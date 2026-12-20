# One serial, packaged, render-free lap of the playable chapter.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Windows,
    [ValidatePattern('^[A-Za-z0-9_-]{1,42}$')][string]$Group=('Chapter'+(Get-Date -Format 'yyyyMMddHHmmss')),
    [switch]$Json
)
$ErrorActionPreference='Stop'
$package=(Resolve-Path -LiteralPath $Windows).Path
$base=Join-Path (Split-Path -Parent $PSScriptRoot) 'Checks/Yard'
$cases=@(
    @{Shot='Check'},
    @{Shot='TestPause';LogicOnly=$true},
    @{Shot='Valley';LogicOnly=$true;Portuguese=$true},
    @{Shot='TestChapter';LogicOnly=$true},
    @{Shot='TestCampaign';LogicOnly=$true},
    @{Shot='TestCampaign';LogicOnly=$true;Portuguese=$true;MeetAtWell=$true}
)
foreach($case in $cases) {
    $case.Group=if($case.MeetAtWell){$Group+'_Well'}else{$Group}
    $case.Windows=$package
    if(Test-Path -LiteralPath (Join-Path $base "$($case.Group)/$($case.Shot)")){
        throw "Choose a fresh group. A $($case.Shot) run is already present."
    }
}
$report=[ordered]@{schema=1;group=$Group;ok=$true;renderer='nullrhi';shipping_sha256=$null;runs=@()}
foreach($case in $cases) {
    $path="$($case.Group)/$($case.Shot)/run.json"
    $file=Join-Path $base $path
    $result=[ordered]@{
        shot=$case.Shot;language=if($case.Portuguese){'pt-BR'}else{'en'}
        receipt=$path;ok=$false;error='runner';duration_ms=$null
    }
    $success=$false
    try{
        if($Json){& "$PSScriptRoot/Yard.ps1" @case *> $null}
        else{& "$PSScriptRoot/Yard.ps1" @case}
        $success=$true
    } catch {
        if(!$Json){Write-Warning $_.Exception.Message}
    }
    if(Test-Path -LiteralPath $file -PathType Leaf) {
        try{
            $r=Get-Content -LiteralPath $file -Encoding UTF8 -Raw | ConvertFrom-Json
            $result.duration_ms=$r.duration_ms
            if($r.error){$result.error=$r.error}
            if(!$report.shipping_sha256){$report.shipping_sha256=$r.build.shipping_sha256}
            if($success){
                $result.error='receipt'
                if($r.schema -eq 1 -and $r.status -eq 'passed' -and $r.renderer -eq 'nullrhi' -and $r.exit_code -eq 0 -and
                   $r.shot -eq $case.Shot -and $r.group -eq $case.Group -and $r.language -eq $result.language -and
                   $r.build.shipping_sha256 -match '^[0-9a-f]{64}\z' -and $r.build.shipping_sha256 -eq $report.shipping_sha256 -and
                   $r.evidence.result_sha256 -match '^[0-9a-f]{64}\z' -and !$r.evidence.failed_lines -and !$r.evidence.images_checked -and
                   $r.request.logic_only -eq [bool]$case.LogicOnly -and
                   ($case.Shot -ne 'TestCampaign' -or ($r.evidence.guidance -eq 10 -and $r.request.meet_at_well -eq [bool]$case.MeetAtWell))){
                    $result.ok=$true
                    $result.error=$null
                }
            }
        } catch {$result.error='invalid_receipt'}
    } else {$result.receipt=$null}
    if(!$result.ok){$report.ok=$false}
    $report.runs+=$result
}
if($Json){ConvertTo-Json -InputObject $report -Depth 6}
else{$report.runs|ForEach-Object {[pscustomobject]$_}|Format-Table shot,language,ok,duration_ms,error,receipt}
if(!$report.ok){throw 'One or more native checks failed. Inspect the receipts in District/Checks/Yard.'}
