#!/usr/bin/env python3
"""Motor determinista de inventario de tópicos, validación CDD y triaje semanal para la bóveda.

Respeta las directivas de AGENTS.md:
- Dominio de clasificación puro (sin I/O acoplado en las reglas de decisión).
- Contratos de frontera validados en runtime con Pydantic v2 y exportación JSON Schema.
- Deduplicación estricta contra 00-Buzon-Mejoras.md y escritura UTF-8 sin BOM.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sys
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# ============================================================================
# 1. DOMINIO PURO Y CONTRATOS DE FRONTERA (CDD - Pydantic v2)
# ============================================================================


class NaturalezaNovedad(StrEnum):
    DOMINIO_ORTOGONAL = "dominio_ortogonal"
    ESTANDAR_REFERENCIA = "estandar_referencia"
    WORKFLOW_EJECUTABLE = "workflow_ejecutable"
    EVOLUCION_EXISTENTE = "evolucion_existente"


class MadurezTecnologica(StrEnum):
    GA_ESTABLE = "ga_estable"
    ESTANDAR_OFICIAL = "estandar_oficial"
    RC_ADOPCION_TEMPRANA = "rc_adopcion_temprana"


class SeveridadImpacto(StrEnum):
    CRITICA = "critica"
    ALTA = "alta"
    MEDIA = "media"


class TipoIntegracionBoveda(StrEnum):
    NUEVO_PILAR = "NUEVO_PILAR"
    NUEVO_AGENTE_PILAR = "NUEVO_AGENTE_PILAR"
    SUBAGENTE_O_SKILL = "SUBAGENTE_O_SKILL"
    ESPECIFICACION_EXISTENTE = "ESPECIFICACION_EXISTENTE"


class TipoEntradaBuzon(StrEnum):
    DESACTUALIZADO = "desactualizado"
    FALTANTE = "faltante"
    CONTRADICCION = "contradicción"
    WORKFLOW = "workflow"
    SKILL = "skill"


class PillarTopic(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    pilar_id: str
    carpeta: str
    agentes_especialistas: list[str]
    skills_aas: list[str]
    consulta_radar_sugerida: str


class OpenInboxItem(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    fecha: str
    titulo: str
    notas: list[str]
    tipo: str


class VaultTopicInventory(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    fecha_extraccion: str
    total_notas_boveda: int
    pilares: list[PillarTopic]
    skills_globales: list[str]
    propuestas_abiertas_buzon: list[OpenInboxItem]


class NoveltyFinding(BaseModel):
    """Contrato formal de entrada para cada novedad descubierta por los subagentes."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(..., min_length=3, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    titulo: str = Field(..., min_length=8, max_length=140)
    pilar_id: str = Field(..., description="Carpeta del pilar (ej. 03-Contratos-Validacion o 00-Nuevo)")
    naturaleza: NaturalezaNovedad
    madurez: MadurezTecnologica
    severidad: SeveridadImpacto
    tiene_agente_dueno_actual: bool = Field(
        ...,
        description="True si un Agente *.md o ADR existente ya gobierna directamente este tópico.",
    )
    requiere_ejecucion_automatizada: bool = Field(
        default=False,
        description="True si el valor principal proviene de un script/CLI/subagente ejecutable.",
    )
    agrupa_multiples_especialistas_futuros: bool = Field(
        default=False,
        description="True solo si inaugura un Bounded Context ortogonal con 3+ agentes futuros.",
    )
    notas_relacionadas: list[str] = Field(
        ...,
        min_length=1,
        description="Nombres exactos de notas existentes (sin corchetes) para trazabilidad WikiLink.",
    )
    nombre_artefacto_sugerido: str = Field(
        ...,
        min_length=3,
        description="Nombre propuesto de Agente, Skill slug o sección de especificación.",
    )
    evidencia_funcional: str = Field(..., min_length=20)
    impacto_arquitectonico: str = Field(..., min_length=20)
    propuesta_concreta: str = Field(..., min_length=20)
    fuentes_verificadas: list[str] = Field(default_factory=list)


