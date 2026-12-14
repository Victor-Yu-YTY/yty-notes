# MongoDB 日志自动轮转 —— 配置学习记录

> 说明：文中 IP、主机名、集群名、库名均为示例占位；目录以本机部署为准（示例为 `/opt` 规划：程序 `/opt/websuite`、配置 `/opt/config`、数据 `/opt/data`、日志 `/opt/logs`）。

---

## 一、背景（简述）

一次磁盘告警排查：三节点 MongoDB 副本集根分区使用率 87% / 88% / 97%，检查发现 `systemLog.path` 指向的 `mongod.log` **自上线起从未轮转**，单文件 3.3~4.7G，占根分区 20%~28%，是磁盘告警的直接原因（数据文件 8.6~8.8G 属常驻占用）。

`/etc/logrotate.d/` 下没有任何 mongodb 规则 —— logrotate 装了也在跑，但没有规则管它，所以文件一路追加。

---

## 二、什么是 MongoDB 日志自动轮转

### 1. 不轮转会怎样

mongod 把日志持续追加到同一个文件（`logAppend: true`，重启也不换文件）。后果：

| 问题 | 现象 |
|---|---|
| 占空间 | 单文件长到几个 G，把磁盘顶满 |
| 难检索 | 想查今天的报错，要在几个 G 里翻 |
| **不敢删** | 进程持有文件句柄，删了还在往“已删除的块”写，空间不释放 |
| 无法归档 | 不能按天压缩、按期限淘汰 |

### 2. 轮转做什么

到条件（按天 / 超过大小）就把当前文件**改名归档**，让 mongod 打开一个新文件继续写；归档按数量保留、压缩、到期删除。

```
轮转前：mongod.log（4.7G）
轮转后：mongod.log              新文件，正在写
        mongod.log.1            上一份
        mongod.log.2.gz ~ .180.gz   更早的，压缩保留
```

本质上就是“换一本账本 + 旧账本按规则归档/淘汰”。

### 3. MongoDB 的三种落地方式

| 方式 | 版本要求 | 原理 | 适用 |
|---|---|---|---|
| **SIGUSR1 信号** / `db.adminCommand({logRotate:1})` | 全版本 | mongod 自己把文件改名，再打开新文件（默认 `logRotate: rename`） | 手动轮转、cron 定时 |
| `logRotate: reopen` + logrotate 的 rename | **4.4+** | logrotate 改名，mongod 重新打开同名路径 | 新版本推荐 |
| **`copytruncate`** | 全版本 | logrotate 复制一份归档，再原地清空原文件，进程 fd 不变 | 老版本（如 4.0）最简单可靠 |

本次环境是 **MongoDB 4.0.20**，没有 `reopen`，所以选 `copytruncate`；第一次手工清理用 SIGUSR1，便于验证“换文件”这条链路是否正常。

### 4. 为什么不能直接 `rm`

进程打开文件后持有的是**文件句柄**，不是文件名。`rm` 只删名字，数据块仍被进程占用，`df` 不降，只有 `lsof +L1` 能看到。必须让进程先“换文件”（松手）再删。

---

## 三、前置检查（只读）

```bash
rpm -q logrotate                        # 是否已安装
ls -l /etc/cron.daily/logrotate         # 每日任务是否存在
grep -E '^\s*include' /etc/logrotate.conf          # 必须包含 /etc/logrotate.d
grep -hE '^\s*(dbPath|destination|logAppend|logRotate|path):' /opt/config/mongodb/*.conf
ls -lh /opt/logs/mongodb/               # 是否只有一个巨型文件、有无 .gz
```

判断要点：**装了 logrotate ≠ 会轮转**，必须要有 mongodb 的规则文件。

---

## 四、配置操作（重点）

> 以 root 执行；建议逐台串行，一台验收完再做下一台。

### 步骤 0　设置变量、确认进程

```bash
LOG_DIR=/opt/logs/mongodb
PID=$(cat /opt/run/mongodb/mongod.pid)
ps -p $PID -o pid,lstart,cmd      # 确认是 mongod 本体，不是过期 pid 文件
```

变量只存在于当前 shell，换窗口需重新赋值。

### 步骤 1　手动轮转（不停服、不重启）

```bash
kill -SIGUSR1 $PID
sleep 3
ls -lh $LOG_DIR/
```

`SIGUSR1` 是 MongoDB 约定的“换日志”信号。mongod 收到后：原 `mongod.log` 改名为 `mongod.log.<UTC时间戳>`，再新建一个空的 `mongod.log`。

**此步不删除任何日志、不释放空间**，只是改名。

### 步骤 2　验证切换（必须通过才继续）

```bash
ps -p $PID -o pid,etime,cmd                             # 进程存活
ls -l /proc/$PID/fd | grep mongod.log                   # fd 指向新文件
sleep 10; ls -lh $LOG_DIR/; tail -2 $LOG_DIR/mongod.log # 新文件在增长
ss -lntp | grep 27017                                   # 端口仍在听

MIP=$(hostname -i | awk '{print $1}')
/opt/websuite/mongodb/bin/mongo --host $MIP --quiet --eval 'db.isMaster().ismaster'
```

