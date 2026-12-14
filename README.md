# 校园失物招领系统 (Campus Lost & Found)

> 软件工程综合实践 · 7 人小组项目
> 覆盖「发布 → 审核 → 检索 → 认领 → 核验 → 归还」全流程的校园失物招领 Web 系统

**当前版本 `v1.4.0`**：M1~M6 全部完成（FR-01~FR-20），后端 **132 个单元测试全绿**，端到端冒烟 **19 步全 PASS**，CI 与 Release 自动发布。

---

## 一、技术栈

| 层 | 技术 | 版本 |
|---|---|---|
| 后端 | Spring Boot + Java | 3.5.9 / **JDK 17** |
| 持久层 | MyBatis-Plus + MySQL | 3.5.9 / 8.0 |
| 鉴权 | JWT（HS256，12h）+ BCrypt | jjwt 0.12.6 |
| 前端 | Vue 3 + Element Plus + Vite + TypeScript | Vue 3.5 / Vite 6 |
| 图表 | ECharts（后台统计，独立分包） | 5.x |
| 容器 | Docker Compose（MySQL 3307 / 后端 8080 / 前端 80） | v2 |
| 测试 | JUnit 5 + Mockito + MockMvc + JaCoCo | — |

---

## 二、快速开始

### 1. 测试同学 / 一键部署（推荐）

```bash
cp .env.example .env                 # 确认 MYSQL_DATABASE=lost_found
docker compose --profile full up -d --build
docker compose --profile full ps     # backend 应为 healthy
```

访问：前端 <http://localhost>，后台 <http://localhost/admin>，自检接口 <http://localhost:8080/api/categories>。

**默认账号**：`admin / Admin@123`（首次启动创建，可用 `ADMIN_INIT_PASSWORD` 覆盖）；
演示学生账号见[使用说明书 §1.3](项目文档/使用说明书.md)。

**冒烟测试（19 步，含负向断言）**：

```bash
scripts\smoke-test.cmd               # Windows（已绕过执行策略）
# 或：powershell -NoProfile -ExecutionPolicy Bypass -File scripts/smoke-test.ps1
```

停止与重置：

```bash
docker compose --profile full stop       # 停止，保留数据
docker compose --profile full down -v    # 彻底重置（删除数据卷，重跑 db/init）
```

> **镜像拉取慢**：可先用镜像站拉取再打回官方标签（`docker.m.daocloud.io/library/mysql:8.0` → `mysql:8.0` 等）。
> 需要的基础镜像：`mysql:8.0`、`eclipse-temurin:17-jre`、`maven:3.9-eclipse-temurin-17`、`node:22-alpine`、`nginx:1.27-alpine`。

### 2. 后端开发

1. IDEA 打开 `backend/pom.xml`，**Project SDK 选 JDK 17**（本机默认 `JAVA_HOME` 可能是 21）；
2. 只起数据库：`docker compose up -d mysql`；
3. 运行 `LostFoundApplication`，连接 `localhost:3307`（`clf / change-me`）；
4. 测试：`mvn -B test`；覆盖率：`mvn -B verify` → `backend/target/site/jacoco/index.html`。

> 本机 Maven 本地仓库只读时加 `-Dmaven.repo.local=%USERPROFILE%\.m2\repository`。

### 3. 前端开发

```bash
cd frontend && npm install && npm run dev    # http://localhost:5173，/api 代理到 8080
npm run build                                 # vue-tsc 严格检查 + 产物
```

---

## 三、目录结构

```
campus-lost-found/
├─ backend/                     # Spring Boot 后端（10 个 controller / 8 个 service / 7 个 mapper）
│  ├─ src/main/java/com/campus/lostfound/
│  │  ├─ controller/            # Auth/User/Item/Upload/Category/Claim/Comment/Message/Admin/System
│  │  ├─ service/impl/          # 业务实现（状态机、权限、消息推送）
│  │  ├─ mapper/                # MyBatis-Plus + 少量关联查询
│  │  ├─ security/              # JwtUtil、JwtInterceptor、SecurityUtil
│  │  └─ common/ config/        # 统一响应、异常、分页、CORS、Jackson
│  └─ src/test/java/            # 17 个测试类 / 132 个用例
├─ frontend/src/                # Vue 3：api/、views/（9 页）、stores/、router/
├─ db/init/01-schema.sql        # 7 张表 + 6 条分类种子（容器首启执行）
├─ scripts/smoke-test.*         # 端到端冒烟（19 步）
├─ docker-compose.yml           # 项目名 clf；卷 clf-mysql-data、clf-uploads
├─ .github/workflows/           # ci.yml（构建+单测）、release.yml（v* 标签自动发版）
├─ 需求文档/                     # 需求规格说明书 V1.2、用例描述、ER 图、用例图、状态图、类图
├─ 项目设计/                     # 概要设计、详细设计（含 6 张顺序图）、API 规格、建库脚本
└─ 项目文档/                     # 使用说明书、交付清单、交接说明、模块开发卷宗、程序开发记录、
                                # 迭代记录（10 篇）、审查意见（4 份）、进度快照、截图
```

---

## 四、开发规范

### Git 分支与留痕

| 分支 | 用途 |
|---|---|
| `main` | 可发布版本（只接受 PR / `--no-ff` 合并） |
| `feature/<模块>-<简述>` | 功能开发 |
| `fix/<问题>` / `docs/<主题>` | 缺陷修复 / 文档 |

