# Package.ps1 copies this beside the private First Hill Windows folder.
[CmdletBinding()]
param(
    [ValidateSet('Menu','Auto','New','Continue','Survey','GroveNight','Hippodrome','Basilica','Milion','Guide','Training','Gallery','Models','Wardrobe')]
    [string]$Mode='Menu',
    [ValidateSet('Auto','EN','PT')][string]$Language='Auto',
    [ValidateRange(0,9999)][int]$CaseNumber=0,
    [string]$Windows,
    [string]$Profiles=(Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Constantinople1150/Development/FirstHill'),
    [string]$Pose,
    [switch]$OriginalTraveller,
    [switch]$Folio,
    [switch]$Iron,
    [switch]$DryRun
)
$ErrorActionPreference='Stop'
if($Folio -and $Iron){throw 'Choose either -Iron or -Folio.'}
# Accept the visible sample address (including the #) or its compact @ form.
if($PSBoundParameters.ContainsKey('Pose')){
    if($Mode -ne 'Models' -or $Pose.Length -gt 128 -or $Pose -notmatch '\A([a-z0-9_-]+(?:/[a-z0-9_-]+){1,2}) *(?:#|@)([0-9]{1,6}(?::(?:full|grip|head|off|hands)-(?:front|right34|right|back|left34|left))?)\z'){
        throw 'Use -Mode Models -Pose "warden/sword/cleave #060".'
    }
    $Pose=$Matches[1]+'@'+$Matches[2]
}
if(!$Windows){$Windows=Join-Path $PSScriptRoot 'Windows'}
$pt=$Language -eq 'PT' -or ($Language -eq 'Auto' -and [Globalization.CultureInfo]::CurrentUICulture.TwoLetterISOLanguageName -eq 'pt')
$localeChosen=$Language -ne 'Auto'
$profiles=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Profiles)

function Get-FirstHillText([string]$English,[string]$Portuguese){
    if($pt){return $Portuguese}
    return $English
}

function Show-FirstHillGuide {
    if($pt){
        Write-Host @'

 PRIMEIRA COLINA     |     Versão de desenvolvimento

 O nó azul
   Espaço pula a travessia. No cais, use Enter para confirmar as escolhas.
   Abra o diário com Tab ou J. Pressione Enter para aceitar o caso.
   Use M e depois 0 para ir ao poço de dia. Fale com Anna ou Leontios com E.
   Use M e depois 3 para ir à padaria. Passe pelo arco central e vire à esquerda.
   B abre o Pátio de Bronze. Use 4 e escolha Duelo ou Exercício antes de F.
   Volte ao poço e consulte o diário para encerrar o caso.

 Passeio
   Use M para abrir o mapa. B leva ao cais, Y ao bosque e G ao Hipódromo.
   Na rua, M e C levam à cisterna. E abre a porta. Gire os dois guinchos.
   Atravesse a ponte e examine as pedras. R leva à escada e E volta à rua.
   Use L para mudar a hora, P para trocar o idioma e Esc para ver os comandos.
   Os passeios têm ajustes próprios e não gravam missões ou equipamento.
'@
    }else{
        Write-Host @'

 FIRST HILL     |     Development build

 The Blue Knot
   Space skips the crossing. At the quay, press Enter to confirm your choices.
   Open the journal with Tab or J. Press Enter to accept the case.
   Press M then 0 for the well in daylight. Face Anna or Leontios and press E.
   Press M then 3 for the bakery. Go through the middle arch and turn left.
   B opens the Bronze Yard. Use 4 and select Duel or Drill before pressing F.
   Return to the well, then open the journal to decide the case.

 Sightseeing
   Press M for the map, then B for the pier, Y for the grove or G for the Hippodrome.
   M then C leads to the cistern. Press E to enter. Turn both winches.
   Cross the bridge to examine the stones. R returns to the stairs and E exits.
   L changes the hour, P switches languages and Esc opens the controls.
   Tours have separate settings. Quest and equipment changes are temporary.
'@
    }
}

