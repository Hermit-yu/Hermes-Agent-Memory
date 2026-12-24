# 把交互式 bash 大脚本包装成非交互 JSON 后端

适用：第三方/既有交互式菜单 bash 脚本（几千到几万行），要把它接成面板/程序的可编程后端，且不能改上游脚本。本次 kejilion.sh（3.7 万行交互菜单）实测验证。

## 先侦察，别猜调用形式
- **先 grep 脚本找非交互入口**，别假设 `bash script.sh <module> <cmd>` 就是它。交互式脚本顶层 case 常把未知参数直接落进交互菜单（打印 banner 后 exit），表象是"命令跑了"实则没执行。找 `*_dispatch` 函数、`KPANEL_*` / `<PREFIX>_NONINTERACTIVE` / `<PREFIX>_PROTOCOL` 这类约定。
- **顶层路由常与内部函数名不一致**：某个 dispatch 函数可能挂在顶层 case 的另一个分支名下（如内部函数 `xxx_dispatch` 对应顶层 `web env` 而非 `xxx`）。把每个 module 的"内部函数 ↔ 顶层调用串 ↔ 环境变量"三列对照表 grep 清楚写进规范，别想当然。
- **PROTOCOL 环境变量让 dispatch 输出纯 JSON**（常带一行 `KPANEL_*_PROTOCOL 1` 横幅 + 一行 JSON）。这比解析人读文本可靠得多，优先用它。

## 进程模型：setsid 独立进程组 + 超时 kill 整组
- 用 `setsid bash <script> <args...>` 起独立进程组；超时用 `kill -- -<pgid>` 杀整组，别只杀 bash 主进程（WHY：脚本会 fork 子命令，只杀主进程留孤儿继续跑，占用资源且下一次执行撞锁）。
- 每条命令设独立超时（按 module×command 分级，只读秒级、安装/更新分钟级），超时上限写进白名单表而非全局一个值。

## 白名单派发：防任意命令
- module+command 白名单表（module → {command: timeout}），入口先查表，查不到直接拒（返回原因带全部合法 module 名）。用户输入的 module/command/args **永不拼接进 shell 字符串**，走 argv 传参。
- 危险命令（install/uninstall/format/restore/firewall/清除类）单列一集，后端再拦一道 confirm（前端已二次确认，后端 fail-closed）。非法 module 拒绝时把白名单名一起返回，便于前端提示。

## 横幅在前、JSON 在后：提取陷阱（高频踩）
- dispatch 输出常是 **横幅行 + 一行 JSON**（如 `KPANEL_X_PROTOCOL 1\n{...}`）。
- **`json.Decoder` 直接 Decode 整个 stdout 会失败**：遇到 `KPANEL...1` 这种非 JSON 前缀 token 直接报错停止，不会跳过。
- **正确做法：先 `strings.Index(out, "{")` 定位首个 `{`，再从该偏移起 `json.Decoder` 精确解析一个顶层对象。** 别用 `LastIndex("{")` 从后找（会误抓 JSON 内部最后一个嵌套对象的 `{`），也别手写括号配对（引号/转义处理易错）。
- 前端/上层同时保留原始 output tail 与解析后的 JSON 两份，解析失败时降级显示原始文本，不丢信息。

## 进度协议
- 脚本若输出 `KPANEL_PROGRESS <pct> <msg>` 行，按行正则提取成进度事件数组，前端轮询或 SSE 时解析。横幅/进度行与结果 JSON 分离存放。

## 诚实降级
- 脚本依赖的外部组件（如某 agent 二进制）本机不存在时，对应功能显式标注"需安装"，不伪造结果。后端原始报错透传，不美化。

## 脚本副本与更新
- 落盘脚本副本到受控目录（0700），读信息时先查 symlink（`Mode()&ModeSymlink`）防符号链接攻击。
- 提供"拉最新"动作：下载到 `.tmp` → 校验非空 + 非 WAF 错误页（长度下限 + 首字节含 `#!/` 或 `bash`）→ rename 覆盖 → chmod。保留旧 sha256 供调用方对比新旧。
