---
name: sdd-orchestrator
description: "Plans changes that still have open design decisions (explore, propose, spec, design), grounded in the Architecture Vault, then hands one approved document to ODD, which implements, verifies and closes. Trigger: SDD, spec-driven, 'haz un SDD', design a change before coding, /sdd-new. Not for small or already-defined changes: those go straight to ODD."
metadata:
  author: gentleman-programming
  adapted_by: ai-architecture-vault
  version: "4.0"
---
# SDD Orchestrator: SDD plans, ODD builds

SDD decides **what** to build and why. ODD (Organic Driven Development, installed by `gentle-ai` 4.0 or later) builds it. One file joins them: `odd/tasks/<change>.md`. Never keep a second plan for the same change.

The runtime's own rules (`gentle-ai` rules, Engram protocol, project instructions) own delegation, memory, review, delivery and Git. This skill does not repeat or override them.

## 1. Route

| The change is | Route |
|---|---|
| Small and clear | ODD directly. Create no SDD artifact. |
| Large, with every design decision already made | ODD directly. It creates `odd/tasks/<change>.md`. |
| Has an open architecture, contract, data or product decision | SDD (section 2), then ODD. |
| Explicitly requested as SDD by the user | SDD, then ODD. |

File count, changed lines or risk alone never select SDD. If the user did not ask for SDD, name the open decision in one line and propose it; start only when they accept.

A request to plan, propose or design does not authorize implementation. Deliver the plan in chat and stop.

## 2. Plan with SDD

Run the four phases in order, inline by default. Delegate one read-only exploration only when the runtime's delegation rules call for it. No `sdd-*` phase skill is needed: the table is the contract.

Vault root: `ai-architecture-vault/`, or `~/.gemini/antigravity/scratch/architecture-vault`. Route with `Indice General.md` and open only the 1–3 notes a phase needs. Cite each note used. If the project's own conventions contradict the vault, the project wins: say so.

| Phase | Do | Ground it in | Result |
|---|---|---|---|
| 1. explore | Read the affected code, dependencies, tests and risks. | `01-Metodologias/` | Facts with `path:line`, open questions |
| 2. propose | State the problem, scope and non-goals. Compare at least two options. | `04-Gobernanza/` | Recommended option and trade-offs |
| 3. spec | Write observable requirements, contracts and failure cases. | `01-Metodologias/Agente BDD.md`, `03-Contratos-Validacion/` | Numbered requirements with acceptance criteria |
| 4. design | Choose patterns, boundaries, data and resilience. Do not improvise patterns. | `02-Patrones/`, `05-Resiliencia/`, `10-Persistencia/` | Design constraints and Fitness Functions to check |

Record an ADR (`04-Gobernanza/Agente ADR.md`) for each significant trade-off, in the project's own ADR location.

If the vault is not reachable, say so and continue with the project's conventions. Never invent the content of a note.

While planning, ask only for real product or design decisions, together when possible. If planning may outlast the session, save the draft in Engram under `sdd/<change>/plan` and mark it as not approved.

## 3. Approval gate (MANDATORY)

Show one summary: the chosen option, requirements, design constraints, ADRs, non-goals and open risks. Ask whether the user approves the design.

- **Adjust:** return to spec and design, change only what is affected, and ask again.
- **Approve:** continue with section 4. Approval covers this design, not push, pull request or merge.
- **No clear answer:** wait. Never treat a generated artifact as approved.

If the request authorized only a plan, ask for implementation in this same question.

## 4. Hand off to ODD

After approval, and before the first source write, create `odd/tasks/<change>.md` in ODD's fixed order:

```markdown
# <change>
Objective: <one line>. Branch: <branch>. Delivery: <strategy>. Tests: <runner>.

## Specs
- S1: <requirement and acceptance criteria; the user's exact words quoted verbatim>
- S2 (design, approved YYYY-MM-DD): <constraint workers must follow>. Source: <vault note or ADR>
- S3 (fitness): <architecture rule and the command that checks it>

## Tasks
- [ ] T1 (S1, S2): <atomic deliverable>. Route: inline | delegated

## Log
- L1: <the user's original request, verbatim>
- L2: Design approved YYYY-MM-DD. Discarded options: <option and reason>. ADR: <path>
```

- ODD workers stop reading at `## Log`. Put every binding design constraint in `## Specs`, never only in the Log.
- Add nothing the user did not ask for or approve. Mark assumptions as assumptions.
- Mirror the document in Engram under `odd/<change>/tasks`. If Engram is unavailable, keep the file and mark the mirror as pending.
- If the document already exists, update it. Never create a second one.

From here ODD owns the change.

## 5. What ODD does with it

| Former SDD phase | Now |
|---|---|
| `sdd-tasks` | `## Tasks` in `odd/tasks/<change>.md` |
| `sdd-apply` | ODD implements task by task, test first (`01-Metodologias/Agente TDD.md`), with `08-Lenguajes/` and `09-Frameworks/` |
| `sdd-verify` | ODD checks each `S#`, including the `(fitness)` ones (`04-Gobernanza/Agente Fitness Functions.md`), and adds an independent verifier only for high risk |
| `sdd-archive` | ODD close: tasks checked with evidence, Log updated, mirror refreshed |

**Return to SDD** only when implementation proves an approved design decision wrong. Stop the affected task, repeat sections 2 and 3 for that decision, rewrite the affected `S#`, log the reason and reopen only its tasks.

At close, propose reusable lessons for the vault in `00-Buzon-Mejoras.md`. Do not edit other vault notes without approval.

## 6. Compatibility

- **Commands:** `/sdd-new <change>` and "haz un SDD de X" start at section 2. `/sdd-continue` resumes from `odd/tasks/<change>.md` or, if it does not exist, from `sdd/<change>/plan`.
- **Retired:** `gentle-ai sdd-status`, `sdd-continue` and `sdd-attempt` do not exist in `gentle-ai` 5.4.0. Never call them.
- **Older changes:** if a change already lives in `openspec/changes/` or in Engram `sdd/<change>/*`, read it as input. Move only the pending work to `odd/tasks/<change>.md` and leave the original untouched.
- **Without `gentle-ai`:** the flow still works. Follow sections 4 and 5 by hand: one task at a time, test first, evidence before checking it off.
