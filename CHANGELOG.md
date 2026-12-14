# 更新日志

本文件记录**面向使用者的变更**（功能、接口、部署方式、破坏性改动）。
每次迭代的详细过程（目标、验证命令、遗留问题）记录在 [`项目文档/迭代记录/`](项目文档/迭代记录/)。

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循语义化版本。

## [1.4.0] - 2026-11-20

以《详细设计 2.0》为准对齐实现：删除设计中不存在的两个接口，其余行为不变。

### 变更（破坏性）
- **删除** `PUT /api/items/{id}/status`（寻物状态推进）：寻物信息不再能标记"已联系/已找回"，仅可通过"关闭"结束
- **删除** `GET /api/system/health`：容器 healthcheck、冒烟脚本与 README 的自检探针改为 `GET /api/categories`
- 端点总数 37 → **35**；单元测试 138 → **132**
- 前端：详情页与个人中心移除"推进"按钮，`api/item.ts` 删除 `advanceItem`

### 其他
- 认领状态文案由"已拒绝"改为"**未通过**"（枚举 + 核验页签 + 文档）
- 三份设计文档替换：`项目设计/详细设计2.0/`、`概要设计说明书2.0.docx`，全部文档内链同步
- 复核记录：[`审查意见/2026-11-20-详细设计2.0与代码差异清单.md`](项目文档/审查意见/2026-11-20-详细设计2.0与代码差异清单.md)

---

## [1.2.1] - 2026-11-20

四张顺序图（图6-3~图6-6）按教材版式重绘：改为 **alt 片段分栏**（正常流程与异常分支各自成框）、消息标签居中于箭头上方、小三角箭头与白底细边激活条；图形内容与接口行为不变。

### 变更
- 图6-3 注册：拆为「学号未被注册 / 学号已注册（1002）」两个分支
- 图6-4 发布与审核：拆为「校验通过 / 校验失败（1001、4004） / 管理员审核」
- 图6-5 留言与消息：拆为「他人留言（通知） / 给自己留言（不通知）」
- 图6-6 数据统计：拆为「管理员正常返回 / 非管理员 2002」
- `.env.example` 的 `APP_VERSION` 对齐 `1.2.1`

---

## [1.2.0] - 2026-11-20

补齐需求阶段的**系统用例图**与设计阶段的 4 张**顺序图**，均提供 draw.io 源文件 + SVG + PNG 三种形式；功能与 v1.1.0 一致。

### 新增
- 需求图：系统用例图（游客 / 学生用户 / 管理员三类角色、17 个用例，含 «include» 与角色继承说明）——[`需求文档/需求分析阶段相关的图/用例图.svg`](需求文档/需求分析阶段相关的图/用例图.svg)（源文件 `用例图.drawio`）
- 设计图：[图6-3 注册时序图](项目设计/详细设计2.0/详细设计阶段相关的图/图6-3-注册时序图.svg)、[图6-4 发布与审核时序图](项目设计/详细设计2.0/详细设计阶段相关的图/图6-4-发布与审核时序图.svg)、[图6-5 留言与消息时序图](项目设计/详细设计2.0/详细设计阶段相关的图/图6-5-留言与消息时序图.svg)、[图6-6 数据统计时序图](项目设计/详细设计2.0/详细设计阶段相关的图/图6-6-数据统计时序图.svg)
- 文档：《需求规格说明书》升 V1.2（新增图 2-1、更新 7.1 配套文档清单）；《用例描述》补用例图指引；《详细设计说明书》新增 6.5~6.8 四节，原"前后端契约约定"顺延为 6.9

### 变更
- `.env.example` 的 `APP_VERSION` 对齐 `1.2.0`
- 需求文档中"用例图（PlantUML）暂缺"条目改为实际文件（draw.io 源文件）

---

## [1.1.0] - 2026-11-19

功能不变，补齐**交付、交接与测试资产**：使用说明书、交付清单、交接说明、模块开发卷宗、程序开发记录、端到端冒烟脚本，并更新类图截图。

