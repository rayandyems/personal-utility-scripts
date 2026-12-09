# --- TEMPLATE PARAMETERS ---
$PythonExe    = "..\.venv\Scripts\python.exe"
$ScriptPath   = ".\batch_file_renamer_template.py"
$TargetFolder = "C:\Path\To\Target_Folder"
$Topic        = "Differential Calculus"
$StartNumber  = 1
$ZeroPad      = 3
$DryRun       = $false
# ---------------------------

$ScriptArgs = @(
    $ScriptPath
    "--folder", $TargetFolder
    "--topic", $Topic
    "--start", $StartNumber
    "--pad", $ZeroPad
)

if ($DryRun) {
    $ScriptArgs += "--dry-run"
}

& $PythonExe @ScriptArgs
