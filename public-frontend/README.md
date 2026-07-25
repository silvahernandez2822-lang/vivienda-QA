# Vivienda — Sitio público de adquisición

Sitio público (storefront) en React + Vite + TypeScript que simula el recorrido completo de adquisición de un
cliente: descubrir proyectos, conversar con una asesora virtual (Sofía) impulsada por OpenAI, ser perfilado
progresivamente, y — sin que el visitante lo note — crear y calificar un Lead real en el backend Django
(`../vivienda_backend`), hasta que aparece automáticamente en el Inbox del asesor (`../frontend`).

Es una aplicación **separada** del CRM de asesores (`../frontend`): distinto público, distinto dominio de UI,
mismo backend.

## Stack

- **React 19** + **Vite** + **TypeScript** (strict).
- **Tailwind CSS** + componentes estilo **shadcn/ui** (Radix primitives + `class-variance-authority`).
- **TanStack Query v5** para el catálogo de proyectos (cache, retry, loading/error states).
- **Axios**, sin autenticación (todos los endpoints públicos son `AllowAny`).
- **React Router v6**.
- **Framer Motion** para las animaciones del chat y las micro-interacciones de la UI.
- **lucide-react** para iconografía.

La IA conversacional (extracción estructurada, prompt de la asesora, llamado a OpenAI) vive **enteramente en el
backend** (`apps.storefront.ai` / `apps.storefront.services`) — el frontend nunca llama a OpenAI directamente ni
maneja la API key; solo consume `POST /public/chat/start/` y `POST /public/chat/message/`, que devuelven
exclusivamente la respuesta conversacional + un estado seguro para el cliente (nunca scores, reglas, decisiones
ni IDs internos).

## Estructura (`src/`)

```
src/
├── api/               # cliente Axios + funciones de bajo nivel (projects.ts, chat.ts)
├── app/                # App.tsx (providers + router) y queryClient
├── chat/               # Todo el feature de chat: ChatProvider (estado global),
│                       # ChatWidget/Launcher/Panel, burbujas, indicador de "escribiendo", input
├── components/
│   ├── ui/             # primitives estilo shadcn (button, card, badge, input, textarea, avatar...)
│   └── common/         # Container, SectionHeading, StatusBadge, EmptyState, ErrorState
├── features/projects/  # ProjectCard/Grid/Filters, galería, amenidades, CTA "hablar con un asesor"...
├── landing/            # Secciones de la home: Hero, FeaturedProjects, Benefits, HowItWorks, ChatCallout
├── layouts/            # Navbar, Footer, PublicLayout
├── pages/              # HomePage, ProjectsPage, ProjectDetailPage, NotFoundPage
├── services/           # chatSession.ts — orquesta api/chat.ts + persistencia en localStorage
├── hooks/              # useProjects, useProject, useChat, useMediaQuery, useOnlineStatus
├── types/domain.ts     # tipos alineados 1:1 con las respuestas reales del backend
└── utils/              # cn(), formatters (moneda/fecha/ubicación), storage, ids
```

## Cómo correr

```bash
cd public-frontend
npm install
cp .env.example .env    # ajusta VITE_API_URL si el backend no corre en localhost:8000
npm run dev              # http://localhost:5174
```

Requiere que el backend Django esté corriendo en `http://localhost:8000` con `OPENAI_API_KEY` configurada en su
`.env` y `CORS_ALLOW_ALL_ORIGINS=True` (ya configurado por defecto en
`vivienda_backend/vivienda_backend/settings/local.py`). El catálogo de proyectos se puebla con:

```bash
python manage.py import_projects_catalog
```

## Rutas

| Ruta | Descripción |
|---|---|
| `/` | Home: hero con buscador, proyectos destacados, beneficios, cómo funciona. |
| `/proyectos` | Catálogo completo — `GET /api/v1/public/projects/`, con búsqueda y filtro por ciudad en cliente. |
| `/proyectos/:slug` | Detalle del proyecto — `GET /api/v1/public/projects/{slug}/`. |

El chat (`Sofía`) se renderiza una sola vez en la raíz de la app (`ChatWidget`, montado en `App.tsx`) y persiste
al navegar entre rutas.

## Integración con el backend

- `GET /api/v1/public/projects/` y `GET /api/v1/public/projects/:slug/` — catálogo público, nunca hardcodeado en
  el frontend; es la misma tabla `Project` que usa el CRM.
- `POST /api/v1/public/chat/start/` — primera interacción: crea el Lead mínimo + la Conversación en el backend y
  devuelve el saludo inicial de la IA.
- `POST /api/v1/public/chat/message/` — cada mensaje del visitante: el backend corre el turno de la IA, la
  extracción estructurada oculta, sincroniza el Lead/Perfil real, y deja que el motor de reglas/scoring/
  recomendación/decisión reaccione automáticamente (sin que el frontend dispare nada de eso explícitamente).

### Estrategia de sesión / una sola conversación por visita

Un mismo navegador reutiliza siempre la **misma** Conversación/Lead mientras dure la sesión (persistida en
`localStorage`, ver `src/services/chatSession.ts`), sin importar si el visitante abre el chat desde la home o
desde distintas páginas de proyecto — igual que documenta el propio backend en
`apps.storefront.api.views.ChatStartView`. `ChatProvider` además comparte una única promesa "en vuelo" para
iniciar la conversación (`ensureConversation`), de forma que si el visitante escribe y envía un mensaje antes de
que llegue el saludo inicial, **no** se dispara una segunda llamada a `chat/start/` (lo que hubiera creado un
Lead duplicado).

## Experiencia de chat

- Burbujas estilo WhatsApp (colas, avatar, timestamp, recibos de lectura: reloj → check → doble check azul).
- Indicador de "escribiendo..." con demora mínima artificial para que las respuestas de la IA nunca se sientan
  instantáneas/robóticas.
- Persistencia del historial en `localStorage`: sobrevive a un refresh de página.
- Manejo de errores: banner de conexión perdida (`navigator.onLine`), reintento por mensaje fallido, mensajes en
  español siempre seguros para el cliente (nunca se exponen errores técnicos crudos).
- Aviso local (no enviado al backend) cuando `reached_advisor_stage` pasa a `true`, celebrando que el lead ya
  puede conectarse con un asesor humano — el resto del tiempo la UI nunca menciona scores, reglas ni decisiones.
- Panel flotante en escritorio (esquina inferior derecha) y pantalla completa en móvil.

## Notas de implementación

- `income_range`, `has_preapproval`, etc. se derivan del lado del **backend** — el frontend jamás calcula ni
  envía datos de negocio, solo texto libre del usuario.
- El catálogo no usa paginación (el backend expone `pagination_class = None`); la búsqueda/filtro por ciudad en
  `/proyectos` es 100% en cliente sobre la lista ya cargada.
- `formatLocation()` (`src/utils/formatters.ts`) deduplica partes de ubicación repetidas — varias filas del
  catálogo importado desde Excel tienen `city` y `locality_or_municipality` idénticos.
