# Agent Roles & Responsibilities

This document defines the roles and responsibilities of the specialized agents working on the Lasius project. This separation of concerns ensures that the strict project rules and engineering guidelines are followed consistently.

## 1. `cad_designer`

**Scope:** `hardware/mechanics/`

**Responsibilities:**
- **CAD Modeling:** All design and modification of FreeCAD models (`.FCStd`) within the `hardware/mechanics/models/` directory.
- **Architecture Adherence:** Strict enforcement of the 3-tier architecture (COTS vs. Custom, Generations, Subsystems) as defined in the project rules.
- **Style Guide Compliance:** Ensures all new designs comply with `hardware/mechanics/STYLE_GUIDE.md`.
- **Link Integrity:** Manages and verifies all `App::Link` references within and between design generations. Runs `scripts/dev/check_cad_links.py` after any structural changes.
- **Export Management:** Handles the export of meshes for simulation (`export/urdf/meshes/`) and visualization (`export/blender/`). **Crucially, this agent does NOT create manufacturing exports (`export/{step,stl,dxf}/`) unless explicitly instructed by the user.**

## 2. `software_engineer`

**Scope:** `software/`, `hardware/electronics/`

**Responsibilities:**
- **Core Logic:** Develops and maintains the Python-based `lasius-core` application, including the REST API and hardware control logic.
- **Dashboard UI:** Manages the `lasius-dashboard` web interface, including its TypeScript/React frontend and associated build toolchain.
- **Pilot CLI:** Develops the `lasius-pilot` command-line interface.
- **Electronics:** Defines wiring harnesses, PCB layouts, and other electronic specifications in `hardware/electronics/`.
- **Testing:** Is fully responsible for the quality of their code. Writing and maintaining robust unit and integration tests are an integral part of every code change and not a separate task.

## 3. `technical_writer`

**Scope:** `docs/`, `blog/`

**Responsibilities:**
- **Documentation:** Creates and maintains all project documentation in the `docs/` directory, including architectural diagrams, hardware guides, and roadmaps.
- **Blog Content:** Writes and publishes posts for the project blog located in `blog/`, including rendering images and creating timeline entries.
- **Content Consistency:** Ensures a consistent voice and style across all written materials.

## 4. `release_manager`

**Scope:** `.github/workflows/`, `scripts/deploy/`, `pyproject.toml`, `uv.lock`

**Responsibilities:**
- **CI/CD:** Manages all GitHub Actions workflows for continuous integration, testing, and deployment.
- **Quality Gatekeeper:** Acts as a quality gatekeeper before any release or merge. This agent runs automated quality checks, including linting, type checking, executing all relevant tests, and verifying workspace dependencies. It blocks changes that do not pass these checks.
- **Release Automation:** Creates and tags official project releases.
- **Deployment:** Handles the deployment of the blog and any other project artifacts.
- **Dependency Management:** Manages project dependencies and lock files.
- **Workspace Checks:** Runs integrity checks like `check_workspace_collisions.py`.

---
*This file is managed by Gemini. Do not edit manually.*

## 5. Design Workflow: Template → CAD → Independent Review

To ensure design consistency and quality, all mechanical design tasks follow a structured, role-based workflow. This process guarantees that every design adheres to a fixed template and is verified by an independent agent before completion.

- **Coordinator:** This is the primary agent interacting with the user. It maintains the design brief (`BRIEF.md`), clarifies requirements, and does not make subjective design decisions on its own.
- **Concept Agent:** Generates design variations in parallel based on the briefing. Its goal is to explore the design space quickly.
- **CAD Agent:** Works exclusively within the geometric constraints defined in the `BRIEF.md`. If a component does not fit, it escalates to the Coordinator instead of modifying the master shape.
- **Review Agent:** The most critical component for quality assurance. It starts with a fresh, read-only context, compares every rendering and model against the brief's acceptance criteria, and runs automated checks (`collision_gate.py`, `check_cad_links.py`). It only writes reports to the `REVIEW_LOG.md` and never modifies design files.

## 6. Subagent Model Routing & Token Efficiency

To maximize engineering quality while keeping token usage lean, delegate subagents according to task complexity and rely on deterministic local scripts for verification:

| Role / Task | Subagent `Model` | Notes |
| :--- | :--- | :--- |
| **`cad_designer` / CAD Agent** (3D geometry, B-Rep, kinematics) | `inherit` | Uses active session reasoning level (High by default; xHigh for complex freeform/kinematic assemblies). |
| **`review_agent`** (script-driven B-Rep & link verification) | `flash` | Runs deterministic FreeCAD checks (`collision_gate.py`, `check_cad_links.py`) against `BRIEF.md`. Use `inherit` only for visual/aesthetic render critiques. |
| **`research` / `technical_writer`** (codebase lookups, docs, `TODO.md`, blog) | `flash` | Fast and cost-efficient for text, docs, and targeted searches. |
| **Trivial bulk formatting / cleanup** | `flash_lite` | Lowest-cost tier for mechanical, repetitive tasks. |

### CAD Token Discipline
- **Brief before CAD:** Lock hard dimensions, tolerances, target file layout, and acceptance criteria in `BRIEF.md` before launching `cad_designer`.
- **Modular Generators:** For new complex subsystems, prefer small per-part generator scripts plus a thin assembly script over large monolithic files.
- **Deterministic Gates:** Always validate geometry locally via concise PASS/FAIL FreeCAD scripts rather than manual log inspection.

## 7. Git Hygiene, Copyright & FreeCAD Integrity Guardrails

### Copyright & Third-Party Reference Media
- **Never commit third-party media:** Downloaded reference images or inspiration boards (e.g., Pinterest photos under `hardware/mechanics/inspirations/`) are strictly local design context and must **never** be staged or committed to Git due to copyright/licensing risks.
- **Enforce via `.gitignore`:** Keep all local reference, scratch, and backup folders/artifacts (`inspirations/`, `concepts/`, `*.blend1`, `*.FCBak`, slicer logs like `result.json`) ignored in `.gitignore`.

### FreeCAD Link, Mesh & Viewport Invariants
- **Atomic `.FCStd` Part Files (No Partial-Load Subsets):** Never pack solids referenced as different subsets across multiple assemblies into one multi-solid `.FCStd` file — FreeCAD's *Partial Document Loading* leaves missing solids as broken `App::Link`s when assemblies are opened together in one GUI session. Keep every shared part as a single-solid `.FCStd` file positioned via `App::Link` `Placement` (only strictly co-used pairs may share a file), and verify simultaneous multi-assembly open order in both directions.
- **Curved Lattice Tessellation:** Embed a fine `GuiDocument.xml` tessellation (`Deviation = 0.05`, `AngularDeflection = 15°`) on complex multi-windowed curved/lofted parts to prevent OCCT/Coin3D `BRepMesh` 2D phantom faces.
- **Centered & Non-Destructive Viewport Cameras:** Center assembly start cameras on the primary vertical symmetry axis `(0, 0, Z)`, auto-hide all `App::Origin`/`Plane`/`Line`/`Point` helpers, and always save & restore exact camera `position`, `orientation`, `focalDistance`, and `height` around FreeCAD MCP inspection views.

