# yty-notes

个人笔记与项目记录。围绕 **数据库运维（MySQL / Oracle / MongoDB / Redis / Greenplum）**、**监控告警（Grafana / Prometheus）**、**消息中间件（Kafka）**、**系统与平台治理**、**金融投资**、**AI Agent（MCP 服务）** 几条线，沉淀可复用的方法、命令与踩坑复盘。

主体是可直接对照执行的文档；`mcp&skill/mcp/` 下另有六个 MCP 的脱敏源码存档，可本地跑离线自检，但开箱不能直接连库（配置需自行补全）。`mcp&skill/skill/` 下是可复用的 Skill 包。

## 目录结构

```
yty-notes/
├── 学习文档/   概念梳理与工具速查
├── 安装教程/   环境搭建的完整步骤
├── 项目经历/   生产环境项目复盘（背景 → 需求 → 方案 → 成果）
├── mcp&skill/  MCP 服务功能说明 + 脱敏源码存档 + 可复用 Skill 包
│   ├── mcp/
│   │   ├── README.md              工具集总览与共同设计取舍
│   │   ├── dba-read-mcp/          只读查询（9 个工具）
│   │   ├── sql-review-ddl-mcp/    DDL 审查（8 个工具）
│   │   ├── sql-review-dml-mcp/    DML 审查（4 个工具）
│   │   ├── sql-executor-mcp/      DDL/DML 执行（5 个工具）
│   │   ├── mongodb-read-mcp/      MongoDB 只读查询与巡检（13 个工具）
│   │   └── redis-read-mcp/        Redis 只读排查（11 个工具）
│   └── skill/
│       └── bilibili将视频转为md文档的skill/   B 站视频转 Markdown 学习笔记的 Skill
├── 金融投资/   行为金融、指数回测、资产配置
└── 参考规范/   MCP 编写规范、可复用脚本模板、运维操作流程
```

`mcp&skill/mcp/` 每个 MCP 子目录的形态一致：一份 `<名称> 功能说明.md` 讲设计，一个代码包（如 `dba-read-mcp/dba-read-mcp/`、`mongodb-read-mcp/mongodb-ro-mcp/`）放 `src/`、`config/`、`scripts/`。SQL 审查类包另有 `standards/` 规则文档，MongoDB / Redis 包另有 `deploy/` 部署脚本与 systemd 模板。`mcp&skill/skill/` 下放独立 Skill 包。

## 内容索引

### 学习文档

| 文档 | 讲什么 |
| --- | --- |
| **数据库** | |
| [MySQL联合索引速查](学习文档/MySQL联合索引速查.md) | 一页决策卡 + 最左前缀法则：触发条件、失效案例、字段顺序怎么定、建完怎么验 |
| [Redis学习文档](学习文档/Redis学习文档.md) | 有 MySQL/MongoDB 背景即可读：键值模型、读写、过期淘汰、持久化、事务与 Lua、什么时候不该用、5/6/7 版本差异 |
| [Greenplum集群学习文档](学习文档/Greenplum集群学习文档.md) | GP 原理（与 MySQL/Oracle 的差别、7 个名词、一条 SQL 怎么跑）→ 示例拓扑与分片分布 → 启停三步与验证 |
| **运维工具** | |
| [Ansible学习文档](学习文档/Ansible学习文档.md) | 零基础建认知：核心概念速查、两个真实 playbook 场景（SSH 公钥推送+白名单加固、硬件信息批采）、常见坑 |
| [Grafana大盘绘制与告警设计](学习文档/Grafana大盘绘制与告警设计.md) | 大盘怎么画、告警怎么设；PromQL 写法与时段阈值的真实踩坑 |
| [Kafka学习文档](学习文档/Kafka学习文档.md) | 消费延迟（Lag）认知：Kafka 是什么、Lag 是什么、表重建为何积压十几万条、其他易积压操作、延迟过大的影响 |
| **通用** | |
| [MCP学习文档](学习文档/MCP学习文档.md) | MCP 速查：三个角色、消息格式、工具八要素、八个坑 |
| [Linux服务器常用命令手册](学习文档/Linux服务器常用命令手册.md) | 运维 / DBA 命令分类速查：远程传输、systemd、进程资源、网络端口、防火墙、文本处理、磁盘、定时任务、Docker、数据库 |

