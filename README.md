# MEYU CITY

MEYU CITY 是一个**政府可控的 AI 城市响应与公共服务能力交付 Web 系统**，按照《MEYU CITY 智慧城市综合项目文档 v1.0》与马来西亚 Whole-of-Government (WoG) 方向设计。

> 本系统不替代政府指挥权或操作系统，而是部署在政府既有架构、平台和法定权责内的高闭环 AI 工作流与城市响应协同平台。

## 快速开始

### 后端

```bash
# 1. 创建虚拟环境并安装依赖
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 2. 启动服务（默认 SQLite，便于本地开发）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 3. 查看 API 文档
open http://localhost:8000/docs
```

### 前端

```bash
cd frontend
source ~/.nvm/nvm.sh && nvm use 22   # 或任意 Node 22+
npm install
npm run dev
# 打开 http://localhost:5173/
```

前端开发服务器已配置代理，所有 `/api` 请求自动转发到 `http://localhost:8000`。

## 默认测试 Token（仅开发环境）

| 角色 | Token |
|------|-------|
| Gov Admin | `gov-admin-token` |
| Staff Operator | `staff-token` |
| Public User | `public-token` |
| Partner User | `partner-token` |
| System | `system-token` |

在请求头中携带：`Authorization: Bearer <token>`

## 项目结构

```
meyu-city/
├── app/                     # FastAPI 后端
│   ├── main.py              # FastAPI 入口
│   ├── database.py          # SQLAlchemy 数据库与 Session
│   ├── models.py            # 核心数据模型
│   ├── schemas.py           # Pydantic 请求/响应模型
│   ├── core/
│   │   ├── auth.py          # 身份与角色权限（可替换为 MyDigital ID）
│   │   ├── audit.py         # 全量审计日志
│   │   └── workflow.py      # 6 阶段生命周期推进
│   └── routers/
│       ├── events.py        # 事件生命周期 API
│       ├── terminals.py     # 4 类终端角色 API
│       └── modules.py       # 6 大业务模块 API
├── frontend/                # React + Vite 前端
│   ├── src/App.jsx          # 四终端统一界面
│   └── vite.config.js       # 开发代理
├── .devin/blueprint.yaml    # Devin 环境蓝图
├── pyproject.toml
└── README.md
```

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `DATABASE_URL` | `sqlite:///./meyu_city.db` | 数据库连接（生产建议 PostgreSQL + PostGIS） |
| `MEYU_SECRET_KEY` | `change-me-in-production` | JWT/会话密钥 |
| `MEYU_DEFAULT_LOCALE` | `ms` | 默认语言（ms/en/zh） |

## 设计原则

1. **政府主导**：政府确定目标、规则、优先级与法定责任。
2. **政府控制**：政府持有数据、密钥、最高权限、模型启停、人工接管与退出权。
3. **批准环境部署**：仅在政府批准并控制的云、数据中心或本地基础设施运行。
4. **本地运营**：本地团队承担长期运行，MEYU 负责建设、培训与升级支持。
5. **兼容既有系统**：优先对接 MyGDX、MyDigital ID 等共享服务，不重复建设。

## 下一步

- 接入 PostgreSQL + PostGIS 以支持地理空间查询
- 替换 `core/auth.py` 中的测试 Token 为政府统一身份认证
- 增加 AI 服务层（分类、摘要、去重、多语言）
- 各模块业务表单与地图组件
- 接入 MyGDX / MyDigital ID / 政府共享服务
