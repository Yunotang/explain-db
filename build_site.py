#!/usr/bin/env python3
"""從 ~/.claude/explain-db 產生可發佈到 GitHub Pages 的靜態網站。

Artifact 版的 HTML 沒有 <head>（平台會自己包），直接放上網會缺 charset 而變亂碼。
這支腳本負責補齊外層結構、加上免責橫幅，並產生首頁索引。

用法：  python build_site.py
之後新增主題，重跑一次即可。
"""

import json
import re
import shutil
import sys
from html import escape
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DB = Path.home() / ".claude" / "explain-db"
INDEX = DB / "index.json"
ENTRIES = DB / "entries"
OUT = Path(__file__).resolve().parent
ALLOWLIST = OUT / "publish.txt"

SITE_TITLE = "解說庫"
SITE_TAGLINE = "把一個主題拆成看得懂的樣子：摘要、白話版、可以動手玩的互動頁。"

# 免責橫幅自帶配色，不依賴各主題頁自己的 CSS 變數
BANNER_CSS = """
  .xp-banner{
    max-width:51rem;margin:0 auto;padding:1rem 1.25rem;
    font:500 0.86rem/1.7 "PingFang TC","Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif;
    color:#5A4522;background:#FDF3D8;border-bottom:1px solid #E8D5A0;
  }
  .xp-banner strong{display:block;font-size:0.94rem;margin-bottom:0.15rem;color:#7A5B18;}
  .xp-banner a{color:inherit;}
  @media (prefers-color-scheme:dark){
    .xp-banner{color:#E6D6AE;background:#2E2716;border-bottom-color:#4A3F22;}
    .xp-banner strong{color:#F0C46A;}
  }
"""

RESET_CSS = """
  *,*::before,*::after{box-sizing:border-box;}
  body{margin:0;}
  img,svg{max-width:100%;}
"""


def banner(date_str):
    return (
        '<div class="xp-banner">'
        "<strong>閱讀前請注意</strong>"
        f"本頁資料查詢日期為 <b>{escape(date_str)}</b>，相關法規與稅率每年修訂，數字可能已經變動。"
        "內容為觀念說明與簡化試算，<b>不構成稅務、法律或投資建議</b>；"
        "實際申報或決策請洽會計師、律師等專業人士，並以主管機關最新公告為準。"
        "</div>"
    )


def wrap(body_html, title, description, date_str):
    """把 Artifact 版的片段包成完整可獨立瀏覽的 HTML。"""
    # <title> 要搬進 <head>，body 裡就不留了
    body_html = re.sub(r"<title\s*>.*?</title\s*>", "", body_html, count=1, flags=re.S | re.I).lstrip()
    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta name="robots" content="index, follow">
