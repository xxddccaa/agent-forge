## 工程习惯（TypeScript 前端 / 全栈 Web）

- **工具链与版本**：TypeScript 必须开启严格模式（`"strict": true`，避免随意写 `any`），包管理用 `pnpm`，边界校验用 `Zod`；落盘前核对最新稳定版本（截至 2026-11：React 19.3、Vite 8、Tailwind CSS 4、Next.js 16 LTS、Node.js 26 LTS）。
- **按场景选存储**：多人并发的云端 Web SaaS 优先 **PostgreSQL**（Drizzle ORM 或 Prisma + 显式 SQL 迁移 + 本地 `docker-compose.yml`）；单机自托管或本地桌面端（Tauri / Electron）优先 **SQLite（WAL 模式）**。
- **安全底线**：所有写操作和受保护数据查询必须在服务端校验登录态与权限；绝不把服务端密钥打包进前端代码。
- **自动化验证**：从工程骨架阶段就跑通类型检查、代码规范检查和核心路径测试（Vitest + 关键流程 Playwright）。