function Get-FirstHillBuild {
    $stampPath=Join-Path $Windows 'RegiaBuild.json'
    $game=Join-Path $Windows 'Regia\Binaries\Win64\Regia-Win64-Shipping.exe'
    if(!(Test-Path -LiteralPath $game -PathType Leaf) -or !(Test-Path -LiteralPath $stampPath -PathType Leaf)){
        throw (Get-FirstHillText "The First Hill package is not ready in $Windows" "O pacote da Primeira Colina ainda não está pronto em $Windows")
    }
    $invalid=Get-FirstHillText 'Expected a FirstHill development stamp in RegiaBuild.json.' 'Era esperado um registro da Primeira Colina em RegiaBuild.json.'
    if((Get-Item -LiteralPath $stampPath).Length -gt 65536){throw $invalid}
    $raw=Get-Content -LiteralPath $stampPath -Raw -Encoding UTF8
    if($raw -notmatch '^\s*\{'){throw $invalid}
    try{$stamp=ConvertFrom-Json -InputObject $raw -ErrorAction Stop}catch{throw $invalid}
    if(($stamp.schema -isnot [int] -and $stamp.schema -isnot [long]) -or $stamp.schema -ne 1 -or
       $stamp.level -isnot [string] -or $stamp.level -cne 'FirstHill' -or
       $stamp.git_commit -isnot [string] -or $stamp.git_commit -notmatch '^[a-f0-9]{40}\z' -or
       $stamp.shipping_sha256 -isnot [string] -or $stamp.shipping_sha256 -notmatch '^[a-f0-9]{64}\z'){
        throw $invalid
    }
    $actual=(Get-FileHash -LiteralPath $game -Algorithm SHA256).Hash
    if($actual -ne $stamp.shipping_sha256){
        throw (Get-FirstHillText 'The game file differs from RegiaBuild.json. Ask for a matching package.' 'O jogo difere de RegiaBuild.json. Peça uma cópia do pacote correto.')
    }
    return [pscustomobject]@{
        Game=(Resolve-Path -LiteralPath $game).Path
        Root=(Resolve-Path -LiteralPath $Windows).Path
        Commit=$stamp.git_commit
        Digest=$actual.ToLowerInvariant()
    }
}

function Assert-FirstHillPath([string]$Path){
    if(Test-Path -LiteralPath $Path){
        $item=Get-Item -LiteralPath $Path -Force
        if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){
            throw (Get-FirstHillText "The private save path contains a link at $Path" "Há um link na pasta de dados privados em $Path")
        }
    }
}

function Get-FirstHillCases {
    Assert-FirstHillPath $profiles
    if(!(Test-Path -LiteralPath $profiles -PathType Container)){return}
    foreach($folder in Get-ChildItem -LiteralPath $profiles -Directory -Force){
        if($folder.Name -notmatch '^Case-([0-9]{4})$'){continue}
        $number=[int]$Matches[1]
        $saved=Join-Path $folder.FullName 'Saved'
        $records=Join-Path $saved 'FirstHill'
        foreach($path in $folder.FullName,$saved,$records){Assert-FirstHillPath $path}
        $found=$false
        foreach($file in 'BronzeYard.json','BronzeYard.json.bak','BlueKnot.json'){
            $path=Join-Path $records $file
            Assert-FirstHillPath $path
            if(Test-Path -LiteralPath $path -PathType Leaf){$found=$true}
        }
        [pscustomobject]@{Number=$number;Saved=$found;Path=$folder.FullName}
    }
}

