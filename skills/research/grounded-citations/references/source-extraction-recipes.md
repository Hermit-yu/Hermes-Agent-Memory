# 取原文的备用配方（当某条抓取路由不可用）

检索路由按环境而定：`web_search`、`web_extract`、`browser_exec`、`terminal`。某一条抓不到正文时（例如 `web_extract` 后端只配了搜索），**别停下来也别改用二手转述**——换下面任一条路，把正文落到 `sources/<slug>.txt` 再引用。

## 1. 本地 trafilatura（最稳，适合批量博客/文档）

系统 `pip` 可能被 PEP 668 拦（externally-managed-environment）——**不要加 `--break-system-packages`**，在 scratch 目录建个 venv：

```bash
python3 -m venv "$SCRATCH/venv" && "$SCRATCH/venv/bin/pip" install --quiet trafilatura
```

取页脚本（stdlib urllib + trafilatura，带浏览器 UA，缓存优先）：

```python
import os, sys, urllib.request, trafilatura
OUT = "<report_dir>/sources"; os.makedirs(OUT, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
for line in sys.stdin.read().strip().splitlines():
    name, url = line.split("\t")
    path = os.path.join(OUT, name + ".txt")
    if os.path.exists(path) and os.path.getsize(path) > 800:
        print("==", name, "cached"); continue
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40).read().decode("utf-8", "ignore")
    t = trafilatura.extract(raw, include_tables=True) or ""
    open(path, "w").write(t); print("==", name, len(t))
```

## 2. 浏览器路径（JS 渲染页）

`browser_exec`：`new_tab(url)` → `wait_for_load()` → `js("document.body.innerText")`，把结果写文件。

- 一次 `Runtime.evaluate timed out` / `Page.navigate timed out` 后，后面的调用会接连失败；**换新 tab 重试一次**（或 `ensure_real_tab()`）再判断，别把一次超时当结论。

## 3. PDF

```bash
curl -sL -o x.pdf "<直链>" && file x.pdf && pdftotext -layout x.pdf x.txt
```

Google Drive 分享链接用 `https://drive.google.com/uc?export=download&id=<FILE_ID>`（网页的 `/view` 链接下不到文件）。

## 4. 两个完整性检查

- **抓完先看长度**：几百字节的“PDF”基本是错误页（404/登录页），`file` 输出和大小都要看。
- **正文要能 grep 到你要引的句子**：引文写进报告前，用 `content_has` 对着 `sources/*.txt` 验一遍。

## 5. 接报告门禁（report_gate）

调研类报告的证据可这样挂：

- `content_has`：引用的原句确实在本地 `sources/<slug>.txt` 里（逐字）。
- `cmd_rc`：`test "$(curl -s -o /dev/null -w '%{http_code}' -L <url>)" = 200`，验关键 URL 活着。
- 提交只放 `REPORT.md` + `report.json`（可含小体积 `.txt`），**大 PDF 不提交**（提取完 `pdftotext` 就删）。