提交信息：`feat(item): 发布信息接口` / `fix(claim): 修复重复申请`。

三层留痕：**提交级**（commit + PR 模板）→ **迭代级**（`项目文档/迭代记录/`）→ **版本级**（`CHANGELOG.md`）；
每个 `v*` 标签由 `.github/workflows/release.yml` 自动创建 Release，正文取 `.github/release-notes/<tag>.md`。

### 接口约定

```json
{ "code": 200, "message": "success", "data": {} }
```

成功码 **200**；错误码分段：`1xxx` 参数/账号、`2xxx` 认证与状态、`3xxx` 认领、`4xxx` 文件、`5xxx` 分类、`9999` 系统。
分页结构：`{ total, page, size, pages, records }`；时间格式统一 `yyyy-MM-dd HH:mm:ss`。
权威定义见[API 接口详细规格](项目设计/详细设计2.0/接口/API接口详细规格.md)。

### 单元测试约定

- 每个 Service 方法覆盖正常 / 边界 / 异常；状态机与核验分支必须完整覆盖；
- 测试类 `<被测类>Test`，方法用中文 `@DisplayName` 描述业务含义；
- CI 每次 push 跑 `mvn -B verify` + 前端 `npm run build`。

---

## 五、功能与接口一览（v1.3.0）

| 模块 | 主要能力 | 接口前缀 |
|---|---|---|
| 用户与认证 | 注册、登录（JWT 12h）、退出、资料、改密、我的三列表 | `/api/auth/*`、`/api/user/*` |
| 失物信息 | 发布（≤3 图）、编辑、关闭、图片上传 | `/api/items`、`/api/upload/image` |
| 浏览检索 | 列表筛选、关键词搜索（标题优先）、详情（联系方式脱敏） | `/api/items`、`/api/categories` |
| 认领核验 | 发起认领、管理员核验（通过/拒绝，其余申请自动拒绝） | `/api/claims/*` |
| 留言消息 | 留言、删除、消息列表、已读、未读数 | `/api/comments`、`/api/messages/*` |
| 管理后台 | 信息审核、分类管理、用户管理（禁用即时生效）、数据统计 | `/api/admin/*` |

共 **35 个 HTTP 端点**（按详细设计 2.0 对齐：不含关闭寻物与系统健康检查）；每次请求经 `JwtInterceptor` 校验签名、过期与账号状态。

**图形材料**（均可编辑，含 `.drawio` + `.svg` + `.png`）：
需求阶段——[用例图](需求文档/需求分析阶段相关的图/用例图.svg)、[ER 图](需求文档/需求分析阶段相关的图/ER图.svg)、[类图](需求文档/需求分析阶段相关的图/类图.svg)、[状态转换图](需求文档/需求分析阶段相关的图/状态转换图.svg)；
设计阶段——[6 张时序图](项目设计/详细设计2.0/详细设计阶段相关的图/)（登录鉴权、认领核验、注册、发布与审核、留言与消息、数据统计）。

---

## 六、文档索引

| 文档 | 说明 |
|---|---|
| [CHANGELOG.md](CHANGELOG.md) | 版本级变更日志（v0.1.0 → v1.3.0） |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 分支、提交、PR、留痕规范 |
| [项目文档/使用说明书.md](项目文档/使用说明书.md) | 按游客 / 学生 / 管理员三角色的操作手册、错误码、FAQ |
| [项目文档/交付清单.md](项目文档/交付清单.md) | 交付物清单、FR-01~FR-20 覆盖映射、尚未完成的缺口 |
| [项目文档/交接说明.md](项目文档/交接说明.md) | 30 分钟上手、改动路径、集成测试专项、排错表 |
| [项目文档/模块开发卷宗/](项目文档/模块开发卷宗/README.md) | M1~M6 模块卷宗（任务/设计/程序清单/单测/遗留） |
| [项目文档/程序开发记录.md](项目文档/程序开发记录.md) | 开发日志、提交索引、环境问题台账、关键决策 |
| [项目文档/审查意见/](项目文档/审查意见/) | 需求与概要设计、详细设计、需求变更后全量复核 |
| [项目文档/迭代记录/](项目文档/迭代记录/) | 10 篇迭代记录（目标/变更/验证/遗留/回滚） |
| [项目文档/进度快照.md](项目文档/进度快照.md) | 当前状态、恢复步骤与本机已知坑 |
| [需求文档/文档说明/需求规格说明书.md](需求文档/文档说明/需求规格说明书.md) | 需求分析组 V1.2 |
| [项目设计/详细设计2.0/详细设计说明书.md](项目设计/详细设计2.0/详细设计说明书.md) | 详细设计（含 6 张顺序图与实现要点） |
| [API 接口详细规格](项目设计/详细设计2.0/接口/API接口详细规格.md) | 请求/响应/错误码权威定义 |
| [docker/README.md](docker/README.md) | 容器环境、端口、排错 |

---

## 七、已知限制

- 同一用户对同一物品**只能申请一次**认领（唯一索引），被拒后需联系管理员或关注其他信息；
- 无密码找回；JWT 无主动吊销（改密后前端强制登出）；
- 上传接口未限制单用户每日张数（发布侧已限 3 张）；
- 管理后台无操作审计日志；性能（NFR-01）、Safari/Firefox 兼容性（NFR-04）、UI 端到端自动化尚未验证。

详见[交付清单 §6](项目文档/交付清单.md)。
