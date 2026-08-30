"use client";

import { useState } from "react";
import { Search, ArrowRight, Camera, Type, BarChart3, Sparkles, Image as ImageIcon } from "lucide-react";
import ImageUpload from "@/components/ImageUpload";
import SearchFiltersPanel from "@/components/SearchFilters";
import ResultsGrid from "@/components/ResultsGrid";
import PriceCompareCard from "@/components/PriceCompareCard";
import { searchProducts, priceCompare } from "@/lib/api";
import { cn } from "@/lib/utils";
import type { SearchFilters, SearchResponse, PriceComparison } from "@/types";

type SearchMode = "image" | "text";
type ViewMode = "search" | "compare";

export default function HomePage() {
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [filters, setFilters] = useState<SearchFilters>({ top_k: 30 });
  const [textQuery, setTextQuery] = useState("");
  const [searchMode, setSearchMode] = useState<SearchMode>("image");
  const [viewMode, setViewMode] = useState<ViewMode>("search");
  const [searchResults, setSearchResults] = useState<SearchResponse | null>(null);
  const [compareResults, setCompareResults] = useState<PriceComparison[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const hasInput = imageFile !== null || textQuery.trim().length > 0;
  const showHero = !searchResults && compareResults.length === 0 && !isLoading;

  const handleSearch = async () => {
    if (!hasInput) return;
    setIsLoading(true);
    setError(null);
    try {
      const searchFilters: SearchFilters = { ...filters, text_query: textQuery.trim() || undefined };
      if (viewMode === "search") {
        const resp = await searchProducts(searchFilters, imageFile);
        setSearchResults(resp);
        setCompareResults([]);
      } else {
        const resp = await priceCompare(textQuery.trim() || undefined, imageFile);
        setCompareResults(resp);
        setSearchResults(null);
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

  return (
    <div style={{ maxWidth: "var(--container-max)" }} className="mx-auto px-4 py-6">
      {/* Hero */}
      {showHero && (
        <div className="text-center py-16 mb-6 fade-up">
          <h1 className="text-[clamp(28px,5vw,44px)] font-bold tracking-tight leading-tight">
            원하는 옷, 사진 한 장으로{" "}
            <span className="relative inline-block">
              찾고 비교
              <span className="absolute -bottom-1 left-0 right-0 h-3 -z-10 opacity-50" style={{ background: "linear-gradient(90deg, rgba(242,153,74,0.56), rgba(255,77,109,0.4))" }} />
            </span>
            하세요
          </h1>
          <p className="mt-3 text-[15px] max-w-md mx-auto" style={{ color: "var(--text-secondary)" }}>
            이미지를 업로드하면 무신사 · 에이블리 · 29CM에서
            가장 비슷한 상품을 찾아 최저가를 비교해드립니다.
          </p>
          <div className="flex justify-center gap-8 mt-8 text-[13px]" style={{ color: "var(--text-muted)" }}>
            <div className="flex items-center gap-2">
              <Sparkles className="w-4 h-4" style={{ color: "var(--accent)" }} />
              CLIP AI 비전
            </div>
            <div className="flex items-center gap-2">
              <BarChart3 className="w-4 h-4" style={{ color: "var(--brand-green)" }} />
              실시간 가격비교
            </div>
          </div>
        </div>
      )}

      {/* Search Area */}
      <div className="grid grid-cols-1 lg:grid-cols-[var(--sidebar-width)_1fr] gap-6">
        <aside className="space-y-4">
          {/* Mode toggle */}
          <div className="flex rounded-lg overflow-hidden" style={{ border: "1px solid var(--border)" }}>
            {[
              { mode: "image" as SearchMode, label: "이미지 검색", icon: Camera },
              { mode: "text" as SearchMode, label: "텍스트 검색", icon: Type },
            ].map(({ mode, label, icon: Icon }) => (
              <button
                key={mode}
                onClick={() => setSearchMode(mode)}
                className="flex-1 flex items-center justify-center gap-1.5 py-2.5 text-[13px] font-medium transition-colors"
                style={{
                  background: searchMode === mode ? "var(--text-primary)" : "var(--bg-card)",
                  color: searchMode === mode ? "var(--bg-card)" : "var(--text-secondary)",
                }}
              >
                <Icon className="w-3.5 h-3.5" />
                {label}
              </button>
            ))}
          </div>

          {/* Image upload or text search */}
          {searchMode === "image" ? (
            <ImageUpload onImageSelect={setImageFile} selectedImage={imageFile} />
          ) : null}

          {/* Text input */}
          <div className="relative">
            <input
              type="text"
              value={textQuery}
              onChange={(e) => setTextQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={searchMode === "image" ? "추가 설명 (선택) - 검정색 블라우스 여름용..." : "검색어 입력 - 오버사이즈 니트 베이지..."}
              className="w-full px-4 py-3 pr-10 text-[14px] rounded-lg outline-none transition-shadow"
              style={{
                border: "1px solid var(--border-strong)",
                background: "var(--bg-card)",
                boxShadow: "var(--shadow-card)",
              }}
              onFocus={(e) => (e.target.style.borderColor = "var(--accent)")}
              onBlur={(e) => (e.target.style.borderColor = "var(--border-strong)")}
            />
            <Search className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4" style={{ color: "var(--text-muted)" }} />
          </div>

          {/* View mode */}
          <div className="flex gap-2">
            {[
              { mode: "search" as ViewMode, label: "유사 상품" },
              { mode: "compare" as ViewMode, label: "가격 비교" },
            ].map(({ mode, label }) => (
              <button
                key={mode}
                onClick={() => setViewMode(mode)}
                className="flex-1 py-2 text-[13px] font-medium rounded-lg border transition-all"
                style={{
                  background: viewMode === mode ? "var(--text-primary)" : "var(--bg-card)",
                  color: viewMode === mode ? "var(--bg-card)" : "var(--text-primary)",
                  borderColor: viewMode === mode ? "var(--text-primary)" : "var(--border-strong)",
                }}
              >
                {label}
              </button>
            ))}
          </div>

          {/* Filters */}
          <SearchFiltersPanel filters={filters} onChange={setFilters} />

          {/* Search button */}
          <button
            onClick={handleSearch}
            disabled={!hasInput || isLoading}
            className="w-full py-3 rounded-lg text-[14px] font-semibold transition-all flex items-center justify-center gap-2"
            style={{
              background: hasInput && !isLoading ? "var(--text-primary)" : "var(--border)",
              color: hasInput && !isLoading ? "var(--bg-card)" : "var(--text-muted)",
              cursor: hasInput && !isLoading ? "pointer" : "not-allowed",
              opacity: hasInput && !isLoading ? 1 : 0.7,
            }}
          >
            {isLoading ? (
              <>
                <div className="w-4 h-4 border-2 rounded-full animate-spin" style={{ borderColor: "rgba(255,255,255,0.3)", borderTopColor: "#fff" }} />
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
            <div
              className="mb-4 px-4 py-3 rounded-lg text-[13px] fade-up"
              style={{ background: "rgba(201,0,0,0.06)", border: "1px solid rgba(201,0,0,0.15)", color: "var(--discount)" }}
            >
              {error}
            </div>
          )}

          {viewMode === "search" ? (
            <ResultsGrid results={searchResults} isLoading={isLoading} />
          ) : (
            <div className="space-y-3">
              {isLoading && (
                <div className="flex items-center gap-2 text-[13px]" style={{ color: "var(--text-secondary)" }}>
                  <div className="w-4 h-4 border-2 rounded-full animate-spin" style={{ borderColor: "var(--border-strong)", borderTopColor: "var(--text-primary)" }} />
                  플랫폼별 가격을 비교하고 있습니다...
                </div>
              )}
              {!isLoading && compareResults.length === 0 && !searchResults && (
                <div className="flex flex-col items-center justify-center py-24 text-center">
                  <BarChart3 className="w-10 h-10 mb-3" style={{ color: "var(--border-strong)" }} />
                  <p className="text-[13px]" style={{ color: "var(--text-secondary)" }}>
                    이미지나 검색어로 가격비교를 시작하세요.
                  </p>
                </div>
              )}
              {compareResults.map((comp, i) => (
                <PriceCompareCard key={i} comparison={comp} index={i} />
              ))}
            </div>
          )}

          {/* Empty state for initial */}
          {showHero && !error && (
            <div className="flex flex-col items-center justify-center py-20 text-center fade-up" style={{ animationDelay: "0.2s" }}>
              <div className="grid grid-cols-3 gap-2 mb-6 opacity-30">
                {Array.from({ length: 6 }).map((_, i) => (
                  <div key={i} className="w-20 h-24 rounded-lg" style={{ background: "var(--border)" }} />
                ))}
              </div>
              <p className="text-[13px]" style={{ color: "var(--text-muted)" }}>
                왼쪽에서 이미지를 업로드하거나 검색어를 입력하세요
              </p>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