### 新增
- 文档：《使用说明书》（[`项目文档/使用说明书.md`](项目文档/使用说明书.md)），按游客 / 学生用户 / 管理员三种角色说明操作步骤、错误码对照与常见问题
- 文档：《交付清单》（[`项目文档/交付清单.md`](项目文档/交付清单.md)）与《交接说明》（[`项目文档/交接说明.md`](项目文档/交接说明.md)），覆盖 FR-01~FR-20 映射、缺口清单、30 分钟上手与集成测试交接
- 文档：《模块开发卷宗》M1~M6（[`项目文档/模块开发卷宗/`](项目文档/模块开发卷宗/README.md)）与《程序开发记录》（[`项目文档/程序开发记录.md`](项目文档/程序开发记录.md)），对应 GB/T 8567 的模块开发卷宗与开发过程记录
- 测试资产：端到端冒烟脚本 [`scripts/smoke-test.ps1`](scripts/smoke-test.ps1)（19 步，含 4 个负向断言，退出码可用于 CI）与免执行策略的 [`smoke-test.cmd`](scripts/smoke-test.cmd)
- 需求图：类图截图更新（[`项目文档/截图/需求图/类图.png`](项目文档/截图/需求图/类图.png)）

### 变更
- `.env.example` 的 `APP_VERSION` 对齐 `1.1.0`
- 文档明确"同一用户对同一物品仅可申请一次认领"（唯一索引 `uk_claim_item_applicant`），纠正此前"被拒后可重申"的错误表述

### 质量
- 后端单元测试保持 **138 个全绿**；CI（后端 `mvn verify` + 前端 `npm run build`）通过
- 冒烟脚本在本地全栈环境 19/19 PASS

---

## [1.0.0] - 2026-11-19

首个功能完整版本：M1~M6 全部落地，FR-01~FR-20 均已实现，138 个单元测试。

