#requires -Version 7.0
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [string]$GameDir
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Get-Sha256([string]$Path) {
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash
}

$gameRoot = (Resolve-Path -LiteralPath $GameDir).Path
$hcbPath = Join-Path $gameRoot "Sakura.hcb"
$graphPath = Join-Path $gameRoot "graph.bin"
$stateDir = Join-Path $gameRoot ".fvp-databank-extended"
$manifestPath = Join-Path $stateDir "install.json"

if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
    throw "No fvp-databank-extended installation manifest found in $stateDir"
}

$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
if ($manifest.status -eq "uninstalled") {
    Write-Host "The patch is already uninstalled."
    return
}
if ($manifest.status -ne "installed") {
    throw "Installation state is '$($manifest.status)', not 'installed'."
}

foreach ($path in @($hcbPath, $graphPath, [string]$manifest.backup.sakuraHcb, [string]$manifest.backup.graph)) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Missing required file: $path"
    }
}

if ((Get-Sha256 $hcbPath) -ne [string]$manifest.installed.sakuraHcb) {
    throw "Sakura.hcb has changed since installation; refusing to uninstall."
}
if ((Get-Sha256 $graphPath) -ne [string]$manifest.installed.graph) {
    throw "graph.bin has changed since installation; refusing to uninstall."
}

$runId = Get-Date -Format "yyyyMMdd-HHmmss-fff"
$removedDir = Join-Path $stateDir "removed\$runId"
$hcbTemp = "$hcbPath.restoring"
$graphTemp = "$graphPath.restoring"

if (-not $PSCmdlet.ShouldProcess($gameRoot, "Uninstall fvp-databank-extended")) {
    return
}

New-Item -ItemType Directory -Path $removedDir -Force | Out-Null

try {
    Move-Item -LiteralPath $hcbPath -Destination (Join-Path $removedDir "Sakura.hcb.installed")
    Move-Item -LiteralPath $graphPath -Destination (Join-Path $removedDir "graph.bin.installed")
    Copy-Item -LiteralPath ([string]$manifest.backup.sakuraHcb) -Destination $hcbTemp
    Copy-Item -LiteralPath ([string]$manifest.backup.graph) -Destination $graphTemp
    Move-Item -LiteralPath $hcbTemp -Destination $hcbPath
    Move-Item -LiteralPath $graphTemp -Destination $graphPath

    if ((Get-Sha256 $hcbPath) -ne [string]$manifest.base.sakuraHcb) {
        throw "Restored HCB verification failed."
    }
    if ((Get-Sha256 $graphPath) -ne [string]$manifest.base.graph) {
        throw "Restored graph verification failed."
    }

    $manifest | Add-Member -NotePropertyName status -NotePropertyValue "uninstalled" -Force
    $manifest | Add-Member -NotePropertyName uninstalledAt -NotePropertyValue (Get-Date).ToString("o") -Force
    $manifest | Add-Member -NotePropertyName removedInstall -NotePropertyValue $removedDir -Force
    $manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8NoBOM
    Write-Host "Uninstalled fvp-databank-extended and restored the original files."
} catch {
    $installedHcb = Join-Path $removedDir "Sakura.hcb.installed"
    $installedGraph = Join-Path $removedDir "graph.bin.installed"
    if (Test-Path -LiteralPath $installedHcb -PathType Leaf) {
        Copy-Item -LiteralPath $installedHcb -Destination $hcbPath -Force
    }
    if (Test-Path -LiteralPath $installedGraph -PathType Leaf) {
        Copy-Item -LiteralPath $installedGraph -Destination $graphPath -Force
    }
    throw
}
