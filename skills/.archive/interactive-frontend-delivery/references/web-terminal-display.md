# Web 终端显示管线：乱码/转义序列三类分层（同族问题）

用户报「终端乱码 / 显示不对」是**三个独立层**叠加的同一个表象。逐层定位，别把一类修好就以为全好了——常见的是修好 UTF-8 后 ANSI 序列照样原样显示，看起来「还在乱码」。

定位总纲：**curl 直连后端、按后端的分帧逻辑解码，看输出是否正常**。
- curl 解码后正常、只有浏览器里坏 → 问题在前端（解码层或渲染层）。
- curl 解码后就乱 → 问题在后端（编码 / locale）。

## 第一层：多字节字符跨分帧被切断 → U+FFFD

SSE/WebSocket 按 offset 分帧推 UTF-8 字节时，块边界会把一个多字节字符（中文/emoji 的 3 字节）切成两帧。每帧 `new TextDecoder().decode(bytes)` 是非流式的，遇到被切断的不完整字节序列就吐 U+FFFD 替换符，中文成乱码。

修法：用**跨帧持久的流式解码器**，把未完整的尾部字节留给下一帧拼接：
```js
let termDecoder = null;                       // 跨帧持有状态
function decodeChunk(bytes) {
  if (!termDecoder) termDecoder = new TextDecoder("utf-8");
  return termDecoder.decode(bytes, { stream: true });   // stream:true 是关键
}
```
新会话打开时 `termDecoder = null` 重置，避免旧会话残留尾部字节污染新会话首帧。
后端读 PTY / 子进程输出记得设 `LANG=C.UTF-8`。

## 第二层：IME 输入吞中文字符

终端/输入框用 `keydown` 且只认 `e.key.length===1` 时，中文输入法（IME）走 `compositionstart/update/end` 事件，可打印字符根本不经过 keydown → 敲中文命令字符全被吞、只进了 ASCII。

修法：监听 `compositionend` 取 `e.data` 拼进行缓冲；或直接交给 xterm 的 `onData`（它已处理 composition）。纯 ASCII 场景才可只靠 keydown。

## 第三层：ANSI/OSC 转义序列被当普通文字渲染

终端里满是 `[?2004h`、`]0;主机名` 这类字面量。简易终端用 `screen.textContent = out` 原样追加时，shell 发的控制序列——CSI（`\x1b[?2004h` 括号粘贴模式、`\x1b[2J` 清屏、SGR 颜色）、OSC（`\x1b]0;标题\x07` 设终端标题）——没有任何 VT 解析器消费，被逐字打印。

根治法：换真终端模拟器 **xterm.js**（内部完整 VT 解析器，颜色/光标/清屏/括号粘贴/OSC 全部正确处理）。

落地要点：
1. vendor `xterm.min.js` + `addon-fit.min.js` + `xterm.min.css` 到本地静态目录，离线自包含，**别依赖 CDN**（CDN 挂了终端就废）。
2. 删掉自写的 `termBuf` / `termRender` / `keydown` 手写绑定，xterm 的 `onData` 接管全部键盘输入（Enter / 退格 / 方向键 / Ctrl 组合键 / IME composition），一并解决第二层。
3. 加尺寸同步：xterm 自适应后的行列数回写 PTY resize 端点，否则长命令换行错位。
4. 新会话打开时 `term.reset()` 清上一会话残留。

## 验收

- 跑 `echo "中文测试_OK" && ls --color=auto / | head -3`：应看到完整中文、彩色文件名、无 `[?2004h` / `]0;` 字面量、无 U+FFFD。
- 用正则扫渲染后的可见文本找转义序列残留：`/(\x1b\[[0-9;?]*[a-zA-Z]|\x1b\][^\x07]*\x07)/`。
- 浏览器截图肉眼确认整体像正常终端（提示符 / 命令回显 / 输出排版 / 光标位置）。

定位信号速查：

| 现象 | 层 | curl 直连解码后是否也乱 |
|---|---|---|
| 中文成 U+FFFD 替换符 | 第一层 UTF-8 跨帧 | 否（浏览器才乱） |
| 敲中文被吞、只进 ASCII | 第二层 IME | —（输入侧，与显示无关） |
| 满是 `[?2004h` / `]0;` 字面量 | 第三层 ANSI/OSC | 是（后端本就发这些序列） |
