# MEYU CITY 架构说明

本文档将《MEYU CITY 智慧城市综合项目文档 v1.0》映射到当前代码骨架。

## 1. 共同底座共享能力（代码映射）

| 文档能力 | 代码位置 | 说明 |
|----------|----------|------|
| 城市事件标准层 | `app/models.py`：`Event`, `EventType`, `LifecycleStage` | 统一事件类型、优先级、责任单位、状态 |
| 数据与接口层 | `app/database.py` + `app/routers/modules.py` | 提供标准化 REST API，预留 GIS/IoT/CCTV 接口 |
| AI 理解层 | `app/routers/events.py`：`/understand` | AI 摘要、分类、去重、影响范围（人工可修改） |
| 工作流与协同层 | `app/core/workflow.py` | 6 阶段生命周期推进、派单、升级、SLA |
| 权限与治理层 | `app/core/auth.py` + `app/models.py`：`User`, `Role` | RBAC、人工确认、审计、模型启停权限 |
| 公众反馈层 | `app/routers/terminals.py`：`/public/*` + `Feedback` | 进度通知、居民确认、申诉、满意度 |
| 分析与复盘层 | `app/routers/modules.py`：`/{module}/analytics` + `/review` | 重复事件、区域压力、SLA、SOP 改进 |

## 2. 6 阶段事件生命周期闭环

```
01_discovered  ->  02_understood  ->  03_authorized  ->  04_action  ->  05_feedback  ->  06_review
```

- **01 发现**：`POST /api/v1/events/discover`
- **02 理解**：`POST /api/v1/events/{id}/understand`
- **03 授权**：`POST /api/v1/events/{id}/authorize`
- **04 行动**：`POST /api/v1/events/{id}/action`
- **05 反馈**：`POST /api/v1/events/{id}/feedback`
- **06 复盘**：`POST /api/v1/events/{id}/review`

## 3. 四类终端角色 API

| 终端 | 路由前缀 | 核心能力 |
|------|----------|----------|
| 政府管理端 | `/api/v1/gov-admin/*` | 城市态势、事件优先级、部门绩效、审计 |
| 工作人员端 | `/api/v1/staff/*` | 任务接收、AI 摘要与 SOP 建议、完成交接 |
| 居民/游客端 | `/api/v1/public/*` | 多语言上报、进度查询、满意度反馈 |
| 合作机构端 | `/api/v1/partner/*` | 资源状态更新、协同 |

## 4. 六大业务模块

| 模块 | 枚举值 | 入口 |
|------|--------|------|
| MODULE 01 区域治理与公共设施 | `area_governance` | `GET /api/v1/modules/area_governance/*` |
| MODULE 02 城市级智慧停车 | `parking` | `GET /api/v1/modules/parking/*` |
| MODULE 03 公共安全与应急 | `public_safety` | `GET /api/v1/modules/public_safety/*` |
| MODULE 04 智慧道路与交通 | `smart_roads` | `GET /api/v1/modules/smart_roads/*` |
| MODULE 05 AI 政务与城市服务 | `gov_services` | `GET /api/v1/modules/gov_services/*` |
| MODULE 06 宗教活动与多元文化 | `religious_multicultural` | `GET /api/v1/modules/religious_multicultural/*` |

## 5. 安全与政府控制

- 数据主权：数据库 URL 与密钥通过环境变量控制，默认 SQLite 仅用于开发。
- 审计：所有关键操作通过 `app/core/audit.py` 写入 `audit_logs`。
- 角色权限：FastAPI 依赖 `require_role` 确保高风险操作（授权、复盘）仅 Gov Admin / Staff 可执行。
- 人工确认：`Event.human_confirmed` 与 `authorized` 阶段强制要求人工确认。
- 政府可控：最高权限、模型启停、数据导出与退出机制将在后续版本通过管理端实现。