### 新增
- 管理后台 M6：`GET /api/admin/items/audit` 待审核列表（默认待审、排除已关闭、带图片与分类）、`PUT /api/admin/items/{id}/audit` 审核（条件更新防重复，驳回必填理由，通知发布者）、分类管理（列表含 itemCount、增改重名 5001、删除被引用 5002）、用户管理（列表含发布数/认领数、启用禁用，不能操作自己与其他管理员）、`GET /api/admin/stats` 数据统计（总数/待审核/已完成认领/归还率 + 分类分布 + 近 30 天趋势）
- 前端：`/admin` 四个页签（审核、分类、用户、统计），统计页使用 ECharts 饼图与折线图，图表独立分包
- 单元测试新增 26 个（AdminService 19 / AdminController 7），合计 138
- 留言与站内消息 M5：`POST /api/comments` 发表留言（通知发布者，自己留言不打扰）、`DELETE /api/comments/{id}` 删除（本人或管理员）、`GET /api/messages` 消息列表（只看自己、可按已读与类型筛选）、`PUT /api/messages/{id}/read` 标记已读（幂等）、`GET /api/messages/unread-count` 未读数
- 前端：详情页留言输入与删除、`/messages` 消息中心（全部/未读/已读筛选、点击已读）、导航栏未读角标（60 秒轮询）
- 单元测试新增 19 个（CommentService 7 / MessageService 7 / Controller 5），合计 112
- 认领与核验 M4：`POST /api/claims` 发起认领（防重复 3003、非本人 3001、仅拾物、未过审 2004，物品进入处理中并通知发布者）、`GET /api/claims` 核验列表（管理员，三表关联，默认待核验）、`PUT /api/claims/{id}/approve` 通过（物品置已完成、其余申请自动拒绝并通知）、`PUT /api/claims/{id}/reject` 拒绝（必填理由，无其他待核验时物品退回进行中）
- 前端：详情页认领弹窗（已申请置灰）、`/admin/claims` 核验页（状态页签/关键词/通过/拒绝）、管理员导航与路由守卫
- 单元测试新增 20 个（ClaimService 15 / ClaimController 5），合计 93
- 失物信息 M2：`POST /api/items` 发布（≤3 图，图片白名单+存在性+未引用校验）、`PUT /api/items/{id}` 编辑（仅进行中，编辑后重新审核）、`PUT /api/items/{id}/close` 关闭（管理员必须填理由，写 `close_reason`，待核验认领自动拒绝）、`PUT /api/items/{id}/status` 寻物状态推进、`POST /api/upload/image` 图片上传（类型/大小/文件头三重校验）
- 浏览检索 M3：`GET /api/items` 列表（类型/分类/状态筛选、关键词搜索且标题命中优先、分页）、`GET /api/items/{id}` 详情（图片、发布者、留言前 10 条、我的认领状态、联系方式按登录态掩码）、`GET /api/categories` 公开分类
- 前端：首页列表（筛选/搜索/卡片/分页）、详情页（图片预览、本人操作）、发布/编辑页（3 图上传）、个人中心发布管理与操作列
- 单元测试新增 31 个（ItemService 20 / FileService 5 / ItemController 6），合计 73
- 个人中心 U1.4~U1.6：`GET/PUT /api/user/profile`、`PUT /api/user/password`、`GET /api/user/{items,claims,comments}`（统一分页结构，列表补齐分类名/封面/认领数/物品标题）
- 前端登录/注册页（`/login`）、个人中心页（`/profile`，5 个页签）、布局与导航；路由守卫按登录态拦截；axios 拦截器自动带 token、401 清登录态并跳转
- 用户认证模块 U1.1~U1.3：`POST /api/auth/register`、`POST /api/auth/login`（JWT，12 小时）、`POST /api/auth/logout`
- 公共基座：`Result`/`ResultCode`（21 个业务码 + HTTP 映射）、`BusinessException`、全局异常处理按错误码返回
- JWT 鉴权拦截器：校验签名/有效期 + 查库校验禁用状态，写入 ThreadLocal；`SecurityUtil` 提供当前用户
- `DataInitializer` 启动时幂等创建管理员（口令来自 `ADMIN_INIT_PASSWORD`）
- 单元测试 24 个：注册/登录/退出/拦截器/JWT/接口校验

### 变更（需注意）
- **破坏性**：`ApiResponse` 已替换为 `Result`，成功码 `200`（对齐《API接口详细规格》1.2），错误码为 1xxx~9999，HTTP 状态按类型返回
- **破坏性**：数据库名改为 `lost_found`、排序规则 `utf8mb4_general_ci`；`db/init/01-schema.sql` 直接同步《详细设计》的 `lost_found.sql`，删除重复的 `02-seed.sql`
- `lost_item` 新增 `close_reason`（关闭/下架理由，管理员必填），`phone` 放宽为 5~20 位联系方式
- 新增接口：`PUT /api/items/{id}/status`（寻物状态推进）、`GET /api/categories`（公开分类）
- 统计趋势默认改为 30 天（对齐 FR-20）；待审核数排除已关闭信息；消息改为事务提交后推送
- 编辑限制收紧为「仅进行中可编辑」；图片 URL 增加白名单、存在性与未引用校验
- compose 新增 `clf-uploads` 卷与 `ADMIN_INIT_PASSWORD`；nginx 反代 `/uploads`

