"use client";

import { useState } from "react";
import { ChevronDown, RotateCcw } from "lucide-react";
import { cn, categoryLabel, platformLabel } from "@/lib/utils";
import type { SearchFilters as Filters } from "@/types";

const PLATFORMS = ["musinsa", "ably", "29cm"] as const;
const CATEGORIES = ["top", "bottom", "outer", "dress", "shoes", "bag"] as const;
const SEASONS = ["봄", "여름", "가을", "겨울"] as const;
const COLORS = ["검정", "흰색", "회색", "네이비", "베이지", "브라운", "빨강", "파랑", "핑크", "녹색"] as const;

interface SearchFiltersProps {
  filters: Filters;
  onChange: (filters: Filters) => void;
}

function FilterChip({ label, active, onClick }: { label: string; active: boolean; onClick: () => void }) {
  return (
    <button
      onClick={onClick}
      className="transition-all text-[13px] py-1 px-3 rounded-full border"
      style={{
        background: active ? "var(--accent-light)" : "var(--bg-card)",
        borderColor: active ? "var(--accent)" : "var(--border-strong)",
        color: active ? "var(--accent)" : "var(--text-primary)",
        fontWeight: active ? 600 : 400,
      }}
    >
      {label}
    </button>
  );
}

function FilterSection({ title, children, defaultOpen = false }: { title: string; children: React.ReactNode; defaultOpen?: boolean }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="py-3" style={{ borderBottom: "1px solid var(--border)" }}>
      <button
        onClick={() => setOpen(!open)}
        className="flex items-center justify-between w-full text-[13px] font-semibold capitalize"
      >
        {title}
        <ChevronDown className={cn("w-3.5 h-3.5 transition-transform", open && "rotate-180")} style={{ color: "var(--text-muted)" }} />
      </button>
      {open && <div className="flex flex-wrap gap-1.5 mt-2.5">{children}</div>}
    </div>
  );
}

export default function SearchFiltersPanel({ filters, onChange }: SearchFiltersProps) {
  const togglePlatform = (p: string) => {
    const current = filters.platforms || [];
    const updated = current.includes(p) ? current.filter((x) => x !== p) : [...current, p];
    onChange({ ...filters, platforms: updated.length ? updated : undefined });
  };

  const activeCount = [
    filters.platforms?.length,
    filters.category ? 1 : 0,
    filters.min_price || filters.max_price ? 1 : 0,
    filters.season ? 1 : 0,
    filters.color ? 1 : 0,
  ].reduce((a, b) => (a || 0) + (b || 0), 0);

  return (
    <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
      <div className="flex items-center justify-between mb-1">
        <span className="text-[12px] font-semibold uppercase tracking-wider" style={{ color: "var(--text-secondary)" }}>
          필터 {activeCount ? `(${activeCount})` : ""}
        </span>
        {activeCount ? (
          <button
            onClick={() => onChange({ text_query: filters.text_query, top_k: filters.top_k })}
            className="flex items-center gap-1 text-[11px] hover:underline"
            style={{ color: "var(--accent)" }}
          >
            <RotateCcw className="w-3 h-3" /> 초기화
          </button>
        ) : null}
      </div>

      <FilterSection title="플랫폼" defaultOpen>
        {PLATFORMS.map((p) => (
          <FilterChip key={p} label={platformLabel(p)} active={!!filters.platforms?.includes(p)} onClick={() => togglePlatform(p)} />
        ))}
      </FilterSection>

      <FilterSection title="카테고리" defaultOpen>
        {CATEGORIES.map((c) => (
          <FilterChip
            key={c}
            label={categoryLabel(c)}
            active={filters.category === c}
            onClick={() => onChange({ ...filters, category: filters.category === c ? undefined : c })}
          />
        ))}
      </FilterSection>

      <FilterSection title="가격">
        <div className="flex gap-2 w-full">
          <input
            type="number"
            placeholder="최소"
            value={filters.min_price ?? ""}
            onChange={(e) => onChange({ ...filters, min_price: e.target.value ? Number(e.target.value) : undefined })}
            className="w-full px-3 py-2 text-[13px] rounded-lg outline-none"
            style={{ border: "1px solid var(--border-strong)", background: "var(--bg-page)" }}
          />
          <span className="flex items-center text-[12px]" style={{ color: "var(--text-muted)" }}>~</span>
          <input
            type="number"
            placeholder="최대"
            value={filters.max_price ?? ""}
            onChange={(e) => onChange({ ...filters, max_price: e.target.value ? Number(e.target.value) : undefined })}
            className="w-full px-3 py-2 text-[13px] rounded-lg outline-none"
            style={{ border: "1px solid var(--border-strong)", background: "var(--bg-page)" }}
          />
        </div>
      </FilterSection>

      <FilterSection title="시즌">
        {SEASONS.map((s) => (
          <FilterChip key={s} label={s} active={filters.season === s} onClick={() => onChange({ ...filters, season: filters.season === s ? undefined : s })} />
        ))}
      </FilterSection>

      <FilterSection title="색상">
        {COLORS.map((c) => (
          <FilterChip key={c} label={c} active={filters.color === c} onClick={() => onChange({ ...filters, color: filters.color === c ? undefined : c })} />
        ))}
      </FilterSection>
    </div>
  );
}
