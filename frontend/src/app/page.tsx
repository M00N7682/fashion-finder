"use client";

import { useState } from "react";
import { Search, ArrowRight, Zap, ShieldCheck, BarChart3 } from "lucide-react";
import ImageUpload from "@/components/ImageUpload";
import SearchFiltersPanel from "@/components/SearchFilters";
import ResultsGrid from "@/components/ResultsGrid";
import PriceCompareCard from "@/components/PriceCompareCard";
import { searchProducts, priceCompare } from "@/lib/api";
import { cn } from "@/lib/utils";
import type { SearchFilters, SearchResponse, PriceComparison } from "@/types";

type ViewMode = "search" | "compare";

export default function HomePage() {
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [filters, setFilters] = useState<SearchFilters>({ top_k: 30 });
  const [textQuery, setTextQuery] = useState("");
  const [viewMode, setViewMode] = useState<ViewMode>("search");

  const [searchResults, setSearchResults] = useState<SearchResponse | null>(null);
  const [compareResults, setCompareResults] = useState<PriceComparison[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const hasInput = imageFile !== null || textQuery.trim().length > 0;

  const handleSearch = async () => {
    if (!hasInput) return;

    setIsLoading(true);
    setError(null);

    try {
      const searchFilters: SearchFilters = {
        ...filters,
        text_query: textQuery.trim() || undefined,
      };

      if (viewMode === "search") {
        const resp = await searchProducts(searchFilters, imageFile);
        setSearchResults(resp);
      } else {
        const resp = await priceCompare(textQuery.trim() || undefined, imageFile);
        setCompareResults(resp);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "검색 중 오류가 발생했습니다.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSearch();
    }
  };

  const showHero = !searchResults && compareResults.length === 0 && !isLoading;

  return (
    <div className="max-w-7xl mx-auto px-4 py-6">
      {showHero && (
        <div className="text-center py-12 mb-8 fade-in">
          <h1 className="text-4xl sm:text-5xl font-bold tracking-tight">
            원하는 옷,{" "}
            <span className="bg-gradient-to-r from-pink-500 via-purple-500 to-indigo-500 bg-clip-text text-transparent">
              AI로 찾고
            </span>{" "}
            비교하세요
          </h1>
          <p className="mt-4 text-lg text-muted-foreground max-w-xl mx-auto">
            이미지를 업로드하면 무신사 · 에이블리 · 29CM에서
            <br className="hidden sm:block" />
            가장 비슷한 상품을 찾아 가격까지 비교해드립니다.
          </p>
          <div className="flex justify-center gap-6 mt-8 text-sm text-muted-foreground">
            <div className="flex items-center gap-2">
              <Zap className="w-4 h-4 text-yellow-500" />
              CLIP AI 기반
            </div>
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-500" />
              3개 플랫폼
            </div>
            <div className="flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-blue-500" />
              실시간 가격비교
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-[320px_1fr] gap-6">
        {/* Search Panel */}
        <aside className="space-y-4">
          <ImageUpload onImageSelect={setImageFile} selectedImage={imageFile} />

          <div className="relative">
            <input
              type="text"
              value={textQuery}
              onChange={(e) => setTextQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="검정색 블라우스 여름용..."
              className="w-full px-4 py-3 pr-10 text-sm rounded-xl border border-border bg-card focus:outline-none focus:ring-2 focus:ring-ring placeholder:text-muted-foreground"
            />
            <Search className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          </div>

          <div className="flex gap-2">
            <button
              onClick={() => setViewMode("search")}
              className={cn(
                "flex-1 py-2 text-sm rounded-lg border transition-all",
                viewMode === "search"
                  ? "bg-foreground text-background border-foreground"
                  : "bg-card text-foreground border-border hover:border-foreground/30"
              )}
            >
              유사 상품
            </button>
            <button
              onClick={() => setViewMode("compare")}
              className={cn(
                "flex-1 py-2 text-sm rounded-lg border transition-all",
                viewMode === "compare"
                  ? "bg-foreground text-background border-foreground"
                  : "bg-card text-foreground border-border hover:border-foreground/30"
              )}
            >
              가격 비교
            </button>
          </div>

          <SearchFiltersPanel filters={filters} onChange={setFilters} />

          <button
            onClick={handleSearch}
            disabled={!hasInput || isLoading}
            className={cn(
              "w-full py-3 rounded-xl text-sm font-semibold transition-all flex items-center justify-center gap-2",
              hasInput && !isLoading
                ? "bg-foreground text-background hover:opacity-90 active:scale-[0.98]"
                : "bg-muted text-muted-foreground cursor-not-allowed"
            )}
          >
            {isLoading ? (
              <>
                <div className="w-4 h-4 border-2 border-background/30 border-t-background rounded-full animate-spin" />
                검색 중...
              </>
            ) : (
              <>
                검색하기
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </aside>

        {/* Results */}
        <section className="min-h-[400px]">
          {error && (
            <div className="mb-4 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-600 dark:text-red-400 text-sm fade-in">
              {error}
            </div>
          )}

          {viewMode === "search" ? (
            <ResultsGrid results={searchResults} isLoading={isLoading} />
          ) : (
            <div className="space-y-4">
              {isLoading && (
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <div className="w-4 h-4 border-2 border-foreground/20 border-t-foreground rounded-full animate-spin" />
                  플랫폼별 가격을 비교하고 있습니다...
                </div>
              )}
              {!isLoading && compareResults.length === 0 && searchResults === null && (
                <div className="flex flex-col items-center justify-center py-20 text-muted-foreground text-center">
                  <BarChart3 className="w-10 h-10 mb-3 opacity-50" />
                  <p className="text-sm">이미지나 검색어로 가격비교를 시작하세요.</p>
                </div>
              )}
              {compareResults.map((comp, i) => (
                <PriceCompareCard key={i} comparison={comp} index={i} />
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
