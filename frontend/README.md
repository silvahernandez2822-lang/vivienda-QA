# Lead Intelligence — Frontend

Frontend en React + Vite + TypeScript para la plataforma "Lead Intelligence", construido según `cursor_frontend_instructions.md` e integrado contra el backend Django en `../vivienda_backend`.

## Stack

- **React 19** + **Vite** + **TypeScript** (strict).
- **Tailwind CSS** + componentes estilo **shadcn/ui** (Radix primitives + `class-variance-authority`), escritos a mano en `src/components/ui/`.
- **TanStack Query v5** para fetching/cache de datos del servidor.
- **Axios** con interceptores JWT (inyección de token + refresh automático en 401).
- **React Router v6** para el enrutamiento.
- **React Hook Form + Zod** para el formulario de login.
- **Zustand** para el estado de sesión (`useAuthStore`).
- **lucide-react** para iconografía.

## Estructura (`src/`)

```
src/
├── api/axios.ts              # instancia Axios + interceptores JWT + RFC 9457
├── components/
│   ├── ui/                   # primitives estilo shadcn (button, input, card, badge, tabs, scroll-area, label)
│   ├── domain/                # badges de dominio (LeadStatusBadge, ScoreGradeBadge, TemperatureBadge)
│   └── layout/AppLayout.tsx  # header + nav + logout
├── features/
│   ├── auth/                 # LoginPage, ProtectedRoute, useAuth (Zustand), authApi
│   ├── workspace/             # InboxPage (bandeja del asesor) + workspaceApi
│   └── lead-360/              # Lead Workspace 360°: profile card, score card,
│                               # recommendations card, next-best-action card, timeline feed
├── types/domain.ts           # interfaces TS (Lead, ScoreFactor, ProjectRecommendation, LeadEvent, AdvisorWorkspaceResponse...)
├── lib/utils.ts               # helper `cn()` (clsx + tailwind-merge)
└── App.tsx                    # QueryClientProvider + BrowserRouter + rutas
```

## Cómo correr

```bash
cd frontend
npm install
cp .env.example .env   # ajusta VITE_API_URL si el backend no corre en localhost:8000
npm run dev            # http://localhost:5173
```

Requiere que el backend Django esté corriendo en `http://localhost:8000` con `CORS_ALLOW_ALL_ORIGINS=True` (ya configurado por defecto en `vivienda_backend/vivienda_backend/settings/local.py`).

### Credenciales de demo

Corre en el backend, si aún no lo has hecho:

```bash
python manage.py seed_demo_users        # crea advisor_laura / advisor_carlos (password: ChangeMe123!)
python manage.py seed_demo_assignment   # asigna leads existentes a los asesores demo para poblar el Inbox
```

Luego inicia sesión en `/login` con `advisor_laura` / `ChangeMe123!`.

## Rutas

| Ruta | Descripción |
|---|---|
| `/login` | Formulario de autenticación (JWT). |
| `/inbox` | Bandeja del asesor — `GET /api/v1/advisor/inbox/`. |
| `/leads/:id/workspace` | Vista 360° del lead — `GET /api/v1/advisor/leads/{id}/workspace/`. |

## Integración con el backend

- **Autenticación**: `POST /api/v1/auth/token/` (login) y `POST /api/v1/auth/token/refresh/` (refresh automático transparente cuando cualquier request responde 401).
- **Errores**: el backend responde en formato RFC 9457 (`Problem Details`). `getProblemMessage()` en `src/api/axios.ts` extrae un mensaje legible (prioriza `errors.<campo>`, luego `detail`, luego `title`).
- **Endpoints agregados para minimizar requests** (implementados/ajustados en el backend como parte de esta integración, en `apps/analytics`):
  - `GET /api/v1/advisor/inbox/` → lista de `AdvisorInboxItem` (lead, score, grado, estado, SLA, próxima cita).
  - `GET /api/v1/advisor/leads/{id}/workspace/` → `AdvisorWorkspaceResponse` completo (lead, perfil, score con factores explicables, recomendaciones con razones/bloqueos, next-best-action, timeline de eventos).

## Notas de implementación

- El hidratado de sesión (`useAuthStore`) se calcula **de forma síncrona** al crear el store (no en un `useEffect`), para evitar un bug de carrera donde un *hard reload* en una ruta protegida redirigía brevemente a `/login` antes de que la sesión persistida en `localStorage` pudiera restaurarse.
- Los valores de enums crudos del backend (`4_8_smlv`, `0_3_months`, etc.) se traducen a texto legible en `src/features/lead-360/profileLabels.ts`.
- Los iconos y colores de cada tipo de evento del timeline están centralizados en `src/features/lead-360/eventTypeMeta.ts`.
- Por ahora la app es de solo lectura de datos (spec, sección "Notas finales"): la mutación de estados, envío de mensajes, etc. queda para la siguiente iteración.