<style>{RESET_CSS}{BANNER_CSS}</style>
</head>
<body>
{banner(date_str)}
{body_html}
</body>
</html>
"""


def home(rows):
    cards = []
    for e in rows:
        d = e.get("updated") or e.get("created", "")
        created = e.get("created", "")
        stamp = f"{created} 製作" + (f"　{d} 更新" if d and d != created else "")
        cards.append(
            f'<li><a href="{escape(e["id"])}/">'
            f'<h2>{escape(e["title"])}</h2>'
            f'<p>{escape(e.get("summary", ""))}</p>'
            f'<span class="xp-date">{escape(stamp)}</span>'
            f"</a></li>"
        )
    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SITE_TITLE}</title>
<meta name="description" content="{escape(SITE_TAGLINE)}">
<style>
{RESET_CSS}
:root{{
  --ground:#EFF3E4;--sky:#BCDFF0;--surface:#FDFAEF;--ink:#2C3E31;--ink2:#4F6353;
  --muted:#7D9181;--line:#D9DCC2;--keep:#6C9C4F;
}}
@media (prefers-color-scheme:dark){{
  :root{{
    --ground:#0F1F22;--sky:#12283A;--surface:#1A2E31;--ink:#ECE6D2;--ink2:#C2CFC1;
    --muted:#8CA398;--line:#2E464A;--keep:#9BC470;
  }}
}}
body{{
  background:var(--ground);
  background-image:linear-gradient(180deg,var(--sky) 0,var(--ground) 22rem);
  background-repeat:no-repeat;color:var(--ink);
  font-family:"Yuanti TC","Hiragino Maru Gothic ProN","PingFang TC","Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif;
  line-height:1.8;
}}
.xp-wrap{{max-width:46rem;margin:0 auto;padding:5rem 1.25rem 5rem;}}
h1{{font-family:"Yu Mincho","Noto Serif TC","Songti TC",Georgia,serif;font-size:clamp(2rem,6vw,2.8rem);margin:0 0 .6rem;}}
.xp-tag{{color:var(--ink2);margin:0 0 3rem;font-size:1.05rem;}}
ul{{list-style:none;padding:0;margin:0;display:flex;flex-direction:column;gap:1rem;}}
li a{{
  display:block;background:var(--surface);border:1px solid var(--line);border-radius:18px;
  padding:1.4rem 1.5rem;text-decoration:none;color:inherit;
  box-shadow:0 10px 28px -14px rgba(0,0,0,.35);transition:transform 180ms ease;
}}
li a:hover,li a:focus-visible{{transform:translateY(-2px);}}
li a:focus-visible{{outline:3px solid var(--keep);outline-offset:3px;}}
h2{{font-family:"Yu Mincho","Noto Serif TC","Songti TC",Georgia,serif;font-size:1.25rem;margin:0 0 .4rem;}}
li p{{margin:0 0 .6rem;color:var(--ink2);font-size:.93rem;}}
.xp-date{{font-family:ui-monospace,Consolas,monospace;font-size:.78rem;color:var(--muted);}}
footer{{margin-top:3.5rem;padding-top:1.25rem;border-top:1px solid var(--line);color:var(--muted);font-size:.83rem;}}
@media (prefers-reduced-motion:reduce){{li a{{transition:none;}}}}
</style>
</head>
<body>
<div class="xp-wrap">
<h1>{SITE_TITLE}</h1>
<p class="xp-tag">{SITE_TAGLINE}</p>
<ul>
{chr(10).join(cards)}
</ul>
<footer>各頁內容為觀念說明，附有查詢日期，不構成專業建議。法規與數字請以主管機關最新公告為準。</footer>
</div>
</body>
</html>
"""


def main():
    if not INDEX.exists():
        print(f"找不到知識庫索引：{INDEX}", file=sys.stderr)
        return 1

    # 白名單制：這是公開網站，知識庫新增條目不會自動上架。
    if not ALLOWLIST.exists():
        print(f"找不到白名單：{ALLOWLIST}", file=sys.stderr)
        print("請建立 publish.txt，一行一個要公開的條目 id。", file=sys.stderr)
        return 1
    allow = [
        ln.strip() for ln in ALLOWLIST.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    if not allow:
        print("publish.txt 是空的，沒有東西要發佈。", file=sys.stderr)
        return 1

    rows = json.loads(INDEX.read_text(encoding="utf-8"))
    known = {e["id"] for e in rows}
    for wanted in allow:
        if wanted not in known:
            print(f"警告：白名單裡的 {wanted} 不在知識庫中", file=sys.stderr)

    skipped = [e["id"] for e in rows if e["id"] not in allow]
    rows = [e for e in rows if e["id"] in allow]
    rows.sort(key=lambda e: e.get("created", ""), reverse=True)
    if skipped:
        print(f'未列入白名單、不發佈：{"、".join(skipped)}\n')

    # 清掉上次建過、這次已從白名單移除的目錄
    for d in OUT.iterdir():
        if d.is_dir() and d.name in known and d.name not in allow:
            shutil.rmtree(d)
            print(f"  ✗ 已移除 {d.name}/")

    published = []
    for e in rows:
        name = e.get("files", {}).get("page")
        if not name:
            print(f'略過（沒有網頁）：{e["id"]}')
            continue
        src = ENTRIES / e["id"] / name
        if not src.exists():
            print(f"略過（檔案不存在）：{src}", file=sys.stderr)
            continue

        folder = OUT / e["id"]
        folder.mkdir(parents=True, exist_ok=True)
        html = wrap(
            src.read_text(encoding="utf-8"),
            e["title"],
            e.get("summary", ""),
            e.get("updated") or e.get("created", ""),
        )
        with open(folder / "index.html", "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        published.append(e)
        print(f'  ✓ {e["id"]}/index.html')

    with open(OUT / "index.html", "w", encoding="utf-8", newline="\n") as f:
        f.write(home(published))
    (OUT / ".nojekyll").write_bytes(b"")
    print(f"\n首頁完成，共 {len(published)} 個主題。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
