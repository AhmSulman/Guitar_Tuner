<#
Builds the Microsoft Store package into windows\out\.

  .\windows\build.ps1            Store package (unsigned; the Store signs it)
  .\windows\build.ps1 -Test      Also builds a copy that can be installed on this PC
#>
param([switch]$Test)
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$root = Split-Path $here
$out = Join-Path $here 'out'
$python = Join-Path $here '.venv\Scripts\python.exe'
$utf8 = New-Object System.Text.UTF8Encoding($false)

function Invoke-Checked([string]$Exe, [string[]]$Arguments) {
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$(Split-Path $Exe -Leaf) failed with exit code $LASTEXITCODE" }
}

if (-not (Test-Path $python)) {
    Invoke-Checked 'py' @('-3.12', '-m', 'venv', (Join-Path $here '.venv'))
    Invoke-Checked $python @('-m', 'pip', 'install', '-r', (Join-Path $here 'requirements-build.txt'))
}
$sdk = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\10.*\x64\makeappx.exe" |
    Sort-Object { [version]$_.Directory.Parent.Name } | Select-Object -Last 1
if (-not $sdk) { throw 'Windows SDK not found (makeappx.exe).' }
$makeappx = $sdk.FullName
$makepri = Join-Path $sdk.DirectoryName 'makepri.exe'

# One version number for both stores. The Store requires the fourth part to be 0.
$match = Select-String -Path (Join-Path $root 'buildozer.spec') -Pattern '^version\s*=\s*(\d+\.\d+\.\d+)\s*$'
$version = $match.Matches[0].Groups[1].Value + '.0'
$id = Get-Content (Join-Path $here 'identity.json') -Raw -Encoding UTF8 | ConvertFrom-Json

New-Item -ItemType Directory -Force $out | Out-Null
foreach ($dir in 'Assets', 'pri') {       # generated; stale tiles must not be packed
    if (Test-Path (Join-Path $out $dir)) { Remove-Item (Join-Path $out $dir) -Recurse -Force }
}
Push-Location $root
try {
    # Tests run alongside the build; nothing is packed unless they pass.
    $testLog = Join-Path $out 'tests.log'
    $tests = Start-Process $python '-m unittest test_tuner' -PassThru -WindowStyle Hidden -RedirectStandardError $testLog
    $null = $tests.Handle       # keeps ExitCode readable after the process ends

    Invoke-Checked $python @((Join-Path $here 'make_assets.py'), $version, $out)
    Invoke-Checked $python @('-m', 'PyInstaller', '--noconfirm', '--log-level', 'WARN',
        '--distpath', (Join-Path $out 'dist'), '--workpath', (Join-Path $out 'work'),
        (Join-Path $here 'guitar_tuner.spec'))

    $tests.WaitForExit()
    Get-Content $testLog
    if ($tests.ExitCode -ne 0) { throw 'Tests failed; no package was built.' }
} finally { Pop-Location }

function New-Package([string]$Publisher, [string]$File) {
    $stage = Join-Path $out 'dist\GuitarTuner'      # recreated by PyInstaller every build
    Copy-Item (Join-Path $out 'Assets') $stage -Recurse -Force
    $xml = Get-Content (Join-Path $here 'AppxManifest.template.xml') -Raw -Encoding UTF8
    $values = @{ NAME = $id.name; PUBLISHER = $Publisher; VERSION = $version
                 DISPLAY_NAME = $id.displayName; PUBLISHER_DISPLAY_NAME = $id.publisherDisplayName }
    foreach ($key in $values.Keys) {
        $xml = $xml.Replace("{{$key}}", [Security.SecurityElement]::Escape($values[$key]))
    }
    [IO.File]::WriteAllText((Join-Path $stage 'AppxManifest.xml'), $xml, $utf8)

    # Resource index, so Windows finds the scaled icons.
    $priRoot = Join-Path $out 'pri'
    New-Item -ItemType Directory -Force $priRoot | Out-Null
    Copy-Item (Join-Path $out 'Assets') $priRoot -Recurse -Force
    $config = Join-Path $out 'priconfig.xml'
    Invoke-Checked $makepri @('createconfig', '/cf', $config, '/dq', 'en-US', '/o') | Out-Null
    # Without this, scales are split into packs that only an app bundle can carry.
    $text = [IO.File]::ReadAllText($config) -replace '(?s)<packaging>.*?</packaging>', ''
    [IO.File]::WriteAllText($config, $text, $utf8)
    Invoke-Checked $makepri @('new', '/pr', $priRoot, '/cf', $config, '/mn', (Join-Path $stage 'AppxManifest.xml'),
        '/of', (Join-Path $stage 'resources.pri'), '/o') | Out-Null

    Invoke-Checked $makeappx @('pack', '/o', '/h', 'SHA256', '/d', $stage, '/p', $File) | Out-Null
    Write-Host ("Built {0} ({1:N1} MB)" -f $File, ((Get-Item $File).Length / 1MB))
}

if ($Test) {
    # Windows 11 installs unsigned packages only when the publisher carries this marker.
    New-Package "$($id.publisher), OID.2.25.311729368913984317654407730594956997722=1" `
        (Join-Path $out "GuitarTuner_${version}_x64_LOCAL-TEST.msix")
}
New-Package $id.publisher (Join-Path $out "GuitarTuner_${version}_x64.msix")

if ("$($id.name) $($id.publisher)" -match 'PLACEHOLDER') {
    Write-Warning 'identity.json still has placeholders. This package CANNOT be uploaded to the Store. See windows\store\GUIDE.md.'
}
