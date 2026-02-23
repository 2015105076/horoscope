# bazi-web backend

## 项目简介
后端负责八字排盘、规则引擎生成 skeleton、以及 LLM 流式解读。

## 技术栈
- FastAPI
- lunar-python（公历转八字）
- httpx（LLM 流式调用）

## 启动步骤
1. `cd bazi-web\backend`
2. `python -m venv .venv`
3. `\.venv\Scripts\activate`
4. `pip install -r requirements.txt`
5. `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

## 环境变量
- `LLM_API_KEY`：LLM API Key，未设置则返回 mock 流
- `LLM_MODEL`：默认 `gpt-4o-mini`
- `LLM_BASE_URL`：默认 `https://api.openai.com/v1`
- `LLM_USE_CHAT_COMPLETIONS`：`true` 使用 Chat Completions 流

## API 说明
### `GET /health`
- 返回健康状态与 LLM 配置状态

### `POST /api/bazi/calc`
请求示例：
```json
{
  "birth_datetime": "1998-06-12T14:30",
  "gender": "male",
  "topic": "career"
}
```
说明：
- `timezone` 可选，默认 `Asia/Shanghai`（北京时间，UTC+8）
响应包含：
- `bazi.pillars` 四柱
- `bazi.day_master`
- `skeleton`（五行统计 + 规则建议）

### `POST /api/chat/stream`
- SSE 事件：`meta`（风险等级）、`data`（文本分片）、`done`（结束）

## 常见问题
- 无 API Key：聊天返回 mock 流，属正常行为
- CORS：默认允许 `http://localhost:5173`
- `lunar-python` 安装失败：检查 Python 版本与网络环境
- 时区格式：必须是 IANA 时区，如 `Asia/Shanghai`（可不传，默认北京时间）
- Windows 报 `Invalid timezone: Asia/Shanghai`：安装 `tzdata`（已在 requirements 中）并重启后端

## 风险声明与限制
- 仅做传统文化/娱乐解读，不提供现实决策建议
- 医疗/法律/投资问题会降级处理

## 可扩展说明
- 增强规则引擎：加入十神、旺衰、大运
- 替换 LLM：保持 OpenAI 风格接口即可兼容
- 部署：可用 `uvicorn` 或容器化

## 测试（可选）
- `pytest -q`
