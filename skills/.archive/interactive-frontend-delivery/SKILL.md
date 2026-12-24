---
name: interactive-frontend-delivery
description: "交付可交互前端：每个视图接真实 API 数据绑定（fetch/v-for），构建+同步+curl 验证后宣称完成。"
version: 1.0.0
category: software-development
---

# 交互式前端交付（Interactive Frontend Delivery）

适用场景：重建或修复云平台 / 安全面板的前端，用户要求"完整可用的功能和界面"而非仅展示卡片说明。

## 核心规则（Always-On）

- 描述内容 ≠ 实际功能。每个功能视图（Assets/Findings/Investigate/AiView/Plans/Audit/Monitor/Settings）必须包含真实数据绑定调用（`fetch()` 或等效），并渲染到 DOM（`v-for`、列表、表格），而非仅静态文本占位符。
- 前端修复黑屏时：直接写入内容到 `App.vue` + 对应视图文件，重建同步，不要依赖路由骨架为空渲染。
- 交付前必须执行：`npm run build` → `deploy/sync-site.sh` → `curl -k --max-time 3` 验证内容真实可见（不是构建成功即止）。
- 用户风格：直接简洁中文回复，不填充"好的，我来"、"正在处理"等无信息文本；每次工具执行后给最终回执（做了什么/什么命令/什么效果 + 验证证据）。
- 用户界面文字 = 大白话（用户两轮明令纠正）：页面上不出现英文状态码（success/pending/open/…）、原始 JSON、§条款号、内部字段名。状态/事件/动作/角色值一律翻译；翻译集中放在一个 labels.js 式字典里，所有视图 import 同一字典，禁止各页现写散落的映射。
- 解释性"术语卡片"（哪吒式 jargon 堆砌面板）是删掉的对象，不保留：换成一句话大白话说明即可。
- 当用户说"继续修刚才的bug"或中断时，不重复已做内容描述，直接执行修复并报告真实状态变化，避免重复解释已完成步骤。

## 步骤顺序（Procedure）

1. **确认视图缺失状态**：检查 `/workspace/` 或项目 `src/views/` 下每个功能视图文件是否存在内容（非空白/骨架）。
2. **写真实交互内容**：每个视图文件写入 `<template>` 包含 `fetch()` 调用（指向实际后端 `/api/*` 端点）+ 数据渲染（`v-for` 或等效循环）。先把每个请求的端点、响应对象变量和实际字段逐项对应，再写绑定；不要按变量名猜数据来源，避免相邻 API 响应串线。文案全中文大白话，解释用一句话直说，不堆术语卡。任何来自 API、主机配置、容器名或进程名的值若进入 `innerHTML`，必须做 HTML 转义；优先用 `textContent`/框架文本插值，防止被管理数据变成脚本注入。
3. **修黑屏**：`App.vue` 直接写入内容（标题 + 卡片 + 运行状态区），不依赖空路由渲染。
4. **构建验证**：运行构建命令（如 `npm run build`），确认无构建错误（检查控制台输出最后 3 行，非"exit 0"即失败）。若脚本内嵌于 HTML 或由 Go `embed` 提供，额外抽取 `<script>` 内容运行可用的 JS 语法检查（如 `node --check`），因为后端编译不会解析前端脚本；对混用 `&&`/`||` 与 `??` 的表达式尤其检查括号，JS 会直接拒绝未分组的混用。
5. **同步部署**：执行同步脚本（如 `deploy/sync-site.sh`），确认同步成功（检查 `nginx reload` + `php-fpm USR2` 输出，非成功即失败）。
6. **真实内容验证**：先用 `curl` 核对路由状态码与 API JSON，再在真实浏览器中以正常登录态打开页面，检查 `document.body.innerText` 和关键表格/卡片确实出现 API 实时值；SPA/Go embed 页面仅返回 200 或 HTML 源码含关键词都不算渲染验收。需要认证时只用已授权的密码库/凭据流程；若无法取得登录态，不得绕过认证或把 curl API 成功替代浏览器验收，报告中将“认证后浏览器渲染”明确列为未验证。对 Go embed 页面，源码变更后必须重建二进制、重启目标服务并再次打开页面，避免浏览器仍看旧构建。
7. **后端确认**：确认后端健康（`curl /api/health` 200；本项目 PHP-FPM 走容器，健康检查从宿主 curl 即可），DB 表存在并可查询（`docker exec mysql …` 或等效）。
8. **交付报告**：直接列出已完成模块（如 Assets/Findings 已接入真实 API 数据绑定，其余视图内容已填充），并明确指出仍缺的具体交互（如"添加资产表单提交"、"查看证据按钮"），不泛泛说"已修复"而不说明缺什么。

## 关键陷阱（Pitfalls）