### 安装教程

| 文档 | 讲什么 |
| --- | --- |
| [MySQL-8.4.10-二进制服务器部署教程](安装教程/MySQL-8.4.10-二进制服务器部署教程.md) | CentOS 7 上用二进制包部署 MySQL 8.4.10：目录规划、my.cnf、初始化、systemd、报错汇总 |
| [mysqld_exporter部署操作文档](安装教程/mysqld_exporter部署操作文档.md) | v0.15.1 采集器部署：安装、建监控用户、配置文件、启动验证、systemd 托管、Prometheus 抓取、常见问题 |
| [DeepSeek-Harness-本地部署与使用教程](安装教程/DeepSeek-Harness-本地部署与使用教程.md) | DSH 本地安装、API Key 配置、开机自启、插件管理 |

### 项目经历

| 文档 | 讲什么 |
| --- | --- |
| [MySQL大表归档](项目经历/MySQL大表归档.md) | 大表历史数据归档：分批方案、六步 SOP、pt-osc 重建、成败判定与维护手册 |
| [MySQL全表扫描诊断与索引优化](项目经历/MySQL全表扫描诊断与索引优化.md) | 百万~千万级业务表实战：三分钟定位法、全表扫描八大类型、联合索引设计规范、两个顺序陷阱、索引解决不了的情况 |
| [数据库备份失败排查与整改](项目经历/数据库备份失败排查与整改.md) | 从"备份失败无人发现"到闭环整改：多源交叉验证排查法 + 六项脚本改造 |
| [生产环境备份清理与自动告警](项目经历/生产环境备份清理与自动告警.md) | Oracle 备份保留策略治理与主机监控建设；生产删除类操作的安全方法论 |
| [Outline升级项目记录](项目经历/Outline升级项目记录.md) | 0.87.3 → 1.12 升级：只换镜像不动组件，备份演练、双库+附件迁移与回滚预案 |
| [服务端口访问收敛-systemd白名单](项目经历/服务端口访问收敛-systemd白名单.md) | 用 systemd `IPAddressAllow` 把服务访问收敛到只允许网关 |
| [CPU飙升排查SOP](项目经历/CPU飙升排查SOP.md) | 告警指向 MySQL 但根因是 cron 采集脚本：从现象到因果链的定位路径，可直接照做 |
| [夜间告警汇总邮件自动化](项目经历/夜间告警汇总邮件自动化.md) | 旁路只读取数 + 定时汇总发信：夜间告警从"命中即发"改为"工作日一封" |

### mcp&skill

