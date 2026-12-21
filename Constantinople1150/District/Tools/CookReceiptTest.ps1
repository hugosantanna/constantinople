# Exercise the two receipt hooks with tiny synthetic files. No Unreal or game process.
$ErrorActionPreference='Stop'
. "$PSScriptRoot/CookReceipt.ps1"
$base=(Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath
$leaf='RegiaReceipt_'+[guid]::NewGuid().ToString('N')
$scratch=Join-Path $base $leaf
$shared=Join-Path $scratch 'District/DerivedDataCache'
$protected=Join-Path $shared 'keep.txt'
$binary='Binaries/Win64/Regia-Win64-Shipping.exe'
$script:checks=0
$link=$null
function Assert-Cook($Ok,[string]$Reason){
    if(!$Ok){throw "Cook test failed. $Reason"}
    $script:checks++
}
function Write-Sample([string]$Path,[string]$Data){
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($Path))
    [IO.File]::WriteAllText($Path,$Data)
}
function New-Sample([string]$Label,[string[]]$Routes=@(),[switch]$Legacy){
    $package=Join-Path $scratch $Label
    $windows=Join-Path $package 'Windows'
    $cook=Join-Path $scratch ($Label+'-Cook')
    $stage=Join-Path $cook 'District'
    $exe=Join-Path $windows "Regia/$binary"
    Write-Sample $exe 'shipping'
    Write-Sample (Join-Path $stage $binary) 'shipping'
    Write-Sample (Join-Path $stage 'Regia.uproject') '{}'
    Write-Sample (Join-Path $stage 'Saved/Cooked/Windows/data.bin') 'test'
    Write-Sample (Join-Path $stage 'Config/DefaultEngine.ini') 'FirstHill'
    $stamp=@{schema=1;level='FirstHill';git_commit='a'*40;shipping_sha256=(Get-FileHash -LiteralPath $exe).Hash.ToLowerInvariant()}
    Write-Sample (Join-Path $windows 'RegiaBuild.json') ($stamp|ConvertTo-Json)
    if(!$Legacy){Register-RegiaCook $windows $stage $Routes}
    [pscustomobject]@{
        Cook=$cook;Stage=$stage;Windows=$windows;Exe=$exe
        Receipt=(Join-Path $package 'CookReceipt.json')
    }
}
function Test-Pass($Sample,[string]$Route='Garden',[string]$Data='passed=1',[int]$Code=0,[switch]$Stale){
    $result=Join-Path $scratch "Checks/$Route/result.txt"
    # NTFS can round a write just before Get-Date. Put fixture times on
    # opposite sides of the check and keep the real freshness guard exact.
    $when=(Get-Date).AddSeconds(1)
    Write-Sample $result $Data
    $finished=if($Stale){$when.AddHours(-1)}else{$when.AddSeconds(1)}
    [IO.File]::SetLastWriteTime($result,$finished)
    Complete-RegiaCook $Sample.Windows $Route $when $result $Code
}
function Assert-Refused($Sample,[string]$Reason){
    $caught=$false
    try{Test-Pass $Sample}catch{$caught=$true}
    Assert-Cook ($caught -and (Test-Path -LiteralPath $Sample.Stage)) "Expected a refusal for $Reason."
}
function Test-Sentinel {
    Assert-Cook ([IO.File]::ReadAllText($protected) -eq 'keep') 'Shared data changed.'
}
New-Item -ItemType Directory -Path $scratch | Out-Null
try {
    Write-Sample $protected 'keep'
    $older=New-Sample Older -Legacy
    Test-Pass $older
    Assert-Cook (Test-Path -LiteralPath $older.Stage) 'Unregistered package.'
    $first=New-Sample Fresh
    Test-Pass $first Garden 'passed=0'
    Test-Pass $first Garden 'passed=10'
    Test-Pass $first Garden ('passed=1'+[char]10+'passed=0')
    Test-Pass $first -Code 2
    Test-Pass $first -Stale
    Assert-Cook (Test-Path -LiteralPath $first.Stage) 'A failed or stale test removed a cook.'
    Test-Pass $first
    Test-Pass $first
    $record=[IO.File]::ReadAllText($first.Receipt)|ConvertFrom-Json
    Assert-Cook ($record.status -ceq 'retired' -and $record.files -eq 4 -and $record.bytes -gt 0 -and
        $record.passed[0].route -ceq 'Garden' -and $record.passed[0].result_sha256.Length -eq 64 -and
        $record.retired_utc -and !(Test-Path -LiteralPath $first.Cook) -and (Test-Path -LiteralPath $first.Exe)) 'Single test receipt.'
    Test-Sentinel
    $multi=New-Sample Shared -Routes Garden,RideHome
    Test-Pass $multi Unrelated
    Test-Pass $multi Garden
    Test-Pass $multi Garden
    $record=[IO.File]::ReadAllText($multi.Receipt)|ConvertFrom-Json
    Assert-Cook ($record.status -ceq 'pending' -and $record.passed.Count -eq 1 -and (Test-Path -LiteralPath $multi.Cook)) 'Incomplete suite.'
    Test-Pass $multi RideHome
    Assert-Cook (!(Test-Path -LiteralPath $multi.Cook) -and (Test-Path -LiteralPath $multi.Exe)) 'Complete suite.'
    $wrong=New-Sample WrongExe
    Write-Sample $wrong.Exe 'other'
    Assert-Refused $wrong 'replaced package'
    $edit=New-Sample Edit
    $inputPath=Join-Path $edit.Stage 'Saved/Cooked/Windows/data.bin'
    $time=[IO.File]::GetLastWriteTimeUtc($inputPath)
    Write-Sample $inputPath 'EDIT'
    [IO.File]::SetLastWriteTimeUtc($inputPath,$time)
    Assert-Refused $edit 'same-size, same-time edit'
    $save=New-Sample Player
    Write-Sample (Join-Path $save.Stage 'Saved/SaveGames/Real.sav') 'keep'
    Assert-Refused $save 'player save'
    $other=New-Sample Other
    Write-Sample (Join-Path $other.Cook 'notes.txt') 'keep'
    Assert-Refused $other 'sibling file'
    $swap=New-Sample Swap
    Copy-Item -LiteralPath $edit.Receipt -Destination $swap.Receipt -Force
    Assert-Refused $swap 'unrelated receipt'
    if($env:OS -eq 'Windows_NT'){
        $linked=New-Sample Links
        $link=Join-Path $linked.Stage 'Shared'
        New-Item -ItemType Junction -Path $link -Target $shared | Out-Null
        try {Assert-Refused $linked 'junction'}
        finally {
            $item=Get-Item -LiteralPath $link -Force
            if($item.LinkType -ne 'Junction' -or $item.Target -ne $shared){throw 'Invalid test junction.'}
            [IO.Directory]::Delete($link,$false)
        }
    }
    Test-Sentinel
    Assert-Cook (Test-Path -LiteralPath $older.Stage) 'Unrelated cook changed.'
    Write-Output "PASS $script:checks private First Hill cook and receipt checks"
} finally {
    $actual=(Resolve-Path -LiteralPath $scratch).ProviderPath
    if($actual -ne [IO.Path]::GetFullPath((Join-Path $base $leaf)) -or $leaf -notmatch '^RegiaReceipt_[a-f0-9]{32}$' -or
       ((Get-Item -LiteralPath $actual -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) -or
       ($link -and (Test-Path -LiteralPath $link))){throw 'Review the test location before removing it.'}
    Remove-Item -LiteralPath $actual -Recurse -Force
}
