# bazi-web

传统文化与娱乐解读应用，包含八字排盘 + 规则引擎 + LLM 润色。
本项目以“可运行 MVP + 结构清晰”为目标，不包含十神/大运等高级命理功能。

## 技术栈
- Frontend: React + Vite + TypeScript
- Backend: FastAPI + lunar-python + httpx

## 目录结构
```
bazi-web/
  backend/
    app/
      main.py
      api/
        bazi.py
        chat.py
      core/
        bazi_calc.py
        rules_engine.py
        prompts.py
        llm_client.py
        safety.py
      data/
        rules.json
    tests/
    requirements.txt
    .env.example
    README.md
  frontend/
    src/
    package.json
    vite.config.ts
    tsconfig.json
    index.html
    README.md
```

## 启动步骤（本地）
1. 克隆项目：`git clone <your_repo>`
2. 后端：
   - `cd bazi-web\backend`
   - `python -m venv .venv`
   - `\.venv\Scripts\activate`
   - `pip install -r requirements.txt`
   - `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
3. 前端：
   - `cd bazi-web\frontend`
   - `npm install`（PowerShell 可用 `npm.cmd install`）
   - `npm run dev`
4. 打开 `http://localhost:5173`

## 测试（可选）
- `cd bazi-web\\backend`
- `pytest -q`

## 环境变量
- `LLM_API_KEY`：未设置时，聊天接口返回本地 mock 流
- `LLM_MODEL`：默认 `gpt-4o-mini`
- `LLM_BASE_URL`：默认 `https://api.openai.com/v1`
- `LLM_USE_CHAT_COMPLETIONS`：设置为 `true` 使用 Chat Completions

## API 简述
- `GET /health`：健康检查 + LLM 配置状态
- `POST /api/bazi/calc`：八字排盘 + 规则引擎 skeleton
- `POST /api/chat/stream`：SSE 流式聊天（meta/data/done）

## 常见问题
- 未配置 `LLM_API_KEY`：聊天会返回 mock 输出
- CORS：前端默认 `http://localhost:5173`，后端已放行
- `lunar-python` 安装失败：确认 Python 版本与网络环境
- 时区：可不传，默认 `Asia/Shanghai`（北京时间，UTC+8）

## 风险声明与限制
- 仅用于传统文化与娱乐解读，不构成现实决策依据
- 不提供医疗/法律/投资等高风险专业建议

## 可扩展方向
- 八字：补充十神、旺衰、大运计算
- 规则引擎：更细粒度主题与权重
- LLM：替换兼容 OpenAI 风格接口的任意提供商
- 部署：本地/云端可用 `uvicorn` 或容器化运行
