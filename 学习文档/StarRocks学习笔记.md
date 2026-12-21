# StarRocks 零基础学习笔记

> 适合第一次接触 StarRocks 的 DBA 实习生快速理解。示例环境：3 个 FE + 3 个 BE。

## 1. 一句话理解

**StarRocks（SR）是一个开源的 MPP 分析型数据库（OLAP 数据仓库）**，用 SQL 对海量数据做统计、报表和多维分析。

它兼容 MySQL 协议，可以用 MySQL 客户端连接，但**不是 MySQL 的替代品**，也不是高并发交易业务库。

- MySQL：擅长“下单、改单、查一条订单”——OLTP 交易；
- StarRocks：擅长“扫几亿行，按日期、地区汇总销售额”——OLAP 分析。

## 2. 集群角色：FE 主备和 BE 数据节点是什么关系

```text
                 MySQL 客户端 / BI 报表
                          |
              FE 集群（管元数据、解析 SQL、调度）
          172.16.2.30（主 FE）
          172.16.2.27 / 172.16.2.28（备 FE）
                          |
        +-----------------+-----------------+
        |                 |                 |
   BE-04 .26        BE-05 .36        BE-06 .37
   数据存储 + 计算   数据存储 + 计算   数据存储 + 计算
```

### FE（Frontend）：大脑

负责：

- 保存元数据：库、表、分区、副本位置、账号权限等；
- 解析 SQL、生成执行计划、调度查询；
- 管理 BE 节点。

**FE 主备是“控制层高可用”，不是数据备份机：**

- 主 FE 挂了，备 FE 可以接管；
- 备 FE 不保存一份完整的业务数据备份；
- FE 本身不存业务表数据，业务数据主要在 BE；
- 备 FE 的具体角色（Follower / Observer）可通过 `SHOW FRONTENDS` 查看。

### BE（Backend）：存储和计算

负责：

- 真正存储数据；
- 执行查询，多个 BE 并行计算；
- 保存多份数据副本。

**BE 数据节点之间不是“一台主 BE 配一台备 BE”的固定关系**，而是：

- 数据被切成很多 tablet（数据分片）；
- 每个 tablet 保存多个副本，分散在不同 BE；
- 某个 BE 挂了，只要还有其他健康副本，数据通常仍可访问；副本不足时会影响查询或写入。

### 两者关系

- **FE 是管理层，BE 是数据层**；
- FE 决定“查什么、去哪查”，BE 负责“真正读数据、算数据”；
- 所以“FE 备机”不等于“BE 数据的备份机”。

## 3. 一个查询是怎么跑的

1. 客户端连接 FE 的 **9030 端口**（MySQL 协议）并发送 SQL；
2. FE 解析 SQL，找到涉及的表、分区和 tablet 在哪些 BE；
3. FE 把查询拆成多个任务发给各 BE；
4. BE 从本地磁盘读取列数据，并行过滤、聚合；
5. FE 汇总各 BE 的结果，返回给客户端。

这种“多节点并行处理”就是 **MPP（大规模并行处理）**。

## 4. 有没有类似 MySQL 的 DDL、DML

有，日常 SQL 基本都能用，但**不是 100% MySQL 兼容**，部分语法、函数、事务行为有差异。

| 类型 | StarRocks 常见语句 |
|---|---|
| DDL | `CREATE DATABASE`、`CREATE TABLE`、`ALTER TABLE`、`DROP TABLE`、`CREATE VIEW`、`CREATE MATERIALIZED VIEW` |
| DQL | `SELECT`、`JOIN`、`GROUP BY`、窗口函数、CTE |
| DML | `INSERT INTO`、`INSERT INTO ... SELECT` |
| 批量导入 | Stream Load、Broker Load、Routine Load |
| 改删 | `UPDATE`、`DELETE`，但受表模型和版本限制，不是高频单行改删的主要场景 |
| 查看 | `SHOW DATABASES`、`SHOW TABLES`、`DESC table`、`EXPLAIN SQL` |

注意：

- StarRocks 主要面向**批量导入 + 批量分析**；
- 不要把它当 MySQL 那样做高频单行更新、复杂事务业务；
- 常用连接方式：`mysql -h FE地址 -P 9030 -u 用户 -p`。

## 5. 数据是怎么存的

### 逻辑结构

```text
Database（库）
  └─ Table（表）
       └─ Partition（分区，可选）
            └─ Bucket（分桶）
                 └─ Tablet（数据分片，多副本）
```

- **Partition**：常按日期分区，查询时只扫需要的日期；
- **Bucket**：按某个字段哈希分桶，让数据均匀分布到不同 BE；
- **Tablet**：StarRocks 管理数据的基本单位，一个 tablet 有多个副本；
- 默认副本数通常是 3，具体看建表属性 `replication_num`。

### 和 MySQL InnoDB 一样吗

**不一样。**

- StarRocks 没有 InnoDB，也不是 MySQL 的 `.ibd` 存储；
- 它使用自研的**列式存储引擎**：同一列的数据连续存放，压缩率高，适合只读某几列做统计；
- 没有 MySQL 那种 B+ 树聚簇索引；常见索引/加速手段包括前缀索引、Zone Map、Bloom Filter、Bitmap 索引等；
- 同一个表可以按需选择表模型：
  - **Duplicate Key**：追加日志类数据；
  - **Aggregate Key**：提前做聚合，适合指标统计；
  - **Unique Key**：按 key 去重/更新；
  - **Primary Key**：支持实时更新删除，更像“有主键的表”。

## 6. StarRocks 和 Greenplum 的区别

| 对比 | StarRocks | Greenplum |
|---|---|---|
| 技术底座 | 自研，兼容 MySQL 协议 | 基于 PostgreSQL，使用 PostgreSQL 生态 |
| SQL/客户端 | `mysql` 客户端、MySQL 协议，9030 端口 | `psql`/JDBC，PostgreSQL 协议 |
| 管理节点 | FE：主 FE + 备 FE | Master + Standby Master |
| 数据节点 | BE：存数据 + 计算 | Segment 主机：跑 Primary Segment / Mirror Segment |
| 主备概念 | 主要是 **FE 主备**；BE 数据靠 tablet 多副本 | Master/Standby Master，以及 **Segment 主/镜像副本** |
| 数据分布 | 分区 + 哈希分桶 + tablet | 按分布键分发到 segment |
| 存储 | 自研列式存储 | PostgreSQL 存储；支持 heap、AO/AOCO 列存表 |
| 典型场景 | 实时分析、BI 报表、湖仓分析 | 传统 MPP 数据仓库、PostgreSQL 生态分析 |

**最关键区别：**

- StarRocks 里说“主备”，首先想到的是 **FE 主备**；BE 之间是多副本，不是一台主 BE、一台备 BE；
- Greenplum 里说“数据节点主备”，通常是指每个 segment 实例有 **primary segment 和 mirror segment**；同时它也有 Master 和 Standby Master。

