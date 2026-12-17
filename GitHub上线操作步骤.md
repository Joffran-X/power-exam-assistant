# 工程考证助手 · GitHub 上线操作步骤

> 目标：把本地文件夹传到 GitHub，开启 Pages，让「公告自动更新 → 首页显示」这条链路跑通。
> 全程只用浏览器，不需要写代码、不需要服务器，**免费**。

---

## 0. 准备工作

**① 一个 GitHub 账号**（没有的话先注册）

1. 打开 https://github.com
2. 点右上角 **Sign up**
3. 填邮箱、密码、用户名（用户名会出现在网址里，建议用英文 + 数字，如 `zhangsan2026`）
4. 去邮箱点验证邮件里的链接

> 提示：GitHub 在国内访问偶尔慢，打不开就换个网络（比如手机热点）多试几次。

**② 把压缩包解压**，得到「工程考证助手」文件夹，里面应该是：

```
index.html
admin.html
data/          （exams.json、notices.json）
scripts/       （fetch_notices.py）
.github/       （workflows/update-notices.yml）
部署说明.md
```

**③ 让隐藏文件夹显示出来（重要）**

`.github` 是隐藏文件夹，Windows 默认看不见：

- 打开文件资源管理器 → 顶部「查看」→ 勾选「**隐藏的项目**」
- 确认能看到 `.github` 文件夹

---

## 1. 新建仓库

1. 登录 GitHub，点右上角 **+** → **New repository**
2. **Repository name**：填 `kaozheng`（英文小写，别用中文）
3. 选 **Public**（公开，免费；Private 要开 Pages 需要付费）
4. 勾选 **Add a README file**（可不勾，勾了更省事）
5. 点 **Create repository**

建好后你会看到仓库页面。

---

## 2. 上传文件

### 方式 A：网页拖拽（推荐）

1. 在仓库页面点 **Add file** → **Upload files**
2. 打开「工程考证助手」文件夹，**全选里面的所有文件和文件夹**（不含最外层那个总文件夹）
3. 把它们拖进网页的上传区域
   - 要一起拖：`index.html`、`admin.html`、`data`、`scripts`、`.github`、`部署说明.md`
4. 等进度条走完
5. 下方「Commit changes」随便写一句，比如 `init`，点 **Commit changes**

### 上传完必须检查：`.github` 在不在

回到仓库首页，看文件列表里有没有 `.github` 文件夹。

**如果没有**（这是最常见的坑，因为隐藏文件夹容易漏传），手动补：

1. 点 **Add file** → **Create new file**
2. 文件名框里输入：`.github/workflows/update-notices.yml`
   - 输入 `/` 时 GitHub 会自动帮你建目录，照着输入即可
3. 把下面这段完整粘贴进去：

```yaml
name: update-notices

on:
  schedule:
    - cron: '0 22 * * *'   # 每天 UTC 22:00（北京时间次日 06:00）
  workflow_dispatch:

jobs:
  fetch:
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install deps
        run: pip install requests beautifulsoup4

      - name: Fetch notices
        run: python scripts/fetch_notices.py

      - name: Commit if changed
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add data/notices.json
          if ! git diff --cached --quiet; then
            git commit -m "chore: update notices"
            git push
          else
            echo "no change"
          fi
```

4. 点 **Commit changes**

### 检查清单（六件套）

- [ ] `index.html`
- [ ] `admin.html`
- [ ] `data/exams.json`
- [ ] `data/notices.json`
- [ ] `scripts/fetch_notices.py`
- [ ] `.github/workflows/update-notices.yml`

---

## 3. 开启 Pages

1. 仓库顶部点 **Settings**
2. 左侧菜单点 **Pages**
3. **Build and deployment** → Source 选 **Deploy from a branch**
4. **Branch**：选 `main`，目录选 `/ (root)`，点 **Save**
5. 等 **1–2 分钟**，刷新这个页面
6. 顶部会出现一行绿字：**Your site is live at https://你的用户名.github.io/kaozheng/**
7. 点进去 —— 应该能看到「工程考证助手」的首页

---

## 4. 打开 Actions 的写入权限

这一步不做的话，自动抓公告的机器人跑完**不能提交**，页面永远不会更新。

1. 仓库 **Settings** → 左侧 **Actions** → **General**
2. 往下找到 **Workflow permissions**
3. 选 **Read and write permissions**
4. 点 **Save**

---

## 5. 手动触发一次，验证抓取

1. 点仓库顶部的 **Actions** 标签
2. 左侧点 **update-notices**
3. 右侧点 **Run workflow** → 再点绿色 **Run workflow**
4. 等 30 秒–1 分钟，刷新页面
5. 应该出现一条记录，前面是 ✅ 绿色

点进这条记录，展开 **Fetch notices**，日志里应该能看到：

```
已写入 .../data/notices.json：30 条
```

---

## 6. 验证「公告 → 首页」

1. 打开你的站：`https://你的用户名.github.io/kaozheng/`
2. 首页往下滑，应该有一张 **「官网公告」** 卡片，显示最新 8 条公告
3. 点其中一条，能跳到中国人事考试网的原文
4. 回到仓库 → **Commits**，能看到一条 `chore: update notices` 的提交

到这一步，链路就通了：**每天 06:00（北京时间）自动抓 → 写入 notices.json → Pages 自动更新 → 首页显示**。

---

## 7. 验证「自动更新」真的在跑

- Actions 页面会按天出现新记录（不需要你做任何事）
- 想立刻确认，就再点一次 Run workflow
- 也可以在仓库 Settings → Pages 里看到最后一次部署时间

---

## 常见问题

| 现象 | 原因 | 怎么办 |
|---|---|---|
| 打开链接 404 | Pages 还没生效 | 等 2 分钟，刷新；确认 branch 选了 `main` 且目录是 `/ (root)` |
| 首页没有「官网公告」卡片 | `data/notices.json` 没传，或路径不对 | 检查文件是否在 `data/` 下；用 F12 看 Network 里 notices.json 是否 200 |
| Actions 里没有 update-notices | `.github` 没上传 | 按第 2 步"手动补"创建文件 |
| Actions 变红 ❌ | 权限没开，或依赖安装失败 | 回第 4 步确认 Read and write；再点一次 Run workflow |
| 页面更新了但还是旧数据 | 浏览器缓存 | Ctrl+F5 强制刷新，或换个浏览器无痕窗口 |
| 打不开 github.com | 网络不稳定 | 换网络（手机热点）多试；不是本站点问题 |

---

## 以后怎么更新数据

1. 在电脑上打开 `admin.html`，改完考试时间/年限/推广链接，点「导出 exams.json」
2. 回到仓库 → 进 `data` 文件夹 → 点 `exams.json` → 右上角铅笔图标（编辑）→ 全选替换成新内容 → Commit
   - **或者**：直接用 GitHub 的 **Add file → Upload files** 把新的 `exams.json` 拖上去覆盖
3. Pages 会自动重新部署（1–2 分钟）

不需要重新配置任何东西。

---

## 两个提醒

1. **仓库是 Public**：代码和数据都公开。目前里面全是公开信息（考试时间、官网公告），没有个人信息，风险很低；但推广链接**会被人看到**——这其实是好事，相当于免费曝光。
2. **想保密也可以**：把仓库设为 Private 后，GitHub Pages 需要付费账号（Pro）才能继续用。初期建议保持 Public，验证完再考虑。
