# DevOps 实践整理

系统整理 Git 版本控制、团队协作工作流、GitLab 平台实战与 GitLab-CI 持续集成流水线实践。

- 在线阅读：<https://devops.yuxingxin.com>
- 姊妹站点（RxJava 中文版）：<https://rxjava.yuxingxin.com>
- 分支说明：
  - `fumadocs`（当前分支）：用于网站构建、本地预览与 Cloudflare Workers 部署
  - [`master`](https://github.com/yuxingxin/DevOps/tree/master)：保留纯 Markdown 文档仓库，便于直接在 GitHub 上阅读与维护原文
- 技术栈：[Fumadocs](https://fumadocs.dev) + Next.js（`output: 'export'` 静态导出）+ Cloudflare Workers Static Assets

---

## 目录结构

```text
.
├── app/
│   ├── (home)/page.tsx         # 站点首页（Hero 与四大专题入口卡片）
│   ├── api/search/route.ts     # 静态预渲染搜索索引（Orama/zbsearch 多语言）
│   ├── docs/                   # 文档阅读页与布局
│   ├── layout.tsx              # 全局 HTML、Metadata 与 no-referrer 设置
│   └── global.css              # Tailwind CSS + Fumadocs 主题样式
├── components/                 # 搜索弹窗、MDX 组件与 Provider
├── content/
│   └── docs/
│       ├── index.md            # 文档导览首页（/docs）
│       ├── meta.json           # 左侧根导航顺序
│       ├── git/                # Git 知识（含 meta.json）
│       ├── workflow/           # 工作流（含 meta.json）
│       ├── gitlab/             # GitLab（含 meta.json）
│       └── gitlab-ci/          # GitLab-CI（含 meta.json）
├── lib/
│   ├── shared.ts               # 站点名称、GitHub 仓库配置与 OG 路由
│   ├── layout.shared.tsx       # 顶部导航栏与外链配置
│   └── source.ts               # Fumadocs 内容源加载与 MDX/Markdown 配置
├── next.config.mjs             # Next.js 静态导出配置
└── wrangler.jsonc              # Cloudflare Workers 静态资源与自定义域名配置
```

---

## 本地开发与预览

环境要求：**Node.js >= 20**、**pnpm 11+**、**Wrangler CLI**（用于部署到 Cloudflare）。

```bash
# 1. 安装依赖
pnpm install

# 2. 启动本地开发服务器（支持热更新）
pnpm dev
```

打开 `http://localhost:3000` 即可预览首页与文档。

常用检查命令：

```bash
# 类型检查（Next.js route types + TypeScript）
pnpm run types:check

# 构建纯静态产物到 out/
pnpm build

# 模拟 Cloudflare Workers 线上静态资源路由本地预览
wrangler dev
```

---

## 更新与维护网站内容

### 1. 修改现有文档

直接编辑 `content/docs/` 下对应的 `.md` 文件（例如 `content/docs/git/branch.md`）。

每篇文档顶部需保留 YAML Frontmatter 中的 `title`（决定页面主标题与侧边栏显示名称）：

```markdown
---
title: "Git 分支操作"
---

正文内容……
```

> **提示**：请保持普通文档为 `.md` 后缀（而非 `.mdx`）。Fumadocs 会以标准 Markdown 解析 `.md`，正文中的代码泛型、尖括号 `<...>` 或 HTML 片段不会触发 MDX JSX 编译报错。如确实需要使用 Fumadocs 自定义 React 组件（如 `<Cards>`、`<Callout>`），再将对应文件改为 `.mdx`。

### 2. 新增文档页面

1. 在目标专题目录下新建 `.md` 文件，例如 `content/docs/gitlab-ci/docker-runner.md`，并在顶部填写 `title` Frontmatter。
2. 打开该目录的 `meta.json`（如 `content/docs/gitlab-ci/meta.json`），将新文件的文件名（不含 `.md` 后缀）加入到 `pages` 数组中，以确定侧边栏顺序：
   ```json
   {
     "title": "GitLab-CI",
     "pages": ["ci", "concept", "configuration", "keyword", "docker-runner"]
   }
   ```
   如果不加入 `meta.json`，页面仍可通过 URL 访问，但不会按预期顺序固定在侧边栏中。

### 3. 新增专题分类

1. 在 `content/docs/` 下新建目录（例如 `content/docs/docker/`），添加 `.md` 文件和 `docker/meta.json`。
2. 在根级 `content/docs/meta.json` 的 `pages` 中加入 `"docker"`。
3. 如需在网站首页展示新专题卡片，同步编辑 `app/(home)/page.tsx` 中的 `sections` 数组。

### 4. 图片资源维护

- 当前仓库部分历史文档仍引用外部图床链接（如 `sinaimg.cn`），`app/layout.tsx` 已配置 `<meta name="referrer" content="no-referrer" />`，且 `lib/source.ts` 已设置 `remarkImageOptions: { external: false }` 避免历史死链中断构建。
- **新增或替换图片时推荐改用本地静态资源**：在仓库根目录创建 `public/images/`，放入图片（如 `public/images/pipeline.png`），然后在 Markdown 中以绝对路径引用：
  ```markdown
  ![CI 流程图](/images/pipeline.png)
  ```

### 5. 修改导航、站点标题或域名

- **站点名称 / GitHub 编辑链接**：修改 `lib/shared.ts` 中的 `appName` 和 `gitConfig`。
- **顶部导航链接**：修改 `lib/layout.shared.tsx` 中的 `links`。
- **域名配置**：修改 `app/layout.tsx` 中的 `metadataBase` 与 `wrangler.jsonc` 中的 `routes`：
  ```jsonc
  "routes": [
    {
      "pattern": "devops.yuxingxin.com",
      "custom_domain": true
    }
  ]
  ```

---

## 发布上线与同步 GitHub

### 1. 发布到 Cloudflare Workers

确保本机已登录对应的 Cloudflare 账号（可通过 `wrangler whoami` 确认，未登录可运行 `wrangler login`）：

```bash
pnpm deploy
```

该命令会依次执行：
1. `pnpm build`：生成最新的静态 HTML、CSS/JS、OG 图片及 `/api/search` 静态搜索索引到 `out/` 目录。
2. `wrangler deploy`：将 `out/` 上传至 Cloudflare Workers（`devops-docs`）并自动维护 `devops.yuxingxin.com` 自定义域与 HTTPS 证书。

### 2. 提交并推送源码到 GitHub

请确保当前处于 `fumadocs` 分支；`out/`、`.source/`、`.next/` 和 `.wrangler/` 均已加入 `.gitignore`，无需提交构建产物：

```bash
git status
git add .
git commit -m "docs: update content"
git push origin fumadocs
```

### 3. GitHub Actions 自动部署与同步 `master`

仓库已内置两套 GitHub Actions 工作流（位于 `.github/workflows/`）：

- **`.github/workflows/deploy.yml`**：向 `fumadocs` 分支推送代码时，自动执行 `pnpm run types:check && pnpm build` 并通过 `wrangler deploy` 部署至 Cloudflare Workers。
  - **前置配置**：需在 GitHub 仓库的 **Settings → Secrets and variables → Actions** 中添加两个 Secrets：
    - `CLOUDFLARE_API_TOKEN`（拥有 Workers 编辑及对应 Zone DNS/路由权限的 API Token）
    - `CLOUDFLARE_ACCOUNT_ID`（你的 Cloudflare Account ID）
- **`.github/workflows/sync-master.yml`**：当 `fumadocs` 分支下的 `content/docs/**` 或 `public/images/**` 有更新时，自动通过 `.github/scripts/sync-master.py` 将纯 Markdown 文档与 `README.md` 章节目录同步提交到 `master` 分支（使用仓库内置 `GITHUB_TOKEN`，无需额外 Secret）。
