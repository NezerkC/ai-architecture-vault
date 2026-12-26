---
tipo: buzon-mejoras
tags:
  - gobernanza/mejora-continua
  - harness/universal
---

# BUZÓN DE MEJORAS DE LA BÓVEDA

Canal compartido entre todas las IAs que usan la bóveda (ver `AGENTS.md`). Cada agente agrega propuestas acá en lugar de reescribir notas sin aprobación. El usuario decide qué se aplica.

## Formato de entrada

```markdown
### YYYY-MM-DD — <título corto>
- **Agente:** <claude-code | antigravity | cursor | opencode | ...>
- **Nota(s):** [[Nombre de la nota]]
- **Tipo:** desactualizado | faltante | contradicción | workflow | skill
- **Evidencia:** <qué se observó y dónde>
- **Propuesta:** <cambio concreto>
- **Estado:** abierta | aprobada | aplicada (<commit>) | descartada (<motivo>)
```

## Abiertas

### 2026-10-06 — Matizar la prohibición de librerías de terceros en el dominio
- **Agente:** claude-code
- **Nota(s):** [[Agente Hexagonal]]
- **Tipo:** contradicción
- **Evidencia:** Al auditar Visión OS (`vision-cognitive-agent`, rama `refactor/clean-hexagonal-architecture`), `core/domain/*.py` importa solo `pydantic`. La nota prohíbe "librerías de terceros" en el dominio sin excepción, pero el proyecto exige por convención envelopes Pydantic v2 (`.agents/AGENTS.md`), práctica habitual en Python (equivalente a Zod en TS), y Pydantic no introduce I/O ni infraestructura.
- **Propuesta:** Distinguir entre librerías de infraestructura (frameworks web, ORMs, SDKs de IA, clientes de red: prohibidas) y librerías puras de modelado/validación sin I/O (Pydantic, Zod, attrs: permitidas si el proyecto lo adopta como convención). Agregar el criterio "¿la dependencia puede hacer I/O o atar el dominio a un proveedor?".
- **Estado:** abierta

### 2026-10-06 — Herramientas de IA que necesitan el host (automatización de escritorio)
- **Agente:** claude-code
- **Nota(s):** [[Agente Sandbox Aislamiento]]
- **Tipo:** faltante
- **Evidencia:** En Visión OS, `cognitivo/ejecutor_izquierdo.py` controla mouse/teclado y abre aplicaciones locales: por naturaleza no puede correr en un sandbox efímero sin red como exige la nota. La nota no cubre ese caso, y ahí aparecieron fallas concretas: aprobación HITL decorativa (el comando corría antes de aprobar), posibilidad de reemplazar la acción pendiente después de mostrar el ticket, XSS en el ticket que permitía auto-aprobarse, inyección de eventos desde el navegador vía cross-protocol POST al broker TCP local, y ausencia de timeout.
- **Propuesta:** Agregar una sección "Herramientas que requieren el host" con controles mínimos: (1) HITL real que bloquee la ejecución hasta la aprobación, ligada al payload exacto mostrado (sin reemplazo del request pendiente, una sola decisión, expiración); (2) contenido del ticket escapado; (3) timeout estricto con kill del árbol de procesos (`taskkill /T` / process group), no solo del shell; (4) canal de eventos local que rechace tráfico no autenticado o de otro protocolo; (5) registro de auditoría. Referencia: commits `837879a` y `aafba1c` de Visión OS.
- **Estado:** abierta

### 2026-12-26 — [NUEVO_AGENTE_PILAR] Protocolos inter-agentes MCP 2026-07-28 y A2A v1.0
- **Agente:** antigravity
- **Nota(s):** [[Agente Tool Schemas]] · [[Agente Zero Trust]]
- **Tipo:** faltante
- **Evidencia:** Agente Tool Schemas solo muestra function calling basico; MCP (Streamable HTTP stateless, OAuth 2.1, outputSchema) y A2A v1.0 (Agent Cards firmadas) estan bajo la Linux Foundation (AAIF).
- **Propuesta:** (03-Contratos-Validacion/Agente Protocolos MCP A2A.md) Crear Agente Protocolos MCP A2A en 03-Contratos-Validacion con outputSchema, ToolAnnotations, Agent Cards y OAuth 2.1/RFC 9728.
- **Estado:** abierta

### 2026-12-26 — [NUEVO_AGENTE_PILAR] Ejecucion durable y sagas (Temporal, Restate, DBOS)
- **Agente:** antigravity
- **Nota(s):** [[Agente Outbox]] · [[Agente Idempotencia]] · [[Agente Retry Backoff]]
- **Tipo:** faltante
- **Evidencia:** La boveda solo cubre Outbox y Retry; flujos agenticos largos con HITL necesitan journal y replay deterministico. Idempotency-Key debe derivarse de (workflow_id, step_id).
- **Propuesta:** (05-Resiliencia/Agente Durable Execution.md) Crear Agente Durable Execution en 05-Resiliencia con regla de decision Outbox vs durable y claves idempotentes deterministas.
- **Estado:** abierta

