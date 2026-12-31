---
tipo: registro
tags:
  - gobernanza/agents-upgrades
  - harness/universal
---

# REGISTRO DE AGENTS UPGRADES

Historial público de las mejoras que los agentes (Claude Code, Antigravity y otros) instalan en cada equipo. Las notas con los pasos, el respaldo y la vuelta atrás están en la carpeta `Agents Upgrades` de la bóveda de Obsidian compartida. Aquí queda el resumen, con el respaldo de Git.

## Versiones

| Upgrade | Versión | Fecha | Estado | Qué trae | Cómo se instala |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `sdd-con-odd` | 1.0.0 | 2026-12-31 | vigente | SDD planifica y ODD construye | [[00-Guia-SDD-con-ODD]] |

## Qué tiene cada equipo

| Equipo | Agente | Upgrade | Resultado | Fecha |
| :--- | :--- | :--- | :--- | :--- |
| equipo-1 | claude-code | `sdd-con-odd` 1.0.0 | ok | 2026-12-31 |
| equipo-1 | antigravity | `sdd-con-odd` 1.0.0 | ok | 2026-12-31 |

## Historial

Lo más nuevo va arriba. No se borran entradas: un error se corrige con otra.

### 2026-12-31 — `sdd-con-odd` 1.0.0 en equipo-1
- **Agentes:** claude-code y antigravity.
- **Comprobación:** las skills `sdd-orchestrator` y `architecture-vault` instaladas son idénticas a las de esta bóveda, y las reglas de ODD están activas en ambos agentes. Antigravity planificó un cambio de prueba, pidió aprobación y no escribió código.
- **Sin comprobar:** un SDD completo desde Claude Code, y ODD en un cambio real después de aprobar el diseño.

### 2026-12-28 — Guía para instalarlo en cualquier equipo
- **Cambio:** se publicó [[00-Guia-SDD-con-ODD]] (`f8e5669`).

### 2026-12-27 — SDD y ODD unidos
- **Cambio:** `sdd-orchestrator` planifica y entrega `odd/tasks/<cambio>.md` a ODD. Se quitaron los comandos retirados `sdd-status`, `sdd-continue` y `sdd-attempt` (`211a6ce`).

### 2026-12-25 — Herramientas y arreglos de base en equipo-1
- **Instalado:** `gentle-ai` 5.4.0 con la telemetría apagada, Engram 3.9.0, Context7, GGA 2.10.1, Go 1.27.5 y `jq` 1.8.2.
- **Arreglado en la bóveda:** la ruta de `architecture-vault` sirve para cualquier usuario (`283ec12`) y las skills compiladas se guardan en UTF-8 sin BOM (`429d5b3`).

---

## Cómo registrar (para los agentes)

1. Registra primero en `Agents Upgrades`, en Obsidian.
2. Actualiza aquí la tabla de equipos y agrega una entrada al historial, también si el resultado fue `fallo` o `revertido`. Si es una versión nueva, agrégala a «Versiones».
3. Usa el alias del equipo, `equipo-N`. Un equipo nuevo toma el siguiente número libre y lo anota como `alias` en su registro de Obsidian.
4. **Este repositorio es público:** no escribas nombres de equipos o de usuarios, direcciones, claves ni rutas con el nombre de usuario.
5. Ejecuta `python check_vault.py`, muestra el cambio a la persona y, con su sí, haz commit y push solo de este archivo: `docs(upgrades): log <upgrade> <versión> on equipo-N`.
6. Si el push se rechaza porque otro equipo subió antes, haz `git pull --rebase origin main` y repite. Si hay un conflicto, `git rebase --abort` y pregunta. Nunca uses `--force`.

Relacionado: [[00-Buzon-Mejoras]] · [[Indice General]]
