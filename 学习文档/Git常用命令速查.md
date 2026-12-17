# Git 从零开始 · 常用命令速查

> 按日常工作顺序排列，以命令为主，`#` 后是说明。每节把「只读查看」和「改写操作」分开列出。

## 1. 配置身份（每台电脑首次使用）

**改写**
```bash
git config --global user.name "你的名字"
git config --global user.email "your@email.com"
```
**只读**
```bash
git config --list          # 查看当前配置
```
> 提交记录里的作者信息就来自这里；去掉 `--global` 则只对当前仓库生效。

## 2. 拿到仓库

**改写**（二选一）
```bash
git clone <仓库地址>       # 把已有远程仓库复制到本地（自带远程关联）
git init                   # 把当前文件夹初始化成空仓库
```

## 3. 查看当前状态

**只读**
```bash
git status                 # 哪些文件被改了、哪些已暂存
git diff                   # 还没暂存的具体改动
git log --oneline          # 提交历史（每条一行）
```

## 4. 保存改动到本地

**改写**
```bash
git add <文件名>            # 暂存指定文件
git add .                  # 暂存所有改动
git commit -m "提交说明"    # 把暂存区提交为一个版本（只存到本地，远程看不到）
```
> 流程：工作区 `--add-->` 暂存区 `--commit-->` 本地仓库。

## 5. 分支

**只读**
```bash
git branch                 # 本地分支（* 是当前分支）
git branch -a              # 本地 + 远程分支
```

**改写**
```bash
git branch <分支名>         # 新建分支（停在当前分支）
git switch <分支名>         # 切换到该分支
git branch -d <分支名>      # 删除已合并的分支
```

在 develop 上再建新分支（分三步）：
```bash
git switch develop          # 1. 先切到 develop
git branch feature/login    # 2. 基于 develop 新建分支
git switch feature/login    # 3. 切到新分支
```
> 新分支从哪里长出来，取决于新建时你正站在哪个分支。

## 6. 远程仓库协作

日常开发大部分时间都在和远程仓库打交道。正确的顺序是：

> **拉取最新代码 → 建分支并改动 → commit 提交到本地 → push 推到远程 → 发起合并**

关键点：`commit` 只是提交到**本地仓库**，远程看不到；`push` 才是把本地提交**上传到远程**。

### 6.1 关联远程仓库

**只读**
```bash
git remote -v              # 查看已关联的远程仓库地址
```
**改写**
```bash
git remote add origin <仓库地址>   # 关联远程仓库（git init 的空仓库需要；clone 的已自带）
```

### 6.2 拉取远程代码到本地

**只读 / 不改工作区**
```bash
git fetch                  # 下载远程的更新到本地，不合并（安全，先看再决定）
```
**改写 / 会合并到当前分支**
```bash
git pull                   # 拉取当前分支对应的远程更新，并合并到当前分支
git pull origin main       # 拉取远程 main 分支并合并到当前分支
```
> `git pull` = `git fetch` + `git merge`。开工第一件事通常是切回主干 `git pull`，保证基于最新代码干活。

### 6.3 推送本地代码到远程

**改写**
```bash
git push origin <分支名>                        # 把本地分支推到远程（分支不存在会自动创建）
git branch --set-upstream-to=origin/<分支名> <分支名>   # 关联上游，之后可直接 git push
git push                                       # 推送当前分支（已关联上游后）
git push --delete origin <分支名>              # 删除远程分支
```

### 6.4 一次完整的日常协作流程（按顺序）

```bash
git switch main                    # 1. 切回主干
git pull                           # 2. 拉取主干最新代码（开工先同步，避免基于旧代码改）
git branch feature/login           # 3. 基于最新主干新建功能分支
git switch feature/login           # 4. 切到新分支
# ... 在本地修改文件 ...            # 5. 改代码
git status                         # 6. 看改了哪些文件
git add .                          # 7. 暂存全部改动
git commit -m "完成登录功能"        # 8. 提交到本地仓库（远程此时仍看不到）
git pull origin main               # 9. 推送前再同步一次主干，防止和别人冲突
git push origin feature/login      # 10. 推送分支到远程仓库
```
最后到 GitHub / Gitee 网页上对这个分支发起 **Pull Request / Merge Request**，审查通过后合并进 main 或 develop。合并完成后，切回主干再 `git pull`，就拿到了含新功能的最新主干。

> 第 9 步若提示冲突，先解决冲突（见第 9 节）再 push。本地手动合并分支的命令见第 7 节。

## 7. 合并分支

**改写**
```bash
git switch main            # 1. 切到接收改动的目标分支
git merge <分支名>         # 2. 把该分支合并进当前分支
```
> 这是本地手动合并；团队协作更常用第 6.4 节的 PR/MR 流程。

## 8. 回滚与撤销

按你现在所处的阶段选：

**① 改了文件，还没 `add`**
```bash
git restore <文件名>        # 丢弃修改，回到上次提交的样子
```

**② 已 `add`，还没 `commit`**
```bash
git restore --staged <文件名>   # 取消暂存（改动还在工作区）
git restore <文件名>            # 再丢弃工作区的改动
```

**③ 已 `commit`，还没 `push`**
```bash
git reset --soft HEAD~1     # 撤销提交，改动保留在暂存区（可重新提交）
git reset --hard HEAD~1     # 撤销提交并丢弃所有改动（危险，不可恢复）
```

**④ 已 `push` 到远程**
```bash
git revert <提交ID>         # 用一次反向提交抵消它，不改写历史（安全）
```

**怎么查 `<提交ID>`**：
```bash
git log --oneline           # 查看提交历史，每行最前面那串短码就是提交ID
git log --oneline -5        # 只看最近 5 条
```
输出示例（左边 `f3a9b21` 这类短码就是提交ID）：
```
f3a9b21 修复登录bug
a1b2c3d 添加登录功能       ← 要撤销这次，就用 a1b2c3d
9e8d7c6 初始化项目
```
拿到后执行，比如 `git revert a1b2c3d`。

> `HEAD~1` 是上一次提交，`HEAD~2` 是上上次。凡是已经 push 到远程、别人可能拉取过的提交，一律用 `revert`，不要改写历史。

## 9. 其他常用场景

临时存草稿（改到一半要去处理别的事）：
```bash
git stash                  # 把当前改动收起来，工作区变干净
git stash pop              # 恢复最近一次 stash 的改动
```

合并冲突：手动改好冲突文件 → `git add <文件>` → `git commit -m "解决冲突"`。

忽略文件：在根目录建 `.gitignore`，写入要忽略的文件/目录，如 `node_modules/`、`.env`、`*.log`。

打版本标签：
```bash
git tag v1.0.0             # 在当前提交上打标签
git push origin v1.0.0     # 把标签推到远程
```
