"use client";

import { useState } from "react";
import { ChevronDown, Filter, RotateCcw } from "lucide-react";
import { cn, categoryLabel, platformLabel } from "@/lib/utils";
import type { SearchFilters as Filters } from "@/types";

const PLATFORMS = ["musinsa", "ably", "29cm"] as const;
const CATEGORIES = ["top", "bottom", "outer", "dress", "shoes", "bag"] as const;
const SEASONS = ["봄", "여름", "가을", "겨울"] as const;
const COLORS = [
  "검정", "흰색", "회색", "네이비", "베이지", "브라운",
  "빨강", "파랑", "녹색", "핑크", "노랑", "보라",
] as const;

interface SearchFiltersProps {
  filters: Filters;
  onChange: (filters: Filters) => void;
}

export default function SearchFiltersPanel({ filters, onChange }: SearchFiltersProps) {
  const [expanded, setExpanded] = useState(false);

  const togglePlatform = (p: string) => {
    const current = filters.platforms || [];
    const updated = current.includes(p)
      ? current.filter((x) => x !== p)
      : [...current, p];
    onChange({ ...filters, platforms: updated.length ? updated : undefined });
  };

  const reset = () => {
    onChange({
      text_query: filters.text_query,
      top_k: filters.top_k,
    });
  };

  return (
    <div className="space-y-3">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-2 text-sm font-medium text-muted-foreground hover:text-foreground transition-colors"
      >
        <Filter className="w-4 h-4" />
        상세 필터
        <ChevronDown
          className={cn(
            "w-4 h-4 transition-transform",
            expanded && "rotate-180"
          )}
        />
      </button>

      {expanded && (
        <div className="space-y-4 p-4 rounded-xl bg-card border border-border fade-in">
          <div>
            <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
              플랫폼
            </label>
            <div className="flex flex-wrap gap-2 mt-2">
              {PLATFORMS.map((p) => (
                <button
                  key={p}
                  onClick={() => togglePlatform(p)}
                  className={cn(
                    "px-3 py-1.5 text-sm rounded-lg border transition-all",
                    filters.platforms?.includes(p)
                      ? "bg-foreground text-background border-foreground"
                      : "bg-card text-foreground border-border hover:border-foreground/30"
                  )}
                >
                  {platformLabel(p)}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
              카테고리
            </label>
            <div className="flex flex-wrap gap-2 mt-2">
              {CATEGORIES.map((c) => (
                <button
                  key={c}
                  onClick={() =>
                    onChange({
                      ...filters,
                      category: filters.category === c ? undefined : c,
                    })
                  }
                  className={cn(
                    "px-3 py-1.5 text-sm rounded-lg border transition-all",
                    filters.category === c
                      ? "bg-foreground text-background border-foreground"
                      : "bg-card text-foreground border-border hover:border-foreground/30"
                  )}
                >
                  {categoryLabel(c)}
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
                최소 가격
              </label>
              <input
                type="number"
                placeholder="0"
                value={filters.min_price ?? ""}
                onChange={(e) =>
                  onChange({
                    ...filters,
                    min_price: e.target.value ? Number(e.target.value) : undefined,
                  })
                }
                className="w-full mt-1.5 px-3 py-2 text-sm rounded-lg border border-border bg-background focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
                최대 가격
              </label>
              <input
                type="number"
                placeholder="∞"
                value={filters.max_price ?? ""}
                onChange={(e) =>
                  onChange({
                    ...filters,
                    max_price: e.target.value ? Number(e.target.value) : undefined,
                  })
                }
                className="w-full mt-1.5 px-3 py-2 text-sm rounded-lg border border-border bg-background focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>
          </div>

          <div>
            <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
              시즌
            </label>
            <div className="flex flex-wrap gap-2 mt-2">
              {SEASONS.map((s) => (
                <button
                  key={s}
                  onClick={() =>
                    onChange({
                      ...filters,
                      season: filters.season === s ? undefined : s,
                    })
                  }
                  className={cn(
                    "px-3 py-1.5 text-sm rounded-lg border transition-all",
                    filters.season === s
                      ? "bg-foreground text-background border-foreground"
                      : "bg-card text-foreground border-border hover:border-foreground/30"
                  )}
                >
                  {s}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
              색상
            </label>
            <div className="flex flex-wrap gap-2 mt-2">
              {COLORS.map((c) => (
                <button
                  key={c}
                  onClick={() =>
                    onChange({
                      ...filters,
                      color: filters.color === c ? undefined : c,
                    })
                  }
                  className={cn(
                    "px-3 py-1.5 text-sm rounded-lg border transition-all",
                    filters.color === c
                      ? "bg-foreground text-background border-foreground"
                      : "bg-card text-foreground border-border hover:border-foreground/30"
                  )}
                >
                  {c}
                </button>
              ))}
            </div>
          </div>

          <button
            onClick={reset}
            className="flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            필터 초기화
          </button>
        </div>
      )}
    </div>
  );
}
