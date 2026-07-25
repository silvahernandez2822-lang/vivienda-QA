# Lead Intelligence Backend — Vivienda

Backend Django que implementa el **núcleo transaccional y de decisión** de la plataforma de gestión del ciclo de vida de leads para proyectos de vivienda, según la especificación `lead_intelligence_backend_django.md`.

Este documento explica:

1. [Arquitectura general y stack](#1-arquitectura-general-y-stack)
2. [Estructura del proyecto](#2-estructura-del-proyecto)
3. [Modelo de datos completo (app por app)](#3-modelo-de-datos-completo)
4. [Motores de negocio (services/engines)](#4-motores-de-negocio)
5. [API REST](#5-api-rest)
6. [Diagrama de flujo (Mermaid)](#6-diagrama-de-flujo-end-to-end)
7. [Diagrama entidad-relación (Mermaid)](#7-diagrama-entidad-relación-simplificado)
8. [Cómo correr el proyecto](#8-cómo-correr-el-proyecto)
9. [Seeds / datos de demostración](#9-seeds--datos-de-demostración)
10. [Frontend](#10-frontend)
11. [Qué falta / próximos pasos](#11-qué-falta--próximos-pasos)

---

## 1. Arquitectura general y stack

Es un **monolito modular**: un solo proyecto Django, dividido en apps de dominio independientes (`apps/*`) que se comunican entre sí mediante **servicios** y **eventos**, nunca accediendo directamente a las tablas internas de otra app salvo por relaciones de FK explícitas y selectors públicos.

| Capa | Tecnología |
|---|---|
| Framework web | Django 5.2 |
| API | Django REST Framework (DRF) |
| Documentación API | drf-spectacular (OpenAPI 3 / Swagger / Redoc) |
| Autenticación interna | JWT (`djangorestframework-simplejwt`) |
| Autenticación externa (integraciones) | API Key + HMAC (`apps/integrations/authentication.py`) |
| Base de datos | PostgreSQL (producción) / SQLite (fallback local, sin configurar `DATABASE_URL`) |
| Cola de tareas asíncronas | Celery + Redis (broker y result backend) |
| Tareas programadas | Celery Beat |
| Config por entorno | `django-environ` + `.env` |
| CORS | `django-cors-headers` |
| Filtros de queryset | `django-filter` |
| Contenedores | Docker + docker-compose (`docker/`) |

**Principios de diseño aplicados de la spec:**

- **Single Source of Truth**: el modelo `Lead` es la única fuente de verdad del estado del prospecto.
- **Event Sourcing / trazabilidad total**: cada cambio relevante genera un `LeadEvent` inmutable (append-only), lo que permite reconstruir un timeline completo de cualquier lead.
- **Idempotencia**: modelo `IdempotencyKey` para que reintentos de integraciones externas (webhooks) no dupliquen efectos.
- **Máquina de estados explícita**: transiciones de `Lead.status` validadas en `apps/leads/state_machine.py`, no se puede pasar a un estado sin cumplir precondiciones.
- **Motor de reglas declarativo**: `RuleDefinition` almacena condiciones/consecuencias en JSON versionado, evaluado por `apps/rules/engine.py`, sin necesidad de deploy para cambiar reglas de negocio.
- **Scoring explicable**: cada `LeadScore` se descompone en `ScoreFactor`s con contribución y explicación en lenguaje natural (no es una caja negra).
- **Decisión determinística**: el motor de decisiones (`apps/decisions/engine.py`) combina reglas + score + recomendaciones para producir la "next best action", registrando siempre el motivo (`reason_codes`).
- **IA como propuesta, nunca como autoridad**: `apps/ai` solo registra invocaciones (`AIInvocation`) con redacción de PII; cualquier dato que toque el negocio pasa por los mismos services/validaciones que un dato humano.

---

## 2. Estructura del proyecto

```
vivienda_backend/
├── vivienda_backend/              # paquete de configuración del proyecto Django
│   ├── settings/
│   │   ├── base.py                # settings compartidos (apps, DRF, Celery, DB, logging)
│   │   ├── local.py                # desarrollo (DEBUG=True, Celery eager, CORS abierto)
│   │   ├── test.py                 # settings para test runner (sqlite en memoria)
│   │   └── production.py           # settings productivos (seguridad, HSTS, cookies seguras)
│   ├── celery.py                   # bootstrap de la app Celery
│   ├── urls.py                     # agrega api/v1/ de cada app + auth + docs
│   └── __init__.py
├── apps/
│   ├── common/          # utilidades base: modelos abstractos, idempotencia, middleware, excepciones RFC 9457
│   ├── accounts/        # usuarios internos (advisors, managers…) y API clients externos
│   ├── leads/           # entidad Lead, identidades, fuentes, consentimientos, máquina de estados
│   ├── profiling/       # perfilamiento progresivo (banco de preguntas, completitud)
│   ├── conversations/   # hilos de conversación, mensajes e interacciones multicanal
│   ├── events/          # bus de eventos inmutable (event sourcing) de cada Lead
│   ├── projects/        # catálogo de proyectos de vivienda, etapas, reglas de elegibilidad
│   ├── rules/           # motor de reglas de negocio configurable (condición/consecuencia en JSON)
│   ├── scoring/         # motor de scoring explicable basado en reglas
│   ├── recommendations/ # motor de recomendación de proyectos compatible con el lead
│   ├── decisions/       # motor de "next best action" (decisión determinística)
│   ├── nurturing/       # flujos de nutrición (segmentos, pasos automatizados) para leads no listos
│   ├── assignments/     # asignación de leads a asesores comerciales
│   ├── appointments/    # agendamiento de citas/visitas con asesores
│   ├── integrations/    # webhooks/adapters de sistemas externos (Meta, Google, WhatsApp, CRM)
│   ├── ai/              # bitácora de invocaciones de IA + redacción de PII
│   └── analytics/       # endpoints agregados de reporting/dashboard (sin modelos propios)
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml          # api + worker + beat + postgres + redis
├── requirements.txt
├── .env.example
└── manage.py
```

**Convención dentro de cada app de dominio** (cuando aplica):

- `models.py` — entidades persistentes.
- `enums.py` — choices controlados (estado, tipo, canal, etc.).
- `selectors.py` — lecturas / queries reutilizables (read-only).
- `services.py` — casos de uso que mutan estado, validan invariantes y emiten eventos.
- `engine.py` — lógica de motor "puro" (reglas, scoring, recomendación, decisión) desacoplada de HTTP.
- `tasks.py` — tareas Celery (asíncronas / programadas).
- `admin.py` — registro en Django Admin.
- `api/` — `serializers.py`, `views.py`, `urls.py` (capa HTTP/DRF).
- `management/commands/` — comandos `seed_*` para poblar datos de demo.

---

## 3. Modelo de datos completo

> Todos los modelos concretos heredan de `TimeStampedModel` (`id` UUID, `created_at`, `updated_at`) salvo que se indique lo contrario. Los que necesitan control de concurrencia optimista heredan además de `VersionedModel` (agrega `version`).

### 3.1 `common` — utilidades base (sin tablas de negocio)

| Modelo | Para qué sirve |
|---|---|
| `TimeStampedModel` *(abstracto)* | Base de toda entidad mutable: PK UUID (seguro para fusionar registros entre sistemas), `created_at`, `updated_at`. |
| `VersionedModel` *(abstracto)* | Añade `version` (entero) para optimistic locking en updates concurrentes (ej. `Lead`, `LeadProfile`). |
| `IdempotencyKey` | Guarda `key` + `endpoint` + `response_status` + `response_body` de una petición ya procesada, para que un webhook reintentado no duplique efectos secundarios. |

### 3.2 `accounts` — usuarios y credenciales

| Modelo | Para qué sirve |
|---|---|
| `User` | Usuario interno de la plataforma (asesor, gerente, analista, admin). Extiende `AbstractUser` + `role`, `is_active_advisor`, `max_concurrent_leads`, `zones`, `project_focus` (para lógica de asignación). |
| `ApiClient` | Credencial de un canal/integración externa: `key` + `secret_hash` (HMAC), `channel`, `role`, `allowed_ips`, para autenticar webhooks entrantes. |

**Enum `Role`:** `admin`, `operations_manager`, `sales_manager`, `advisor`, `marketing_analyst`, `data_analyst`, `integration_client`, `auditor`.

### 3.3 `leads` — núcleo del dominio

| Modelo | Para qué sirve |
|---|---|
| `Lead` | **La entidad central.** Representa a un prospecto único a lo largo de todo su ciclo de vida: `status` (máquina de estados), `temperature`, datos de contacto primario, `owner` (asesor asignado), `current_score`/`current_score_grade`, `current_decision`, `next_action_at`, `merged_into` (si fue fusionado con otro lead), `outcome_label` (resultado final). Hereda `VersionedModel`. |
| `LeadIdentity` | Identidad normalizada del lead (`email`, `phone`, `whatsapp`, id de Meta/Google, hash de documento) usada para **deduplicación**. Constraint único por `(identity_type, normalized_value)`. |
| `LeadSource` | Registra cada "touch" de adquisición: canal, campaña, `adset_id`/`ad_id`, `landing_page`, payload crudo. Permite atribución multi-touch (`first_touch`/`last_touch`). |
| `Consent` | Consentimiento otorgado/revocado (marketing, procesamiento de datos, plantillas de WhatsApp) con evidencia (`evidence` JSON) para cumplimiento regulatorio. |

**Enums:**
- `LeadStatus`: `new → captured → identified → profiling → profiled → qualified → nurturing/sales_ready → assigned → appointment_scheduled → visited → negotiation → won/lost/disqualified/dormant`.
- `LeadTemperature`: `cold`, `warm`, `hot`.
- `IdentityType`: `email`, `phone`, `whatsapp`, `meta`, `google`, `portal`, `crm`, `document_hash`.
- `Channel`: `meta_ads`, `google_ads`, `whatsapp`, `landing`, `portal`, `contact_center`, `qr`, `fair`, `referral`, `organic`.
- `ConsentType`: `marketing_contact`, `data_processing`, `whatsapp_templates`.
- `OutcomeLabel`: `won`, `lost_no_capacity`, `lost_credit`, `lost_no_contact`, `lost_project_mismatch`, `lost_timing`, `lost_non_affiliate_limit`, `lost_competitor`, `still_nurturing`.

### 3.4 `profiling` — perfilamiento progresivo

| Modelo | Para qué sirve |
|---|---|
| `LeadProfile` | Perfil agregado 1:1 con `Lead`: afiliación, ingresos, empleo, ubicación deseada, capacidad financiera (cuota inicial, ahorros, cesantías, subsidio), estado crediticio, horizonte de compra, presupuesto máximo, `completeness_percentage`. |
| `LeadProfileField` | Traza de **cada dato individual** capturado: `field_name`, `value`, `source_type` (respuesta del lead, canal, asesor, regla de negocio, inferencia de IA...), `confidence`, si fue verificado, y `superseded_by` (para versionar respuestas que cambian). Es la base de auditoría de "de dónde vino cada dato". |

**Enums:** `AffiliationStatus` (`affiliate`, `non_affiliate`, `unknown`, `eligible_to_affiliate`), `CreditStatus`, `PurchaseHorizon`, `SourceType`.

El banco de preguntas controlado vive en `apps/profiling/questions.py` (`QUESTION_BANK`), mapeando 1:1 cada pregunta a un campo de `LeadProfile` y marcando cuáles son "datos mínimos" (`critical`).

### 3.5 `conversations` — interacción multicanal

| Modelo | Para qué sirve |
|---|---|
| `Conversation` | Hilo de conversación con un lead en un canal (WhatsApp, etc.), con `bot_handled`/`human_handoff_at`. |
| `Message` | Mensaje individual dentro de una `Conversation` (dirección, tipo, contenido, payload crudo del proveedor). |
| `Interaction` | Registro más amplio que un mensaje: cualquier contacto con el lead (llamada, visita, nota, override manual), usado para el timeline general. |

### 3.6 `events` — event sourcing

| Modelo | Para qué sirve |
|---|---|
| `LeadEvent` | **Tabla de eventos inmutable (append-only).** Cada acción de negocio relevante sobre un lead genera un registro: `event_type`, `payload`, `actor_type`/`actor_id`, `correlation_id` (agrupa eventos de una misma operación), `causation_id` (evento que lo originó), `schema_version`. Es la fuente de verdad para reconstruir el timeline/historial completo y para auditoría. |

**Enum `EventType`** (24 valores): `lead.created`, `lead.identity_added`, `lead.source_added`, `lead.duplicate_detected`, `lead.merged`, `lead.status_changed`, `lead.profile_started`, `lead.profile_field_recorded`, `lead.profile_completed`, `lead.affiliation_verified`, `lead.rule_executed`, `lead.score_calculated`, `lead.recommendations_generated`, `lead.decision_made`, `lead.nurture_enrolled`, `lead.nurture_step_completed`, `lead.assigned`, `lead.appointment_scheduled`, `lead.visit_completed`, `lead.negotiation_started`, `lead.won`, `lead.lost`, `lead.synced_to_crm`, `lead.consent_recorded`, `lead.interaction_recorded`.

### 3.7 `projects` — catálogo de vivienda

| Modelo | Para qué sirve |
|---|---|
| `Project` | Proyecto de vivienda: ubicación, rango de precio/ingreso, `allows_non_affiliates`, `affiliate_priority` (para la regla 90/10), unidades disponibles, brochure/tour virtual. |
| `ProjectStage` | Etapa/fase de un proyecto (fecha de entrega, precios y unidades propias de esa etapa). |
| `ProjectEligibilityRule` | Regla de elegibilidad de un lead para un proyecto (`rule_type` + `operator` + `expected_value`), puede ser restricción dura (`is_hard_constraint`) o solo ponderar el score de compatibilidad (`weight`). |
| `ProjectBuyerProfile` | Distribución histórica del perfil de compradores de un proyecto (snapshot), usada como **señal** adicional del recomendador, nunca como exclusión dura. |

**Enums:** `ProjectStatus` (`draft`, `active`, `paused`, `sold_out`, `closed`), `EligibilityRuleType` (ingreso mínimo, presupuesto, ubicación, afiliación, horizonte de compra, capacidad de cuota inicial, subsidio, tipo de hogar, disponibilidad), `RuleOperator` (`eq`, `neq`, `gte`, `lte`, `gt`, `lt`, `in`, `contains`, `exists`).

### 3.8 `rules` — motor de reglas de negocio

| Modelo | Para qué sirve |
|---|---|
| `RuleDefinition` | Regla de negocio versionada y declarativa: `condition` (JSON) + `consequence` (JSON), `scope`, `priority`, `active`, ventana de vigencia (`effective_from`/`effective_until`). Permite cambiar reglas de negocio **sin deploy**. |
| `RuleExecution` | Auditoría de cada evaluación de una regla contra un lead: `input_snapshot`, si hizo match, `result`, tiempo de ejecución. |

### 3.9 `scoring` — motor de scoring explicable

| Modelo | Para qué sirve |
|---|---|
| `ScoreModel` | Configuración versionada del modelo de scoring (pesos/métricas en JSON), permite tener varios modelos activos/histórico (`code` + `version` único). |
| `LeadScore` | Resultado de una corrida de scoring para un lead: `score`, `grade` (A-D), `probability`, `input_snapshot`, `trigger` (qué disparó el cálculo). |
| `ScoreFactor` | **Cada factor que contribuyó al score**, con `contribution` (+/-), `direction` y `explanation` en lenguaje natural — el score nunca es una caja negra. |

### 3.10 `recommendations` — motor de recomendación de proyectos

| Modelo | Para qué sirve |
|---|---|
| `RecommendationRun` | Una ejecución del motor de recomendación para un lead (snapshot de entrada, estado). |
| `ProjectRecommendation` | Proyecto sugerido dentro de una corrida, con `rank`, `compatibility_score`, `eligible`, `reasons`/`blockers` (explicabilidad) y `estimated_financing` (cuota inicial/saldo estimados). |

### 3.11 `decisions` — motor de next-best-action

| Modelo | Para qué sirve |
|---|---|
| `Decision` | La decisión determinística tomada para un lead en un momento dado: `decision_type` (ej. `recommend_projects`, `send_to_advisor`, `schedule_visit`, `enroll_nurture`, `reprofile_later`, `pause_contact`, `mark_not_eligible`, `manual_review`), `status`, `score_snapshot`, `recommendation_run` asociado, `reason_codes` + `explanation`, `next_action`, `decided_by` (`engine` o usuario), `superseded_by` (si una decisión posterior la reemplazó). |
| `DecisionOverride` | Auditoría de cuándo un humano **sobrescribe** una decisión del motor (`previous_value`/`new_value`/`reason`). |

**Enums:** `DecisionType`, `DecisionStatus` (`active`, `executed`, `overridden`, `superseded`).

### 3.12 `nurturing` — flujos de nutrición

| Modelo | Para qué sirve |
|---|---|
| `NurtureSegment` | Segmento de nutrición con condiciones de entrada/salida en JSON (ej. "lead frío sin presupuesto suficiente"). |
| `NurtureEnrollment` | Inscripción de un lead a un segmento: `status`, `next_step_at`, `exited_at`/`exit_reason`. |
| `NurtureStep` | Paso individual programado/ejecutado dentro de una inscripción (tipo de acción, canal, plantilla, resultado). |

### 3.13 `assignments` — asignación a asesores

| Modelo | Para qué sirve |
|---|---|
| `Assignment` | Asigna un lead a un asesor (`advisor`), opcionalmente ligado a un `project`, con `priority`, `sla_due_at` y motivo de asignación. |

**Enum `AssignmentStatus`:** `pending`, `accepted`, `completed`, `reassigned`, `expired`.

### 3.14 `appointments` — citas/visitas

| Modelo | Para qué sirve |
|---|---|
| `Appointment` | Cita agendada entre lead y asesor: tipo (`visit`, `call`, `virtual_meeting`, `general`), horario, ubicación/`meeting_url`, `external_calendar_id`. |

**Enums:** `AppointmentType`, `AppointmentStatus` (`scheduled`, `confirmed`, `completed`, `cancelled`, `no_show`).

### 3.15 `integrations` — sistemas externos

| Modelo | Para qué sirve |
|---|---|
| `ExternalSync` | Estado de sincronización de un lead contra un sistema externo (CRM, calendario, servicio de afiliación): último intento, último éxito, último error, payload. |

`apps/integrations/ports.py` define las interfaces (puertos) de estos sistemas externos y `adapters.py` sus implementaciones mock, siguiendo un patrón de puertos y adaptadores para poder reemplazar integraciones reales sin tocar el dominio.

### 3.16 `ai` — trazabilidad de invocaciones de IA

| Modelo | Para qué sirve |
|---|---|
| `AIInvocation` | Registro **obligatorio** de cada llamada a un proveedor de IA: caso de uso, proveedor/modelo, `input_redacted` (PII removida vía `redaction.py`), `output`, `confidence`, latencia, tokens, costo. Garantiza que la IA nunca actúa "en silencio": toda sugerencia queda auditada. |

### 3.17 `analytics` — reporting

No tiene modelos propios: expone `selectors.py` que agregan datos de las demás apps (funnel, conversión por canal, regla 90/10, tiempo de ciclo de vida, desempeño de asesores) vía endpoints de solo lectura.

---

## 4. Motores de negocio

| Motor | Archivo | Entrada | Salida |
|---|---|---|---|
| **Máquina de estados** | `apps/leads/state_machine.py` | estado actual + estado destino | valida transición o levanta error de dominio |
| **Motor de reglas** | `apps/rules/engine.py` | `Lead` + `RuleDefinition`s activas | `RuleExecution`s (match/no match + consecuencia) |
| **Motor de scoring** | `apps/scoring/engine.py` | perfil del lead + reglas de scoring | `LeadScore` + `ScoreFactor`s explicables |
| **Motor de recomendación** | `apps/recommendations/engine.py` | perfil del lead + catálogo de `Project` | `RecommendationRun` + `ProjectRecommendation`s rankeadas |
| **Motor de decisión** | `apps/decisions/engine.py` | score + recomendaciones + reglas | `Decision` (next best action) con `reason_codes` |
| **Servicios de captura/transición de lead** | `apps/leads/services.py` | payload externo (webhook/API) | `Lead` creado/actualizado + eventos emitidos |

Todos los motores son **funciones puras / deterministas** desacopladas de la capa HTTP: reciben datos, devuelven un resultado + explicación, y son las *views*/*tasks* quienes los invocan y persisten el resultado.

---

## 5. API REST

Todo vive bajo el prefijo `/api/v1/`, un módulo `api/urls.py` por app (ver `vivienda_backend/urls.py`). Endpoints principales por dominio:

| Recurso | Rutas clave |
|---|---|
| **Auth** | `POST /api/v1/auth/token/`, `POST /api/v1/auth/token/refresh/` (JWT) |
| **Leads** | `GET/POST /api/v1/leads/`, `GET /api/v1/leads/{id}/`, `POST /api/v1/leads/{id}/status-transition/`, `POST /api/v1/leads/{id}/merge/`, `GET /api/v1/leads/{id}/summary/`, `GET /api/v1/leads/{id}/timeline/`, `GET /api/v1/leads/{id}/next-best-action/` |
| **Profiling** | `GET/PATCH /api/v1/leads/{id}/profile/`, `POST /api/v1/leads/{id}/profile/answers/`, `GET /api/v1/leads/{id}/profile/missing-fields/`, `POST /api/v1/leads/{id}/profile/verify-field/` |
| **Scoring** | `POST /api/v1/leads/{id}/scores/calculate/`, `GET /api/v1/leads/{id}/scores/`, `GET /api/v1/leads/{id}/scores/latest/` |
| **Recommendations** | `POST /api/v1/leads/{id}/recommendations/generate/`, `GET /api/v1/leads/{id}/recommendations/latest/`, `POST .../select/`, `POST .../reject/` |
| **Decisions** | `POST /api/v1/leads/{id}/decisions/evaluate/`, `GET /api/v1/leads/{id}/decisions/`, `GET .../current/`, `POST .../{decision_id}/execute/`, `POST .../{decision_id}/override/` |
| **Nurturing** | `GET /api/v1/leads/{id}/nurture/`, `POST .../enroll/`, `POST .../exit/`, `POST .../pause/`, `POST .../resume/` |
| **Assignments** | `GET/POST /api/v1/assignments/`, `POST .../{id}/accept/`, `.../complete/`, `.../reassign/`, `GET /api/v1/advisor/inbox/` |
| **Appointments** | CRUD `/api/v1/appointments/`, `.../confirm/`, `.../no-show/`, `GET /api/v1/availability/` |
| **Projects** | CRUD `/api/v1/projects/`, reglas de elegibilidad anidadas |
| **Events** | `GET /api/v1/events/` (filtrable por lead) |
| **Rules** | CRUD `/api/v1/rules/`, `POST /api/v1/rules/evaluate/` |
| **Integrations (webhooks)** | `POST /api/v1/webhooks/meta/leads/`, `.../google/leads/`, `.../whatsapp/messages/`, `.../forms/{form_code}/` (auth por API Key/HMAC) |
| **Analytics** | `GET /api/v1/analytics/funnel/`, `.../conversion/`, `.../channels/`, `.../projects/`, `.../nurture/`, `.../advisors/`, `.../scoring/`, `.../regulatory-90-10/`, `.../lead-cycle-time/` |
| **Advisor (agregados para el frontend)** | `GET /api/v1/advisor/inbox/` (bandeja del asesor), `GET /api/v1/advisor/leads/{id}/workspace/` (dossier 360° del lead: perfil + score + recomendaciones + next-best-action + timeline en un solo request) |
| **Docs** | `GET /api/schema/`, `GET /api/docs/` (Swagger), `GET /api/redoc/` |

Autenticación: **JWT** (`Authorization: Bearer <token>`) para usuarios internos; **API Key + HMAC** (`apps/integrations/authentication.py`) para webhooks/integraciones de canales externos.

---

## 6. Diagrama de flujo end-to-end

Flujo real validado (ver sección de pruebas), desde la captura del lead hasta la decisión de siguiente acción:

```mermaid
flowchart TD
    A["Canal externo\n(Meta Ads / Google / WhatsApp / Landing)"] -->|webhook + API Key/HMAC| B["apps.integrations\nWebhookView"]
    UI["Usuario interno\n(Postman / Frontend)"] -->|JWT| C["apps.leads.api\nLeadViewSet.create"]

    B --> D["CaptureLeadService"]
    C --> D

    D --> E{"¿Identidad ya existe?\n(email/phone/doc_hash)"}
    E -- sí --> E1["Vincular a Lead existente\n+ evento lead.duplicate_detected"]
    E -- no --> E2["Crear nuevo Lead\n(status = new → captured)"]

    E1 --> F
    E2 --> F["Emitir LeadEvent(s):\nlead.created / identity_added /\nsource_added / consent_recorded /\nstatus_changed"]

    F --> G["apps.profiling\nProfileAnswersView"]
    G --> H["record_profile_answer()\nactualiza LeadProfile + LeadProfileField"]
    H --> I{"¿Completeness >= mínimo\nconfigurado (LEAD_MIN_PROFILE_COMPLETENESS)?"}
    I -- no --> G
    I -- sí --> J["status: profiling → profiled/qualified"]

    J --> K["apps.decisions\nEvaluateDecisionView"]
    K --> L["RuleEngine.evaluate()\n(apps.rules)"]
    K --> M["ProjectRecommender.run()\n(apps.recommendations)"]
    K --> N["ScoreEngine.calculate()\n(apps.scoring)"]

    L --> O["DecisionEngine.decide()"]
    M --> O
    N --> O

    O --> P{"Tipo de decisión"}
    P -->|"score alto + proyecto compatible"| Q["send_to_advisor /\nrecommend_projects"]
    P -->|"score bajo / datos incompletos"| R["reprofile_later /\nrequest_missing_data"]
    P -->|"no listo para ventas"| S["enroll_nurture"]
    P -->|"no elegible"| T["mark_not_eligible / pause_contact"]

    Q --> U["apps.assignments\nAssignment(lead, advisor)"]
    U --> V["apps.appointments\nAppointment scheduling"]
    V --> W["Lead.status = visited/negotiation"]

    S --> X["apps.nurturing\nNurtureEnrollment + NurtureStep\n(Celery Beat periódico)"]
    X -->|"reingresa cuando cambia perfil"| G

    W --> Y{"Resultado"}
    Y -->|gana| Z1["Lead.status = won\nOutcomeLabel.won"]
    Y -->|pierde| Z2["Lead.status = lost\nOutcomeLabel.lost_*"]

    O -.->|"cada paso emite"| EV["apps.events.LeadEvent\n(append-only, correlation_id compartido)"]
    Z1 -.-> EV
    Z2 -.-> EV

    subgraph "Observabilidad / Auditoría"
      EV --> TL["/leads/{id}/timeline/\nreconstrucción cronológica"]
      K -.-> AI1["apps.ai.AIInvocation\n(si algún paso usa IA, con PII redactada)"]
      O -.-> DO["DecisionOverride\n(si un humano corrige la decisión)"]
    end
```

---

## 7. Diagrama entidad-relación (simplificado)

```mermaid
erDiagram
    LEAD ||--o{ LEAD_IDENTITY : tiene
    LEAD ||--o{ LEAD_SOURCE : tiene
    LEAD ||--o{ CONSENT : otorga
    LEAD ||--|| LEAD_PROFILE : perfila
    LEAD ||--o{ LEAD_PROFILE_FIELD : registra
    LEAD ||--o{ LEAD_EVENT : emite
    LEAD ||--o{ CONVERSATION : participa
    LEAD ||--o{ INTERACTION : registra
    LEAD ||--o{ RULE_EXECUTION : evalua
    LEAD ||--o{ LEAD_SCORE : calcula
    LEAD ||--o{ RECOMMENDATION_RUN : genera
    LEAD ||--o{ DECISION : recibe
    LEAD ||--o{ NURTURE_ENROLLMENT : inscribe
    LEAD ||--o{ ASSIGNMENT : asigna
    LEAD ||--o{ APPOINTMENT : agenda
    LEAD ||--o{ EXTERNAL_SYNC : sincroniza
    LEAD ||--o{ AI_INVOCATION : invoca
    LEAD }o--o| LEAD : merged_into

    USER ||--o{ LEAD : owns
    USER ||--o{ ASSIGNMENT : advisor
    USER ||--o{ APPOINTMENT : advisor
    USER ||--o{ DECISION_OVERRIDE : overrides

    PROJECT ||--o{ PROJECT_STAGE : tiene
    PROJECT ||--o{ PROJECT_ELIGIBILITY_RULE : define
    PROJECT ||--o{ PROJECT_BUYER_PROFILE : historico
    PROJECT ||--o{ PROJECT_RECOMMENDATION : sugerido_en
    PROJECT ||--o{ ASSIGNMENT : contexto
    PROJECT ||--o{ APPOINTMENT : contexto
    PROJECT ||--o| LEAD_PROFILE : interested_project

    RECOMMENDATION_RUN ||--o{ PROJECT_RECOMMENDATION : contiene
    RECOMMENDATION_RUN ||--o| DECISION : soporta

    SCORE_MODEL ||--o{ LEAD_SCORE : produce
    LEAD_SCORE ||--o{ SCORE_FACTOR : explica

    RULE_DEFINITION ||--o{ RULE_EXECUTION : origina

    NURTURE_SEGMENT ||--o{ NURTURE_ENROLLMENT : agrupa
    NURTURE_ENROLLMENT ||--o{ NURTURE_STEP : ejecuta

    CONVERSATION ||--o{ MESSAGE : contiene

    DECISION ||--o{ DECISION_OVERRIDE : puede_ser_corregida
    DECISION }o--o| DECISION : superseded_by
```

---

## 8. Cómo correr el proyecto

### Local (SQLite, sin Docker)

```powershell
cd vivienda_backend
python -m venv ..\env
..\env\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env    # dejar DATABASE_URL sin definir para usar SQLite
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

Documentación interactiva disponible en `http://127.0.0.1:8000/api/docs/`.

### Con Docker (PostgreSQL + Redis + Celery)

```bash
cd docker
docker compose up --build
```

Levanta: `api` (Django/DRF), `worker` (Celery), `beat` (Celery Beat), `db` (PostgreSQL), `redis`.

### Variables de entorno relevantes (`.env`)

| Variable | Para qué sirve |
|---|---|
| `DATABASE_URL` | Si se define, usa PostgreSQL; si se omite, cae a SQLite local. |
| `CELERY_TASK_ALWAYS_EAGER` | En `True` (default local) ejecuta tareas Celery de forma síncrona, sin necesitar worker/Redis corriendo. |
| `NON_AFFILIATE_QUOTA_RATIO` | Parámetro de negocio para la regla 90/10 (cuota máxima de leads no afiliados). |
| `LEAD_MIN_PROFILE_COMPLETENESS` | % mínimo de completitud de perfil requerido antes de pasar a scoring/decisión. |

---

## 9. Seeds / datos de demostración

| Comando | Qué crea |
|---|---|
| `python manage.py seed_projects` | 12 proyectos de vivienda de ejemplo (Bogotá, Cajicá, Chía, Girardot, Soacha) con precios y elegibilidad. |
| `python manage.py seed_rules` | Reglas de negocio base (elegibilidad, priorización, regla 90/10). |
| `python manage.py seed_score_model` | Modelo de scoring `rules_v1` con sus factores explicables. |
| `python manage.py seed_nurture_segments` | Segmentos de nutrición base. |
| `python manage.py seed_demo_users` | Usuarios internos de ejemplo (admin, asesores). |
| `python manage.py import_brochure_links` | Utilidad para cargar URLs de brochures de proyectos. |

### Flujo de prueba manual validado

1. `POST /api/v1/auth/token/` → JWT.
2. `POST /api/v1/leads/` → captura lead (identidad + fuente + consentimiento) → dispara eventos.
3. `POST /api/v1/leads/{id}/profile/answers/` (una por pregunta del `QUESTION_BANK`) → perfil llega a 100% de completitud.
4. `POST /api/v1/leads/{id}/decisions/evaluate/` → corre reglas + score + recomendaciones → devuelve `Decision` con `reason_codes` explicables.
5. `GET /api/v1/leads/{id}/scores/latest/` → score desglosado en `ScoreFactor`s.
6. `GET /api/v1/leads/{id}/recommendations/latest/` → proyectos rankeados con razones/bloqueos.
7. `GET /api/v1/leads/{id}/timeline/` → reconstrucción cronológica de todos los `LeadEvent`.

---

## 10. Frontend

El frontend (React 19 + Vite + TypeScript + Tailwind/shadcn + TanStack Query) vive en `../frontend`, generado a partir de `cursor_frontend_instructions.md`. Consume este backend vía JWT contra `/api/v1/`, con dos vistas principales:

- **Advisor Inbox** (`/inbox`) → `GET /api/v1/advisor/inbox/`.
- **Lead Workspace 360°** (`/leads/:id/workspace`) → `GET /api/v1/advisor/leads/{id}/workspace/`.

Ver `../frontend/README.md` para instrucciones de instalación y arquitectura del lado del cliente. Ambos endpoints "advisor" en `apps/analytics` fueron ampliados específicamente para esta integración, de forma que devuelven exactamente la forma `AdvisorWorkspaceResponse`/`AdvisorInboxItem` que el frontend espera, en una sola llamada (score con factores explicables, recomendaciones con razones/bloqueos, next-best-action y timeline incluidos).

## 11. Qué falta / próximos pasos

- **Serializers explícitos en algunas `APIView`** (actualmente varias vistas de acción usan `Serializer` inline o ninguno): genera warnings cosméticos en drf-spectacular, no afecta funcionalidad.
- **`OpenApiAuthenticationExtension`** para `ApiKeyAuthentication`, para que el schema de Swagger documente correctamente la autenticación de webhooks.
- **Adapters reales de integración** (`apps/integrations/adapters.py`): actualmente son mocks; falta conectar CRM/calendario/servicio de afiliación reales.
- **Tests automatizados** (unit/integration) — no se generaron en esta iteración, se validó manualmente vía API.
- **Autenticación de producción** (rotación de secretos, política de expiración de JWT, rate limiting en webhooks).
