# EduAnim Studio — Git 代码上传与三人协作操作手册

> **仓库地址**：https://github.com/sleepbear001/edu-anim-studio  
> **适用对象**：全体成员（尤其是第一次用 Git/GitHub 协作的同学，照着抄命令即可）。

---

## 一、加入仓库与首次拉取代码（每人只需做一次）

### 第 1 步：接受协作者邀请
1. 登录自己的 GitHub 账号；
2. 打开负责人发来的**邀请链接**（或打开自己注册 GitHub 的邮箱找到邀请邮件），点击绿色按钮 **Accept invitation**。

### 第 2 步：克隆仓库并切到自己的专属分支
> **铁律**：千万不要直接在 `main` 分支上写代码！每人只在自己的分支、自己的目录里开发，合并时零冲突。

在电脑任意新建文件夹中打开终端（或 VS Code 终端），按你的角色复制对应命令执行：

#### 队友 1（负责 `backend/engine/`，Python 内核）
```bash
git clone https://github.com/sleepbear001/edu-anim-studio.git
cd edu-anim-studio
git checkout -b feat/ai-manim-engine
```

#### 队友 2（负责 `frontend/`，React + Remotion 前端工作台）
```bash
git clone https://github.com/sleepbear001/edu-anim-studio.git
cd edu-anim-studio
git checkout -b feat/web-studio-ui
```

### 第 3 步：确认本地 Git 用户名和邮箱（防止提交时报错）
如果电脑以前没配过 Git，先运行这两句（把引号里的内容换成自己的）：
```bash
git config --global user.name "你的名字"
git config --global user.email "你的邮箱@example.com"
```

---

## 二、每天开工前：同步主干最新更新（可选但强烈推荐）

如果负责人在群里通知“主干 `main` 更新了契约或后端接口”，开工前执行：
```bash
git checkout main
git pull origin main
git checkout 你的分支名
git merge main
```

---

## 三、写完代码后：上传代码的 4 个标准步骤

你可以任选 **方式 A（命令行，最稳）** 或 **方式 B（VS Code 点按钮，不敲命令）**。

### 方式 A：命令行 4 步上传（推荐）

```bash
# 1. 检查改了哪些文件（重点确认：千万不能出现 .env 密钥文件！）
git status

# 2. 把当前所有修改加入暂存区
git add .

# 3. 提交到本地仓库（引号里用一句话写清你这次干了啥）
git commit -m "feat: 完成分镜规划与TTS配音模块"

# 4. 推送到 GitHub 自己的分支
# 队友 1 用这句：
git push -u origin feat/ai-manim-engine
# 队友 2 用这句：
git push -u origin feat/web-studio-ui
```
> 💡 **提示**：只有**第一次**推送需要写 `-u origin 分支名`；以后每次改完代码，直接按顺序跑 `git add .` → `git commit -m "说明"` → `git push` 即可！

---

### 方式 B：VS Code 图形界面点按钮上传

1. 用 VS Code 打开 `edu-anim-studio` 文件夹；
2. 确认窗口**最左下角**显示的分支名是你自己的分支（`feat/ai-manim-engine` 或 `feat/web-studio-ui`），不是 `main`；
3. 点击左侧菜单栏的 **源代码管理（分叉图标，快捷键 `Ctrl + Shift + G`）**；
4. 在上方输入框填写一句提交说明（例如 `feat: 完成Remotion播放器模板`）；
5. 点击蓝色按钮 **提交（Commit）**（若弹窗询问“是否自动暂存所有更改并提交”，点 **是**）；
6. 提交完成后按钮会变成 **发布分支（Publish Branch）** 或 **同步更改（Sync Changes）**，再点一下即上传成功！

---

## 四、上传后：发起合并申请（Pull Request）交给负责人

1. 打开浏览器访问：https://github.com/sleepbear001/edu-anim-studio ；
2. 刚推完代码时，页面顶部会自动弹出提示条，点击绿色按钮 **Compare & pull request**；
   - 如果没看到提示条：点顶部 **Pull requests** → **New pull request** → `base` 选 `main`，`compare` 选你自己的分支；
3. 标题写明本次完成的功能，点击 **Create pull request**；
4. 在微信群里通知负责人审核合并即可！

---

## 五、负责人合并代码与拉取更新的操作

当两位队友提交了 Pull Request 后，负责人在 GitHub 网页操作：
1. 打开仓库 **Pull requests** → 点进队友的 PR → 浏览 **Files changed** 确认无误（检查没有泄露 `.env`、没有误改公共契约）；
2. 点击 **Merge pull request** → **Confirm merge** 完成合并；
3. 回到自己电脑终端执行以下两句，把最新代码拉回本地联调：
```bash
git checkout main
git pull origin main
```

---

## 六、常见报错速查（遇到直接照做）

| 报错现象 / 场景 | 一句话解决办法 |
| :--- | :--- |
| **`git push` 弹出登录框 / 提示认证失败** | Windows 弹窗直接选 **Sign in with your browser**（浏览器授权登录 GitHub），不要手输账号密码。 |
| **报错 `Author identity unknown`** | 没配 Git 用户名/邮箱，按本文 **第一章第 3 步** 运行两句 `git config` 后再重新 `git commit`。 |
| **不小心在 `main` 分支上写完代码了** | 别删代码！直接运行 `git checkout -b 你的分支名`，改动会自动带到新分支，再正常 `add / commit / push`。 |
| **报错 `Could not resolve host: github.com` 或超时** | 校园网直连 GitHub 偶发波动，开代理或切换手机热点后重试 `git push`。 |
| **不小心把 `.env` 密钥放进去了** | `.gitignore` 已默认屏蔽 `.env`，只要不强制 `-f` 添加就不会上传；提交前看一眼 `git status` 确认列表里没有 `.env` 即可。 |
