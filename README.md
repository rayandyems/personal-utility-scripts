# Personal Utility Scripts

A collection of lightweight Python and PowerShell automation scripts for everyday file organization and document processing.

## Repository Structure

```text
personal-utility-scripts/
├── .gitignore
├── AGENTS.md
├── README.md
├── requirements.txt
├── batch-file-renamer/
│   ├── batch_file_renamer.py
│   ├── batch_file_renamer_template.py
│   └── Run-BatchRenamer.ps1
└── png-to-pdf/
    ├── png_to_pdf.py
    ├── png_to_pdf_template.py
    └── Run-PngToPdf.ps1
```

## Prerequisites

* **Python 3.8+** installed and added to your system `PATH`
* **PowerShell** (Windows PowerShell 5.1 or PowerShell 7+)
* **Shared Virtual Environment (`.venv`)** with dependencies from `requirements.txt` (including **Pillow** for `png-to-pdf`):

  ```powershell
  python -m venv .venv
  .\.venv\Scripts\pip.exe install -r requirements.txt
  ```

---

## Utilities

### 1. Batch File Renamer (`batch-file-renamer/`)

Sorts all files in a target directory by **Date Modified** (oldest first by default, with an optional newest-first mode) and renames them sequentially using the `XXX Topic` format (e.g., `001 Differential Calculus.png`). Uses a safe two-pass rename to prevent filename collisions and supports dry-run previews.

#### Option A: Interactive Python Script (`batch_file_renamer.py`)

1. Run the script in PowerShell (no file editing required):

   ```powershell
   .\.venv\Scripts\python.exe .\batch-file-renamer\batch_file_renamer.py
   ```

2. Follow the interactive terminal prompts for **Target folder**, **Topic**, **Newest file first?** (`[y/N]`), and **Dry run (preview only)?** (`[Y/n]`). (`START_NUMBER = 1` and `ZERO_PAD = 3` are configured as defaults at the top of the file.)

#### Option B: Reusable CLI Template (`batch_file_renamer_template.py`)

Run directly from PowerShell without modifying the source file (add `--dry-run` to preview planned renames without modifying files):

```powershell
.\.venv\Scripts\python.exe .\batch-file-renamer\batch_file_renamer_template.py `
    --folder "C:\Path\To\Target_Folder" `
    --topic "Differential Calculus" `
    --start 1 `
    --pad 3 `
    --newest-first `
    --dry-run
```

#### Option C: PowerShell Wrapper (`Run-BatchRenamer.ps1`)

1. Edit the parameters at the top of `batch-file-renamer/Run-BatchRenamer.ps1` (including `$NewestFirst = $false` or `$true`, and `$DryRun = $false` or `$true`).
2. Execute the wrapper from any directory (e.g., from the repository root):

   ```powershell
   .\batch-file-renamer\Run-BatchRenamer.ps1
   ```

---

### 2. PNG / Image to PDF Converter (`png-to-pdf/`)

Reads all matching image files (`.png`, `.jpg`, and `.jpeg` by default) from a source directory in ascending filename order and merges them into a single PDF (one image per page, respecting EXIF orientation and flattening alpha transparency onto white). Supports dry-run previews.

#### Option A: Interactive Python Script (`png_to_pdf.py`)

1. Run the script in PowerShell (no file editing required):

   ```powershell
   .\.venv\Scripts\python.exe .\png-to-pdf\png_to_pdf.py
   ```

2. Follow the interactive terminal prompts for **Source folder**, **Destination folder** (defaults to the source folder), **Output PDF filename**, **Extensions** (defaults to `.png,.jpg,.jpeg`), and **Dry run (preview only)?** (`[Y/n]`).

#### Option B: Reusable CLI Template (`png_to_pdf_template.py`)

Run directly from PowerShell without modifying the source file (add `--dry-run` to preview pages without creating directories or files, or pass `--extensions` to filter specific formats):

```powershell
.\.venv\Scripts\python.exe .\png-to-pdf\png_to_pdf_template.py `
    --source "C:\Path\To\Source_Images" `
    --dest "C:\Path\To\Destination_Folder" `
    --name "001 Differential Calculus.pdf" `
    --extensions ".png,.jpg,.jpeg" `
    --dry-run
```

#### Option C: PowerShell Wrapper (`Run-PngToPdf.ps1`)

1. Edit the parameters at the top of `png-to-pdf/Run-PngToPdf.ps1` (including `$Extensions` and `$DryRun = $false` or `$true`).
2. Execute the wrapper from any directory (e.g., from the repository root):

   ```powershell
   .\png-to-pdf\Run-PngToPdf.ps1
   ```