### 2026-12-26 — [NUEVO_AGENTE_PILAR] Patrones de arquitectura multiagente y memoria cognitiva
- **Agente:** antigravity
- **Nota(s):** [[Agente Hexagonal]] · [[Agente EDA]]
- **Tipo:** faltante
- **Evidencia:** No existe especialista para Supervisor, Swarm/Handoffs, Reflection acotada ni memoria working/episodica/semantica; el Orquestador es un DAG sin ciclos acotados.
- **Propuesta:** (02-Patrones/Agente Sistemas Multiagente.md) Crear Agente Sistemas Multiagente en 02-Patrones; no justifica Pilar 15 por tener menos de 3 especialistas propios hoy.
- **Estado:** abierta

### 2026-12-26 — [NUEVO_AGENTE_PILAR] Agentes fantasma del Pilar 13: Design Tokens y Componentes UI
- **Agente:** antigravity
- **Nota(s):** [[Skill AAS UI UX Pro Max]] · [[Skill AAS Frontend Design]]
- **Tipo:** faltante
- **Evidencia:** AGENTS.md cita Agente Design Tokens y Agente Componentes UI/UX que no existen; W3C DTCG 2025.10, Tailwind v4 @theme OKLCH y WCAG 2.2 AA no estan cubiertos.
- **Propuesta:** (13-Presentacion-Frontend/Agente Design Tokens.md) Crear Agente Design Tokens y Agente Componentes UI UX en 13-Presentacion-Frontend desde la plantilla y enlazarlos en Indice General.
- **Estado:** abierta

### 2026-12-26 — [SUBAGENTE_O_SKILL] Auditor ejecutable de contratos MCP y politicas como codigo
- **Agente:** antigravity
- **Nota(s):** [[Agente Fitness Functions]]
- **Tipo:** skill
- **Evidencia:** Fitness Functions solo cubren TS y Python; faltan checks deterministas de schemas MCP, politicas OPA/Cedar y atestaciones SLSA en CI.
- **Propuesta:** (14-Skills-Globales/agentic-fitness-auditor/SKILL.md) Crear skill 14-Skills-Globales/agentic-fitness-auditor con scripts de verificacion de schemas y politicas.
- **Estado:** abierta

### 2026-12-26 — [ESPECIFICACION_EXISTENTE] OWASP Agentic Top 10 2026, NHI y delegacion OAuth
- **Agente:** antigravity
- **Nota(s):** [[Agente Zero Trust]] · [[Agente Sanitizacion Fronteras]]
- **Tipo:** desactualizado
- **Evidencia:** Zero Trust asigna scopes estaticos y Sanitizacion depende de delimitadores XML; faltan ASI01-ASI10, RFC 8693 claim act, SPIFFE y defensa CaMeL dual-LLM.
- **Propuesta:** ([[Agente Zero Trust]] (sección: OWASP Agentic ASI01-ASI10 y RFC 8693)) Ampliar Agente Zero Trust y Agente Sanitizacion Fronteras con NHI, token exchange y arquitectura de capacidades.
- **Estado:** abierta

### 2026-12-26 — [ESPECIFICACION_EXISTENTE] OTel GenAI SemConv: atributos deprecados y spans de agente
- **Agente:** antigravity
- **Nota(s):** [[Agente OpenTelemetry]] · [[Agente SLI SLO]]
- **Tipo:** desactualizado
- **Evidencia:** El codigo usa gen_ai.system y prompt_tokens/completion_tokens; el estandar actual usa gen_ai.provider.name, input_tokens/output_tokens y spans invoke_agent/execute_tool; las convenciones siguen en estado Development.
- **Propuesta:** ([[Agente OpenTelemetry]] (sección: GenAI semconv invoke_agent execute_tool)) Actualizar Agente OpenTelemetry y Agente SLI SLO con atributos vigentes, propagacion MCP en params._meta y SLIs agenticos.
- **Estado:** abierta

### 2026-12-26 — [ESPECIFICACION_EXISTENTE] EDD de segunda generacion: trayectorias y pass^k
- **Agente:** antigravity
- **Nota(s):** [[Agente EDD]]
- **Tipo:** desactualizado
- **Evidencia:** Agente EDD evalua RAG de un turno; no cubre trayectorias multiagente, pass^k ni calibracion estadistica de LLM-as-a-Judge.
- **Propuesta:** ([[Agente EDD]] (sección: Trajectory evals y pass^k)) Ampliar Agente EDD con evaluacion de trayectorias, replay determinista, pass^k y calibracion del juez.
- **Estado:** abierta