- **陷阱：只填描述卡片而不接数据**。修复方法：每个视图文件必须包含可运行的 `fetch()` 调用和数据渲染循环；构建完成后必须检查构建产物（如 `dist/assets/index-*.js` 大小变化）并用浏览器刷新验证内容可见。
- **陷阱：把"没接后端"写成"依赖未就绪"，而依赖其实早就在跑**。下结论前必须先查真实后端是否已有数据（`curl` / 浏览器直接调端点看有没有返回），再决定标"未就绪"还是接上。多节点/应用目录/写操作这类能力常常 agent 侧早已实现并注册，只有前端没绑——把真实数据甩成"依赖未就绪"是**造假**（漏报已就绪的能力），用户圈出来要返工。规则：标"依赖未就绪"必须是**端点查过确实无数据/能力未启用**，且注明查了什么端点、拿到什么。
- **陷阱：构建成功 ≠ 内容同步成功**。修复方法：`sync-site.sh` 可能因目录缺失或 nginx 配置错误失败；每次同步后检查 `nginx -t` 和站点可访问状态。
- **陷阱：用户中断（"继续修刚才的bug"）时重复解释已完成内容**。修复方法：中断后直接执行修复动作（写文件/构建/验证），报告结果变化，不重复历史步骤。
- **陷阱：用静态 HTML 说明替代真实交互模块**。修复方法：实际功能模块必须有可执行的数据绑定代码（非注释中的"已实现"），并可通过实际 API 调用验证。
- **陷阱：忽略缓存**。修复方法：浏览器缓存可能使修改内容不可见；验证时使用 `Ctrl+F5` 强制刷新或在请求中加缓存破坏参数（如 `?vN`）。
- **陷阱：翻译字典键名凭记忆写**。修复方法：写 labels 前先查两个真源——后端白名单（如 collector.php 的 probe 键）与数据库实际值（`SELECT DISTINCT status/event_type/evidence_type …`）；键不匹配时 `t()` 兜底原样返回，改起来要全站返工。
- **陷阱：透传列直接渲染后端 JSON/复合标识符**。修复方法：详情/目标列加显示层翻译（JSON.parse → 逐键翻成短语，布尔值丢弃，解析失败截断展示原文；标识符如 `plan#6`、`cron-host-YYYYMMDDHHMMSS` 用正则解析成"处置建议 #6""定时检查 · host · 日期"）。不动数据库，只改展示层。
- **陷阱：shell 嵌入变量拼 JSON 断言必翻车**。在 `curl -d '{"time_from":"$(date ...)"}'` 这类行内 heredoc/单行命令里，shell 先展开变量导致 JSON 值带不可见空格/换行、甚至整个 payload 被拆断（表现为端点返回 id=0 或 400 而非预期）。规则：E2E 脚本里日期/变量一律先 `VAR=$(...)` 单独赋值，再以 `"$VAR"` 拼 JSON；或把整段写成 .sh 文件再执行（同用户大块命令规则）。
- **陷阱：断言"按钮/区块不存在"前先查数据门控**。多数列表页的默认选中项来自"最后一台资产"之类规则，若该资产没有数据（0 发现/0 计划），v-if 门控的按钮根本不会渲染——不是 UI 缺失。验收前先确认被选资产有数据，没有就切到/造出有数据的资产再断言；API 侧同构（先 GET 列表看分布再点按钮）。
- **陷阱：curl 测会话型 API 拿不到 cookie**。修复方法：PHP 会话的 sid 在 `Set-Cookie` 头而非 JSON 响应体里；用 `curl -c jar.txt` 登录再从 jar 里取 sid 作后续请求的 `-b`，别从响应 body grep。注意登录请求本身也要先看原始返回判成败（`{"ok":true,"id":N}` 才有效），id=0/null 说明 payload 没成形，后续全 404 是连锁假象。
- **陷阱：动态创建的元素漏设 `id`，`$('#id')` 永远 null**。用 `document.createElement('div')` + `el.className='kj-tool-result'` 建结果框时，若只设 class 没设 `el.id='kj-tool-result'`，后续 `$('#kj-tool-result')` 每次返回 null，结果框被反复重建、内容看似写对（textContent 正确）却永远查不到——执行链路表现成"点了没结果"，页面无任何报错，极易误判成 API/事件绑定问题。规则：`$()` 按 id 取元素时，创建该元素的那行必须同时显式设 `id`，不能只靠 class；验收前先在浏览器确认 `document.querySelector('.cls').id` 非空。定位信号：`outerHTML` 里内容正确但 `querySelector('#id')` 为 null。
- **陷阱：改了源码但服务端读的是另一个路径的静态文件**。服务可能用 `--static-dir /app/web/dist` 这类启动参数指定伺服目录，把改好的文件拷到 `web/`（非 dist）后"部署成功"却全是旧内容。改文件前先看 `ps aux | grep <proc>` 的 `--static-dir`/`--data-dir` 实参或 `systemctl cat` 的 ExecStart 确认目标路径；`curl` 直连后端端口（绕 nginx）拿到的内容与磁盘不符或为空，即说明读错路径。
- **陷阱：只看元素是否存在于 DOM 就断言渲染成功/失败**。`querySelector('.kj-tool-result')` 为 null 但父容器 `innerHTML` 末尾确实拼上了该 div 时，是选择器维度的问题（id vs class），不是渲染问题。排查 DOM 时先用 `eval_on_selector(父容器, el => el.innerHTML)` 看真实结构，再决定改选择器还是改创建逻辑。
- **陷阱：Playwright 用固定长 sleep 等待结果，超时误判功能缺失**。执行类请求（真实 apply/回读）需数秒，`wait_for_timeout(3000)` 常在结果落地前就断言失败。改用轮询直到文本条件满足（`for i in range(N): sleep(1); txt=textContent(...); if '执行中' not in txt: break`）或 `wait_for_selector` 配合文本断言；固定 sleep 既慢又把"仍在执行"误报成"无结果"。
- **陷阱：分帧字节流逐帧独立 decode 中文变乱码**。SSE/WebSocket 按 offset 分帧推送 UTF-8 字节时，块边界会把一个多字节字符（中文/emoji 的 3 字节）切成两帧；每帧 `new TextDecoder().decode(bytes)` 是非流式的，遇到被切断的不完整字节序列就吐 U+FFFD 替换符，中文成乱码。改用**跨帧持久的流式解码器**（`decode(bytes, {stream:true})`，把未完整尾部留给下一帧拼接），并在新会话打开时重置解码器避免旧会话尾部字节污染。后端读 PTY/子进程输出记得设 `LANG=C.UTF-8`。定位信号：curl 直连后端解码后中文完整、只有浏览器里乱码 → 问题在前端解码层。
- **陷阱：自动轮询打爆后端或请求堆积**。给面板实时数据加 `setInterval` 前先看后端采集开销——若接口靠固定采样窗口阻塞（如两次读 /proc/stat 算 CPU 占用率，单次请求 0.7~1.1s），轮询间隔必须大于单次耗时，且加两道门控：`document.hidden` 为真时跳过（标签切后台不刷）、上一次请求未返回时跳过（in-flight 标志防并发叠加）。离开该页/登出时 `clearInterval`。否则低配机上请求会堆积拖垮 agent。
- **陷阱：PTY 输出的 ANSI/OSC 转义序列被当普通文字渲染（终端里满是 `[?2004h`、`]0;主机名` 这类字面量）**。简易终端用 `screen.textContent = out` 原样追加时，shell 发的控制序列——CSI（`\x1b[?2004h` 括号粘贴模式、`\x1b[2J` 清屏、SGR 颜色）、OSC（`\x1b]0;标题\x07` 设终端标题）——没有任何 VT 解析器消费，被逐字打印。这与 UTF-8 解码是**两类独立问题**：流式 TextDecoder 修的是多字节字符跨帧被切（中文成 U+FFFD），修好它 ANSI 序列照样原样显示，别误判「还在乱码」就重复改解码层。根治法是换真终端模拟器 xterm.js（内部完整 VT 解析器，颜色/光标/清屏/括号粘贴/OSC 全部正确处理，`onData` 同时接管键盘输入含 IME，并记得把自适应行列数回写 PTY resize）。vendor 到本地静态目录离线自包含，别依赖 CDN。三类分层定位见 `references/web-terminal-display.md`。定位信号：浏览器终端满是 `[?...h`/`]0;...` 字面量，curl 直连后端解码后同样可见 → 渲染层缺解析，不是编码问题。
- **陷阱：`keydown` 捕获输入吞掉中文/IME 字符**。终端/输入框用 `keydown` 且只认 `e.key.length===1` 时，中文输入法（IME）走 `compositionstart/update/end` 事件，可打印字符根本不经过 keydown，表现为敲中文命令字符全被吞、只进了 ASCII。要支持 CJK 输入得监听 `compositionend` 取 `e.data` 拼进行缓冲（或直接交给 xterm 的 `onData`，它已处理 composition）；纯 ASCII 场景才可只靠 keydown。定位信号：API 直发中文正常、键盘敲中文被吞。
- **陷阱：全站改文案后只 curl 验收**。修复方法：浏览器逐页点一遍，用正则扫 `document.body.innerText` 找英文状态码残留再宣称完成；正则必须用非捕获组 `(?:…)`，否则捕获组会产出空串误报。

## 参考文件

- 相关项目规则：`yuntong-product-governance`（原创性、部署路径、UI 验收标准）
- 交付前检查清单：`references/frontend-interactive-checklist.md`（含大白话验收项）
- Web 终端乱码三类分层定位：`references/web-terminal-display.md`（U+FFFD 跨帧 / IME 吞字 / ANSI-OSC 当文字，含 xterm.js 接入与验收）
- 构建与同步脚本位置：项目内 `deploy/sync-site.sh`、`deploy/build-bundle.sh`
