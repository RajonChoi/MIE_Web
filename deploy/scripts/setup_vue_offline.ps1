param(
    [string]$VueJs,
    [string]$VueTar
)

$ErrorActionPreference = "Stop"

function Show-Usage {
    @"
Usage:
  powershell -ExecutionPolicy Bypass -File .\deploy\scripts\setup_vue_offline.ps1 -VueJs C:\path\to\vue.global.prod.js
  powershell -ExecutionPolicy Bypass -File .\deploy\scripts\setup_vue_offline.ps1 -VueTar C:\path\to\vue-runtime-package.tar.gz

What this script does:
  1. Creates local static directories for the portal, cmdb, and graph_agents services.
  2. Copies an offline Vue runtime bundle into all active services.
  3. Writes a small environment helper file for local development.

Notes:
  - This script does not download anything from the internet.
  - Use only one of -VueJs or -VueTar.
"@
}

function Write-Log([string]$Message) {
    Write-Host "[setup-vue-offline] $Message"
}

function Fail([string]$Message) {
    throw "[setup-vue-offline] ERROR: $Message"
}

if (([string]::IsNullOrWhiteSpace($VueJs)) -and ([string]::IsNullOrWhiteSpace($VueTar))) {
    Show-Usage
    Fail "You must provide either -VueJs or -VueTar."
}

if ((-not [string]::IsNullOrWhiteSpace($VueJs)) -and (-not [string]::IsNullOrWhiteSpace($VueTar))) {
    Fail "Use only one of -VueJs or -VueTar."
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path

$PortalVendorDir = Join-Path $RepoRoot "services\portal_service\static\vendor\vue"
$CmdbVendorDir = Join-Path $RepoRoot "services\cmdb_service\static\vendor\vue"
$GraphAgentsVendorDir = Join-Path $RepoRoot "services\graph_agents_service\static\vendor\vue"
$LocalBinDir = Join-Path $RepoRoot ".local\bin"
$VueTargetName = "vue.global.prod.js"

$null = New-Item -ItemType Directory -Force -Path $PortalVendorDir
$null = New-Item -ItemType Directory -Force -Path $CmdbVendorDir
$null = New-Item -ItemType Directory -Force -Path $GraphAgentsVendorDir
$null = New-Item -ItemType Directory -Force -Path $LocalBinDir

$TempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("webapp-vue-" + [System.Guid]::NewGuid().ToString("N"))
$null = New-Item -ItemType Directory -Force -Path $TempDir

try {
    $VueSourceFile = $null

    if (-not [string]::IsNullOrWhiteSpace($VueJs)) {
        if (-not (Test-Path -LiteralPath $VueJs -PathType Leaf)) {
            Fail "Vue JS file not found: $VueJs"
        }
        $VueSourceFile = (Resolve-Path $VueJs).Path
    }

    if (-not [string]::IsNullOrWhiteSpace($VueTar)) {
        if (-not (Test-Path -LiteralPath $VueTar -PathType Leaf)) {
            Fail "Vue tarball not found: $VueTar"
        }

        tar -xzf $VueTar -C $TempDir
        $Match = Get-ChildItem -Path $TempDir -Recurse -File | Where-Object { $_.Name -eq $VueTargetName } | Select-Object -First 1
        if ($null -eq $Match) {
            Fail "Could not find $VueTargetName inside tarball"
        }
        $VueSourceFile = $Match.FullName
    }

    if (-not (Test-Path -LiteralPath $VueSourceFile -PathType Leaf)) {
        Fail "Resolved Vue runtime file is missing"
    }

    Copy-Item -LiteralPath $VueSourceFile -Destination (Join-Path $PortalVendorDir $VueTargetName) -Force
    Copy-Item -LiteralPath $VueSourceFile -Destination (Join-Path $CmdbVendorDir $VueTargetName) -Force
    Copy-Item -LiteralPath $VueSourceFile -Destination (Join-Path $GraphAgentsVendorDir $VueTargetName) -Force

    $EnvHelperPath = Join-Path $LocalBinDir "webapp-env.ps1"
    @(
        ('$env:WEBAPP_ROOT = "{0}"' -f $RepoRoot),
        ('$env:PORTAL_VUE_RUNTIME = "{0}"' -f (Join-Path $PortalVendorDir $VueTargetName)),
        ('$env:CMDB_VUE_RUNTIME = "{0}"' -f (Join-Path $CmdbVendorDir $VueTargetName)),
        ('$env:GRAPH_AGENTS_VUE_RUNTIME = "{0}"' -f (Join-Path $GraphAgentsVendorDir $VueTargetName))
    ) | Set-Content -Path $EnvHelperPath -Encoding ascii

    Write-Log "Vue runtime copied to:"
    Write-Log "  $(Join-Path $PortalVendorDir $VueTargetName)"
    Write-Log "  $(Join-Path $CmdbVendorDir $VueTargetName)"
    Write-Log "  $(Join-Path $GraphAgentsVendorDir $VueTargetName)"
    Write-Log "Environment helper written to $EnvHelperPath"
    Write-Log "Offline Vue setup completed successfully"
}
finally {
    if (Test-Path -LiteralPath $TempDir) {
        Remove-Item -LiteralPath $TempDir -Recurse -Force
    }
}
