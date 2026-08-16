# 解說庫

把一個主題拆成看得懂的樣子：結構化摘要、白話版（附法源出處）、可以動手玩的互動頁。

網站：https://yunotang.github.io/explain-db/

## 這個 repo 是什麼

靜態網站，由本機知識庫（`~/.claude/explain-db`）產生。原始內容不在這裡，這裡只有發佈版。

```
├── build_site.py   建置腳本
├── publish.txt     白名單：要公開哪些主題
├── index.html      首頁（自動產生）
└── <主題 id>/
    └── index.html  主題頁（自動產生）
```

## 怎麼更新

1. 編輯 `publish.txt`，一行一個要公開的主題 id
2. 重跑建置

```bash
python build_site.py
```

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
