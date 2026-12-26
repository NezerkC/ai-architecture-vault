"""Suite TDD para el motor de radar semanal y triaje arquitectónico (radar_vault.py)."""
from __future__ import annotations

import importlib.util
import pathlib
import sys
from types import ModuleType


def _load_radar_module() -> ModuleType:
    script_path = (
        pathlib.Path(__file__).resolve().parents[1] / "scripts" / "radar_vault.py"
    )
    spec = importlib.util.spec_from_file_location("radar_vault", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["radar_vault"] = mod
    spec.loader.exec_module(mod)
    return mod


radar = _load_radar_module()
VAULT_ROOT = pathlib.Path(__file__).resolve().parents[3]


def test_extract_vault_inventory_discovers_all_13_pillars() -> None:
    inventory, note_names = radar.extract_vault_inventory(VAULT_ROOT)
    assert len(inventory.pilares) == 13
    assert "Agente Orquestador" in note_names
    assert "Agente Hexagonal" in note_names
    assert "architecture-vault" in inventory.skills_globales


def test_classify_new_specialist_agent_in_pillar() -> None:
    finding = radar.NoveltyFinding(
        id="mcp-a2a-protocol",
        titulo="Protocolos Inter-Agentes MCP OAuth 2.1 y Agent2Agent (A2A)",
        pilar_id="03-Contratos-Validacion",
        naturaleza=radar.NaturalezaNovedad.ESTANDAR_REFERENCIA,
        madurez=radar.MadurezTecnologica.ESTANDAR_OFICIAL,
        severidad=radar.SeveridadImpacto.CRITICA,
        tiene_agente_dueno_actual=False,
        requiere_ejecucion_automatizada=False,
        agrupa_multiples_especialistas_futuros=False,
        notas_relacionadas=["Agente Tool Schemas", "Agente Zero Trust"],
        nombre_artefacto_sugerido="Agente Protocolos MCP A2A",
        evidencia_funcional="Estandarización de MCP con Streamable HTTP + OAuth 2.1 y protocolo A2A bajo Linux Foundation.",
        impacto_arquitectonico="Define contratos formales de interoperabilidad y autenticación entre herramientas y enjambres.",
        propuesta_concreta="Crear Agente Protocolos MCP A2A.md en 03-Contratos-Validacion conectado con Agente Tool Schemas.",
    )
    decision = radar.classify_novelty(
        finding,
        existing_note_names={"Agente Tool Schemas", "Agente Zero Trust", "Indice General"},
        open_items=[],
    )
    assert decision.tipo_integracion == radar.TipoIntegracionBoveda.NUEVO_AGENTE_PILAR
    assert decision.destino_propuesto == "03-Contratos-Validacion/Agente Protocolos MCP A2A.md"
    assert decision.prioridad == "P0-Critica"


def test_classify_executable_subagent_or_skill() -> None:
    finding = radar.NoveltyFinding(
        id="otel-genai-auditor-skill",
        titulo="Auditor ejecutable de trazas OpenTelemetry GenAI en CI",
        pilar_id="06-Observabilidad",
        naturaleza=radar.NaturalezaNovedad.WORKFLOW_EJECUTABLE,
        madurez=radar.MadurezTecnologica.GA_ESTABLE,
        severidad=radar.SeveridadImpacto.ALTA,
        tiene_agente_dueno_actual=False,
        requiere_ejecucion_automatizada=True,
        notas_relacionadas=["Agente OpenTelemetry", "Agente EDD"],
        nombre_artefacto_sugerido="otel-genai-trace-auditor",
        evidencia_funcional="Validación automatizada de spans gen_ai.* sobre trazas exportadas en pipelines de evaluación.",
        impacto_arquitectonico="Automatiza la verificación de observabilidad agentica antes de promover releases.",
        propuesta_concreta="Implementar skill global ejecutable en 14-Skills-Globales/otel-genai-trace-auditor/SKILL.md.",
    )
    decision = radar.classify_novelty(
        finding,
        existing_note_names={"Agente OpenTelemetry", "Agente EDD", "Indice General"},
        open_items=[],
    )
    assert decision.tipo_integracion == radar.TipoIntegracionBoveda.SUBAGENTE_O_SKILL
    assert decision.destino_propuesto == "14-Skills-Globales/otel-genai-trace-auditor/SKILL.md"
    assert decision.tipo_buzon == radar.TipoEntradaBuzon.SKILL


def test_classify_existing_agent_specification_and_deduplicate_inbox() -> None:
    open_items = [
        radar.OpenInboxItem(
            fecha="2026-10-06",
            titulo="Herramientas de IA que necesitan el host (automatización de escritorio)",
            notas=["Agente Sandbox Aislamiento"],
            tipo="faltante",
        )
    ]
    finding = radar.NoveltyFinding(
        id="host-desktop-hitl-controls",
        titulo="Controles HITL para herramientas de automatización de escritorio en el host",
        pilar_id="07-Seguridad",
        naturaleza=radar.NaturalezaNovedad.EVOLUCION_EXISTENTE,
        madurez=radar.MadurezTecnologica.GA_ESTABLE,
        severidad=radar.SeveridadImpacto.ALTA,
        tiene_agente_dueno_actual=True,
        requiere_ejecucion_automatizada=False,
        notas_relacionadas=["Agente Sandbox Aislamiento"],
        nombre_artefacto_sugerido="Herramientas que requieren el host y HITL criptográfico",
        evidencia_funcional="Controles bloqueantes HITL, escape de payloads y terminación de árbol de procesos.",
        impacto_arquitectonico="Cierra vectores de RCE y auto-aprobación en agentes con acceso al escritorio host.",
        propuesta_concreta="Añadir sección normativa en Agente Sandbox Aislamiento con los 5 controles mínimos.",
    )
    decision = radar.classify_novelty(
        finding,
        existing_note_names={"Agente Sandbox Aislamiento", "Indice General"},
        open_items=open_items,
    )
    assert decision.tipo_integracion == radar.TipoIntegracionBoveda.ESPECIFICACION_EXISTENTE
    assert decision.accion_buzon == "enriquecer_existente"
    assert decision.entrada_buzon_coincidente is not None
