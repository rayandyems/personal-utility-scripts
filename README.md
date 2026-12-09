# Personal Utility Scripts

A collection of lightweight Python and PowerShell automation scripts for everyday file organization and document processing.

## Repository Structure

```text
personal-utility-scripts/
├── .gitignore
├── README.md
└── batch-file-renamer/
    ├── batch_file_renamer.py
    ├── batch_file_renamer_template.py
    └── Run-BatchRenamer.ps1
```

## Prerequisites

* **Python 3.8+** installed and added to your system `PATH`
* **PowerShell** (Windows PowerShell 5.1 or PowerShell 7+)

---

## Utilities

### 1. Batch File Renamer (`batch-file-renamer/`)

Sorts all files in a target directory in ascending order and renames them sequentially using the `XXX Topic` format (e.g., `001 Differential Calculus.png`). Uses a safe two-pass rename to prevent filename collisions.

#### Option A: Direct Python Script (`batch_file_renamer.py`)

1. Open `batch-file-renamer/batch_file_renamer.py` and edit the configuration block at the top:

   ```python
   TARGET_FOLDER = r\"C:\Users\YourName\Documents\ECE_Reviewers\"
   TOPIC = \"Differential Calculus\"
   START_NUMBER = 1
   ZERO_PAD = 3
   ```

2. Run the script in PowerShell:

   ```powershell
   python .\batch-file-renamer\batch_file_renamer.py
   ```

#### Option B: Reusable CLI Template (`batch_file_renamer_template.py`)

Run directly from PowerShell without modifying the source file:

```powershell
python .\batch-file-renamer\batch_file_renamer_template.py `
    --folder \"C:\Part\To\Target_Folder\" `
    --topic \"Differential Calculus\" `
    --start 1 `
    --pad 3
```

#### Option C: PowerShell Wrapper (`Run-BatchRenamer.ps1`)

1. Edit the parameters at the top of `batch-file-renamer/Run-BatchRenamer.ps1`.
2. Navigate into the folder and execute:

   ```powershell
   cd .\batch-file-renamer
   .\Run-BatchRenamer.ps1
   ```
