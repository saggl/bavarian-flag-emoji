$ErrorActionPreference = 'Stop'
$vs = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products '*' -property installationPath
Import-Module "$vs\Common7\Tools\Microsoft.VisualStudio.DevShell.dll"
Enter-VsDevShell -VsInstallPath $vs -SkipAutomaticLocation -DevCmdArguments '-arch=arm64 -host_arch=arm64'
cl.exe /nologo /EHsc experiments/platforms/windows.cpp
if ($LASTEXITCODE) { exit $LASTEXITCODE }
.\windows.exe
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
if (!(Test-Path $edge)) { $edge = "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe" }
@(
    [System.Environment]::OSVersion.VersionString
    (Get-Item $edge).VersionInfo.ProductVersion
    (Get-FileHash "$env:windir\Fonts\seguiemj.ttf").Hash
) | Tee-Object results/windows.txt
$url = [uri]::new((Resolve-Path flags.html).Path).AbsoluteUri
Start-Process $edge -Wait -ArgumentList @('--headless', '--no-first-run', '--disable-background-mode',
    "--user-data-dir=$env:RUNNER_TEMP\edge", '--window-size=1280,400', '--force-device-scale-factor=1',
    "--screenshot=$PWD\results\edge.png", $url)
if (!(Test-Path 'results/edge.png')) { throw 'No Edge screenshot' }
