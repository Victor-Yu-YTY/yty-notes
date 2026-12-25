# Linux 下 MySQL 启动与验证速查（通用版）

> 适用于不同 Linux 服务器：先判断系统版本与 init 体系，再选启动命令。路径、服务名、端口以实际为准。

## 1. 看操作系统版本与 init 体系

```bash
# 发行版与版本（哪个有就看哪个）
cat /etc/os-release
cat /etc/redhat-release 2>/dev/null
cat /etc/issue

# 判断 init 体系
ps -p 1 -o comm=
command -v systemctl
```

- `/etc/os-release`：现代发行版通用（CentOS 7+、Ubuntu 14.04+、Debian 8+），看 `PRETTY_NAME`、`VERSION_ID`。
- `/etc/redhat-release`：CentOS / RHEL 6 等较老系统没有 os-release 时看它。
- `/etc/issue`：兜底，多数发行版都有。
- `ps -p 1 -o comm=`：PID 1 是 `init` → SysV/Upstart（CentOS 6 等）；是 `systemd` → systemd（CentOS 7+、Ubuntu 16.04+、Debian 8+）。

| 判断结果 | 启动方式 |
|---|---|
| 有 `systemctl`，PID 1 = systemd | `systemctl start <服务名>` |
| 无 `systemctl`，PID 1 = init（老系统） | `/etc/init.d/<服务名> start` 或 `service <服务名> start` |
| 容器内（无 init/无 systemd） | 没有服务管理，直接运行 `mysqld`/`mysqld_safe`，或用镜像的启动入口 |

## 2. 查看 MySQL 是否在运行（ps / ss）

```bash
# 服务状态：systemd 或 SysV 二选一
systemctl status mysqld --no-pager
service mysqld status

# 进程与端口
ps -ef | grep '[m]ysqld'
ss -tlnp | grep ':3306'
```

| 阶段 | 服务状态 | ps | ss |
|---|---|---|---|
| 启动前 | inactive / stopped | 无 mysqld 进程 | 无 3306 监听 |
| 启动后 | active (running) | mysqld 进程（经 mysqld_safe 启动时还有 mysqld_safe） | `LISTEN ... *:3306 ... users:(("mysqld",PID,fd))` |

- 服务名按实际：RHEL/CentOS 多为 `mysqld`，Debian/Ubuntu 多为 `mysql`，MariaDB 为 `mariadb`。
- `ps -ef`：`UID` 运行用户、`PID` 进程号、`PPID` 父进程号、`STIME` 启动时间，最后一列是完整命令及参数。
- `ss -tlnp`：`-t` TCP、`-l` 监听、`-n` 数字显示、`-p` 显示进程；`users:(("mysqld",PID,fd))` 给出占用端口的进程。

## 3. 启动命令（按环境选）

### 3.1 systemd 系统（CentOS 7+/RHEL 7+、Ubuntu 16.04+、Debian 8+）

```bash
systemctl start mysqld
systemctl status mysqld --no-pager
```

服务名按实际（见第 2 节）。

### 3.2 SysV / CentOS 6 老系统

```bash
/etc/init.d/mysqld start
# 等价：
service mysqld start
```

服务名以 `/etc/init.d/` 下的实际脚本为准（如 `mysql`、`mariadb`）。部分脚本启动失败时会等待较久，不要反复重试，另开窗口看日志。

### 3.3 通用兜底：直接拉起进程（服务管理不可用时）

```bash
# mysqld_safe 是 mysqld 的守护/拉起程序，实际路径用 command -v 或 find 确认
nohup mysqld_safe --user=mysql >/dev/null 2>&1 &

# 仅应急/排障，绕过 mysqld_safe，没有崩溃自动拉起
nohup mysqld --defaults-file=/etc/my.cnf --user=mysql >/dev/null 2>&1 &
```

- datadir、socket、port、pid-file 一般在 `/etc/my.cnf` 中已有（没有则加 `--datadir=...`）。
- `nohup` + 重定向可避免退出 SSH 时进程被 SIGHUP 带走。
- 这种方式不写 `/var/lock/subsys/...`，与 `service ... stop` 的状态可能对不上，仅作备用。

### 3.4 停止

```bash
systemctl stop mysqld                      # systemd
/etc/init.d/mysqld stop                    # SysV
mysqladmin -h127.0.0.1 -P3306 -uroot -p shutdown   # 通用优雅关闭
```

## 4. 启动后验证

```bash
# 日志：出现 ready for connections 和版本行
tail -n 30 <错误日志路径>

# 登录可用性（-p 交互输密码，不要把密码写在命令行）
mysqladmin -h127.0.0.1 -P3306 -uroot -p --connect-timeout=5 ping

# 只读状态
mysql -h127.0.0.1 -P3306 -uroot -p --connect-timeout=5 -e "
SELECT VERSION(), NOW(), @@read_only;
SHOW GLOBAL STATUS LIKE 'Uptime';
SHOW GLOBAL STATUS LIKE 'Threads_connected';
SHOW GLOBAL STATUS LIKE 'Threads_running';
"
```

- 日志路径看配置里的 `log-error`；systemd 系统也可用 `journalctl -u <服务名> -n 50 --no-pager`。
- 端口监听只是前提，`mysqladmin ping` 返回 `mysqld is alive`、`Uptime` 有值才算真正可用。
- 查询语句随版本不同：`SHOW SLAVE STATUS`（8.0.22 之前）与 `SHOW REPLICA STATUS`（8.0.22+）；`@@super_read_only` 在 5.6 中不存在，5.7+ 才有。
