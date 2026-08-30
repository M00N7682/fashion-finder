"use client";

import { Clock, Layers } from "lucide-react";
import ProductCard from "./ProductCard";
import type { SearchResponse } from "@/types";

interface ResultsGridProps {
  results: SearchResponse | null;
  isLoading: boolean;
}

export default function ResultsGrid({ results, isLoading }: ResultsGridProps) {
  if (isLoading) {
    return (
      <div className="space-y-4">
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <div className="w-4 h-4 border-2 border-foreground/20 border-t-foreground rounded-full animate-spin" />
          AI가 유사한 상품을 검색하고 있습니다...
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={i} className="rounded-xl overflow-hidden border border-border">
              <div className="aspect-[3/4] skeleton" />
              <div className="p-3 space-y-2">
                <div className="h-3 w-16 skeleton rounded" />
                <div className="h-4 w-full skeleton rounded" />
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
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <div className="p-4 rounded-full bg-accent mb-4">
          <Layers className="w-8 h-8 text-muted-foreground" />
        </div>
        <h3 className="text-lg font-semibold">검색 결과가 없습니다</h3>
        <p className="text-sm text-muted-foreground mt-1 max-w-sm">
          다른 이미지를 업로드하거나 검색어를 변경해보세요.
          데이터가 아직 수집되지 않았다면 관리 페이지에서 크롤링을 시작하세요.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-sm font-medium">
            {results.total}개 상품 발견
          </span>
          <span className="flex items-center gap-1 text-xs text-muted-foreground">
            <Clock className="w-3 h-3" />
            {results.processing_time_ms.toFixed(0)}ms
          </span>
        </div>
        {results.query_text && (
          <span className="text-xs text-muted-foreground">
            &quot;{results.query_text}&quot;
          </span>
        )}
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3">
        {results.results.map((result, i) => (
          <ProductCard key={result.product.id} result={result} index={i} />
        ))}
      </div>
    </div>
  );
}
