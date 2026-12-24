# 单二进制 SPA 交付 + Docker（Go 嵌入前端）

在 `/opt/<TaskName>/` 做一个带 Web UI 的小型演示/内部工具时用的标准配方：Go 后端用 `go:embed` 嵌入构建好的前端产物，做成单文件二进制或单容器，纯 HTTP 端口交付。

## 目录形态

```
<TaskName>/
  backend/
    go.mod            # 纯标准库优先，避免 require 网络下载
    cmd/server/main.go
    internal/server/  # API handlers + embed 静态资源
    internal/server/static/   # 构建时拷入，不进 git（仅构建产物）
    internal/store/   # 内存/文件存储
  frontend/           # Vue3+Vite 或任意 SPA
  Dockerfile          # 多阶段：node 构建前端 → go 嵌入编译 → alpine 运行
  docker-compose.yml
```

## Procedure

1. 写后端：`go:embed all:static` 必须放在被编译的包里（如 `internal/server/assets.go`），**static 目录必须在 `go build` 前存在**，否则 `pattern all:static: no matching files found`。
2. 写前端并 `npm install --registry=https://registry.npmmirror.com && npm run build`，确认 dist 产物存在（index.html + assets/）。
3. 拷贝产物：`cp -r frontend/dist/* backend/internal/server/static/`，然后 `go build -o /tmp/<name> ./cmd/server/`。
4. 先本机 smoke test（后台跑二进制）：`curl /api/health`、`curl /`（应返回 front index.html）、POST 创建一条数据、GET 列表、GET 详情、GET 日志。**全部端点验证一次再构建镜像**。
5. Dockerfile 多阶段：前端 stage → 后端 stage（先 `COPY --from=frontend dist ./internal/server/static/` 再 `go build`）→ `FROM alpine` + 非 root 用户 + `EXPOSE 8080`。
6. 选宿主机端口前查占用：`docker ps --format '{{.Names}} -> {{.Ports}}'` + `ss -tlnp`。**不要硬写常见端口**（8010 曾被其他容器占用，改 8020）。
7. `docker compose up -d` 在本终端会被当作长驻进程，必须用 background=true 启动，轮询输出直到看到 `Started`；若报 `port is already allocated`，换端口重建，不是改代码。
8. 验收：`curl http://127.0.0.1:<hostport>/` 200 且在输出里确认 `<title>` 关键词；`curl /api/stats` 返回 JSON；容器 `docker logs <name>` 无 FATAL。

## Pitfalls（Go ServeMux 路由顺序）

Go 的 `http.ServeMux` 用**首个匹配的 case 生效**，不是最具体匹配。`switch` 里必须把**更具体的路由放在前面**：

```go
// 错：tasks/ 前缀的 GET 会先于 /logs 后缀匹配，日志请求被 getTask 吃掉吞掉
case strings.HasPrefix(rest, "tasks/") && r.Method == http.MethodGet:
    s.getTask(w, strings.TrimPrefix(rest, "tasks/"))
case strings.HasSuffix(rest, "/logs") && r.Method == http.MethodGet:
    s.taskLogs(w, strings.TrimPrefix(strings.TrimSuffix(strings.TrimSuffix(rest, "/logs"), "tasks"), "/"))

// 对：先注册后缀型路由
case strings.HasSuffix(rest, "/logs") && r.Method == http.MethodGet:
    s.taskLogs(w, strings.TrimPrefix(strings.TrimSuffix(rest, "/logs"), "tasks/"))
case strings.HasPrefix(rest, "tasks/") && r.Method == http.MethodGet:
    s.getTask(w, strings.TrimPrefix(rest, "tasks/"))
```

日志端点一直回 `task not found` 就是被前缀 case 截胡了。

## 坑清单

- **`docker compose up -d` 报 `Created` 但进程不在、端口 8010 “already allocated”**：先 `docker ps --format '{{.Names}} -> {{.Ports}}'` 查宿主端口占用，换空闲端口再 `up -d`，不要改内部容器端口。
- **`go build` 后前端没嵌入导致 `/` 返回 404 “frontend not built”**：构建前忘了拷 dist，重新 `cp` 再编译；Dockerfile 里 `COPY --from=frontend` 也必须在 `COPY backend/` 之前。
- **embed 静态资源只在编译时决定**，运行时改 dist 不会生效——要重新 `go build` + 重启容器。
- **`curl /api/`（根）返回 301**：ServeMux 对裸 `/api` 会重定向到 `/api/`，属正常行为，前端请求子路径（`/api/stats`）不受影响。