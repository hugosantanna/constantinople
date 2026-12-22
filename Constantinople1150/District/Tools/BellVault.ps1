# BellVault.cmd starts a sword run. Try -Mode Pack -Weapon axe -Language PT.
[CmdletBinding(PositionalBinding=$false)]
param(
    [switch]$FirstHillGame,
    [Alias('VaultMode')][ValidateSet('Passage','Solo','Pack')][string]$Mode='Passage',
    [Alias('VaultWeapon')][ValidateSet('sword','axe','longsword','mace','staff','spear','bow',
        'longbow','crossbow','emberblade','froststaff')][string]$Weapon='sword',
    [ValidateSet('Auto','EN','PT')][string]$Language='Auto',
    [string]$Windows,
    [string]$Profiles,
    [switch]$FromHome,
    [switch]$Expedition,
    [string]$DaphneSeed,
    [switch]$FromPier,
    [switch]$RideTrial,
    [switch]$CloseView,
    [switch]$OriginalTraveller,
    [switch]$Folio,
    [switch]$Iron,
    [switch]$Opening,
    [switch]$DryRun
)
$ErrorActionPreference='Stop'
if($Folio -and $Iron){throw 'Choose either -Iron or -Folio.'}
$pt=$Language -eq 'PT' -or ($Language -eq 'Auto' -and [Globalization.CultureInfo]::CurrentUICulture.TwoLetterISOLanguageName -eq 'pt')

function Get-BellVaultText([string]$English,[string]$Portuguese) {
    if($pt){return $Portuguese}
    return $English
}

function Read-BellVaultStamp([string]$File) {
    $name=Split-Path -Leaf $File
    $invalid=Get-BellVaultText "Missing or invalid $name. Use the complete Bell Vault package." "Arquivo ausente ou inválido ($name). Use o pacote completo de Bell Vault."
    if(!(Test-Path -LiteralPath $File -PathType Leaf) -or (Get-Item -LiteralPath $File).Length -gt 65536){throw $invalid}
    $json=Get-Content -LiteralPath $File -Raw -Encoding UTF8
    if($json -notmatch '^\s*\{'){throw $invalid}
    try{$data=ConvertFrom-Json -InputObject $json -ErrorAction Stop}catch{throw $invalid}
    if(($data.schema -isnot [int] -and $data.schema -isnot [long]) -or $data.schema -ne 1 -or
        $data.git_commit -isnot [string] -or $data.git_commit -notmatch '^[a-f0-9]{40}\z' -or
        $data.shipping_sha256 -isnot [string] -or $data.shipping_sha256 -notmatch '^[a-f0-9]{64}\z'){
        throw $invalid
    }
    return $data
}

