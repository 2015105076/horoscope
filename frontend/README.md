# bazi-web frontend

## 启动步骤
1. `cd bazi-web\frontend`
2. `npm install`
3. `npm run dev`
4. 打开 `http://localhost:5173`

## 前后端联调
1. 后端启动：`uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
2. 前端请求：默认调用 `http://localhost:8000`
3. SSE：使用 `fetch + ReadableStream`（POST）解析流式输出

## Windows PowerShell 提示
若 `npm` 报 `PSSecurityException`：
- 推荐：`npm.cmd install` / `npm.cmd run dev`
- 或执行：`Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

## 常见问题
- 后端未启动：前端会显示请求错误
- CORS：确保后端允许 `http://localhost:5173`
- SSE 解析失败：检查响应头 `text/event-stream`
- 时区：前端默认按北京时间（Asia/Shanghai，UTC+8）排盘
