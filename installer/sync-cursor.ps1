# Sync canonical core/ artifacts into derived agent mirrors.
# Edit sources under core/ only — then run: .\installer\sync-cursor.ps1
#
# Refreshes .cursor/, .claude/, and .github/skills/. Prune removes only
# skill folders this sync previously marked with .devflow-managed.
# Unmarked folders are left in place.

param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
)

$ErrorActionPreference = "Stop"
$ManagedMarker = ".devflow-managed"

function Get-ContextDir {
    param([string]$Root)
    if ($env:DEVFLOW_CONTEXT_DIR) {
        return $env:DEVFLOW_CONTEXT_DIR.Trim()
    }
    $manifest = Join-Path $Root "devflow.context.yaml"
    if (Test-Path $manifest) {
        foreach ($line in Get-Content $manifest) {
            $trimmed = $line.Trim()
            if ($trimmed -match '^context_dir:\s*(.+)$') {
                return $Matches[1].Trim().Trim('"').Trim("'")
            }
        }
    }
    return "artifacts"
}

function Expand-ContextPaths {
    param([string]$Content, [string]$ContextDir)
    $text = $Content.Replace('@{context_dir}/', "@$ContextDir/")
    return $text.Replace('{context_dir}/', "$ContextDir/")
}

function Sync-Mirror {
    param(
        [string]$AgentsDest,
        [string]$SkillsDest,
        [string]$ContextDir,
        [string]$Root
    )

    if ($AgentsDest) {
        New-Item -ItemType Directory -Force -Path (Split-Path $AgentsDest) | Out-Null
        $agentsText = Expand-ContextPaths -Content (Get-Content (Join-Path $Root "core\AGENTS.md") -Raw) -ContextDir $ContextDir
        Set-Content -Path $AgentsDest -Value $agentsText -NoNewline
        Write-Host "Synced core/AGENTS.md -> $AgentsDest (context_dir: $ContextDir)"
    }

    New-Item -ItemType Directory -Force -Path $SkillsDest | Out-Null
    $coreSkills = Join-Path $Root "core\skills"
    $keep = @{}

    Get-ChildItem -Path $coreSkills -Directory | Where-Object {
        Test-Path (Join-Path $_.FullName "SKILL.md")
    } | ForEach-Object {
        $destDir = Join-Path $SkillsDest $_.Name
        if (Test-Path $destDir) {
            Remove-Item -Path $destDir -Recurse -Force
        }
        Copy-Item -Path $_.FullName -Destination $destDir -Recurse
        $skillText = Expand-ContextPaths -Content (Get-Content (Join-Path $_.FullName "SKILL.md") -Raw) -ContextDir $ContextDir
        Set-Content -Path (Join-Path $destDir "SKILL.md") -Value $skillText -NoNewline
        Set-Content -Path (Join-Path $destDir $ManagedMarker) -Value "devflow`n" -NoNewline
        $keep[$_.Name] = $true
        Write-Host "Synced skill: $($_.Name) -> $SkillsDest"
    }

    Get-ChildItem -Path $SkillsDest -Directory | ForEach-Object {
        if ($keep.ContainsKey($_.Name)) {
            return
        }
        $marker = Join-Path $_.FullName $ManagedMarker
        if (Test-Path $marker) {
            Remove-Item -Path $_.FullName -Recurse -Force
            Write-Host "Removed stale skill: $($_.Name)"
        }
        else {
            Write-Host "Left user skill unchanged: $($_.Name)"
        }
    }

    foreach ($name in $keep.Keys) {
        $nested = Join-Path (Join-Path $SkillsDest $name) $name
        if (Test-Path $nested) {
            Remove-Item -Path $nested -Recurse -Force
            Write-Host "Removed nested duplicate: $nested"
        }
    }
}

$ContextDir = Get-ContextDir -Root $RepoRoot
$coreAgents = Join-Path $RepoRoot "core\AGENTS.md"
$coreSkills = Join-Path $RepoRoot "core\skills"
if (-not (Test-Path $coreAgents)) { throw "Missing $coreAgents" }
if (-not (Test-Path $coreSkills)) { throw "Missing $coreSkills" }

$setup = Join-Path $coreSkills "devflow-setup"
if (Test-Path $setup) {
    $references = Join-Path $setup "references"
    New-Item -ItemType Directory -Force -Path $references | Out-Null
    Copy-Item (Join-Path $RepoRoot "core\templates\SPEC.template.md") (Join-Path $references "SPEC.template.md") -Force
    Copy-Item (Join-Path $RepoRoot "core\templates\PROJECT_STATE.template.md") (Join-Path $references "PROJECT_STATE.template.md") -Force
    Copy-Item (Join-Path $RepoRoot "core\templates\devflow.context.template.yaml") (Join-Path $references "devflow.context.template.yaml") -Force
    Write-Host "Synced core/templates -> devflow-setup/references"
}

Sync-Mirror -AgentsDest (Join-Path $RepoRoot ".cursor\AGENTS.md") -SkillsDest (Join-Path $RepoRoot ".cursor\skills") -ContextDir $ContextDir -Root $RepoRoot
Sync-Mirror -AgentsDest (Join-Path $RepoRoot ".claude\AGENTS.md") -SkillsDest (Join-Path $RepoRoot ".claude\skills") -ContextDir $ContextDir -Root $RepoRoot
Sync-Mirror -AgentsDest "" -SkillsDest (Join-Path $RepoRoot ".github\skills") -ContextDir $ContextDir -Root $RepoRoot

Write-Host "Done. Canonical sources: core/"
