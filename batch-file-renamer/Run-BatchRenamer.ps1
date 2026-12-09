# --- TEMPLATE PARAMETERS ---
$ScriptPath   = ".\batch_file_renamer_template.py"
$TargetFolder = "C:\Path\To\Target_Folder"
$Topic        = "Differential Calculus"
$StartNumber  = 1
$ZeroPad      = 3
# ---------------------------

python $ScriptPath `
    --folder "$TargetFolder" `
    --topic "$Topic" `
    --start $StartNumber `
    --pad $ZeroPad