### 文档 / 设计
- 修复 P2 的 14 条文档一致性问题（O-15~O-28）：ER 留言联系改为 M:N 并补图示说明、需求书升 V1.1（路径/Node 20+/`close_reason`）、认领自己统一 3001、核验文案更正、关闭与核验时给被自动拒绝的申请人补通知、`message.type` 去默认值、`user`/`claim` 补 `updated_at`、删除 Redis 浏览量表述、Mapper 与 Controller 表述修正、`checkClaim` 签名统一、用例图引用改为真实路径
- 审查需求分析阶段全部材料（需求书、用例描述、ER 图与关系模式、状态转换图 2 张、类图）与概要设计说明书 V1.0，输出 [审查意见](项目文档/审查意见/2026-11-17-需求与概要设计审查.md)：6 个阻塞项（响应码冲突、寻物无完成路径、状态耦合、关闭理由缺字段、分类接口缺失、图片路径未定）、6 个待确认、12 个一致性项
- 《可行性分析报告》补第 7 章「可行性实测记录」，版本升 V1.1：把立项阶段的定性判断换成 v0.1.0 实测数据（构建耗时、镜像体积、已识别风险）
- 需求分析阶段 4 张图渲染为 PNG，便于评审查阅：`项目文档/截图/需求图/`
- 审查详细设计第一版（说明书 1890 行、API 规格 835 行、建库脚本、21 张图），输出 [详细设计审查](项目文档/审查意见/2026-11-19-详细设计审查.md)：7 个阻塞项、5 个待确认、14 个一致性项
- 新增 [待定与待解决问题总清单](项目文档/审查意见/2026-11-19-待定与待解决问题总清单.md)：合并三轮审查为 P0 8 条 / P1 6 条 / P2 14 条，附已关闭 12 条与评审会 8 个决策点
- 详细设计材料入库：`项目设计/详细设计2.0/`（说明书、API 规格、`lost_found.sql`、21 张图）

---

## [0.1.0] - 2026-11-12

首个可部署版本：**开发环境基座 + 需求解读**，无业务功能。

### 新增
- 后端骨架（Spring Boot 3.5.9 / JDK 17）：统一响应体 `ApiResponse`、全局异常处理、跨域配置、健康检查 `GET /api/system/health`（含数据库连通性）
- 前端骨架（Vue 3 + Element Plus + Vite 6 + TypeScript）：环境自检首页，展示后端与数据库状态、模块清单、环境速查
- 数据库基线：7 张表（user / category / lost_item / item_image / claim / comment / message）+ 6 个分类种子数据，`utf8mb4`，时区 +08:00
- Docker Compose 三环境编排：`mysql`（3307）、`backend`（8080）、`frontend`（80）；`docker compose --profile full up -d --build` 一键起全栈
- 后端 Dockerfile（多阶段构建）、前端 Dockerfile（Node 构建 → nginx 托管）、nginx 反向代理 `/api` 与 `/health`
- 容器内 Maven 使用阿里云镜像配置 `backend/maven-settings.xml`
- 单元测试基座：JUnit 5 + Mockito + MockMvc 切片测试（健康检查正常 / 数据库降级两条路径）
- 覆盖率：JaCoCo，`mvn verify` 生成 `backend/target/site/jacoco/index.html`
- CI：GitHub Actions（后端 `mvn verify` + 上传覆盖率、前端类型检查与构建）
- 工程规范：`.gitignore`、`.editorconfig`、`.env.example`、`docker/README.md`
- 文档：需求规格说明书（V1.0 归档）、需求理解与工程方案（含 12 个待设计确认问题 Q1~Q12）、进度快照、迭代记录

### 修复
- 工程目录含中文导致 `docker compose` 项目名为空 → 显式 `name: clf`
- 工程目录含中文导致 JaCoCo 写不出 exec 数据 → 数据文件改到 `${java.io.tmpdir}`
- `vite build` 因系统临时目录限制报 esbuild `Access is denied` → 构建时 `TEMP/TMP` 指向项目内 `.tmp`

### 备注
- 服务端不含任何业务接口，仅环境自检；业务代码待《详细设计 / 接口文档》评审后开始。
- 首次部署需 5 个基础镜像，Docker Hub 直连可能超时，可用镜像站拉取后 `docker tag` 回官方名（见 README）。

[Unreleased]: https://github.com/shensuhuaming/campus-lost-found/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/shensuhuaming/campus-lost-found/releases/tag/v0.1.0
