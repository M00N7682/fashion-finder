"use client";

import { Clock, PackageSearch } from "lucide-react";
import ProductCard from "./ProductCard";
import type { SearchResponse } from "@/types";

interface ResultsGridProps {
  results: SearchResponse | null;
  isLoading: boolean;
}

export default function ResultsGrid({ results, isLoading }: ResultsGridProps) {
  if (isLoading) {
    return (
      <div>
        <div className="flex items-center gap-2 text-[13px] mb-4" style={{ color: "var(--text-secondary)" }}>
          <div className="w-4 h-4 border-2 rounded-full animate-spin" style={{ borderColor: "var(--border-strong)", borderTopColor: "var(--text-primary)" }} />
          AI가 유사한 상품을 검색하고 있습니다...
        </div>
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
          {Array.from({ length: 8 }).map((_, i) => (
            <div key={i} className="rounded-xl overflow-hidden" style={{ border: "1px solid var(--border)" }}>
              <div style={{ height: 300 }} className="skeleton" />
              <div className="p-3 space-y-2">
                <div className="h-3 w-14 skeleton rounded" />
                <div className="h-3 w-full skeleton rounded" />
                <div className="h-4 w-20 skeleton rounded" />
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (!results) return null;

  if (results.total === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-24 text-center">
        <div className="w-14 h-14 rounded-full flex items-center justify-center mb-4" style={{ background: "var(--border)" }}>
          <PackageSearch className="w-6 h-6" style={{ color: "var(--text-muted)" }} />
        </div>
        <h3 className="text-[16px] font-semibold mb-1">검색 결과가 없습니다</h3>
        <p className="text-[13px] max-w-xs" style={{ color: "var(--text-secondary)" }}>
          다른 이미지를 업로드하거나 검색어를 변경해보세요. 아직 데이터가 없다면 관리 페이지에서 크롤링을 시작하세요.
        </p>
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <span className="text-[13px] font-medium">
          {results.total}개 상품
        </span>
        <div className="flex items-center gap-3">
          {results.query_text && (
            <span className="text-[12px]" style={{ color: "var(--text-muted)" }}>
              &ldquo;{results.query_text}&rdquo;
            </span>
          )}
          <span className="flex items-center gap-1 text-[11px]" style={{ color: "var(--text-muted)" }}>
            <Clock className="w-3 h-3" />
            {results.processing_time_ms.toFixed(0)}ms
          </span>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
        {results.results.map((result, i) => (
          <ProductCard key={result.product.id} result={result} index={i} />
        ))}
      </div>
    </div>
  );
}
