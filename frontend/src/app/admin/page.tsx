"use client";

import { useEffect, useState } from "react";
import {
  Database,
  Download,
  Play,
  RefreshCw,
  Server,
  CheckCircle2,
  AlertCircle,
  Loader2,
} from "lucide-react";
import { cn, platformLabel, formatPrice } from "@/lib/utils";
import { getHealth, getProductStats, getCrawlStatus, startCrawl, startCrawlAll } from "@/lib/api";
import type { HealthStatus, CrawlStatus } from "@/types";

export default function AdminPage() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [stats, setStats] = useState<Record<string, any> | null>(null);
  const [crawlStatus, setCrawlStatus] = useState<{ jobs: Record<string, any>; database: CrawlStatus[] } | null>(null);
  const [loading, setLoading] = useState(true);
  const [crawling, setCrawling] = useState<Record<string, boolean>>({});
  const [messages, setMessages] = useState<string[]>([]);

  const refresh = async () => {
    try {
      const [h, s, c] = await Promise.all([
        getHealth().catch(() => null),
        getProductStats().catch(() => null),
        getCrawlStatus().catch(() => null),
      ]);
      setHealth(h);
      setStats(s);
      setCrawlStatus(c);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refresh();
    const interval = setInterval(refresh, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleStartCrawl = async (platform: string) => {
    setCrawling((prev) => ({ ...prev, [platform]: true }));
    try {
      const result = await startCrawl(platform, undefined, 5);
      setMessages((prev) => [
        ...prev,
        `[${platformLabel(platform)}] ${(result as any).message || "크롤링 시작"}`,
      ]);
    } catch {
      setMessages((prev) => [...prev, `[${platformLabel(platform)}] 크롤링 시작 실패`]);
    } finally {
      setCrawling((prev) => ({ ...prev, [platform]: false }));
    }
  };

  const handleStartAll = async () => {
    setCrawling({ musinsa: true, ably: true, "29cm": true });
    try {
      const result = await startCrawlAll(3);
      setMessages((prev) => [...prev, `[전체] ${(result as any).message || "전체 크롤링 시작"}`]);
    } catch {
      setMessages((prev) => [...prev, "[전체] 크롤링 시작 실패"]);
    } finally {
      setCrawling({});
    }
  };

  const platforms = ["musinsa", "ably", "29cm"] as const;

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">관리 대시보드</h1>
          <p className="text-sm text-muted-foreground mt-1">
            크롤링, 임베딩, 시스템 상태를 관리합니다.
          </p>
        </div>
        <button
          onClick={refresh}
          className="flex items-center gap-2 px-4 py-2 text-sm rounded-lg border border-border hover:bg-accent transition-colors"
        >
          <RefreshCw className={cn("w-4 h-4", loading && "animate-spin")} />
          새로고침
        </button>
      </div>

      {/* System Status */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatusCard
          label="시스템 상태"
          value={health?.status === "healthy" ? "정상" : "확인 필요"}
          icon={health?.status === "healthy" ? CheckCircle2 : AlertCircle}
          color={health?.status === "healthy" ? "text-emerald-500" : "text-yellow-500"}
        />
        <StatusCard
          label="CLIP 모델"
          value={health?.model_loaded ? "로드됨" : "미로드"}
          icon={Server}
          color={health?.model_loaded ? "text-emerald-500" : "text-muted-foreground"}
        />
        <StatusCard
          label="전체 상품"
          value={health?.total_products?.toLocaleString() ?? "0"}
          icon={Database}
          color="text-blue-500"
        />
        <StatusCard
          label="임베딩 완료"
          value={health?.total_embedded?.toLocaleString() ?? "0"}
          icon={Download}
          color="text-purple-500"
        />
      </section>

      {/* Crawl Controls */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold">크롤링</h2>
          <button
            onClick={handleStartAll}
            disabled={Object.values(crawling).some(Boolean)}
            className="flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-lg bg-foreground text-background hover:opacity-90 disabled:opacity-50 transition-all"
          >
            <Play className="w-4 h-4" />
            전체 크롤링
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {platforms.map((p) => {
            const dbInfo = crawlStatus?.database?.find((d) => d.platform === p);
            const jobInfo = crawlStatus?.jobs?.[p];
            const isRunning = crawling[p] || jobInfo?.status === "running";

            return (
              <div
                key={p}
                className="rounded-xl border border-border bg-card p-4 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-sm">{platformLabel(p)}</span>
                  {isRunning ? (
                    <span className="flex items-center gap-1 text-xs text-yellow-500">
                      <Loader2 className="w-3 h-3 animate-spin" />
                      진행 중
                    </span>
                  ) : jobInfo?.status === "completed" ? (
                    <span className="flex items-center gap-1 text-xs text-emerald-500">
                      <CheckCircle2 className="w-3 h-3" />
                      완료
                    </span>
                  ) : null}
                </div>

                <div className="grid grid-cols-2 gap-2 text-xs text-muted-foreground">
                  <div>
                    <p className="font-medium text-foreground text-lg">
                      {dbInfo?.total_products?.toLocaleString() ?? "0"}
                    </p>
                    <p>수집된 상품</p>
                  </div>
                  <div>
                    <p className="font-medium text-foreground text-lg">
                      {dbInfo?.embedded_products?.toLocaleString() ?? "0"}
                    </p>
                    <p>임베딩 완료</p>
                  </div>
                </div>

                {dbInfo?.last_crawl && (
                  <p className="text-[10px] text-muted-foreground">
                    마지막 크롤링: {new Date(dbInfo.last_crawl).toLocaleString("ko-KR")}
                  </p>
                )}

                <button
                  onClick={() => handleStartCrawl(p)}
                  disabled={isRunning}
                  className="w-full py-2 text-xs font-medium rounded-lg border border-border hover:bg-accent disabled:opacity-50 transition-colors"
                >
                  {isRunning ? "크롤링 중..." : "크롤링 시작"}
                </button>
              </div>
            );
          })}
        </div>
      </section>

      {/* Category Stats */}
      {stats?.by_category && Object.keys(stats.by_category).length > 0 && (
        <section className="space-y-3">
          <h2 className="text-lg font-semibold">카테고리별 상품 수</h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {Object.entries(stats.by_category as Record<string, number>)
              .sort(([, a], [, b]) => b - a)
              .map(([cat, count]) => (
                <div key={cat} className="rounded-lg border border-border bg-card p-3">
                  <p className="text-xs text-muted-foreground capitalize">{cat}</p>
                  <p className="text-lg font-semibold mt-0.5">{count.toLocaleString()}</p>
                </div>
              ))}
          </div>
        </section>
      )}

      {/* Log Messages */}
      {messages.length > 0 && (
        <section className="space-y-2">
          <h2 className="text-lg font-semibold">로그</h2>
          <div className="rounded-xl border border-border bg-card p-4 max-h-48 overflow-y-auto font-mono text-xs space-y-1">
            {messages.map((msg, i) => (
              <p key={i} className="text-muted-foreground">
                <span className="text-foreground/50">
                  {new Date().toLocaleTimeString("ko-KR")}
                </span>{" "}
                {msg}
              </p>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

function StatusCard({
  label,
  value,
  icon: Icon,
  color,
}: {
  label: string;
  value: string;
  icon: any;
  color: string;
}) {
  return (
    <div className="rounded-xl border border-border bg-card p-4 flex items-start gap-3">
      <div className={cn("p-2 rounded-lg bg-accent", color)}>
        <Icon className="w-5 h-5" />
      </div>
      <div>
        <p className="text-xs text-muted-foreground">{label}</p>
        <p className="text-lg font-semibold mt-0.5">{value}</p>
      </div>
    </div>
  );
}
