# CDP 浏览器自动化配方（browser_exec / 真机 UI 验收）

经 OrangeCatPanel 多轮生产验收实测验证的 CDP 操作序列。适用任何用 `browser_exec` 驱动真实浏览器做 UI 验收的任务。

## 设置文件输入（上传测试）

`DOM.setFileInputFiles` 需要真实节点 id。**可靠路径**：

```python
# 1. Runtime.evaluate 拿 objectId（不是 DOM.querySelector——depth=0/-1 下常返回 nodeId 0）
ev = cdp('Runtime.evaluate', expression='document.getElementById("fsUploadFile")', returnByValue=False)
obj = ev['result']['objectId']
# 2. DOM.describeNode 拿 backendNodeId（不是 DOM.resolveNode——返回空 node）
desc = cdp('DOM.describeNode', objectId=obj)
bnid = desc['node']['backendNodeId']
# 3. 用 backendNodeId 设文件
cdp('DOM.setFileInputFiles', backendNodeId=bnid, files=['/tmp/upload-source.txt'])
```

踩过的坑：`DOM.querySelector`（nodeId 0 / 找不到节点）、`DOM.resolveNode`（返回空 node、报 `Could not find node with given id`）、`DOM.requestNode`（报 `Either nodeId or backendNodeId must be specified`）——只有 `Runtime.evaluate` 拿 objectId → `DOM.describeNode` 拿 backendNodeId → `DOM.setFileInputFiles(backendNodeId=...)` 全链可用。

## 会话 cookie 在面板重部署后失效（每次重部署都重置）

重部署会清内存会话 → 所有 cookie 失效。验收前必须：

```python
# 1. 重新 POST /api/login（正确 Origin 头）拿新 Set-Cookie 头，手动提取值
# 2. 注入新 cookie（domain/path/secure/sameSite 全对齐，httpOnly 只在会话 cookie 设 True）
cdp('Network.setCookie', name='ocp_session', value=sess, domain='hermes.taoque.top',
    path='/orangecat/', secure=True, httpOnly=True, sameSite='Lax')
cdp('Network.setCookie', name='ocp_csrf', value=csrf, domain='hermes.taoque.top',
    path='/orangecat/', secure=True, httpOnly=False, sameSite='Strict')
goto_url('https://hermes.taoque.top/orangecat/'); wait_for_load()
```

登录后校验：`js("!document.getElementById('loginForm')||document.getElementById('loginForm').style.display==='none'")` 为 True 才算注入成功。cookie 值绝不写入聊天/持久记录，用完即弃。

## 页面 HTML 变更后旧标签页 DOM 陈旧

panel 重部署改了 index.html 后，已打开的标签页仍是旧 DOM（新元素 `getElementById` 返回 null）。**必须 `goto_url` 重载 + `wait_for_load` + sleep(3)** 再查询，否则误判"元素不存在"。

## JS 字符串转义（Python 侧）

`browser_exec` 的 `code` 是 Python。给浏览器传含换行的 JS 字符串字面量：`js("...\\n...")`（Python 侧 `\\n` → 浏览器真换行）；`js("...\n...")` 会被 Python 转成字面换行、塞进 JS 字符串造成 SyntaxError。

## 带 CSRF 的 fetch 写请求（前端配方）

```js
const r = await fetch(APP_BASE + '/api/fs/upload', {method:'POST', credentials:'same-origin',
  headers: {'X-CSRF-Token': csrfCookie()}, body: fd});
const d = await r.json();
```

`credentials:'same-origin'` 必须带（否则 cookie 不随请求）；CSRF 头从 `ocp_csrf` cookie 读取。

## 验证真实磁盘/审计而非仅 UI

浏览器 UI 报"成功"只证明前端收到 200。**真实落盘与审计必须另路验证**：

```python
# 磁盘内容
cat /tmp/ocp-e2e-p44/ocp-upload-source.txt
# 审计留痕
grep 'fs_upload' /var/log/ocp-panel/auth-audit.jsonl | tail -3
```

只信 UI 会放过"渲染成功但数据没写"的假绿。
