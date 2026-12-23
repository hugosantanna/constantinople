# Only a fresh, stamped First Hill package can own a private staging project.
# The receipt contains evidence. Never read a deletion path from it.
function Get-RegiaCookLayout([string]$Windows) {
    $windowsDir=Get-Item -LiteralPath $Windows -Force -ErrorAction Stop
    $package=$windowsDir.Parent
    if(!$windowsDir.PSIsContainer -or $windowsDir.Name -cne 'Windows' -or
       $package.Name -cnotmatch '^[A-Za-z0-9_-]+\z' -or !$package.Parent){throw 'Unexpected package location.'}
    $base=$package.Parent.FullName
    $cook=Join-Path $base ($package.Name+'-Cook')
    $stage=Join-Path $cook 'District'
    $stamp=Join-Path $Windows 'RegiaBuild.json'
    $exe=Join-Path $Windows 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
    foreach($path in $base,$package.FullName,$windowsDir.FullName,$cook,$stage,$stamp,
            "$Windows/Regia","$Windows/Regia/Binaries","$Windows/Regia/Binaries/Win64",$exe){
        $item=Get-Item -LiteralPath $path -Force -ErrorAction Stop
        if($item.Attributes -band [IO.FileAttributes]::ReparsePoint){throw "Linked path in package or cook. $path"}
    }
    $build=[IO.File]::ReadAllText($stamp) | ConvertFrom-Json
    if($build.schema -ne 1 -or $build.level -cne 'FirstHill' -or
        $build.git_commit -cnotmatch '^[0-9a-f]{40}\z' -or $build.shipping_sha256 -cnotmatch '^[0-9a-f]{64}\z' -or
        (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ne $build.shipping_sha256){
        throw 'First Hill stamp and shipping binary must agree.'
    }
    [pscustomobject]@{
        Label=$package.Name; Cook=$cook; Stage=$stage; Build=$build
        Marker=(Join-Path $cook 'RegiaCook.id')
        Receipt=(Join-Path $package.FullName 'CookReceipt.json')
    }
}

function Get-RegiaCookSnapshot($Layout) {
    # Enumerate one level at a time. Never descend through links.
    $stage=[IO.DirectoryInfo]::new($Layout.Stage)
    $todo=[Collections.Generic.Stack[IO.DirectoryInfo]]::new()
    $todo.Push($stage)
    $dirs=[Collections.Generic.Stack[IO.DirectoryInfo]]::new()
    $files=[Collections.Generic.List[IO.FileInfo]]::new()
    $rows=[Collections.Generic.List[string]]::new()
    $bytes=0L
    $shipping=$null
    $sha=[Security.Cryptography.SHA256]::Create()
    try {
        while($todo.Count){
            $dir=$todo.Pop()
            $dirs.Push($dir)
            foreach($item in $dir.EnumerateFileSystemInfos()){
                $rel=$item.FullName.Substring($stage.FullName.Length+1)
                if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
                   ($item -is [IO.FileInfo] -and $item.IsReadOnly) -or
                   $item.Name -in '.git','SaveGames','Screenshots','Autosaves','Backup' -or
                   $item.Extension -in '.sav','.blend','.psd','.kra','.max'){
                    throw "Keep this cook for review. Found $rel"
                }
                if($item -is [IO.DirectoryInfo]){
                    $rows.Add("D|$rel")
                    $todo.Push($item)
                    continue
                }
                $stream=$item.OpenRead()
                try {$hash=[BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-','')}
                finally {$stream.Dispose()}
                $rows.Add("F|$rel|$($item.Length)|$($item.LastWriteTimeUtc.Ticks)|$hash")
                $files.Add($item)
                $bytes+=$item.Length
                if($rel.Replace('\','/') -ieq 'Binaries/Win64/Regia-Win64-Shipping.exe'){$shipping=$hash}
            }
        }
        if(!$shipping -or $shipping -ne $Layout.Build.shipping_sha256 -or
           ![IO.File]::Exists((Join-Path $stage.FullName 'Regia.uproject'))){
            throw 'Missing or unrelated private cook.'
        }
        $rows.Sort([StringComparer]::Ordinal)
        $data=[Text.Encoding]::UTF8.GetBytes(($rows -join [char]10))
        $sum=[BitConverter]::ToString($sha.ComputeHash($data)).Replace('-','').ToLowerInvariant()
    } finally {$sha.Dispose()}
    [pscustomobject]@{Digest=$sum;Bytes=$bytes;Files=$files;Dirs=$dirs}
}

function Register-RegiaCook([string]$Windows,[string]$PrivateSource,[string[]]$Routes=@()) {
    $ErrorActionPreference='Stop'
    $layout=Get-RegiaCookLayout $Windows
    if([IO.Path]::GetFullPath($PrivateSource) -ne $layout.Stage -or
       (Test-Path -LiteralPath $layout.Receipt) -or
       @([IO.Directory]::GetFileSystemEntries($layout.Cook)).Count -ne 1){throw 'Cook ownership is ambiguous.'}
    $tree=Get-RegiaCookSnapshot $layout
    $receipt=[ordered]@{
        schema=1;status='pending';label=$layout.Label;id=[guid]::NewGuid().ToString('N')
        git_commit=$layout.Build.git_commit;shipping_sha256=$layout.Build.shipping_sha256
        cook_sha256=$tree.Digest;bytes=$tree.Bytes;files=$tree.Files.Count
        required=@($Routes | Sort-Object -Unique);passed=@();retired_utc=$null
    }
    $marker=$receipt.id+' '+$receipt.cook_sha256+' '+$receipt.git_commit+' '+$receipt.shipping_sha256+' '+($receipt.required -join ',')
    [IO.File]::WriteAllText($layout.Marker,$marker)
    [IO.File]::WriteAllText($layout.Receipt,($receipt | ConvertTo-Json -Depth 4))
}

function Complete-RegiaCook([string]$Windows,[string]$Route,[datetime]$Started,[string]$Result,[int]$ExitCode) {
    $ErrorActionPreference='Stop'
    $path=Join-Path (Split-Path -Parent $Windows) 'CookReceipt.json'
    if(!(Test-Path -LiteralPath $path -PathType Leaf)){return}
    $receipt=Get-Item -LiteralPath $path -Force
    if($receipt.LinkType -or ($receipt.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Linked cook receipt.'}
    $record=[IO.File]::ReadAllText($path) | ConvertFrom-Json
    if($record.status -ceq 'retired'){return}
    if($ExitCode -ne 0 -or $Route -notmatch '^[A-Za-z0-9_-]+\z' -or
       ($record.required.Count -and $Route -notin $record.required)){return}
    $proof=Get-Item -LiteralPath $Result -Force
    $values=@([IO.File]::ReadAllLines($Result) | Where-Object {$_ -match '^passed='})
    if($proof.LastWriteTime -lt $Started -or $proof.Directory.Name -ine $Route -or
       $values.Count -ne 1 -or $values[0] -cne 'passed=1'){return}
    $layout=Get-RegiaCookLayout $Windows
    $token=Get-Item -LiteralPath $layout.Marker -Force
    $expected=$record.id+' '+$record.cook_sha256+' '+$record.git_commit+' '+$record.shipping_sha256+' '+($record.required -join ',')
    if($record.schema -ne 1 -or $record.status -cne 'pending' -or $record.label -cne $layout.Label -or
       $record.id -cnotmatch '^[a-f0-9]{32}\z' -or $record.git_commit -cne $layout.Build.git_commit -or
       $record.shipping_sha256 -cne $layout.Build.shipping_sha256 -or
       $token.LinkType -or ($token.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $token.LastWriteTime -gt $Started -or
       [IO.File]::ReadAllText($layout.Marker) -cne $expected -or
       @([IO.Directory]::GetFileSystemEntries($layout.Cook)).Count -ne 2){throw 'Private cook identity changed.'}

    $pass=[ordered]@{route=$Route;result_sha256=(Get-FileHash -LiteralPath $Result -Algorithm SHA256).Hash.ToLowerInvariant()}
    $record.passed=@($record.passed | Where-Object {$_.route -ine $Route})+@($pass)
    $left=@($record.required | Where-Object {$_ -notin $record.passed.route})
    if(!$left.Count){
        $tree=Get-RegiaCookSnapshot $layout
        if($tree.Digest -cne $record.cook_sha256 -or $tree.Bytes -ne $record.bytes -or
           $tree.Files.Count -ne $record.files){throw 'Private cook changed since packaging.'}
        # Only remove the inventoried files. A later arrival keeps its directory.
        foreach($file in $tree.Files){$file.Delete()}
        foreach($dir in $tree.Dirs){$dir.Delete($false)}
        $token.Delete()
        [IO.Directory]::Delete($layout.Cook,$false)
        $record.status='retired'
        $record.retired_utc=[datetime]::UtcNow.ToString('o')
        Write-Host "Verified $($layout.Label). Removed $($tree.Bytes) bytes of private cook files."
    }
    [IO.File]::WriteAllText($layout.Receipt,($record | ConvertTo-Json -Depth 4))
}
