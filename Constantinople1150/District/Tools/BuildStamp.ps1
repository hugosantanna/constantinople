# Attach a revision only to an archive built between matching clean checks.
# Generated Content and the cooker's caches are deliberately outside this claim.
function Get-RegiaPackageRevision([string]$District) {
    $previous=Get-Variable LASTEXITCODE -Scope Global -ValueOnly -ErrorAction SilentlyContinue
    $locks=$env:GIT_OPTIONAL_LOCKS
    try {
        $env:GIT_OPTIONAL_LOCKS='0'
        $git=Get-Command git -CommandType Application -ErrorAction Stop | Select-Object -First 1
        $head=& $git.Source -C $District rev-parse --verify 'HEAD^{commit}' 2>$null
        if($LASTEXITCODE -or $head -isnot [string] -or $head -notmatch '^[a-f0-9]{40}\z'){return $null}
        $tracked=& $git.Source -C $District ls-files --error-unmatch -- Regia.uproject 2>$null
        if($LASTEXITCODE -or $tracked -ne 'Regia.uproject'){return $null}
        $changes=@(& $git.Source -C $District status --porcelain=v1 --untracked-files=normal -- . ../SourceFiles.json 2>$null)
        if($LASTEXITCODE -or $changes.Count){return $null}
        return $head.ToLowerInvariant()
    } catch {
        return $null
    } finally {
        $env:GIT_OPTIONAL_LOCKS=$locks
        $global:LASTEXITCODE=$previous
    }
}

function Write-RegiaBuildStamp([string]$District,[string]$Windows,[string]$Before,
                               [ValidateSet('FirstHill','HagiaSophia')][string]$Level='HagiaSophia') {
    if(!$Before -or $Before -ne (Get-RegiaPackageRevision $District)){
        Write-Warning 'Skipping the build stamp. The source revision was unavailable, changed or had local edits.'
        return
    }
    $file=Join-Path $Windows 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
    $stamp=[ordered]@{
        schema=1
        level=$Level
        git_commit=$Before
        shipping_sha256=(Get-FileHash -LiteralPath $file -Algorithm SHA256 -ErrorAction Stop).Hash.ToLowerInvariant()
        created_utc=[datetime]::UtcNow.ToString('o')
    }
    $json=ConvertTo-Json -InputObject $stamp
    [IO.File]::WriteAllText((Join-Path $Windows 'RegiaBuild.json'),$json,[Text.UTF8Encoding]::new($false))
    Write-Output "Recorded the shipping executable and clean District source at $Before"
}