try{
    if($Mode -eq 'Guide'){Show-FirstHillGuide;return}
    if($CaseNumber -and $Mode -ne 'Continue'){
        throw (Get-FirstHillText 'Use -CaseNumber with -Mode Continue.' 'Use -CaseNumber com -Mode Continue.')
    }
    $build=Get-FirstHillBuild
    $cases=@(Get-FirstHillCases | Sort-Object Number -Descending)
    $saved=@($cases | Where-Object {$_.Saved})
    if($DryRun -and $Mode -eq 'Menu'){$Mode='Auto'}
    while($Mode -eq 'Menu'){
        Write-Host ''
        Write-Host (Get-FirstHillText '   CONSTANTINOPLE 1150   |   FIRST HILL   |   Development' '   CONSTANTINOPLA 1150   |   PRIMEIRA COLINA   |   Desenvolvimento')
        Write-Host ''
        Write-Host ("   Unreal   /   "+$build.Commit.Substring(0,8))
        Write-Host (Get-FirstHillText '   1   New case by boat. Keep earlier saves.' '   1   Novo caso de barco. Preserva os jogos anteriores.')
        if($saved.Count){
            Write-Host ((Get-FirstHillText '   2   Continue a saved case. Latest slot ' '   2   Continuar um caso salvo. Último espaço ')+$saved[0].Number)
        }
        Write-Host (Get-FirstHillText '   3   Walk from Mangana pier' '   3   Passeio a partir do cais de Mangana')
        Write-Host (Get-FirstHillText '   4   Visit the burial grove at night' '   4   Visita ao bosque à noite')
        Write-Host (Get-FirstHillText '   5   Visit the Hippodrome' '   5   Visita ao Hipódromo')
        Write-Host (Get-FirstHillText '   6   Explore the Basilica Cistern' '   6   Explorar a Cisterna da Basílica')
        Write-Host (Get-FirstHillText '   7   Case and sightseeing guide' '   7   Guia do caso e dos passeios')
        Write-Host (Get-FirstHillText '   L   Walk the Mese from the Milion' '   L   Caminhar pela Mese a partir do Milion')
        Write-Host (Get-FirstHillText '   8   Training and equipment          Temporary' '   8   Treino e equipamento         Temporário')
        Write-Host (Get-FirstHillText '   9   Equipment gallery               Temporary' '   9   Galeria de equipamento       Temporário')
        Write-Host (Get-FirstHillText '   M   Characters and animation        No saves' '   M   Modelos e animações          Sem salvar')
        Write-Host (Get-FirstHillText '   W   Try the Wardrobe in training    Temporary' '   W   Provar equipamento no treino   Temporário')
        Write-Host ''
        Write-Host (Get-FirstHillText '   P   Português     Q   Close' '   P   English       Q   Fechar')
        Write-Host ''
        $default=if($saved.Count){2}else{1}
        $answer=(Read-Host (Get-FirstHillText "   Choose, or press Enter for $default" "   Escolha ou use Enter para $default")).Trim()
        switch($answer){
            ''  {$Mode='Auto'}
            '1' {$Mode='New'}
            '2' {
                if($saved.Count){
                    $Mode='Continue'
                    if($saved.Count -gt 1){
                        Write-Host ((Get-FirstHillText 'Saved cases   ' 'Casos salvos   ')+($saved.Number -join ', '))
                        $slot=(Read-Host (Get-FirstHillText 'Number or Enter for latest' 'Número ou Enter para o mais recente')).Trim()
                        if($slot){
                            if($slot -match '^[1-9][0-9]{0,3}$' -and $saved.Number -contains [int]$slot){$CaseNumber=[int]$slot}
                            else{$Mode='Menu'}
                        }
                    }
                }
            }
            '3' {$Mode='Survey'}
            '4' {$Mode='GroveNight'}
            '5' {$Mode='Hippodrome'}
            '6' {$Mode='Basilica'}
            '7' {Show-FirstHillGuide}
            'L' {$Mode='Milion'}
            '8' {$Mode='Training'}
            '9' {$Mode='Gallery'}
            'M' {$Mode='Models'}
            'W' {$Mode='Wardrobe'}
            'P' {$pt=!$pt;$localeChosen=$true}
            'Q' {return}
        }
    }
    if($Mode -eq 'Auto'){$Mode=if($saved.Count){'Continue'}else{'New'}}
    $flags=@()
    switch($Mode){
        'New' {
            $next=if($cases.Count){$cases[0].Number+1}else{1}
            if($next -gt 9999){throw (Get-FirstHillText 'All case slots are in use.' 'Todos os espaços privados estão em uso.')}
            $userDir=Join-Path $profiles ('Case-{0:D4}' -f $next)
            $flags+='-Arrival'
        }
        'Continue' {
            $picked=$saved | Where-Object {!$CaseNumber -or $_.Number -eq $CaseNumber} | Select-Object -First 1
            if(!$picked){throw (Get-FirstHillText 'No matching case. Choose a new crossing.' 'Caso não encontrado. Escolha uma nova travessia.')}
            $userDir=$picked.Path
            $flags+='-DistrictWalk'
        }
        default {
            $userDir=Join-Path $profiles 'Survey'
            $flags+=@('-DistrictWalk','-NoYardSave')
            if($Mode -eq 'GroveNight'){$flags+='-GroveNight'}
            if($Mode -eq 'Hippodrome'){$flags+='-Hippodrome'}
            if($Mode -eq 'Basilica'){$flags+='-Basilica'}
            if($Mode -eq 'Milion'){$flags+='-Milion'}
            if($Mode -in 'Training','Gallery','Wardrobe'){$flags+='-BronzeYard'}
            if($Mode -eq 'Gallery'){$flags+='-YardGallery'}
            if($Mode -eq 'Models'){
                $userDir=Join-Path $profiles 'ModelReview'
                $flags+=@('-BronzeYard','-RegiaModels')
                if($Pose){$flags+="-RegiaPose=$Pose"}
            }
        }
    }
    if($OriginalTraveller){$flags+='-OriginalTraveller'}
    $savedDir=Join-Path $userDir 'Saved'
    $local=Join-Path $savedDir 'FirstHill'
    foreach($path in $userDir,$savedDir,$local){Assert-FirstHillPath $path}
    if(Test-Path -LiteralPath $local -PathType Container){
        foreach($entry in Get-ChildItem -LiteralPath $local -Force){Assert-FirstHillPath $entry.FullName}
    }
    $locale=if($pt){'PT'}else{'EN'}
    # A returning visitor keeps the language selected in the game unless P
    # or an explicit language was requested in this launcher.
    if($localeChosen -or !(Test-Path -LiteralPath (Join-Path $local 'Settings.json') -PathType Leaf)){
        $flags+="-$locale"
    }else{$locale='Saved'}
    $flags+=@(('-UserDir="'+$userDir+'"'),'-windowed','-ResX=1600','-ResY=900')
    if($Mode -eq 'Wardrobe'){$flags+='-RegiaWardrobe'}
    elseif($Folio){$flags+='-RegiaFolio'}
    elseif($Iron){$flags+='-RegiaIron'}
    if($DryRun){
        [pscustomobject]@{
            Level='FirstHill';Mode=$Mode;Language=$locale;Commit=$build.Commit
            ShippingSHA256=$build.Digest;Executable=$build.Game;UserDir=$userDir;Arguments=($flags -join ' ')
        }
        return
    }
    if($Mode -ne 'Continue' -and ($Mode -eq 'New' -or !(Test-Path -LiteralPath $userDir))){
        # No -Force. A concurrent new game must never reuse an occupied slot.
        New-Item -Path $userDir -ItemType Directory -ErrorAction Stop | Out-Null
    }
    Write-Host (Get-FirstHillText 'Opening First Hill. Press Esc for controls.' 'Abrindo a Primeira Colina. Pressione Esc para ver os comandos.')
    Start-Process -FilePath $build.Game -WorkingDirectory $build.Root -ArgumentList $flags
}catch{
    $Host.UI.WriteErrorLine($_.Exception.Message)
    exit 1
}
