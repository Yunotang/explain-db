#Requires -Version 5.1
<#
.SYNOPSIS
    把 explain-studio 知識庫的條目上架到 GitHub Pages。

.DESCRIPTION
    一次做完：加白名單 → 重建靜態站 → commit → push → 印出線上網址。

    白名單機制刻意保留：知識庫新增條目不會自動上架，必須明講要公開哪一篇。
    這支腳本只是把「改 publish.txt、跑 build_site.py、推上去」串起來，
    沒有繞過任何檢查。

.PARAMETER Add
    要新增上架的條目 id，可給多個。已在白名單裡的會自動略過。
    省略時只重建現有白名單的內容（例如你改了某篇的 page.html）。

.PARAMETER Message
    自訂 commit 訊息。省略時自動產生。

.PARAMETER NoPush
    只 commit 不 push，讓你先自己檢查。

.EXAMPLE
    .\publish.ps1 -Add taiwan-employee-retirement-tax
    上架一篇新主題。

.EXAMPLE
    .\publish.ps1
    某篇內容改過了，重建並推上去。

.EXAMPLE
    .\publish.ps1 -Add topic-a,topic-b -NoPush
    一次上架兩篇，但先不推。
#>
[CmdletBinding()]
param(
    [string[]]$Add,
    [string]$Message,
    [switch]$NoPush
)

$ErrorActionPreference = 'Stop'

function Fail([string]$m) { Write-Host "✗ $m" -ForegroundColor Red; exit 1 }
function Step([string]$m) { Write-Host "`n▸ $m" -ForegroundColor Cyan }
function Note([string]$m) { Write-Host "  $m" -ForegroundColor DarkGray }

$repo      = $PSScriptRoot
$allowFile = Join-Path $repo 'publish.txt'
$buildFile = Join-Path $repo 'build_site.py'
$indexFile = Join-Path $HOME '.claude\explain-db\index.json'

# ── 0. 環境檢查 ───────────────────────────────────────────────
if (-not (Test-Path $allowFile)) { Fail "找不到白名單：$allowFile" }
if (-not (Test-Path $buildFile)) { Fail "找不到建置腳本：$buildFile" }
if (-not (Test-Path $indexFile)) { Fail "找不到知識庫索引：$indexFile（explain-studio 還沒建立任何條目？）" }
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { Fail "PATH 裡找不到 python" }
if (-not (Get-Command git    -ErrorAction SilentlyContinue)) { Fail "PATH 裡找不到 git" }

$known = (Get-Content $indexFile -Raw -Encoding UTF8 | ConvertFrom-Json) | ForEach-Object { $_.id }

# ── 1. 加白名單 ───────────────────────────────────────────────
$added = @()
if ($Add) {
    Step '更新白名單'
    $lines   = Get-Content $allowFile -Encoding UTF8
    $current = $lines | Where-Object { $_.Trim() -and -not $_.Trim().StartsWith('#') } | ForEach-Object { $_.Trim() }

    foreach ($id in $Add) {
        $id = $id.Trim()
        if ($known -notcontains $id) {
            Fail "知識庫裡沒有這個條目：$id`n  現有條目：$($known -join '、')"
        }
        if ($current -contains $id) {
            Note "已在白名單，略過：$id"
            continue
        }
        Add-Content -Path $allowFile -Value $id -Encoding UTF8
        $added += $id
        Write-Host "  + $id" -ForegroundColor Green
    }
    if (-not $added) { Note '白名單沒有變化' }
}

# ── 2. 重建靜態站 ─────────────────────────────────────────────
Step '重建靜態站'
& python $buildFile
if ($LASTEXITCODE -ne 0) { Fail "build_site.py 失敗（exit $LASTEXITCODE），沒有推送任何東西" }

# ── 3. 有沒有變化 ─────────────────────────────────────────────
Step '檢查變更'
$changed = git -C $repo status --porcelain
if (-not $changed) {
    Write-Host '  沒有任何檔案變動，不需要 commit。' -ForegroundColor Yellow
    exit 0
}
$changed | ForEach-Object { Note $_ }

# ── 4. commit ─────────────────────────────────────────────────
Step 'Commit'
if (-not $Message) {
    if ($added) { $Message = "feat: 上架 $($added -join '、')" }
    else        { $Message = 'chore: 重建解說庫網站' }
}
git -C $repo add -A
if (-not $?) { Fail 'git add 失敗' }
git -C $repo commit -m $Message
if ($LASTEXITCODE -ne 0) { Fail 'git commit 失敗' }

# ── 5. push ───────────────────────────────────────────────────
if ($NoPush) {
    Write-Host "`n已 commit，依 -NoPush 略過推送。確認後手動執行：" -ForegroundColor Yellow
    Write-Host "  git -C `"$repo`" push origin main"
    exit 0
}
Step 'Push'
git -C $repo push origin main
if ($LASTEXITCODE -ne 0) { Fail 'git push 失敗' }

# ── 6. 印出線上網址 ───────────────────────────────────────────
$remote = git -C $repo remote get-url origin
$base   = $null
if ($remote -match 'github\.com[:/]([^/]+)/([^/.]+)') {
    $base = "https://$($Matches[1].ToLower()).github.io/$($Matches[2])/"
}

Step '完成'
if ($base) {
    Write-Host "  首頁　$base" -ForegroundColor Green
    $final = Get-Content $allowFile -Encoding UTF8 |
             Where-Object { $_.Trim() -and -not $_.Trim().StartsWith('#') }
    foreach ($id in $final) {
        $mark = ' '
        if ($added -contains $id.Trim()) { $mark = '*' }
        Write-Host "  $mark $base$($id.Trim())/"
    }
    Write-Host "`n  GitHub Pages 通常 1 分鐘內生效，瀏覽器可能需要強制重整（Ctrl+F5）。" -ForegroundColor DarkGray
} else {
    Note "無法從 remote 推出 Pages 網址：$remote"
}
