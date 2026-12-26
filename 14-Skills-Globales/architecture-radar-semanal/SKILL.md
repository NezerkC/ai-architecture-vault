---
name: architecture-radar-semanal
description: Automatización semanal de vigilancia tecnológica, informe ejecutivo y triaje arquitectónico para ai-architecture-vault. Analiza todos los pilares (01-13) y skills (14), investiga novedades funcionales con subagentes en paralelo, valida hallazgos con Pydantic v2 / JSON Schema y dictamina si cada novedad debe integrarse como Nuevo Pilar, Nuevo Agente Especialista, Subagente/Skill Ejecutable o Especificación en un Agente existente, preparando propuestas gobernadas para 00-Buzon-Mejoras.md.
---

# Architecture Radar Semanal (Vigilancia & Triaje Gobernado)

Pipeline multiagente determinista para mantener `ai-architecture-vault` sincronizada con el estado del arte de ingeniería de software, arquitectura cloud-native y sistemas multiagente sin violar la gobernanza de `AGENTS.md`.

## 1. Arquitectura del Pipeline (Scatter-Gather + Triaje Hexagonal)

```mermaid
flowchart LR
    T["1. Extracción de Tópicos\nradar_vault.py topics"] --> SG["2. Scatter-Gather Subagentes\nBúsqueda Web por Pilares 01-13"]
    SG --> V["3. Validación CDD & Triaje\nradar_vault.py triage (Pydantic v2)"]
    V --> R["4. Informe Semanal + Propuestas\n00-Buzon-Mejoras.md (sin mutar notas)"]
    R --> L["5. Gate de Integridad\npython3 check_vault.py"]
```

## 2. Matriz de Decisión de Integración (Ontología Metro)

Cada novedad funcional validada pasa por el motor de triaje interno (`radar_vault.py triage`) que evalúa su naturaleza operativa, cohesión de dominio y solapamiento con notas existentes:

| Dictamen (`tipo_integracion`) | Condición Arquitectónica | Artefacto Destino en la Bóveda |
| :--- | :--- | :--- |
| **`NUEVO_PILAR`** | Inaugura un *Bounded Context* ortogonal que no pertenece cohesivamente a ninguno de los Pilares `01`–`13` y agrupa 3+ especialistas futuros. | Nueva estación `XX-<Nombre>/` usando `00-TEMPLATE-Pilar-Dominio.md`. |
| **`NUEVO_AGENTE_PILAR`** | Estándar de referencia duradero (*Concepts > Code*), protocolo o adaptador primario con invariantes propias sin estación especialista dueña hoy. | Nueva nota `Agente <Tema>.md` dentro de un Pilar `01`–`13` e indexada en `Indice General.md`. |
| **`SUBAGENTE_O_SKILL`** | Flujo operativo multi-paso, auditoría automatizada, CLI/script ejecutable o rol de subagente delegable con entradas/salidas deterministas. | Nueva carpeta `14-Skills-Globales/<slug>/SKILL.md` (o `Skill AAS *.md`) compilada con `compilar_agentes.py`. |
| **`ESPECIFICACION_EXISTENTE`** | Nueva versión estable, parche de seguridad, convención semántica o sub-patrón de un tópico que **ya posee dueño** en un `Agente *.md` o `ADR`. | Propuesta de enriquecimiento sobre `[[Agente Existente]]` en `00-Buzon-Mejoras.md` (evita fragmentación). |

## 3. Protocolo de Ejecución Semanal (Paso a Paso)

1. **Extraer el inventario vivo de tópicos y buzón actual:**
   ```bash
   python3 14-Skills-Globales/architecture-radar-semanal/scripts/radar_vault.py topics \
     --vault-root /home/antigravity/NezerkC/ai-architecture-vault
   ```
2. **Desplegar subagentes de investigación en paralelo (`invoke_subagent`):**
   - Dividir los pilares en al menos 2 bloques concurrentes (`Pilares 01-07: Metodologías, Patrones, Contratos, Gobernanza, Resiliencia, Observabilidad, Seguridad` y `Pilares 08-13: Lenguajes, Frameworks, Persistencia, DevOps, Agilidad, Frontend`).
   - Exigir **solo novedades funcionales verificables en producción** (RFCs/estándares publicados, releases GA/LTS, cambios de seguridad OWASP/CVE, deprecaciones críticas de infraestructura). Descartar hype, anuncios sin SDK/spec o herramientas alpha efímeras.
3. **Ejecutar validación de contratos (CDD) y motor de triaje:**
   - Consolidar los hallazgos en un archivo JSON conforme al esquema (`radar_vault.py schema`) y ejecutar:
   ```bash
   python3 14-Skills-Globales/architecture-radar-semanal/scripts/radar_vault.py triage \
     --vault-root /home/antigravity/NezerkC/ai-architecture-vault \
     --input hallazgos_semana.json \
     --report-out reporte_radar_semanal.md
   ```
   - Si se desea registrar automáticamente las propuestas deduplicadas como `Estado: abierta` en `00-Buzon-Mejoras.md` (respetando `AGENTS.md` §3: **prohibido reescribir notas canónicas sin aprobación explícita del usuario**), añadir `--append-inbox`.
4. **Comprobar integridad total:**
   ```bash
   python3 check_vault.py
   python3 compilar_agentes.py
   ```