| 文档 | 讲什么 |
| --- | --- |
| [MCP 工具集总览](mcp&skill/mcp/README.md) | 六个数据库 MCP 的职责分工（MySQL 线：只读查询 → 规范审查 → 写操作执行；MongoDB / Redis 线：只读摸底）与共同设计取舍 |
| [线下只读MySQL MCP](mcp&skill/mcp/dba-read-mcp/线下只读MySQL%20MCP.md) | 只读 MySQL 能力接入 AgentSpec 体系：身份平台发证 → 受管网关验票转发 → MCP 执行 |
| [SQL Executor MCP 功能说明](mcp&skill/mcp/sql-executor-mcp/SQL%20Executor%20MCP%20功能说明.md) | 执行类 MCP：服务边界、5 个工具、判定模型、执行机制与安全设计 |
| [SQL Review DDL MCP 功能说明](mcp&skill/mcp/sql-review-ddl-mcp/SQL%20Review%20DDL%20MCP%20功能说明.md) | DDL 审核 MCP：8 个工具、四态判定、设计要点与已知边界 |
| [SQL Review DML MCP 功能说明](mcp&skill/mcp/sql-review-dml-mcp/SQL%20Review%20DML%20MCP%20功能说明.md) | DML 审核 MCP：4 个工具、三态判定、典型调用流程 |
| [MongoDB Read MCP 功能说明](mcp&skill/mcp/mongodb-read-mcp/MongoDB%20Read%20MCP%20功能说明.md) | MongoDB 只读 MCP：13 个工具、算子递归黑名单、副本集与慢操作巡检 |
| [Redis Read MCP 功能说明](mcp&skill/mcp/redis-read-mcp/Redis%20Read%20MCP%20功能说明.md) | Redis 只读 MCP：11 个工具、只读边界为何只能落在代码里、Predixy 白名单与兼容坑 |
| [bilibili-video-to-md](mcp&skill/skill/bilibili将视频转为md文档的skill/bilibili-video-to-md/README.md) | B 站视频转 Markdown 学习笔记的 Skill：如何用、API 速查与踩坑 |

### 参考规范

| 文档 | 讲什么 |
| --- | --- |
| [MCP编写规范](参考规范/MCP编写规范.md) | 从 3 个真实 MCP 归纳：标准目录结构、7 条设计经验、写新 MCP 前的 5 个问题清单、命名与版本约定、常见坑 |
| [大表归档脚本编写模板](参考规范/大表归档脚本编写模板.md) | PUB 集群三步脚本速查：全量归档、表重建、每日增量各自的脚本与定时拉起方式，附闭环验收 |
| [虚拟机磁盘扩容操作流程](参考规范/虚拟机磁盘扩容操作流程.md) | 归档数据库磁盘扩容（DBA 侧）：场景、前置检查、扩容步骤、验证与回滚 |

### 金融投资

| 文档 | 讲什么 |
| --- | --- |
| [为什么总抄底在半山腰-学习笔记](金融投资/为什么总抄底在半山腰-学习笔记.md) | 价格行为「投降反转」：识别真底部的形态、假底的常见伪装、投降反转的可交易特征 |
| [定投真的能穿越牛熊吗-学习笔记](金融投资/定投真的能穿越牛熊吗-学习笔记.md) | 7 个指数 40 年数据回测：定投在不同周期、不同市场形态下的胜率与收益 |
| [红利指数-学习笔记](金融投资/红利指数-学习笔记.md) | 红利指数为何长期跑赢主动基金、投资者却很少直接买；背后的行为金融学原因 |
| [资产再平衡怎么调仓-学习笔记](金融投资/资产再平衡怎么调仓-学习笔记.md) | 再平衡的三种策略（恒定权重 / 固定区间 / 时间窗口）、调仓频率、再平衡与再平衡 vs 不调仓的长期收益对比 |

## 阅读约定

- **全部文档已脱敏**：主机名、IP、域名、账号、工单号、看板 UID 等均为 `10.x.x.x`、`grafana.example.com` 这类占位符；方法论和技术结论不受影响。
- **项目类文档结构统一**：背景与需求 → 方案设计 → 实施与验证 → 成果与经验，附关键命令和排障清单。
- 文中代码块可直接对照自己的环境执行，**执行前先看该节的前置检查**。
- **mcp&skill/mcp 的源码**是脱敏存档：目录结构和规则逻辑完整，但 `config/` 里的地址与凭据是占位值，需替换后才能真正连库。

## 维护

- 新增文档按主题放入对应目录，文件名用中文标题，首行写 `# 标题`。
- 单篇控制在"能独立看懂"的粒度：一篇讲清一个问题，不追求大而全。
- 提交信息说明"改了什么"，例：`新增 systemd 端口收敛记录`、`更新 Grafana 时段阈值写法`。
