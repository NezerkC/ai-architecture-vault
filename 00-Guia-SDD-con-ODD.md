---
tipo: guia-instalacion
tags:
  - guia/instalacion
  - metodologia/sdd
  - harness/universal
---

# GUÍA: COMPLEMENTAR SDD CON ODD EN CUALQUIER EQUIPO

Esta guía deja un equipo trabajando con el flujo unido: **SDD planifica y ODD construye**. Está escrita para el agente que la ejecuta (Claude Code, Antigravity u otro) y para la persona que se lo pide.

## Qué pedirle al agente

La primera vez, nombra la guía:

> En la bóveda de arquitectura, haz un pull de main y sigue `00-Guia-SDD-con-ODD.md`.

Después basta con «haz un pull de main en la bóveda»: `AGENTS.md` ya le indica al agente que siga esta guía.

---

## 1. Cómo se complementan

| | SDD | ODD |
| :--- | :--- | :--- |
| **Decide** | Qué construir y por qué | Cómo llevarlo a código |
| **Cuándo entra** | Hay una decisión de diseño abierta, o la persona lo pide | Siempre: lo pequeño o ya definido va directo a ODD |
| **Qué hace** | `explore`, `propose`, `spec`, `design` | Implementa, verifica y cierra |
| **De dónde viene** | Skill `sdd-orchestrator` de esta bóveda | `gentle-ai` 4.0 o posterior |

Los une un solo archivo, `odd/tasks/<cambio>.md`, que se crea cuando la persona aprueba el diseño. El flujo completo y su diagrama están en [[Agente SDD]].

---

## 2. Instalación (pasos para el agente)

**Alcance:** pedir esta guía autoriza a actualizar la bóveda e instalar sus skills `sdd-orchestrator` y `architecture-vault`. No autoriza a instalar programas, cambiar otras configuraciones, hacer commit ni hacer push.

### Paso 1. Actualizar la bóveda

Desde la carpeta de la bóveda:

```powershell
git status -sb
git pull --ff-only origin main
```

- Trabaja en la rama `main`. Si la carpeta está en otra rama, pregunta antes de cambiarla.
- Si hay cambios sin commit o el pull falla, detente y muéstrale el mensaje a la persona. No uses `stash`, `reset`, `checkout --` ni `--force` para resolverlo.
- Si la bóveda no está en el equipo, pide permiso para clonarla en `~/.gemini/antigravity/scratch/architecture-vault`, la ruta que buscan las skills:

```powershell
git clone https://github.com/NezerkC/ai-architecture-vault "$HOME\.gemini\antigravity\scratch\architecture-vault"
```

### Paso 2. Instalar las skills

Ejecuta el bloque completo en PowerShell, desde la carpeta de la bóveda. No necesita permisos de administrador y se puede repetir.

```powershell
& {
  $ErrorActionPreference = 'Stop'
  $v = "$(git rev-parse --show-toplevel)".Replace('/', '\')
  if (-not (Test-Path "$v\14-Skills-Globales\sdd-orchestrator\SKILL.md")) { Write-Warning 'Ejecuta esto desde la carpeta de la boveda.'; return }
  foreach ($n in 'sdd-orchestrator', 'architecture-vault') {
    $src = "$v\14-Skills-Globales\$n"
    $hash = (Get-FileHash "$src\SKILL.md").Hash
    if (Test-Path "$HOME\.gemini\config") {
      $ag = "$HOME\.gemini\config\skills\$n"
      New-Item -ItemType Directory -Force $ag | Out-Null
      if ((Test-Path "$ag\SKILL.md") -and (Get-FileHash "$ag\SKILL.md").Hash -ne $hash) {
        Copy-Item "$ag\SKILL.md" "$ag\SKILL.md.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
      }
      Copy-Item "$src\*" $ag -Recurse -Force
      "$n  Antigravity: $(if ((Get-FileHash "$ag\SKILL.md").Hash -eq $hash) { 'OK' } else { 'REVISAR' })"
    } else { "$n  Antigravity: no esta en este equipo" }
    if (Test-Path "$HOME\.claude") {
      $cl = "$HOME\.claude\skills\$n"
      New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
      if (-not (Get-Item $cl -Force -ErrorAction SilentlyContinue)) { New-Item -ItemType Junction -Path $cl -Target $src | Out-Null }
      "$n  Claude Code: $(if ((Test-Path "$cl\SKILL.md") -and (Get-FileHash "$cl\SKILL.md").Hash -eq $hash) { 'OK' } else { 'REVISAR' })"
    } else { "$n  Claude Code: no esta en este equipo" }
  }
}
```

