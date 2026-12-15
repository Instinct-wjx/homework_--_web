# 本地环境配置

在项目根目录执行 PowerShell 命令，已有配置请保留本地凭据并按需调整。

```powershell
Copy-Item .env.example/frontend.env.example .env.local
Copy-Item .env.example/backend.env.example backend/.env
```

根目录 `.env.local` 的 `BACKEND_URL` 填写 Next.js 服务实际可访问的后端地址。浏览器继续请求相对路径 `/api`，由 Next.js 代理转发，数据库凭据仅放在后端。

`backend/.env` 的 `PUBLIC_ORIGIN` 填写浏览器访问前端的完整来源，包含协议和端口，不带路径或末尾斜杠。`localhost` 与 `127.0.0.1` 是不同来源。本地统一使用 `http://localhost:3000`，数据库使用真实本地连接串。

分别运行根目录 `npm run dev` 和后端目录 `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`。修改配置后重启对应服务。验证后端 `/api/health`、前端 `/api/health` 和携带 Cookie、Origin、CSRF 令牌的认证请求。

真实 `.env.local`、`backend/.env` 被 Git 忽略。此目录仅保存脱敏模板，可以提交。部署时替换服务地址和数据库凭据，HTTPS 环境启用 `COOKIE_SECURE=true`。
