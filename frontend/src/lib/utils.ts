import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatPrice(price: number, currency = "KRW"): string {
  return new Intl.NumberFormat("ko-KR", {
    style: "currency",
    currency,
    maximumFractionDigits: 0,
  }).format(price);
}

export function formatDiscount(rate: number | null | undefined): string {
  if (!rate) return "";
  return `${Math.round(rate)}%`;
}

export function platformLabel(platform: string): string {
  const map: Record<string, string> = {
    musinsa: "무신사",
    ably: "에이블리",
    "29cm": "29CM",
  };
  return map[platform] || platform;
}

export function platformColor(platform: string): string {
  const map: Record<string, string> = {
    musinsa: "#1a1a1a",
    ably: "#ff4d6d",
    "29cm": "#ff6b35",
  };
  return map[platform] || "#6b7280";
}

export function categoryLabel(category: string): string {
  const map: Record<string, string> = {
    top: "상의",
    bottom: "하의",
    outer: "아우터",
    dress: "원피스",
    shoes: "신발",
    bag: "가방",
    accessory: "악세서리",
    other: "기타",
  };
  return map[category] || category;
}

export function similarityToPercent(score: number): number {
  return Math.round(score * 100);
}
