#requires -Version 7.0
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [ValidateSet("moeli", "steam")]
    [string]$Profile,

    [Parameter(Mandatory)]
    [string]$GameDir,

    [Parameter(Mandatory)]
    [string]$PatchedHcb,

    [Parameter(Mandatory)]
    [string]$PatchedGraph,

    [switch]$WithTextJump
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Get-Sha256([string]$Path) {
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash
}

$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot "..\.."))
$gameRoot = (Resolve-Path -LiteralPath $GameDir).Path
$hcbPath = Join-Path $gameRoot "Sakura.hcb"
$graphPath = Join-Path $gameRoot "graph.bin"

foreach ($path in @($hcbPath, $graphPath, $PatchedHcb, $PatchedGraph)) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Missing required file: $path"
    }
}

$profilePath = Join-Path $repoRoot "profiles\sakura-moyu\$Profile.json"
$profileData = Get-Content -LiteralPath $profilePath -Raw | ConvertFrom-Json

if ($Profile -eq "moeli") {
    $baseHcb = [string]$profileData.base.sakura_hcb_sha256
    $expectedHcb = if ($WithTextJump) {
        [string]$profileData.output.with_text_jump_hcb_sha256
    } else {
        [string]$profileData.output.databank_only_hcb_sha256
    }
} else {
    if ($WithTextJump) {
        throw "-WithTextJump is only available for the moeli profile."
    }
    $baseHcb = [string]$profileData.base.sakura_hcb_sha256
    $expectedHcb = [string]$profileData.output.sakura_hcb_sha256
}

$baseGraph = [string]$profileData.base.graph_sha256
$expectedGraph = [string]$profileData.output.graph_sha256
$currentHcb = Get-Sha256 $hcbPath
$currentGraph = Get-Sha256 $graphPath
$candidateHcb = Get-Sha256 $PatchedHcb
$candidateGraph = Get-Sha256 $PatchedGraph

if ($currentHcb -ne $baseHcb) {
    throw "Sakura.hcb does not match the selected profile base. Current=$currentHcb Expected=$baseHcb"
}
if ($currentGraph -ne $baseGraph) {
    throw "graph.bin does not match the selected profile base. Current=$currentGraph Expected=$baseGraph"
}
if ($candidateHcb -ne $expectedHcb) {
    throw "Patched HCB hash mismatch. Current=$candidateHcb Expected=$expectedHcb"
}
if ($candidateGraph -ne $expectedGraph) {
    throw "Patched graph hash mismatch. Current=$candidateGraph Expected=$expectedGraph"
}

$stateDir = Join-Path $gameRoot ".fvp-databank-extended"
$backupDir = Join-Path $stateDir "backup-v23"
$manifestPath = Join-Path $stateDir "install.json"
$backupHcb = Join-Path $backupDir "Sakura.hcb.original"
$backupGraph = Join-Path $backupDir "graph.bin.original"

if (Test-Path -LiteralPath $manifestPath) {
    $existing = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    if ($existing.status -eq "installed") {
        throw "The patch is already installed. Run the uninstall script first."
    }
    if ($existing.status -ne "uninstalled") {
        throw "An incomplete prior transaction exists in $stateDir"
    }
}

if (-not $PSCmdlet.ShouldProcess($gameRoot, "Install $Profile Data Bank patch")) {
    return
}

New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
if (-not (Test-Path -LiteralPath $backupHcb -PathType Leaf)) {
    Copy-Item -LiteralPath $hcbPath -Destination $backupHcb
}
if (-not (Test-Path -LiteralPath $backupGraph -PathType Leaf)) {
    Copy-Item -LiteralPath $graphPath -Destination $backupGraph
}
if ((Get-Sha256 $backupHcb) -ne $baseHcb) {
    throw "Existing Sakura.hcb backup hash mismatch: $backupHcb"
}
if ((Get-Sha256 $backupGraph) -ne $baseGraph) {
    throw "Existing graph.bin backup hash mismatch: $backupGraph"
}

$runId = Get-Date -Format "yyyyMMdd-HHmmss-fff"
$preserveDir = Join-Path $stateDir "base-links\$runId"
New-Item -ItemType Directory -Path $preserveDir -Force | Out-Null
$hcbTemp = "$hcbPath.installing"
$graphTemp = "$graphPath.installing"

$manifest = [ordered]@{
    status = "installing"
    project = "fvp-databank-extended"
    version = "v23"
    profile = $Profile
    variant = if ($WithTextJump) { "with-text-jump" } else { "databank-only" }
    installedAt = (Get-Date).ToString("o")
    gameDir = $gameRoot
    base = [ordered]@{
        sakuraHcb = $baseHcb
        graph = $baseGraph
    }
    installed = [ordered]@{
        sakuraHcb = $expectedHcb
        graph = $expectedGraph
    }
    backup = [ordered]@{
        sakuraHcb = $backupHcb
        graph = $backupGraph
    }
}
$manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8NoBOM

try {
    Move-Item -LiteralPath $hcbPath -Destination (Join-Path $preserveDir "Sakura.hcb.base-link")
    Move-Item -LiteralPath $graphPath -Destination (Join-Path $preserveDir "graph.bin.base-link")
    Copy-Item -LiteralPath $PatchedHcb -Destination $hcbTemp
    Copy-Item -LiteralPath $PatchedGraph -Destination $graphTemp
    Move-Item -LiteralPath $hcbTemp -Destination $hcbPath
    Move-Item -LiteralPath $graphTemp -Destination $graphPath

    if ((Get-Sha256 $hcbPath) -ne $expectedHcb) {
        throw "Installed HCB verification failed."
    }
    if ((Get-Sha256 $graphPath) -ne $expectedGraph) {
        throw "Installed graph verification failed."
    }

    $manifest.status = "installed"
    $manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8NoBOM
    Write-Host "Installed fvp-databank-extended $($manifest.version) ($($manifest.variant))."
    Write-Host "Backup: $backupDir"
} catch {
    if (Test-Path -LiteralPath $backupHcb -PathType Leaf) {
        Copy-Item -LiteralPath $backupHcb -Destination $hcbPath -Force
    }
    if (Test-Path -LiteralPath $backupGraph -PathType Leaf) {
        Copy-Item -LiteralPath $backupGraph -Destination $graphPath -Force
    }
    $manifest.status = "failed"
    $manifest.failure = $_.Exception.Message
    $manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8NoBOM
    throw
}
