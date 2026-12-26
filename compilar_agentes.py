#!/usr/bin/env python3
"""Cross-platform compiler from Architecture Vault to native Antigravity/Claude/Cursor skills.

Mirrors compilar_agentes.ps1 for Linux, macOS, and Windows environments.
Exports 14-Skills-Globales/* and Skill *.md into .agents/skills and ~/.gemini/config/skills
encoded strictly as UTF-8 without BOM.
"""
from __future__ import annotations

import pathlib
import re
import shutil
import sys

DESCRIPTIONS: dict[str, str] = {
    "aas_context_distiller": (
        "Analista de Requerimientos y Destilador de Contexto. Transforma conversaciones "
        "informales en un plan de accion estructurado (DAG) con diagrama Mermaid."
    ),
    "aas_code_review": (
        "Revision estricta de Pull Requests, validacion de invariantes de Clean Architecture, "
        "cumplimiento de contratos CDD y gates de merge contra ADRs."
    ),
    "aas_security_engineer": (
        "Auditoria de seguridad integral, analisis de vulnerabilidades OWASP, SAST/SCA, "
        "sanitizacion de fronteras y hardening de infraestructura."
    ),
    "aas_devops_cloud": (
        "Automatizacion de infraestructura cloud, pipelines CI/CD deterministas, monitoreo "
        "de metricas DORA y orquestacion de despliegues."
    ),
    "aas_rpa_windows": (
        "Automatizacion robotica de procesos en Windows, scripts de PowerShell, inspeccion "
        "de UI y orquestacion de tareas desktop."
    ),
    "aas_frontend_design": (
        "Diseno e implementacion de sistemas de diseno visual, componentes en React/Tailwind "
        "y tokens de diseno para interfaces modernas."
    ),
    "aas_ui_ux_pro_max": (
        "Transformacion de requerimientos funcionales y Design Tokens en interfaces de usuario "
        "usables, accesibles y mantenibles con librerias homologadas."
    ),
}

FRONTMATTER_RE = re.compile(r"^---\s*\r?\n(.*?)\r?\n---\r?\n?", re.DOTALL)


def resolve_target_dirs(vault_path: pathlib.Path) -> list[pathlib.Path]:
    """Return all native skill discovery directories to synchronize."""
    targets: list[pathlib.Path] = [vault_path / ".agents" / "skills"]
    home = pathlib.Path.home()

    if (home / ".gemini").exists():
        targets.append(home / ".gemini" / "config" / "skills")

    # In cloud/multi-repo workspaces where CWD is $HOME, also populate ~/.agents/skills
    if vault_path != home and vault_path.is_relative_to(home):
        targets.append(home / ".agents" / "skills")

    return targets


def normalize_skill_slug(stem: str) -> str:
    raw = stem.replace("Skill ", "").strip().lower()
    slug = re.sub(r"[^a-z0-9]", "_", raw)
    return re.sub(r"_+", "_", slug).strip("_")


def compile_aas_markdown(raw_text: str, folder_name: str, raw_name: str) -> str:
    content = raw_text.lstrip("\ufeff")
    desc = DESCRIPTIONS.get(folder_name, f"Agente especialista: {raw_name}")
    match = FRONTMATTER_RE.match(content)

    if match:
        fm = match.group(1)
        has_name = bool(re.search(r"^name:", fm, re.MULTILINE))
        has_desc = bool(re.search(r"^description:", fm, re.MULTILINE))
        prefix_lines: list[str] = []
        if not has_name:
            prefix_lines.append(f"name: {folder_name}")
        if not has_desc:
            prefix_lines.append(f'description: "{desc}"')
        merged_fm = "\n".join(prefix_lines + [fm.strip()]).strip()
        body = content[match.end() :]
        return f"---\n{merged_fm}\n---\n{body}"

    return f'---\nname: {folder_name}\ndescription: "{desc}"\n---\n\n{content}'


def copy_tree_utf8_clean(src_dir: pathlib.Path, dest_dir: pathlib.Path) -> None:
    dest_dir.mkdir(parents=True, exist_ok=True)
    for item in src_dir.rglob("*"):
        if "__pycache__" in item.parts or item.suffix == ".pyc":
            continue
        rel = item.relative_to(src_dir)
        target = dest_dir / rel
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        elif item.suffix.lower() in {".md", ".py", ".json", ".yaml", ".yml", ".sh", ".ps1"}:
            raw = item.read_bytes()
            if raw.startswith(b"\xef\xbb\xbf"):
                raw = raw[3:]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)


def compile_vault_skills(vault_path: pathlib.Path | None = None) -> tuple[int, int, list[pathlib.Path]]:
    root = (vault_path or pathlib.Path(__file__).resolve().parent).resolve()
    targets = resolve_target_dirs(root)
    for target in targets:
        target.mkdir(parents=True, exist_ok=True)

    global_skills_dir = root / "14-Skills-Globales"
    global_count = 0
    if global_skills_dir.is_dir():
        for skill_dir in sorted(p for p in global_skills_dir.iterdir() if p.is_dir()):
            for target in targets:
                copy_tree_utf8_clean(skill_dir, target / skill_dir.name)
            global_count += 1

    aas_files = sorted(
        p
        for p in root.rglob("Skill *.md")
        if "14-Skills-Globales" not in p.parts and ".agents" not in p.parts
    )
    aas_count = 0
    for skill_file in aas_files:
        raw_name = skill_file.stem.replace("Skill ", "").strip()
        folder_name = normalize_skill_slug(skill_file.stem)
        compiled = compile_aas_markdown(
            skill_file.read_text(encoding="utf-8-sig"),
            folder_name=folder_name,
            raw_name=raw_name,
        )
        for target in targets:
            dest_file = target / folder_name / "SKILL.md"
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            dest_file.write_bytes(compiled.encode("utf-8"))
        aas_count += 1

    return global_count, aas_count, targets


def main() -> int:
    global_count, aas_count, targets = compile_vault_skills()
    print("Sincronizacion completada exitosamente.")
    print(f"  - Destinos: {', '.join(str(t) for t in targets)}")
    print(f"  - {global_count} Skills Globales vinculadas.")
    print(f"  - {aas_count} Skills AAS de Arquitectura compiladas.")
    print(f"  - Total: {global_count + aas_count} Skills nativas disponibles.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
