# Installs the published SDK for Windows ARM64 and the environment of MSVC.
param([Parameter(Mandatory)][string]$Version)
$ErrorActionPreference = 'Stop'

$name = "foundation-$Version-windows-aarch64"
$base = "https://github.com/mirkobrombin/foundation-lang/releases/download/v$Version"
$archive = Join-Path $env:RUNNER_TEMP "$name.zip"
Invoke-WebRequest -Uri "$base/$name.zip" -OutFile $archive
Invoke-WebRequest -Uri "$base/$name.zip.sha256" -OutFile "$archive.sha256"
$expected = ((Get-Content "$archive.sha256" -Raw).Trim() -split '\s+')[0]
if ((Get-FileHash $archive -Algorithm SHA256).Hash -ne $expected) {
    throw "$name.zip does not match its SHA-256 file"
}
Expand-Archive -Path $archive -DestinationPath $env:RUNNER_TEMP
$root = Join-Path $env:RUNNER_TEMP $name
Add-Content -Path $env:GITHUB_ENV -Value "FOUNDATION_SDK_ROOT=$root"

$installer = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer'
$studio = & (Join-Path $installer 'vswhere.exe') -latest -products * -property installationPath
$setup = Join-Path $studio 'Common7\Tools\VsDevCmd.bat'
$before = @{}
Get-ChildItem Env: | ForEach-Object { $before[$_.Name] = $_.Value }
$known = $before['Path'] -split ';'
$added = @()
cmd /c "`"$setup`" -arch=arm64 -host_arch=arm64 -no_logo && set" | ForEach-Object {
    if ($_ -notmatch '^([^=]+)=(.*)$') { return }
    $key, $value = $Matches[1], $Matches[2]
    if ($key -eq 'Path') {
        $added = @($value -split ';' | Where-Object { $_ -and $known -notcontains $_ })
    } elseif ($before[$key] -ne $value) {
        Add-Content -Path $env:GITHUB_ENV -Value "$key=$value"
    }
}
# The last path added to the file is the first one searched.
[array]::Reverse($added)
$added | Add-Content -Path $env:GITHUB_PATH
Add-Content -Path $env:GITHUB_PATH -Value (Join-Path $root 'bin')