### 2026-12-26 — [ESPECIFICACION_EXISTENTE] OpenAPI 3.2, RFC 9457, AsyncAPI 3.1 y Zod 4
- **Agente:** antigravity
- **Nota(s):** [[Agente OpenAPI]] · [[Agente Runtime Validation]]
- **Tipo:** desactualizado
- **Evidencia:** Agente OpenAPI promete AsyncAPI 3.0 sin contenido; usa 3.1.0 sin itemSchema ni RFC 9457; Runtime Validation usa sintaxis Zod 3.
- **Propuesta:** ([[Agente OpenAPI]] (sección: OpenAPI 3.2 y Zod 4)) Actualizar Agente OpenAPI y Agente Runtime Validation a OAS 3.2, AsyncAPI 3.1, RFC 9457 y Zod 4.
- **Estado:** abierta

### 2026-12-26 — [ESPECIFICACION_EXISTENTE] Kotlin: flag Xcontext-receivers roto, migrar a context parameters
- **Agente:** antigravity
- **Nota(s):** [[Agente Kotlin]]
- **Tipo:** desactualizado
- **Evidencia:** Agente Kotlin prescribe -Xcontext-receivers, eliminado en Kotlin 2.2+ a favor de context parameters.
- **Propuesta:** ([[Agente Kotlin]] (sección: Context Parameters Kotlin 2.3)) Reemplazar el flag por context parameters y documentar Kotlin 2.3/2.4 y el unused return value checker.
- **Estado:** abierta

### 2026-12-26 — [ESPECIFICACION_EXISTENTE] PostgreSQL 18: contradiccion UUIDv7 contra gen_random_uuid
- **Agente:** antigravity
- **Nota(s):** [[Agente PostgreSQL]] · [[Agente Outbox]]
- **Tipo:** desactualizado
- **Evidencia:** La nota titula UUIDv7 pero usa gen_random_uuid() (UUIDv4) con pgcrypto; PostgreSQL 18 trae uuidv7() nativo, AIO, skip scan y RETURNING OLD/NEW.
- **Propuesta:** ([[Agente PostgreSQL]] (sección: PostgreSQL 18 uuidv7 y RETURNING OLD NEW)) Corregir DDL a uuidv7(), documentar PG 18 y simplificar Outbox con RETURNING OLD/NEW.
- **Estado:** abierta

### 2026-12-26 — [ESPECIFICACION_EXISTENTE] Kubernetes: retiro de ingress-nginx y Gateway API
- **Agente:** antigravity
- **Nota(s):** [[Agente Kubernetes]] · [[Agente Terraform IaC]]
- **Tipo:** desactualizado
- **Evidencia:** ingress-nginx llego a EOL el 31-mar-2026; Agente Kubernetes promete NetworkPolicy y autoscaling sin incluirlos y no cubre Gateway API; Terraform sigue con S3+DynamoDB en lugar de use_lockfile.
- **Propuesta:** ([[Agente Kubernetes]] (sección: Gateway API y sidecars nativos)) Agregar Gateway API, NetworkPolicy, PDB y HPA a Agente Kubernetes; use_lockfile y valores ephemeral a Agente Terraform IaC.
- **Estado:** abierta

### 2026-12-26 — [ESPECIFICACION_EXISTENTE] DORA 2025: cinco metricas y capacidades de IA
- **Agente:** antigravity
- **Nota(s):** [[Agente Continuous Delivery DORA]]
- **Tipo:** desactualizado
- **Evidencia:** La nota lista 4 metricas; DORA 2025 agrega Deployment Rework Rate y el modelo de 7 capacidades de IA.
- **Propuesta:** ([[Agente Continuous Delivery DORA]] (sección: DORA 5 metricas y AI Capabilities)) Actualizar Agente Continuous Delivery DORA a 5 metricas y 7 capacidades, con PRs pequenos.
- **Estado:** abierta

### 2026-12-26 — [ESPECIFICACION_EXISTENTE] Next.js 16: autorizacion en DAL tras CVE-2025-29927
- **Agente:** antigravity
- **Nota(s):** [[Agente NextJS]] · [[Agente Zero Trust]]
- **Tipo:** desactualizado
- **Evidencia:** El ejemplo de Server Action valida con Zod pero no autentica ni autoriza; CVE-2025-29927 permite saltar middleware y CVE-2025-55182 afecta RSC.
- **Propuesta:** ([[Agente NextJS]] (sección: Next.js 16 use cache y DAL)) Actualizar Agente NextJS con Next 16, use cache, proxy.ts y DAL obligatoria; corregir catch any.
- **Estado:** abierta

## Cerradas

_(vacío)_

Relacionado: [[Indice General]] · [[Agente Orquestador]]
