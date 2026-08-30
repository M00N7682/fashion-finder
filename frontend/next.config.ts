import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    remotePatterns: [
      { protocol: "https", hostname: "image.musinsa.com" },
      { protocol: "https", hostname: "*.musinsa.com" },
      { protocol: "https", hostname: "image.a-bly.com" },
      { protocol: "https", hostname: "*.a-bly.com" },
      { protocol: "https", hostname: "img.29cm.co.kr" },
      { protocol: "https", hostname: "*.29cm.co.kr" },
    ],
  },
  async rewrites() {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    return [
      {
        source: "/api/v1/:path*",
        destination: `${apiUrl}/api/v1/:path*`,
      },
    ];
  },
};

export default nextConfig;