try {
    if($Opening -and ($Folio -or !$Expedition)){
        throw (Get-BellVaultText 'Use -Opening with -Expedition and without -Folio.' 'Use -Opening com -Expedition e sem -Folio.')
    }
    $hasSeed=$PSBoundParameters.ContainsKey('DaphneSeed')
    if($hasSeed){
        if(!$Expedition){
            throw (Get-BellVaultText 'Use -DaphneSeed with CryptExpedition.cmd or -Expedition.' 'Use -DaphneSeed com CryptExpedition.cmd ou -Expedition.')
        }
        # Parse decimal digits directly. PowerShell can round fractions bound to [int].
        $seed=0
        if(![int]::TryParse($DaphneSeed,[Globalization.NumberStyles]::None,[Globalization.CultureInfo]::InvariantCulture,[ref]$seed) -or $seed -lt 1){
            throw (Get-BellVaultText 'Use a whole number from 1 to 2147483647 for -DaphneSeed.' 'Use um número inteiro de 1 a 2147483647 para -DaphneSeed.')
        }
    }
    # Windows PowerShell 5.1 can leave PSScriptRoot empty in parameter defaults.
    if(!$Windows){$Windows=Join-Path $PSScriptRoot 'Windows'}
    if(!(Test-Path -LiteralPath $Windows -PathType Container)){
        throw (Get-BellVaultText 'Missing Windows package folder.' 'Falta a pasta Windows do pacote.')
    }
    $folder=Get-Item -LiteralPath $Windows
    $game=Join-Path $folder.FullName 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
    $build=Read-BellVaultStamp (Join-Path $folder.FullName 'RegiaBuild.json')
    if($build.level -isnot [string] -or $build.level -cne 'FirstHill'){
        throw (Get-BellVaultText 'Bell Vault requires the First Hill map.' 'Bell Vault requer o mapa da Primeira Colina.')
    }
    $feature=Read-BellVaultStamp (Join-Path $folder.Parent.FullName 'BellVault.json')
    if($feature.git_commit -ne $build.git_commit -or $feature.shipping_sha256 -ne $build.shipping_sha256){
        throw (Get-BellVaultText 'BellVault.json belongs to a different build.' 'BellVault.json pertence a outra versão.')
    }
    if($FirstHillGame){
        if($FromHome -or $FromPier -or $RideTrial){
            throw (Get-BellVaultText 'First Hill chooses the start from your save.' 'A Primeira Colina escolhe o início pelo seu progresso salvo.')
        }
        if($feature.first_hill_game -isnot [bool] -or !$feature.first_hill_game -or
           $feature.riding -isnot [bool] -or !$feature.riding){
            throw (Get-BellVaultText 'This build has no First Hill arrival.' 'Esta versão não inclui a chegada à Primeira Colina.')
        }
        $Expedition=$true
    }
    if($Expedition){
        if($FromPier -or $RideTrial -or $PSBoundParameters.ContainsKey('Weapon') -or $PSBoundParameters.ContainsKey('Mode')){
            throw (Get-BellVaultText 'Select weapons at the home chest for expeditions.' 'Selecione as armas no baú de casa para expedições.')
        }
        if($feature.expedition -isnot [bool] -or !$feature.expedition){
            throw (Get-BellVaultText 'This build predates saved expeditions.' 'Este pacote ainda não inclui expedições salvas.')
        }
        if($hasSeed -and ($feature.daphne -isnot [bool] -or !$feature.daphne)){
            throw (Get-BellVaultText 'This package has no Daphne expedition. Use a Daphne build or omit -DaphneSeed.' 'Este pacote não tem a expedição de Dafne. Use uma versão com Dafne ou retire -DaphneSeed.')
        }
        $FromHome=$true
    }
    if(($FromHome -and ($FromPier -or $RideTrial)) -or ($FromPier -and $RideTrial)){
        throw (Get-BellVaultText 'Choose one starting point.' 'Escolha um único ponto de partida.')
    }
    if(($FromPier -or $RideTrial) -and ($feature.riding -isnot [bool] -or !$feature.riding)){
        throw (Get-BellVaultText 'This build has no riding routes.' 'Esta versão não inclui os percursos de montaria.')
    }
    if($CloseView -and ($feature.close_view -isnot [bool] -or !$feature.close_view)){
        throw (Get-BellVaultText 'This build has no close view shortcut.' 'Esta versão não inclui o atalho de câmera próxima.')
    }
    if($FromHome -and ($feature.resident_door -isnot [bool] -or !$feature.resident_door)){
        throw (Get-BellVaultText 'This build predates the resident entrance.' 'Este pacote ainda não inclui o acesso pela casa.')
    }
    if(!(Test-Path -LiteralPath $game -PathType Leaf) -or
       (Get-FileHash -LiteralPath $game -Algorithm SHA256).Hash -ne $build.shipping_sha256){
        throw (Get-BellVaultText 'The game file is missing or has changed.' 'O executável está ausente ou foi alterado.')
    }

    if(!$Profiles){
        $Profiles=Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Constantinople1150/Development/BellVault'
    }
    $base=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Profiles)
    if($base -match '["\r\n]'){throw (Get-BellVaultText 'Invalid profile folder.' 'Pasta de perfil inválida.')}
    # Only explicit expeditions reuse a profile. The game holds a per-profile
    # lease so a second window cannot spend or overwrite the same deposit.
    $userDir=if($Expedition){Join-Path $base 'Resident'}else{Join-Path $base ('Run-'+[guid]::NewGuid().ToString('N'))}
    $locale=if($pt){'PT'}else{'EN'}
    $Mode=switch($Mode){'Solo'{'Solo'} 'Pack'{'Pack'} 'Passage'{'Passage'}}
    $Weapon=$Weapon.ToLowerInvariant()
    $entry=if($FirstHillGame){'-FirstHillGame'}elseif($FromPier){'-RideHome'}elseif($RideTrial){'-RideTrial'}elseif($FromHome){'-ManganaHome'}else{'-BellVault'}
    if($Expedition){
        $flags=@($entry,'-Expedition')
        if($hasSeed){$flags+="-DaphneSeed=$seed"}
    }else{
        $flags=@($entry,"-VaultMode=$Mode","-VaultWeapon=$Weapon")
    }
    if($Opening){
        $flags+='-RegiaOpening'
        # The title has a language switch. Preserve it across play sessions.
        if($Language -eq 'Auto' -and (Test-Path -LiteralPath (Join-Path $userDir 'Saved/FirstHill/Settings.json') -PathType Leaf)){
            $locale='Saved'
        }
    }
    $flags+=@('-NoYardSave','-DistrictWalk')
    if($locale -ne 'Saved'){$flags+="-$locale"}
    $flags+=@(('-UserDir="'+$userDir+'"'),'-windowed','-ResX=1600','-ResY=900')
    if($CloseView){$flags+='-VaultCloseView'}
    if($OriginalTraveller){$flags+='-OriginalTraveller'}
    if($Folio){$flags+='-RegiaFolio'}
    elseif($Iron){$flags+='-RegiaIron'}
    if($DryRun){
        [pscustomobject]@{
            Level=$build.level;Mode=if($Expedition){'Expedition'}else{$Mode}
            Weapon=if($Expedition){'Chest'}else{$Weapon};Language=$locale
            Commit=$build.git_commit;ShippingSHA256=$build.shipping_sha256.ToLowerInvariant()
            Executable=$game;UserDir=$userDir;Arguments=($flags -join ' ')
        }
        return
    }
    if(!$Expedition -or !(Test-Path -LiteralPath $userDir -PathType Container)){
        New-Item -ItemType Directory -Path $userDir -ErrorAction Stop | Out-Null
    }
    if($FirstHillGame){
        Write-Host (Get-BellVaultText 'Opening First Hill  |  Development build' 'Abrindo Primeira Colina  |  Versão de desenvolvimento')
    }else{
        Write-Host (Get-BellVaultText 'Opening Bell Vault  |  Development build' 'Abrindo Bell Vault  |  Versão de desenvolvimento')
    }
    Start-Process -FilePath $game -WorkingDirectory $folder.FullName -ArgumentList $flags
}catch{
    $Host.UI.WriteErrorLine($_.Exception.Message)
    exit 1
}
