# 前端/SPA 交付验证与黑屏排查 recipe

适用：声明"前端已做完/可用"之前；或用户报"只有标题、内容空白/黑屏"。核心原则：**页面返回 200 只证明 HTML 壳能下，不证明 JS 渲染出了内容**。必须真浏览器端到端验证。

## 症状 → 根因

| 症状 | 最可能根因 | 定位命令 |
| --- | --- | --- |
| 只有顶栏/标题，内容区全黑 | App.vue 用了 `<router-view>`/动态 ViewMap，但 `main.js` 没 `createRouter`/没接 hash 路由，路由没注册 | `grep -rn 'createRouter\|location.hash\|ViewMap' src/main.js src/App.vue` |
| 某页空白、其它页正常 | 该视图被覆盖成"说明卡片壳"（丢了 `api.*` 数据绑定 + `v-for`） | `grep -c 'api\.' src/views/X.vue`（0 或极少 = 被壳化）；对照 `git show HEAD:src/views/X.vue` |
| 内容在但数据不对/乱码 | 数据源 charset 或后端字段名与前端 shape 不一致 | 浏览器 Network 看真实 JSON；对齐 API struct 的 `json:` tag |

## 恢复误覆盖的功能版（最快路径）

1. 别在覆盖后的壳上继续堆。先 `git status --short` 看哪些视图被改。
2. 若基线是可用的功能版：`git checkout -- <被覆盖的视图/组件/App.vue>`（一次性恢复，保住真实数据绑定与路由）。
3. 只把**追加性**改动（说明卡片、新字段）在恢复版上重新叠加，不整文件替换。
4. 重新 `vite build` → 同步 dist → 站点 → 浏览器验证。

## 真浏览器端到端断言（build 成功 ≠ 能用）

1. 打开面板 → 走真实登录（用户名/密码填表单 + 触发 input 事件，`dispatchEvent(new Event('input',{bubbles:true}))`，否则 Vue 绑定吃不到值）。
2. 逐路由切换（SPA 用 `location.hash = '#<page>'`），每个页面 `read document.body.innerText`。
3. 断言 `innerText` 含**预期实时数据**（资产名/审计时间戳/统计数字），而不只是静态标题。出现 `Ã…` 双字节乱码 = 数据层 charset 问题（写 UTF-8 忘了 `--default-character-set=utf8mb4`）。
4. 空态（"暂无发现"）不等于坏——要确认是"数据源确实空"而非"没请求到"：看该页有没有触发对应 API、回包 200。

## 判定"前端可用"的最低证据

- 登录门可进 + 每个路由渲染出对应内容（innerText 非空且含数据）。
- 至少一个真实数据回包（非 mock）能上屏。
- 没有黑屏路由。三者齐了才可报"前端已交付"；缺任一报"骨架/待接入"。

## 带 CSP nonce 门禁的内联页面（Go embed / 单文件 index.html）

- **页面 HTML 禁任何 `style=` / `onclick=` 内联属性**——仓库里有门禁测试逐字扫描，写一个就红。新 UI 一律走现有 CSS class，缺的尺寸/布局自己补一条 class，别为单个元素写内联 style。
- **前端单测的 DOM 桩常无 `querySelectorAll`**：事件绑定不要顶层批量查找，放进渲染函数末尾、对每个渲染出的元素直接 `el.addEventListener`（先渲染后绑定）；否则桩环境直接抛、门禁红。
- **打补丁前先确认目标文件行尾**：`file`/`od` 看是否 CRLF。CRLF 文件里用 LF 字符串做 `patch` 会静默不匹配；大段重写走 Python `open(...,'rb')` 整块替换，小补丁给显式 `\r\n`，写完用门禁脚本复验。
- **JS 语法单独验**：内联 `<script>` 后端编译解析不到，抽取后 `node --check`（或项目的 index.test.mjs）必须过，GET 200 不算数。
- **browser_exec 里写多行 JS 字符串，字面 `\n` 必须写成 `\\n`**（Python 源码里）：browser_exec 的 `code` 是 Python、`js()` 传的是 JS 表达式字符串，Python 会把 `'...\n...'` 里的 `\n` 当换行符转义成真换行，插进 JS 表达式就成 `SyntaxError: Invalid or unexpected token`。要表达 JS 字符串里的换行，Python 层写 `\\n`（双反斜杠），或改用 `String.fromCharCode(10)` 拼接（WHY：Python 先转义一次、JS 再解析一次，单反斜杠在 Python 层就被消费掉了）。

## node:vm 测试桩（index.test.mjs）补齐真实浏览器全局

带内联 `<script>` 的单页（Go embed 的 index.html）用 node:vm + `runInNewContext` 跑前端单测时，**沙箱只 mock 了部分 DOM，真实浏览器有的全局缺了就会在顶层执行时抛 `ReferenceError`/`TypeError`，把 3 个 CSRF 断言一起打红**。

```js
// 缺失的全局 → 顶层 `let x=localStorage.getItem(...)`、`document.body.classList`、`el.style.display=`、`classList.toggle()` 全部炸
const sandbox = {
  localStorage: { _store:{}, getItem(k){return this._store[k]??null}, setItem(k,v){this._store[k]=String(v)}, removeItem(k){delete this._store[k]} },
  document: { body: docEl, cookie, getElementById: ..., querySelector: el },
};
// 且 docEl 的 classList 必须有 toggle()/contains()，style 必须是 {}（不是 undefined）
classList: { add(){}, remove(){}, toggle(){}, contains(){return false} },
style: {},
```

规律：**给测试桩加 mock 是修复测试环境的正确动作，不是改产品代码去迁就桩**。症状是 `localStorage is not defined`（ReferenceError）、`Cannot read properties of undefined (reading 'classList')`、`Cannot set properties of undefined (setting 'display')`——这三类都是桩缺全局/缺方法，逐个在 `sandbox` 或 `el()` 上补 mock 即可，产品代码保持原样（WHY：把产品代码改到"能在残缺桩上跑"会引入真实浏览器不需要的分支，且会让门禁失去对真实路径的约束）。
