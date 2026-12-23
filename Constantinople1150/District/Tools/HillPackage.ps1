# Package the campaign in a private project. Never change live .ini files or
# rename either editor map, even briefly, when another person can be playing.
function New-FirstHillPackageSource {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Source,
        [Parameter(Mandatory)][string]$Destination,
        [switch]$WithGalata
    )
    $ErrorActionPreference='Stop'
    # A private cook must stay outside all folders robocopy traverses.
    $target=[IO.Path]::GetFullPath($Destination).TrimEnd('\')+'\'
    foreach($dir in 'Build','Config','Source','Binaries','Content','Art/Reference/Fonts','Art/Folio'){
        $tree=[IO.Path]::GetFullPath((Join-Path $Source $dir)).TrimEnd('\')+'\'
        if($target.StartsWith($tree,[StringComparison]::OrdinalIgnoreCase)){
            throw "Choose a CampaignRoot outside $tree"
        }
    }
    $campaign=Join-Path $Source 'Checks/Campaign'
    $map=Join-Path $Source 'Content/OldCity/FirstHill.umap'
    $stamps=Get-Content -LiteralPath (Join-Path $campaign 'Imported.json') -Raw | ConvertFrom-Json
    foreach($item in @(
        @($map,$stamps.map),
        @((Join-Path $Source 'Art/Scene/world.json'),$stamps.base),
        @((Join-Path $campaign 'Scene/world.json'),$stamps.scene))){
        $hash=(Get-FileHash -LiteralPath $item[0] -Algorithm SHA256).Hash
        if($hash -ne $item[1]){throw "Campaign input changed. Import -FirstHill before cooking. $($item[0])"}
    }
    $expected=@{FirstHill=$stamps.map}
    if($WithGalata){
        $bank=Join-Path $Source 'Checks/GalataWalk'
        $north=Get-Content -LiteralPath (Join-Path $bank 'Imported.json') -Raw | ConvertFrom-Json
        $bundle=Get-Content -LiteralPath (Join-Path $bank 'Bundle.json') -Raw | ConvertFrom-Json
        if($north.base -ne $stamps.base -or $north.scene -ne $bundle.scene -or
            $bundle.format -cne 'galata-1' -or (($bundle.masters.PSObject.Properties.Name|Sort-Object) -join '') -cne 'FPRSW'){
            throw 'Both shores must use the same survey and all five accepted Galata models.'
        }
        foreach($record in @(
            @('Bundle.json',$north.bundle),@('Scene/world.json',$north.scene),@('Entry.json',$bundle.entry))){
            if((Get-FileHash -LiteralPath (Join-Path $bank $record[0]) -Algorithm SHA256).Hash -ne $record[1]){
                throw "Galata input changed. Stage and import -GalataWalk before cooking. $($record[0])"
            }
        }
        $expected['GalataWalk']=$north.map
    }
    foreach($entry in $stamps.interiors.PSObject.Properties){
        $key=$entry.Name
        if($key -notmatch '^FH_[A-Za-z0-9_]+$'){throw "Invalid interior $key"}
        $expected[$key]=$entry.Value.map
        $scene=Join-Path $campaign "Scene/$key.json"
        if((Get-FileHash -LiteralPath $scene -Algorithm SHA256).Hash -ne $entry.Value.scene){
            throw "Reimport the $key interior before staging."
        }
    }
    if(!$expected.ContainsKey('FH_Basilica')){throw 'A current First Hill import must include the Basilica Cistern.'}
    foreach($page in 'FHPlanEN','FHPlanPT','FHResidentEN','FHResidentPT','FHManganaBelow','FHNeighbourhood','FHPlaceEN','FHPlacePT'){
        $guide=Join-Path $Source ("Content/Guide/$page.uasset")
        $hash=(Get-FileHash -LiteralPath (Join-Path $campaign "Guide/$page.png") -Algorithm SHA256).Hash
        if(!(Test-Path -LiteralPath $guide -PathType Leaf) -or $hash -ne $stamps.guide.$page){
            throw "Guide $page needs a new First Hill import."
        }
    }
    if(Test-Path -LiteralPath $Destination){throw "Cook source already exists. Choose a new label. $Destination"}
    New-Item -ItemType Directory -Path $Destination | Out-Null
    $dest=(Resolve-Path -LiteralPath $Destination).Path
    function Copy-HillDirectory([string]$Name,[string[]]$Omit=@()){
        $inputFolder=Join-Path $Source $Name
        $outputFolder=Join-Path $dest $Name
        & robocopy $inputFolder $outputFolder /E /R:1 /W:1 /XJ /MT:2 /NFL /NDL /NJH /NJS /NP /XF *.pdb *.exp *.lib *.ilk @Omit
        if($LASTEXITCODE -ge 8){throw "First Hill staging failed for $Name, robocopy status $LASTEXITCODE"}
    }
    Copy-Item -LiteralPath (Join-Path $Source 'Regia.uproject') -Destination $dest
    # Unreal creates Build on demand. A fresh checkout can stage a private
    # cook before its first in-place package, without a source Build folder.
    if(Test-Path -LiteralPath (Join-Path $Source 'Build') -PathType Container){Copy-HillDirectory 'Build'}
    foreach($dir in 'Config','Source'){Copy-HillDirectory $dir}
    # Regia.Build.cs stages both variable faces and their SIL notices as UFS.
    Copy-HillDirectory 'Art/Reference/Fonts'
    if(Test-Path -LiteralPath (Join-Path $Source 'Art/Folio') -PathType Container){
        Copy-HillDirectory 'Art/Folio'
    }
    Copy-HillDirectory 'Binaries' @('Regia-Win64-Shipping.*')
    # The full map and the full-size plan pages have their own distribution.
    # Exclude local, unregistered sounds from DirectoriesToAlwaysCook.
    $omit=@('HagiaSophia.umap')
    if(!$WithGalata){
        $omit+=@('GalataWalk.umap','GT_*.uasset','MI_GT_*.uasset',
                 'PlanEN.uasset','PlanPT.uasset','PlaceEN.uasset','PlacePT.uasset','Neighbourhood.uasset')
    }
    $registry=Join-Path (Split-Path -Parent $Source) 'SourceFiles.json'
    $sounds=@{}
    foreach($entry in (Get-Content -LiteralPath $registry -Raw | ConvertFrom-Json)){
        if($entry.file -like 'District/Art/Sound/*.wav'){$sounds[[IO.Path]::GetFileNameWithoutExtension($entry.file)]=$true}
    }
    if(!$sounds.Count){throw "No registered sound inputs in $registry"}
    # market_sounds.py synthesizes these nine cues during the geometry bake.
    foreach($cue in 'ClayBreak','Discovery','WaterEntry','Tap_clay','Tap_cloth','Tap_food','Tap_metal','Tap_wicker','Tap_wood'){
        $sounds[$cue]=$true
    }
    # palace_lyre.py generates the four Apollo cues during First Hill assembly.
    foreach($cue in 'ApolloLow','ApolloMid','ApolloHigh','ApolloChord'){
        $sounds[$cue]=$true
    }
    # east_sounds.py generates exactly these cues for the First Hill walk.
    foreach($cue in @(
        'LoopEastRill','LoopEastFall','LoopEastLap','EastDrop','EastDrip',
        'EastFinch','EastThrush','EastChirp','EastTrill','EastGullA',
        'EastGullB','EastTow','EastFender','EastRigging','EastSpall',
        'EastSluice','EastLatch'
    )){
        $sounds[$cue]=$true
    }
    foreach($key in $sounds.Keys){
        $record=$stamps.sounds.$key
        $wav=Join-Path $Source "Art/Sound/$key.wav"
        if(!$record -or !$record.asset -or !(Test-Path -LiteralPath $wav -PathType Leaf) -or
            (Get-FileHash -LiteralPath $wav -Algorithm SHA256).Hash -ne $record.source){
            throw "Sound $key is missing or changed. Import -FirstHill again before cooking."
        }
    }
    foreach($file in Get-ChildItem -LiteralPath (Join-Path $Source 'Content/Soundscapes') -Filter '*.uasset' -File){
        if(!$sounds.ContainsKey($file.BaseName)){$omit+=$file.Name}
    }
    Copy-HillDirectory 'Content' $omit
    New-Item -ItemType Directory -Path (Join-Path $dest 'Checks') |Out-Null
    foreach($file in 'DefaultEngine.ini','DefaultGame.ini'){
        $path=Join-Path $dest "Config/$file"
        $text=[IO.File]::ReadAllText($path).Replace('/Game/OldCity/HagiaSophia','/Game/OldCity/FirstHill')
        $text=$text.Replace('Constantinople 1150 | Hagia Sophia','Constantinople 1150 | First Hill')
        if(!$text.Contains('/Game/OldCity/FirstHill')){throw "Missing default map in $file"}
        [IO.File]::WriteAllText($path,$text)
    }
    $levels=@(Get-ChildItem -LiteralPath (Join-Path $dest 'Content') -Recurse -Filter '*.umap' -File)
    if($levels.Count -ne $expected.Count){throw 'Staged maps differ from the checked campaign.'}
    foreach($key in $expected.Keys){
        $asset=Join-Path $dest "Content/OldCity/$key.umap"
        if((Get-FileHash -LiteralPath $asset -Algorithm SHA256).Hash -ne $expected[$key]){
            throw "Incorrect or missing staged level $key"
        }
    }
    $saved=Get-ChildItem -LiteralPath (Join-Path $dest 'Content/Soundscapes') -Filter '*.uasset' -File
    if(@($saved).Count -ne $sounds.Count){throw 'Check the sound inventory before packaging.'}
    foreach($file in $saved){
        $key=$file.BaseName
        if(!$sounds.ContainsKey($key) -or
            (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash -ne $stamps.sounds.$key.asset){
            throw "Unexpected or stale staged sound $key. Import -FirstHill again."
        }
    }
    Write-Host "Staged First Hill with $($sounds.Count) sound assets in $dest"
}
