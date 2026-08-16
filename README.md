# 解說庫

把一個主題拆成看得懂的樣子：結構化摘要、白話版（附法源出處）、可以動手玩的互動頁。

網站：https://yunotang.github.io/explain-db/

## 這個 repo 是什麼

靜態網站，由本機知識庫（`~/.claude/explain-db`）產生。原始內容不在這裡，這裡只有發佈版。

```
├── publish.ps1     一鍵上架（Windows）
├── build_site.py   建置腳本
├── publish.txt     白名單：要公開哪些主題
├── index.html      首頁（自動產生）
└── <主題 id>/
    └── index.html  主題頁（自動產生）
```

## 怎麼更新

### 一鍵版（Windows / PowerShell）

```powershell
.\publish.ps1 -Add <主題 id>
```

加白名單 → 重建 → commit → push → 印出線上網址，一次做完。

| 用法 | 情境 |
| :--- | :--- |
| `.\publish.ps1 -Add topic-id` | 上架一篇新主題 |
| `.\publish.ps1 -Add a,b` | 一次上架多篇 |
| `.\publish.ps1` | 某篇內容改過了，重建並推上去 |
| `.\publish.ps1 -Message "..."` | 自訂 commit 訊息 |
| `.\publish.ps1 -NoPush` | 只 commit 不 push，先自己檢查 |

會擋下來的狀況：知識庫裡沒有這個 id、`build_site.py` 失敗、`git` 出錯 —— 任一發生就中止，不會推送半成品。沒有檔案變動時也不會產生空 commit。

> `publish.ps1` 必須維持 **UTF-8 with BOM** 編碼。PowerShell 5.1 沒看到 BOM 會用系統 ANSI 代碼頁解析 `.ps1`，檔案裡的中文會全部變亂碼。

### 手動版

1. 編輯 `publish.txt`，一行一個要公開的主題 id
2. `python build_site.py`
3. commit 並 push，GitHub Pages 會自動更新

**白名單制**：知識庫新增條目不會自動上架，沒寫進 `publish.txt` 就不會發佈。從白名單移除的主題，重跑建置時會一併刪掉對應目錄。

## 建置腳本做了什麼

原始 HTML 是為 Artifact 平台寫的，沒有 `<head>`（平台會自己包）。直接放上網會缺 `charset` 而中文變亂碼。腳本負責：

- 補上 `<!doctype>`、`<html lang="zh-Hant">`、`<meta charset="utf-8">`、viewport
- 把 `<title>` 從 body 搬進 head，加上 description
- 在頁面頂端插入免責橫幅（自動帶入該主題的資料查詢日期）
- 產生首頁索引

## 免責聲明

各頁內容為觀念說明與簡化試算，**不構成稅務、法律或投資建議**。每頁頂端都標示資料查詢日期，相關法規逐年修訂，請以主管機關最新公告為準；實際申報或決策請洽會計師、律師等專業人士。
