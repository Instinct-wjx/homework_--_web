# FastAPI 评论后端

使用独立的 `.venv`，依赖及锁文件由 uv 管理。在本目录运行命令。

1. `uv sync`
2. 将根目录 `.env.example/backend.env.example` 复制为 `backend/.env`，填写本地 PostgreSQL 连接和 ADMIN_USERNAME。自行创建专用数据库和具有迁移权限的账号，勿使用生产超级用户。
3. `uv run alembic upgrade head`
4. `uv run python -m app.create_admin`，在终端安全输入作者密码。
5. `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`

前端通过 `/api` 同源代理访问后端。正式部署配置 PUBLIC_ORIGIN 与 HTTPS Cookie，迁移前备份数据库。

`uv run pytest` 使用内存 SQLite 隔离测试，不能替代真实 PostgreSQL 的连接、迁移和并发验证。数据库不会在应用启动时自动建表。

访客清除 Cookie 会失去原评论的管理身份。删除主评论同时删除回复。登录会轮换令牌，会话存储令牌哈希。登录与会话创建按来源限流，评论按访客限流；代理部署需要可信代理与限流配置。当前无验证码，公开上线前需评估垃圾评论防护。
