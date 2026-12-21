# Run direct starts through the same paths as the desktop shortcuts.
function Get-DistrictEntryOptions {
    param([string]$Route)
    switch ($Route) {
        'Racecourse' { '-Hippodrome' }
        'SophiaEntry' { '-HagiaSophia' }
        'GeorgeEntry' { '-StGeorge' }
        'GroveLoop' { '-ManganaPier' }
        'GroveDusk' { '-GroveNight' }
        'CryptWalk' { '-ManganaGrove' }
        'GardensEntry'   { '-FirstHill','-NoYardSave','-PalaceVisit=Gardens' }
        'TribunalEntry'  { '-FirstHill','-NoYardSave','-PalaceVisit=Tribunal' }
        'DaphneEntry'    { '-FirstHill','-NoYardSave','-PalaceVisit=Daphne' }
        'BoukoleonEntry' { '-FirstHill','-NoYardSave','-PalaceVisit=Boukoleon' }
    }
}

# The read-only preview runs with its own content, binaries and project file.
# Treat it as a game for GPU scheduling. Any other editor keeps its lock.
function Get-DistrictEditorState {
    $editing=$false
    $playing=$false
    $processes=Get-CimInstance -ClassName Win32_Process -Filter "Name='UnrealEditor.exe' OR Name='UnrealEditor-Cmd.exe' OR Name='Regia-Win64-Shipping.exe' OR Name='Regia.exe'" -ErrorAction Stop
    foreach($proc in $processes){
        if($proc.Name -like 'Regia*' -or
           ($proc.Name -eq 'UnrealEditor.exe' -and $proc.CommandLine -match '[\\/]DistrictLifePreview[\\/]Regia\.uproject"?.* -game(\s|$)')){
            $playing=$true
        }else{
            $editing=$true
        }
    }
    [pscustomobject]@{Editing=$editing;Playing=$playing}
}