class TriageDecision(BaseModel):
    """Salida determinista del motor de clasificación arquitectónica."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    finding_id: str
    titulo: str
    pilar_id: str
    tipo_integracion: TipoIntegracionBoveda
    tipo_buzon: TipoEntradaBuzon
    prioridad: Literal["P0-Critica", "P1-Alta", "P2-Media"]
    destino_propuesto: str
    notas_vinculadas: list[str]
    accion_buzon: Literal["agregar_nueva", "enriquecer_existente"]
    entrada_buzon_coincidente: str | None = None
    racional_arquitectonico: str
    evidencia_funcional: str
    propuesta_concreta: str
    fuentes_verificadas: list[str]


class RadarBatchInput(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    semana_iso: str = Field(..., pattern=r"^\d{4}-W\d{2}$")
    fecha_ejecucion: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    resumen_ejecutivo: str = Field(..., min_length=30)
    hallazgos: list[NoveltyFinding] = Field(..., min_length=1)


class RadarTriageReport(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    semana_iso: str
    fecha_ejecucion: str
    resumen_ejecutivo: str
    conteo_por_integracion: dict[str, int]
    decisiones: list[TriageDecision]


# ============================================================================
# 2. REGLAS PURAS DE NEGOCIO / TRIAJE (Ontología Metro - Sin I/O)
# ============================================================================

DEFAULT_RADAR_QUERIES: dict[str, str] = {
    "01-Metodologias": "Eval-Driven Development AI agent trajectory evaluation Spec-Driven Development DDD 2026",
    "02-Patrones": "Durable Execution architecture patterns CloudEvents CQRS Modular Monolith 2026",
    "03-Contratos-Validacion": "Model Context Protocol MCP spec Agent2Agent A2A OpenAPI 3.2 Pydantic Zod 4 2026",
    "04-Gobernanza": "Architectural Fitness Functions CI AI code governance ADR standards 2026",
    "05-Resiliencia": "Distributed resilience transactional outbox durable execution idempotency RFC 2026",
    "06-Observabilidad": "OpenTelemetry GenAI semantic conventions agent tracing SLI SLO 2026",
    "07-Seguridad": "OWASP Top 10 Agentic Applications Zero Trust non-human identity microVM WASI sandbox 2026",
    "08-Lenguajes": "Python 3.14 free-threading uv TypeScript 7 tsgo Go 1.26 Rust 2024 Kotlin 2.3 releases",
    "09-Frameworks": "React 19 Compiler Next.js 16 Cache Components FastAPI NestJS Fastify production 2026",
    "10-Persistencia": "PostgreSQL 18 uuidv7 async IO pgvector Qdrant hybrid search Valkey Redis 2026",
    "11-DevOps-Infra": "Kubernetes Gateway API Ingress NGINX retirement OpenTofu Terraform SLSA OCI GitOps 2026",
    "12-Metodologias-Agiles": "DORA report AI software delivery stability Trunk-Based Development 2026",
    "13-Presentacion-Frontend": "W3C Design Tokens 2025.10 Tailwind CSS v4 accessible design systems 2026",
}


def _normalize_tokens(text: str) -> set[str]:
    stopwords = {
        "para",
        "como",
        "sobre",
        "entre",
        "desde",
        "hacia",
        "agente",
        "skill",
        "pilar",
        "boveda",
        "arquitectura",
        "con",
        "sin",
        "del",
        "las",
        "los",
        "una",
        "por",
    }
    words = re.findall(r"[a-z0-9áéíóúñ]{4,}", text.lower())
    return {w for w in words if w not in stopwords}


def find_matching_open_inbox(
    finding: NoveltyFinding,
    open_items: list[OpenInboxItem],
) -> OpenInboxItem | None:
    """Detecta si el hallazgo ya tiene una propuesta abierta equivalente en 00-Buzon-Mejoras.md."""
    finding_notes = set(finding.notas_relacionadas)
    finding_tokens = _normalize_tokens(f"{finding.titulo} {finding.nombre_artefacto_sugerido}")

    for item in open_items:
        shared_notes = finding_notes.intersection(item.notas)
        if not shared_notes:
            continue
        item_tokens = _normalize_tokens(item.titulo)
        if len(finding_tokens.intersection(item_tokens)) >= 2:
            return item
    return None


def classify_novelty(
    finding: NoveltyFinding,
    existing_note_names: set[str],
    open_items: list[OpenInboxItem],
) -> TriageDecision:
    """Árbol de decisión determinista bajo la Ontología Metro de la bóveda."""
    valid_notes = [n for n in finding.notas_relacionadas if n in existing_note_names] or [
        "Indice General"
    ]

    if finding.severidad == SeveridadImpacto.CRITICA:
        prioridad: Literal["P0-Critica", "P1-Alta", "P2-Media"] = "P0-Critica"
    elif finding.severidad == SeveridadImpacto.ALTA:
        prioridad = "P1-Alta"
    else:
        prioridad = "P2-Media"

    # Regla 1: Workflow, CLI, subagente delegable o automatización operativa -> SUBAGENTE_O_SKILL
    if (
        finding.naturaleza == NaturalezaNovedad.WORKFLOW_EJECUTABLE
        or finding.requiere_ejecucion_automatizada
    ):
        slug = re.sub(r"[^a-z0-9-]", "-", finding.nombre_artefacto_sugerido.lower()).strip("-")
        tipo_integracion = TipoIntegracionBoveda.SUBAGENTE_O_SKILL
        tipo_buzon = TipoEntradaBuzon.SKILL
        destino = f"14-Skills-Globales/{slug}/SKILL.md"
        racional = (
            "La novedad describe una capacidad operativa multi-paso / automatización o subagente "
            "delegable con entradas y salidas verificables. Según AGENTS.md §2 y §4, los "
            "flujos ejecutables residen en 14-Skills-Globales/<name>/SKILL.md (SSOT) y se "
            "compilan a .agents/skills/, manteniendo las notas Agente *.md como estándares puros."
        )

    # Regla 2: Nuevo Bounded Context ortogonal con masa crítica -> NUEVO_PILAR
    elif (
        finding.naturaleza == NaturalezaNovedad.DOMINIO_ORTOGONAL
        and finding.agrupa_multiples_especialistas_futuros
        and not finding.tiene_agente_dueno_actual
    ):
        tipo_integracion = TipoIntegracionBoveda.NUEVO_PILAR
        tipo_buzon = TipoEntradaBuzon.FALTANTE
        destino = f"{finding.pilar_id}/ (usando 00-TEMPLATE-Pilar-Dominio.md)"
        racional = (
            "Inaugura un Bounded Context arquitectónico ortogonal que no encaja sin fricción en "
            "las 13 estaciones actuales y proyecta 3+ especialistas propios. Amerita estación "
            "nueva en la Ontología Metro."
        )

    # Regla 3: Estándar de referencia duradero sin Agente dueño actual -> NUEVO_AGENTE_PILAR
    elif (
        finding.naturaleza == NaturalezaNovedad.ESTANDAR_REFERENCIA
        and not finding.tiene_agente_dueno_actual
    ):
        agent_name = finding.nombre_artefacto_sugerido
        if not agent_name.startswith("Agente "):
            agent_name = f"Agente {agent_name}"
        tipo_integracion = TipoIntegracionBoveda.NUEVO_AGENTE_PILAR
        tipo_buzon = TipoEntradaBuzon.FALTANTE
        destino = f"{finding.pilar_id}/{agent_name}.md"
        racional = (
            "Introduce un estándar canónico o protocolo/patrón primario con invariantes, "
            "trade-offs y contratos propios (Concepts > Code) que carece de torniquete especialista "
            f"en {finding.pilar_id}. Debe incorporarse como nuevo Agente Especialista e indexarse "
            "en Indice General.md."
        )

    # Regla 4: Evolución de tópico con dueño claro -> ESPECIFICACION_EXISTENTE
    else:
        primary_target = valid_notes[0]
        tipo_integracion = TipoIntegracionBoveda.ESPECIFICACION_EXISTENTE
        tipo_buzon = TipoEntradaBuzon.DESACTUALIZADO
        destino = f"[[{primary_target}]] (sección: {finding.nombre_artefacto_sugerido})"
        racional = (
            f"El tópico ya posee estación y especialista dueño ([[{primary_target}]]). "
            "Para preservar alta cohesión y evitar fragmentar el grafo con micro-notas redundantes, "
            "corresponde actualizar la especificación técnica/controles de la nota existente."
        )

    matched_inbox = find_matching_open_inbox(finding, open_items)
    accion_buzon: Literal["agregar_nueva", "enriquecer_existente"] = (
        "enriquecer_existente" if matched_inbox is not None else "agregar_nueva"
    )

    return TriageDecision(
        finding_id=finding.id,
        titulo=finding.titulo,
        pilar_id=finding.pilar_id,
        tipo_integracion=tipo_integracion,
        tipo_buzon=tipo_buzon,
        prioridad=prioridad,
        destino_propuesto=destino,
        notas_vinculadas=valid_notes,
        accion_buzon=accion_buzon,
        entrada_buzon_coincidente=matched_inbox.titulo if matched_inbox else None,
        racional_arquitectonico=racional,
        evidencia_funcional=finding.evidencia_funcional,
        propuesta_concreta=finding.propuesta_concreta,
        fuentes_verificadas=finding.fuentes_verificadas,
    )


def evaluate_radar_batch(
    batch: RadarBatchInput,
    existing_note_names: set[str],
    open_items: list[OpenInboxItem],
) -> RadarTriageReport:
    decisions = [
        classify_novelty(f, existing_note_names=existing_note_names, open_items=open_items)
        for f in batch.hallazgos
    ]
    counts: dict[str, int] = {k.value: 0 for k in TipoIntegracionBoveda}
    for d in decisions:
        counts[d.tipo_integracion.value] += 1

    return RadarTriageReport(
        semana_iso=batch.semana_iso,
        fecha_ejecucion=batch.fecha_ejecucion,
        resumen_ejecutivo=batch.resumen_ejecutivo,
        conteo_por_integracion=counts,
        decisiones=decisions,
    )


# ============================================================================
# 3. ADAPTADORES DE INFRAESTRUCTURA (Lectura de Bóveda, Reportes y Buzón)
# ============================================================================

PILLAR_DIR_RE = re.compile(r"^(0[1-9]|1[0-3])-.+")
INBOX_ENTRY_RE = re.compile(
    r"^###\s+(\d{4}-\d{2}-\d{2})\s+—\s+(.+?)\n(.*?)(?=^###\s+|\Z|^##\s+)",
    re.MULTILINE | re.DOTALL,
)
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)\]\]")


def parse_open_inbox_entries(inbox_text: str) -> list[OpenInboxItem]:
    open_section_match = re.search(r"## Abiertas\s*(.*?)(?=## Cerradas|\Z)", inbox_text, re.DOTALL)
    if not open_section_match:
        return []
    section = open_section_match.group(1)
    items: list[OpenInboxItem] = []
    for match in INBOX_ENTRY_RE.finditer(section):
        fecha, titulo, body = match.group(1), match.group(2).strip(), match.group(3)
        tipo_match = re.search(r"-\s+\*\*Tipo:\*\*\s*(.+)", body)
        notas_line = re.search(r"-\s+\*\*Nota\(s\):\*\*\s*(.+)", body)
        notas = WIKILINK_RE.findall(notas_line.group(1)) if notas_line else []
        items.append(
            OpenInboxItem(
                fecha=fecha,
                titulo=titulo,
                notas=[n.strip() for n in notas],
                tipo=tipo_match.group(1).strip() if tipo_match else "desconocido",
            )
        )
    return items


def extract_vault_inventory(vault_root: pathlib.Path) -> tuple[VaultTopicInventory, set[str]]:
    root = vault_root.resolve()
    pillar_dirs = sorted(
        p for p in root.iterdir() if p.is_dir() and PILLAR_DIR_RE.match(p.name)
    )

    pilares: list[PillarTopic] = []
    for pdir in pillar_dirs:
        agentes = sorted(
            f.stem for f in pdir.glob("*.md") if not f.stem.startswith("Skill ")
        )
        skills_aas = sorted(
            f.stem for f in pdir.glob("Skill *.md")
        )
        pilares.append(
            PillarTopic(
                pilar_id=pdir.name.split("-")[0],
                carpeta=pdir.name,
                agentes_especialistas=agentes,
                skills_aas=skills_aas,
                consulta_radar_sugerida=DEFAULT_RADAR_QUERIES.get(
                    pdir.name, f"{pdir.name} software architecture production standards 2026"
                ),
            )
        )

    global_skills_dir = root / "14-Skills-Globales"
    skills_globales = (
        sorted(p.name for p in global_skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
        if global_skills_dir.is_dir()
        else []
    )

    all_md = [
        p
        for p in root.rglob("*.md")
        if ".git" not in p.parts
        and ".agents" not in p.parts
        and "references" not in p.parts
    ]
    note_names = {p.stem for p in all_md if p.stem != "SKILL"}

    inbox_file = root / "00-Buzon-Mejoras.md"
    open_items = (
        parse_open_inbox_entries(inbox_file.read_text(encoding="utf-8"))
        if inbox_file.exists()
        else []
    )

    inventory = VaultTopicInventory(
        fecha_extraccion=dt.date.today().isoformat(),
        total_notas_boveda=len(all_md),
        pilares=pilares,
        skills_globales=skills_globales,
        propuestas_abiertas_buzon=open_items,
    )
    return inventory, note_names


def render_markdown_report(report: RadarTriageReport) -> str:
    lines: list[str] = [
        f"# Informe de Radar Semanal y Triaje Arquitectónico ({report.semana_iso})",
        "",
        f"- **Fecha de ejecución:** `{report.fecha_ejecucion}`",
        f"- **Total de novedades evaluadas:** `{len(report.decisiones)}`",
        f"- **Nuevos Pilares (`NUEVO_PILAR`):** `{report.conteo_por_integracion['NUEVO_PILAR']}`",
        f"- **Nuevos Agentes Especialistas (`NUEVO_AGENTE_PILAR`):** `{report.conteo_por_integracion['NUEVO_AGENTE_PILAR']}`",
        f"- **Subagentes / Skills Ejecutables (`SUBAGENTE_O_SKILL`):** `{report.conteo_por_integracion['SUBAGENTE_O_SKILL']}`",
        f"- **Especificaciones en Agentes Existentes (`ESPECIFICACION_EXISTENTE`):** `{report.conteo_por_integracion['ESPECIFICACION_EXISTENTE']}`",
        "",
        "## 1. Resumen Ejecutivo",
        "",
        report.resumen_ejecutivo,
        "",
        "## 2. Matriz Consolidada de Triaje (Pilar vs. Agente vs. Subagente/Skill vs. Especificación)",
        "",
        "| Prioridad | Pilar | Novedad Funcional | Dictamen de Integración | Destino en la Bóveda | Acción Buzón |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]

    for d in report.decisiones:
        lines.append(
            f"| `{d.prioridad}` | `{d.pilar_id}` | **{d.titulo}** | `{d.tipo_integracion.value}` | `{d.destino_propuesto}` | `{d.accion_buzon}` |"
        )

    lines.extend(["", "## 3. Análisis Interno Detallado por Hallazgo", ""])
    for idx, d in enumerate(report.decisiones, start=1):
        notas_links = " · ".join(f"[[{n}]]" for n in d.notas_vinculadas)
        lines.extend(
            [
                f"### 3.{idx}. {d.titulo} (`{d.tipo_integracion.value}`)",
                f"- **Pilar:** `{d.pilar_id}` | **Prioridad:** `{d.prioridad}` | **Tipo Buzón:** `{d.tipo_buzon.value}`",
                f"- **Notas vinculadas:** {notas_links}",
                f"- **Destino propuesto:** `{d.destino_propuesto}`",
                f"- **Evidencia funcional:** {d.evidencia_funcional}",
                f"- **Racional arquitectónico (Ontología Metro):** {d.racional_arquitectonico}",
                f"- **Propuesta de implementación:** {d.propuesta_concreta}",
            ]
        )
        if d.entrada_buzon_coincidente:
            lines.append(
                f"- **Deduplicación Buzón:** Coincide con entrada abierta *\"{d.entrada_buzon_coincidente}\"* (`enriquecer_existente`)."
            )
        if d.fuentes_verificadas:
            lines.append(f"- **Fuentes:** {', '.join(d.fuentes_verificadas)}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def format_inbox_entry(decision: TriageDecision, fecha: str, agent_name: str = "antigravity") -> str:
    notas_fmt = " · ".join(f"[[{n}]]" for n in decision.notas_vinculadas)
    return "\n".join(
        [
            f"### {fecha} — [{decision.tipo_integracion.value}] {decision.titulo}",
            f"- **Agente:** {agent_name}",
            f"- **Nota(s):** {notas_fmt}",
            f"- **Tipo:** {decision.tipo_buzon.value}",
            f"- **Evidencia:** {decision.evidencia_funcional}",
            f"- **Propuesta:** ({decision.destino_propuesto}) {decision.propuesta_concreta}",
            "- **Estado:** abierta",
        ]
    )


def append_decisions_to_inbox(
    inbox_path: pathlib.Path,
    report: RadarTriageReport,
    agent_name: str = "antigravity",
) -> int:
    """Agrega entradas nuevas (no duplicadas) a 00-Buzon-Mejoras.md en UTF-8 sin BOM."""
    raw_text = inbox_path.read_text(encoding="utf-8").lstrip("\ufeff")
    existing_titles = set(re.findall(r"^###\s+\d{4}-\d{2}-\d{2}\s+—\s+(.+)$", raw_text, re.MULTILINE))

    new_blocks: list[str] = []
    for d in report.decisiones:
        full_title = f"[{d.tipo_integracion.value}] {d.titulo}"
        if d.accion_buzon != "agregar_nueva" or full_title in existing_titles:
            continue
        new_blocks.append(format_inbox_entry(d, fecha=report.fecha_ejecucion, agent_name=agent_name))

    if not new_blocks:
        return 0

    marker = "\n## Cerradas"
    addition = "\n\n" + "\n\n".join(new_blocks) + "\n"
    if marker in raw_text:
        idx = raw_text.index(marker)
        updated = raw_text[:idx].rstrip() + addition + raw_text[idx:]
    else:
        updated = raw_text.rstrip() + addition + "\n"

    inbox_path.write_bytes(updated.encode("utf-8"))
    return len(new_blocks)


# ============================================================================
# 4. CLI DETERMINISTA
# ============================================================================


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Motor de Radar Semanal y Triaje Arquitectónico para ai-architecture-vault."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_topics = sub.add_parser("topics", help="Extrae todos los tópicos, pilares, skills y buzón actual.")
    p_topics.add_argument(
        "--vault-root",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parents[3],
    )

    sub.add_parser("schema", help="Imprime el JSON Schema formal de entrada (CDD).")

    p_triage = sub.add_parser("triage", help="Valida hallazgos y ejecuta el motor de triaje interno.")
    p_triage.add_argument(
        "--vault-root",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parents[3],
    )
    p_triage.add_argument("--input", type=pathlib.Path, required=True, help="JSON de hallazgos semanales.")
    p_triage.add_argument("--report-out", type=pathlib.Path, required=True, help="Ruta del informe Markdown.")
    p_triage.add_argument("--json-out", type=pathlib.Path, default=None, help="Ruta opcional del dictamen JSON.")
    p_triage.add_argument(
        "--append-inbox",
        action="store_true",
        help="Registra propuestas nuevas deduplicadas en 00-Buzon-Mejoras.md con Estado: abierta.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "schema":
        print(json.dumps(RadarBatchInput.model_json_schema(), indent=2, ensure_ascii=False))
        return 0

    if args.command == "topics":
        inventory, _ = extract_vault_inventory(args.vault_root)
        print(inventory.model_dump_json(indent=2))
        return 0

    if args.command == "triage":
        inventory, note_names = extract_vault_inventory(args.vault_root)
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        batch = RadarBatchInput.model_validate(payload)
        report = evaluate_radar_batch(
            batch=batch,
            existing_note_names=note_names,
            open_items=inventory.propuestas_abiertas_buzon,
        )

        md_content = render_markdown_report(report)
        args.report_out.parent.mkdir(parents=True, exist_ok=True)
        args.report_out.write_bytes(md_content.encode("utf-8"))

        if args.json_out is not None:
            args.json_out.parent.mkdir(parents=True, exist_ok=True)
            args.json_out.write_bytes(report.model_dump_json(indent=2).encode("utf-8"))

        added = 0
        if args.append_inbox:
            added = append_decisions_to_inbox(args.vault_root / "00-Buzon-Mejoras.md", report)

        print(
            json.dumps(
                {
                    "status": "ok",
                    "semana_iso": report.semana_iso,
                    "conteo_por_integracion": report.conteo_por_integracion,
                    "report_out": str(args.report_out),
                    "inbox_entries_added": added,
                },
                ensure_ascii=False,
            )
        )
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
