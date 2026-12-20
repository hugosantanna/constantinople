# Generate local Explorer shortcuts for a packaged city. Each play link
# points at the Windows bootstrapper. The folder link opens Explorer.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Folder,
    [switch]$DesktopFolder
)

$ErrorActionPreference = 'Stop'
$windows = (Resolve-Path -LiteralPath $Folder).Path
$exe = Join-Path $windows 'Regia.exe'
if (!(Test-Path -LiteralPath $exe -PathType Leaf) -or
    !(Test-Path -LiteralPath (Join-Path $windows 'Regia\Binaries\Win64\Regia-Win64-Shipping.exe') -PathType Leaf)) {
    throw "Expected a packaged Regia city in $windows"
}
$links = @(
    @{Name='1 - Mangana pier'; Option='-ManganaPier'; Hint='Start at the landing and walk inland.'}
    @{Name='2 - Grove in daylight'; Option='-ManganaGrove'; Hint='Visit the lane in daylight. Press L for dusk.'}
    @{Name='3 - Crypt at night'; Option='-GroveNight'; Hint='Start outside the crypt with the night patrols active.'}
)
$shell = New-Object -ComObject WScript.Shell
function Write-ManganaShortcut {
    param([string]$Path,[string]$Target,[string]$Option,[string]$Hint)
    $link = $shell.CreateShortcut($Path)
    if (Test-Path -LiteralPath $Path) {
        if ($link.TargetPath -ne $Target -or $link.Arguments -ne $Option) {
            throw "Leaving an existing shortcut intact at $Path"
        }
    } else {
        $link.TargetPath = $Target
        $link.Arguments = $Option
        $link.WorkingDirectory = $windows
        $link.Description = $Hint
        $link.WindowStyle = 1
        $link.Save()
    }
    $saved = $shell.CreateShortcut($Path)
    if ($saved.TargetPath -ne $Target -or $saved.Arguments -ne $Option -or
        $saved.WorkingDirectory -ne $windows) {
        throw "Failed to verify $Path"
    }
    Write-Output "$Path -> $Target $Option"
}
foreach ($item in $links) {
    $path = Join-Path $windows ($item.Name+'.lnk')
    Write-ManganaShortcut $path $exe $item.Option $item.Hint
}
$guide = Join-Path $windows 'Guide\index.html'
if (Test-Path -LiteralPath $guide -PathType Leaf) {
    $path = Join-Path $windows 'Map and guide.lnk'
    Write-ManganaShortcut $path $guide '' 'Open the walking map and compare day and dusk in English or Portuguese.'
}
if ($DesktopFolder) {
    $desktop = [Environment]::GetFolderPath('DesktopDirectory')
    $path = Join-Path $desktop 'Constantinople - Mangana Grove folder.lnk'
    Write-ManganaShortcut $path $windows '' 'Open the Mangana pier, daytime grove and night crypt starts.'
}
