---
name: ima-knowledge-base
version: 1.0.0
author: zhiyan
license: MIT
description: Operate Tencent IMA knowledge bases & notebooks via OpenAPI.
tags: [ima, knowledge-base, tencent, openapi, api]
---

# IMA 知识库操作（腾讯 ima.qq.com OpenAPI）

## When to Use
对腾讯 IMA 知识库 / 笔记做任何程序化操作：建文件夹、批量导入网页、列条目、搜索、配凭证、把知识库接进 agent 工作流。装好的 skill 在 `/root/.hermes/skills/ima-skill/`（官方包 ima-skills-1.1.10，含 `notes/` 笔记 + `knowledge-base/` 知识库两子模块 + `ima_api.cjs` 封装）。

## 凭证与鉴权（先配好再干活）
- 两个凭证：`Client ID` + `API Key`。脚本从 `~/.config/ima/{client_id,api_key}` 自动读（推荐，0600 权限），或环境变量 `IMA_CLIENT_ID`/`IMA_API_KEY`（也认 `IMA_OPENAPI_CLIENTID`/`IMA_OPENAPI_APIKEY`）。
- 请求头是 `ima-openapi-clientid` / `ima-openapi-apikey` / `ima-openapi-ctx: skill_version=<ver>`。**鉴权是否通过看返回码语义，别只看 HTTP 200**：HTTP 恒 200，真实结果在 body 的 `code` 字段（0=成功）。
- 凭证明文文件收紧到 0600。**凭证永不进日志/journal/聊天**——排查时 grep 日志确认无 key 片段。

## 鉴权成功 vs 参数错的判别（关键，别误判）
返回 body 的 `code` 分层，用它判断走没走对：
- `code:0` = 成功，数据在 `data`。
- **`code:51`「invalid ...Req.<Field>」= 鉴权已通过、只是 body 参数不合法**（缺必填/超范围）。看到它说明凭证没问题，去补参数，别去查凭证。
- `code:220001` = media_type / 参数结构错。
- `code:220004` = 缺必填字段（msg 直接点名，如 `missing required field: note_info`）。
- 真 404 = 端点路径不存在（OpenAPI 路径不对，见下）。

## OpenAPI 路径（wiki 知识库）
所有端点 `POST https://ima.qq.com/openapi/wiki/v1/<action>`。已验证可用：`get_knowledge_base` / `get_knowledge_list` / `search_knowledge` / `search_knowledge_base` / `get_addable_knowledge_base_list` / `create_folder` / `import_urls` / `add_knowledge` / `create_media` / `get_media_info` / `check_repeated_names`。笔记端点在 `/openapi/note/v1/`（`list_note` / `list_notebook` / `search_note` / `create` / `append_doc` / `get_doc_content` / `import_doc`）。

## 建文件夹（隐藏端点）
官方文档**没有**记载 `create_folder`，但端点真实可用：`POST /openapi/wiki/v1/create_folder`，body `{"knowledge_base_id":"<kb>","name":"<文件夹名>"}`，成功返回 `data.media_id = "folder_<数字>"`。列条目时文件夹条目的 `media_type` 是 **99**（`get_knowledge_list` 根目录里 `media_type:99` 的就是文件夹）。**(MediaType 枚举表里没有 99，别被文档误导以为建不了文件夹)**。文件夹建好后，后续 `import_urls` / `add_knowledge` 传 `folder_id=<那个 folder id>` 就归档进去。

## 批量导入网页（最常用）
`POST /openapi/wiki/v1/import_urls`，body `{"knowledge_base_id":KB,"folder_id":FOLDER,"urls":[...]}`，返回 `data.results.<url>.ret_code`（0=成功）+ `.media_id`。
- **真实批量上限是 10/次**，官方文档写 50 是错的——超 10 返回 `code:51 "value must contain between 1 and 10 items"`。按 10 一批切。
- 服务端自动抓取+解析网页并建条目，**不必自己先抓正文**。
- 批间 `sleep 2` 限速保护；写断点续跑（把已成功的 url 存进度文件，重跑跳过）。

## 读内容：IMA 只做索引，正文要自己 fetch 原始 URL
**关键边界**：网页型条目（`media_type:2`）`get_media_info` 只返回 `{media_type:2, url_info:{url:...}}`，即**只给原始 URL，不返回抓取后的全文**。IMA API 没有"导出/读取全文"接口。要拿正文，从条目拿到 URL 后**自己直接 fetch 那个 URL** 读原文（curl/web_extract）。搜索命中时才会在 `highlight_content` 返回匹配片段。

所以完整闭环 = **IMA 负责索引+检索定位，正文靠 fetch 原始 URL**。别指望从 IMA 拉回整篇正文做二次处理。

## 调用方式：node fetch + 环境变量传凭证（避开 shell/argv 坑）
- **用 node 直接 fetch，不用 shell curl 拼 body**：curl 的单引号 body 在含中文/引号时易出转义问题（曾致 "cannot unmarshal string into map"）。node `fetch(path,{method:'POST',headers,body:JSON.stringify(obj)})` 干净。
- **凭证用环境变量传，别走 argv**：`node -e "<脚本>"` 下 `process.argv` 偏移易错位（`argv[2]` 不是你以为的第一个参数，会报 `undefined is not valid JSON`）。用 `process.env.CI/AK/PATHAPI/BODY` 传，脚本内读 env。
- 脚本里 `console.log` 把 HTTP 状态和 body 分隔标记（如 `console.log('STATUS',r.status);console.log(t)`），返回值用 `json.loads` 前先剥前缀。
- 鉴权失败的返回也是 HTTP 200，**别用 `r.status` 判成功**，用 body `code`。

## 验证（真实核验，不靠日志自报）
- 导入成功凭证 = 每页 `ret_code==0` + 非空 `media_id`。**以逐页 ret_code 为成功真相**，别拿日志行数当数量。
- 搜索验证：用几个文档特有词 `search_knowledge`，确认命中真实条目标题（如导入文档后搜专属术语，命中即证明内容真入库）。
- 搜索索引服务端异步建立，刚导入的条目部分词**暂时 0 命中是正常的**，等几分钟。别据此判定导入失败——导入的 ret_code 才是准绳。

## 坑
- **分页游标不可靠，别用它清点数量**：`get_knowledge_list` 的 `next_cursor` 可能重复返回同一批条目（同一 id 反复出现）、`file_number`/`folder_number` 是异步索引字段**延迟显示 0**（刚导入完查是 0，不代表没导入）。**清点/验证一律以导入时逐页 ret_code 为准**，不要靠分页遍历数条目——会得到重复的虚高数或假的 0。
- **文档参数表会串行**：api.md 里相邻端点的请求参数表偶尔粘在一起（读到上一个端点的字段）。以实测返回的 `code:51` msg 点名的字段名为准，别硬信文档表格。
- **别把 `code:51` 当鉴权失败**：它是参数校验错，说明鉴权已过（见上"判别"节）。误判会去瞎换凭证浪费时间。
- **web 网页类型不能走 `add_knowledge` 单独建**（media_type=2 需 `web_info`），批量网页一律用 `import_urls`。`add_knowledge` 适合上传本地文件（create_media→COS 上传→add_knowledge）。
- **装第三方 skill 包前安全审查**：扫端点白名单（只连官方 `ima.qq.com` + 腾讯云 COS `*.myqcloud.com`）、扫硬编码凭证、确认 `execFileSync`/`child_process` 只调可信命令。这是通用纪律，装任何外部 skill 都适用。
