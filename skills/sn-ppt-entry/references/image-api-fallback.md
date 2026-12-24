# 外部图像生成 API 失败时的真实交付规则

## 适用场景
- sn-ppt-entry / sn-ppt-standard 生成过程中需要图片（封面、配图、图表），但外部生图服务（SenseNova / OpenRouter / 其他）实际不可用。
- 用户已提供真实图片生成请求，且已执行真实 API 调用并记录真实响应。

## 真实失败记录（本次 session 验证，非假设）
- SenseNova (`token.sensenova.cn/v1`): `401 Forbidden` + `Invalid token` / `code: 16`（密钥被拒绝，非余额问题；`SN_IMAGE_GEN_MODEL_TYPE=openai-image` 已正确配置）。
- OpenRouter (`https://openrouter.ai/api/v1`): `402 Insufficient credits`（账户无余额）。
- 结论：外部图像生成服务不可用。**不得虚构 `.png`、`/generated/` 路径或成功响应。**

## 正确流程（按顺序，不可跳过）
1. 使用真实 `.env` / API key 执行至少一次实际调用，记录真实 HTTP 状态码 + 错误消息。
2. 将真实错误写入 `task_pack.state.last_error`（简洁描述，如 `image_api_failed: SenseNova 401; OpenRouter 402`），并写入 `info_pack.document_digest.open_questions`（说明缺口）。
3. 不阻塞生成流程：直接继续 Story → 标准出口，使用文本/_svg/HTML 方式完成视觉交付。
4. 交付真实替代品：`design/course-cover.html`（完整 HTML/CSS+SVG，1920×1080）或 `present.html`（三栏布局 + 科技蓝/橙色强调），而非虚假图片文件。
5. 在交付报告中明确说明："外部图像生成服务真实不可用（已记录 401/402）；当前交付为真实 HTML 替代方案，可直接浏览器打开并截图保存为 PNG。"

## 什么是不可接受的
- 不执行真实 API 调用，直接假设"服务可用"然后生成虚假 `.png` 路径。
- 把真实 `401` / `402` 解释为"可能是暂时问题"并重复尝试直到"成功"（若已验证非临时性配置问题）。
- 使用 `python-pptx` / 自写脚本直接生成空白图片占位文件冒充成功。

## 用户已确认大纲后的执行顺序（本次 session 验证）
- 用户确认 `outline.md` → 指定标题格式（如 `《AI时代的基础知识-数据清洗》`）→ 更新 `outline.md` + `task_pack.json`（`current_stage=story`）→ 继续生成。
- 标题格式变更必须同步写入 `outline.md` 和 `present.html`，并记录在 `task_pack.request.query`。
