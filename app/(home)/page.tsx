import Link from 'next/link';
import { GitBranch, GitMerge, FolderGit2, Workflow, ArrowRight } from 'lucide-react';

const sections = [
  {
    title: 'Git 知识',
    description: '分布式版本控制基础、安装配置、常用命令、分支模型与标签管理。',
    href: '/docs/git/git',
    icon: GitBranch,
  },
  {
    title: '研发工作流',
    description: '集中式工作流、Feature 分支、GitFlow 与 Forking 协作规范。',
    href: '/docs/workflow/workflow',
    icon: GitMerge,
  },
  {
    title: 'GitLab 实战',
    description: '个人与群组管理、Issue 跟踪、Merge Request 评审与 Wiki 沉淀。',
    href: '/docs/gitlab/gitlab',
    icon: FolderGit2,
  },
  {
    title: 'GitLab-CI 流水线',
    description: 'Pipeline 与 Stages 概念、Runner 注册配置及 .gitlab-ci.yml 关键字详解。',
    href: '/docs/gitlab-ci/ci',
    icon: Workflow,
  },
];

export default function HomePage() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center px-6 py-16">
      <div className="mx-auto max-w-4xl text-center">
        <span className="inline-flex items-center rounded-full border bg-fd-secondary px-3 py-1 text-xs font-medium text-fd-secondary-foreground mb-6">
          DevOps Engineering Guide
        </span>
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl mb-4">
          DevOps 实践整理
        </h1>
        <p className="mx-auto max-w-2xl text-base text-fd-muted-foreground sm:text-lg mb-8">
          系统梳理 Git 版本控制、团队协作工作流、GitLab 平台实战与 GitLab-CI 持续集成流水线实践。
        </p>
        <div className="flex flex-wrap items-center justify-center gap-3 mb-14">
          <Link
            href="/docs"
            className="inline-flex items-center gap-2 rounded-lg bg-fd-primary px-5 py-2.5 text-sm font-medium text-fd-primary-foreground transition hover:opacity-90"
          >
            开始阅读
            <ArrowRight className="size-4" />
          </Link>
          <a
            href="https://github.com/yuxingxin/DevOps"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center rounded-lg border bg-fd-background px-5 py-2.5 text-sm font-medium transition hover:bg-fd-accent"
          >
            GitHub 仓库
          </a>
        </div>

        <div className="grid gap-4 text-left sm:grid-cols-2">
          {sections.map((section) => {
            const Icon = section.icon;
            return (
              <Link
                key={section.href}
                href={section.href}
                className="group rounded-xl border bg-fd-card p-6 transition hover:border-fd-primary/50 hover:bg-fd-accent/40"
              >
                <div className="mb-3 inline-flex rounded-lg border bg-fd-background p-2 text-fd-primary">
                  <Icon className="size-5" />
                </div>
                <h2 className="text-lg font-semibold mb-1.5 group-hover:text-fd-primary transition-colors">
                  {section.title}
                </h2>
                <p className="text-sm text-fd-muted-foreground leading-relaxed">
                  {section.description}
                </p>
              </Link>
            );
          })}
        </div>
      </div>
    </main>
  );
}
