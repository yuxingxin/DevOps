import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import { Provider } from '@/components/provider';
import './global.css';

const inter = Inter({
  subsets: ['latin'],
});

export const metadata: Metadata = {
  metadataBase: new URL("https://devops.yuxingxin.com"),
  title: {
    template: "%s | DevOps 实践整理",
    default: "DevOps 实践整理",
  },
  description: "DevOps 实践总结：Git 知识、团队工作流、GitLab 协作与 GitLab-CI 持续集成。",
};

export default function Layout({ children }: LayoutProps<'/'>) {
  return (
    <html lang="zh-CN" className={inter.className} suppressHydrationWarning>
      <head>
        <meta name="referrer" content="no-referrer" />
      </head>
      <body className="flex flex-col min-h-screen">
        <Provider>{children}</Provider>
      </body>
    </html>
  );
}
