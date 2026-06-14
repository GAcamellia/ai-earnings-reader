import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "AI 财报总结器",
  description: "可视化查看 watchlist、抓取 SEC 财报并生成中文摘要。"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
