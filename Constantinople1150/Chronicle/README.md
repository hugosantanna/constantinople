# Chronicle

An experimental, local action RPG and authoring workspace set in the existing district around 1150. The packaged Unreal walk and its launcher stay independent. This branch is in development.

## Local service

Use the project Python environment and Node.js 20 or newer. From the repository root in PowerShell, run the following.

```powershell
. .\Develop.ps1 Shell
Set-Location Constantinople1150\Chronicle
npm.cmd ci --ignore-scripts --no-audit --no-fund
python -X utf8 -m unittest discover -s Tests
python -X utf8 serve.py
```

The server binds to [127.0.0.1 on port 11500](http://127.0.0.1:11500/). Ctrl+C stops it. Use the same port and host between sessions to keep browser saves. Do not forward this port. The server reads local browser modules, selected art directories and generated assets. It has no upload, file editing or account endpoint. Generated content belongs in the repository's ignored `Work` folder.

## Dependencies and rights

[Three.js](https://github.com/mrdoob/three.js) and [meshoptimizer](https://github.com/zeux/meshoptimizer) are pinned in the npm lockfile. Keep their MIT license notices with any redistributed copies. See [project credits](../CREDITS.md) for the district assets. Source art and its original terms stay with the district. Check individual licenses before moving anything to another project.
