# AGENTS.md — Repository Workflow & Engineering Standards

This file is the single source of truth for AI-assisted development (Antigravity CLI) in `personal-utility-scripts`. Follow every rule below when creating, modifying, documenting, or committing utilities.

---

## 1. Repository Architecture & Naming Conventions

* **Root Directory:** `personal-utility-scripts/`
* **Utility Subfolders:** Lowercase `kebab-case` named after the tool purpose (e.g., `batch-file-renamer/`, `png-to-pdf/`).
* **Required Three-File Pattern per Utility:**
  1. `<tool_name>.py` — Direct, ready-to-run Python script with a `# --- CONFIGURATION ---` block at the top.
  2. `<tool_name>_template.py` — Reusable CLI script accepting parameters via `argparse` (with zero hardcoded user paths).
  3. `Run-<ToolName>.ps1` — PowerShell wrapper with a `# --- TEMPLATE PARAMETERS ---` block that invokes `<tool_name>_template.py`.

---

## 2. Python & PowerShell Coding Standards

* **Style & Formatting:** Follow **PEP 8** (4-space indentation, `snake_case` for functions/variables, `UPPER_SNAKE_CASE` for configuration constants).
* **Type Annotations:** Include Python type hints on all function signatures and return types (`str`, `int`, `bool`, `None`).
* **Docstrings:** Use concise **Google-style docstrings** for modules and functions (`Args:`, `Returns:`, `Raises:`).
* **Comments:** Write brief inline comments explaining *why* non-obvious logic exists (e.g., two-pass temp renaming to avoid collisions, RGBA-to-RGB alpha flattening). Do not comment self-explanatory lines.
* **Deterministic Ordering:** Always sort directory listings explicitly (`sorted(...)`) before processing files.
* **Path Handling:** Use `os.path` or `pathlib.Path` with `os.makedirs(..., exist_ok=True)` so target directories are created safely.

---

## 3. Safety & Shared Virtual Environment Rules

* **Mandatory `--dry-run` Support:** Every file-modifying utility (both direct script via `DRY_RUN = False` and CLI template via `--dry-run`) must support a preview mode that prints planned actions without renaming, overwriting, or deleting files.
* **Shared Root Virtual Environment:** All Python dependencies live in the single root `.venv/` and are tracked in root `requirements.txt`.
* **PowerShell Runner Binding:** Every `Run-<ToolName>.ps1` script must resolve paths via `$PSScriptRoot` using `$PythonExe = Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe"` and `$ScriptPath = Join-Path $PSScriptRoot "<tool_name>_template.py"` so scripts run inside the shared environment from any working directory without requiring manual activation.
* **Dependency Updates:** Whenever a new third-party package is installed in `.venv`, immediately update root `requirements.txt` via `.\.venv\Scripts\pip.exe freeze | Set-Content -Path "requirements.txt" -Encoding utf8`.

---

## 4. Terminal Command & File Creation Rules

* **Avoid Multi-Line Here-Strings (`@' ... '@`):** In VS Code PowerShell terminals, pasting long multi-line here-strings often clips the closing delimiter and traps the prompt in `>>`.
* **Use Single-Line Array Writes:** Always generate or update files via `Set-Content -Path "<file>" -Encoding utf8 -Value @(...)` and `Add-Content -Path "<file>" -Encoding utf8 -Value @(...)` with single-quoted lines.
* **Step Verification:** Include a brief verification command (`Get-ChildItem`, `Get-Content`, or `git status`) after file creation and Git operations.

---

## 5. Incremental Documentation (`README.md`)

Whenever a new utility folder is added or modified:
1. Update the **Repository Structure** tree in root `README.md`.
2. Add any new third-party package install command under **Prerequisites**.
3. Append a numbered section under **Utilities** documenting Option A (Direct Python Script), Option B (Reusable CLI Template including `--dry-run`), and Option C (PowerShell Wrapper).

---

## 6. Git Commit Tags & Workflow

Stage and commit changes atomically per logical unit (code separate from documentation). Choose the commit tag automatically based on the task performed:

* `[FEAT]` — New utility script, new CLI flag (such as `--dry-run`), or new functional capability.
* `[DOCS]` — Updates to `README.md`, `AGENTS.md`, docstrings, or usage guides.
* `[CHORE]` — Dependency updates (`requirements.txt`), `.gitignore` rules, `.venv` wrapper wiring, or repository housekeeping.
* `[FIX]` — Bug fixes, path resolution corrections, or syntax/encoding repairs.
* `[REFACTOR]` — Code restructuring or optimization without changing external behavior.
* `[TEST]` — Adding or updating unit tests, sample test fixtures, or dry-run validation scripts.

### Standard Commit & Push Sequence
```powershell
git status
git add <utility-folder>/
git commit -m "[FEAT] Add <utility-name> Python and PowerShell scripts"
git add README.md
git commit -m "[DOCS] Update README with <utility-name> usage guide"
git push
```
