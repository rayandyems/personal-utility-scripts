# --- TEMPLATE PARAMETERS ---
$PythonExe    = Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe"
$ScriptPath   = Join-Path $PSScriptRoot "png_to_pdf_template.py"
$SourceFolder = "C:\Path\To\Source_PNGs"
$DestFolder   = "C:\Path\To\Destination_Folder"
$OutputName   = "001 Differential Calculus.pdf"
$DryRun       = $false
# ---------------------------

$ScriptArgs = @(
    $ScriptPath
    "--source", $SourceFolder
    "--dest", $DestFolder
    "--name", $OutputName
)

if ($DryRun) {
    $ScriptArgs += "--dry-run"
}

& $PythonExe @ScriptArgs