> 注意：若 `bindIp` 只绑了业务 IP，用 `127.0.0.1` 连会 `connection refused`，那不是服务故障；用 `--host $MIP`。`serverStatus` 需要权限，`isMaster` 不需要。

### 步骤 3　归档保留期内的日志

以保留 6 个月为例，**边过滤边压缩**，避免先落一个几百 MB 的明文文件：

```bash
CUTOFF=$(date -d '-6 months' +%Y-%m-%d)
OLD=$(ls -1t $LOG_DIR/mongod.log.20* | head -1)
echo "保留起点：$CUTOFF   源文件：$OLD"

# 先测一下要压多少，评估空间
OFF=$(grep -b -m1 "^$CUTOFF" "$OLD" | cut -d: -f1)
RAW=$(( $(stat -c %s "$OLD") - OFF ))
echo "保留期原始: $((RAW/1024/1024)) MB，预估压缩: $((RAW/11/1024/1024)) MB"

awk -v c="$CUTOFF" \
  '/^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T/{keep=($1>=c)} keep' "$OLD" \
  | gzip -1 > $LOG_DIR/mongod-${CUTOFF}_$(date +%F).log.gz

ls -lh $LOG_DIR/
```

要点：
- `awk` 用时间戳前缀做过滤，`keep` 标志保证多行堆栈记录不被打散；
- 直连 `gzip` 是关键：**输出只有压缩后的大小**（实测 11:1 左右），磁盘紧张时也能跑；
- 4.0 是文本格式日志，级别在 `$2`，时间戳在 `$1`。

### 步骤 4　校验归档（不通过不删旧文件）

```bash
gzip -t $LOG_DIR/mongod-*.log.gz && echo "压缩包完整"
zcat $LOG_DIR/mongod-*.log.gz | head -1 | cut -c1-40   # 应为保留起点
zcat $LOG_DIR/mongod-*.log.gz | tail -1 | cut -c1-40   # 应为轮转那一刻
zcat $LOG_DIR/mongod-*.log.gz | grep -c '^[0-9][0-9][0-9][0-9]-'
```

### 步骤 5　删除旧日志，回收空间

```bash
ls -lh $LOG_DIR/                       # 确认文件名
unlink $LOG_DIR/mongod.log.<时间戳>
df -h /
```

`rm -f` 不可用或通配符不展开时，三种等价写法：

```bash
unlink /opt/logs/mongodb/mongod.log.<时间戳>                        # 单文件
find /opt/logs/mongodb -maxdepth 1 -type f -name 'mongod.log.20*' -delete
truncate -s 0 /opt/logs/mongodb/mongod.log.<时间戳>                 # 清空，空间同样释放
```

> 顺序不能反：先验证进程已换文件，再删旧文件，否则空间不释放。

### 步骤 6　写 logrotate 规则

```bash
cat > /etc/logrotate.d/mongodb <<'EOF'
/opt/logs/mongodb/mongod.log {
    daily
    maxsize 200M
    rotate 180
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}
EOF

cat /etc/logrotate.d/mongodb
logrotate -d /etc/logrotate.d/mongodb      # 预演，不动文件
```

参数含义：

| 参数 | 含义 |
|---|---|
| `daily` | 每天检查一次 |
| `maxsize 200M` | 超 200M 不等当天到点，立即切（防突发） |
| `rotate 180` | 保留 180 份，按天约等于 6 个月 |
| `compress` | 归档 gzip 压缩 |
| `delaycompress` | 最近一份先不压，方便直接看 |
| `missingok` / `notifempty` | 文件不存在/为空时不报错 |
| `copytruncate` | 复制归档 + 原地清空，**不需重启、不需发信号** |

> 预演若提示 `log does not need rotating (log has been already rotated)` 属正常：刚手动切过，新文件太“新”。`rotate 180` 的 180 是**份数**，按天切才约等于 180 天。

### 步骤 7　强制跑一次，验证真能用

```bash
logrotate -f /etc/logrotate.d/mongodb      # 成功时静默无输出
ls -lh $LOG_DIR/                           # 出现 mongod.log.1，mongod.log 变小
sleep 5; tail -2 $LOG_DIR/mongod.log       # 仍在写入
ls -l $LOG_DIR/mongod.log $LOG_DIR/mongod.log.1   # 属主仍是 mongod:mongod
```

`-d` 只证明语法对，`-f` 才证明“能在该目录建文件、清空后进程能继续写”。

### 步骤 8　次日确认自动化生效

```bash
ls -lh /opt/logs/mongodb/                     # 出现 mongod.log.1.gz
grep mongod /var/lib/logrotate/logrotate.status   # 有记录说明 cron 真跑了
```
