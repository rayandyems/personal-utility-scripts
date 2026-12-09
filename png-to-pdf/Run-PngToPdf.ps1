# --- TEMPLATE PARAMETERS ---
$ScriptPath   = ".\png_to_pdf_template.py"
$SourceFolder = "C:\Path\To\Source_PNGs"
$DestFolder   = "C:\Path\To\Destination_Folder"
$OutputName   = "001 Differential Calculus.pdf"
# ---------------------------

python $ScriptPath `
    --source "$SourceFolder" `
    --dest "$DestFolder" `
    --name "$OutputName"