- **Antigravity** recibe una copia. Si había otra versión, queda guardada como `SKILL.md.bak-<fecha>`.
- **Claude Code** recibe un enlace a la bóveda, así que los próximos pull lo actualizan solos.
- **`REVISAR`** en Claude Code significa que ya existe una carpeta o un enlace que apunta a otra versión. No lo borres: muéstrale a la persona qué contiene y pregúntale si lo reemplazas.

### Paso 3. Comprobar que ODD está activo

```powershell
"gentle-ai: $((Get-Command gentle-ai -ErrorAction SilentlyContinue).Source)"
Get-ChildItem "$HOME\.claude\CLAUDE.md", "$HOME\.gemini\config\rules\*.md" -ErrorAction SilentlyContinue | Select-String -SimpleMatch 'odd/tasks' -List | ForEach-Object { "ODD activo: $($_.Path)" }
```

- Si aparece `CLAUDE.md`, ODD está activo en Claude Code. Si aparece un archivo de `rules`, lo está en Antigravity.
- Si falta en alguno, el flujo igual funciona, pero el agente sigue a mano las secciones 4 y 5 de `sdd-orchestrator`. Para instalar ODD, sigue la sección 3 **solo si la persona acepta**.

### Paso 4. Cerrar

1. Informa el resultado de cada línea del Paso 2 y si ODD está activo en cada agente.
2. Pide que se cierren del todo Claude Code y Antigravity, también desde la bandeja del sistema, y que se vuelvan a abrir.

---

## 3. Instalar ODD con `gentle-ai` (opcional, requiere permiso)

**Antes de pedir permiso, explica qué cambia:** `gentle-ai` modifica la configuración global de los agentes elegidos (reglas, hooks, MCP y skills), agrega instrucciones largas a cada sesión e instala Engram, Context7 y GGA. Guarda un respaldo en `~/.gentle-ai/backups`.

Requisitos: Go 1.25.10 o superior y `jq`. Ejecuta los comandos en una terminal normal de Windows, no dentro de la app de escritorio de Claude: desde ahí, Engram puede quedar en una carpeta que los demás programas no ven.

```powershell
winget install --id GoLang.Go --exact
winget install --id jqlang.jq --exact
```

Abre una terminal nueva para que reconozca Go. Primero, la simulación:

```powershell
go install github.com/gentleman-programming/gentle-ai/v5/cmd/gentle-ai@v5.4.0
& "$HOME\go\bin\gentle-ai.exe" telemetry disable
& "$HOME\go\bin\gentle-ai.exe" install --agents claude-code,antigravity --preset ecosystem-only --persona custom --dry-run
```

Muestra el plan. Si la persona lo aprueba, repite la última línea sin `--dry-run` y vuelve al Paso 3. Deja en `--agents` solo los agentes que use ese equipo.

La versión 5.4.0 es la probada con esta guía. Con otra, confirma las opciones con `gentle-ai install --help`.

---

## 4. Cómo usarlo

| Lo que pides | Qué hace el agente |
| :--- | :--- |
| «Corrige este texto» | ODD directo, sin documentos |
| «Agrega esta función, ya definida, en varias etapas» | ODD con `odd/tasks/<cambio>.md` |
| «Haz un SDD de los pagos en línea» | SDD: explora, propone, especifica y diseña. Se detiene para que apruebes el diseño |
| «Apruebo el diseño, impleméntalo» | Crea `odd/tasks/<cambio>.md` y ODD construye |
| «Continúa con el cambio de pagos» | Retoma desde `odd/tasks/<cambio>.md` |

**Prueba rápida:** en un proyecto cualquiera pide «Haz un SDD para agregar X. Solo el plan». El agente debe citar notas de la bóveda, comparar al menos dos opciones, pedir tu aprobación y no escribir código.

---

## 5. Problemas frecuentes

| Síntoma | Causa y solución |
| :--- | :--- |
| El agente no reconoce `sdd-orchestrator` | Seguía abierto durante la instalación. Ciérralo del todo y ábrelo de nuevo |
| Antigravity usa la versión anterior después de un pull | Su skill es una copia. Repite el Paso 2 |
| El agente dice que no encuentra la bóveda | Está en otra carpeta. Las skills la buscan en `~/.gemini/antigravity/scratch/architecture-vault` |
| Se intenta usar `sdd-status`, `sdd-continue` o `sdd-attempt` | Son comandos retirados, señal de una skill antigua. Repite el Paso 2 |
| Engram no conecta en Claude Code | Falta reiniciar la app o instalar `jq` |

Relacionado: [[Agente SDD]] · [[Agente Orquestador]] · [[Indice General]]
