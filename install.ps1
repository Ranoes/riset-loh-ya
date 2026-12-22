<#
.SYNOPSIS
Installs the 13 Riset Loh Ya skills (including Python scripts, templates, and references)
for OpenAI Codex CLI, Claude Code, and/or project-local .agents/skills.

.EXAMPLE
.\install.ps1 -Target codex
.\install.ps1 -Target claude -WithDeps
.\install.ps1 -Target all -WithDeps
#>
param(
    [ValidateSet("codex", "agents", "claude", "all")]
    [string]$Target = "all",
    [switch]$WithDeps
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillsSrc = Join-Path $RepoRoot "skills"

if (-not (Test-Path $SkillsSrc)) {
    throw "Folder skills/ tidak ditemukan di: $RepoRoot"
}

$Targets = switch ($Target) {
    "codex"  { @(Join-Path $HOME ".codex\skills") }
    "agents" { @(Join-Path $HOME ".agents\skills") }
    "claude" { @(Join-Path $HOME ".claude\skills") }
    "all"    { @((Join-Path $HOME ".codex\skills"), (Join-Path $HOME ".claude\skills")) }
}

$SkillDirs = Get-ChildItem -Path $SkillsSrc -Directory

foreach ($DestBase in $Targets) {
    New-Item -ItemType Directory -Force -Path $DestBase | Out-Null
    foreach ($Skill in $SkillDirs) {
        $DestSkill = Join-Path $DestBase $Skill.Name
        if (Test-Path $DestSkill) {
            Remove-Item -Path $DestSkill -Recurse -Force
        }
        Copy-Item -Path $Skill.FullName -Destination $DestSkill -Recurse -Force
        Get-ChildItem -Path $DestSkill -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
            Remove-Item -Recurse -Force
        Get-ChildItem -Path $DestSkill -Recurse -File -Include "*.pyc","*.pyo" -ErrorAction SilentlyContinue |
            Remove-Item -Force
    }
    Write-Host "[OK] Terpasang $($SkillDirs.Count) skill ke: $DestBase" -ForegroundColor Green
}

if ($WithDeps) {
    $ReqFile = Join-Path $SkillsSrc "skripsi-docx\requirements.txt"
    if (Test-Path $ReqFile) {
        Write-Host "[INFO] Memasang dependensi Python dari $ReqFile ..." -ForegroundColor Cyan
        python -m pip install -r $ReqFile
    }
} else {
    Write-Host "[TIP] Jalankan sekali jika belum pasang paket Python:" -ForegroundColor Yellow
    Write-Host "      pip install -r `"$SkillsSrc\skripsi-docx\requirements.txt`""
}

Write-Host "[SELESAI] Buka ulang terminal / sesi Claude Code atau Codex agar daftar skill termuat." -ForegroundColor Green
