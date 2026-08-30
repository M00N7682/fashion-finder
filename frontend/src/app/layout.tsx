import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import Header from "@/components/Header";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "FashionFinder - AI 패션 검색 & 가격비교",
  description:
    "이미지를 업로드하면 무신사, 에이블리, 29CM에서 가장 비슷한 상품을 찾아 가격을 비교해줍니다.",
  keywords: ["패션", "가격비교", "무신사", "에이블리", "29CM", "AI", "이미지 검색"],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body className={`${geistSans.variable} ${geistMono.variable} antialiased`}>
        <Header />
        <main className="min-h-[calc(100vh-3.5rem)]">{children}</main>
      </body>
    </html>
  );
}
