"use client";

import { ArrowRight, TrendingDown, ExternalLink } from "lucide-react";
import { formatPrice, platformLabel, formatDiscount, similarityToPercent } from "@/lib/utils";
import type { PriceComparison } from "@/types";
import { motion } from "framer-motion";

const PLATFORM_COLORS: Record<string, string> = {
  musinsa: "#000",
  ably: "#ff4d6d",
  "29cm": "#ff6b35",
};

export default function PriceCompareCard({ comparison, index }: { comparison: PriceComparison; index: number }) {
  const savings = comparison.highest_price - comparison.lowest_price;

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25, delay: index * 0.05 }}
      className="rounded-xl overflow-hidden"
      style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}
    >
      {/* Header */}
      <div className="px-4 py-3 flex items-start justify-between" style={{ borderBottom: "1px solid var(--border)" }}>
        <div className="min-w-0">
          <h3 className="text-[14px] font-semibold line-clamp-1">{comparison.product_name}</h3>
          {comparison.brand && (
            <p className="text-[11px] mt-0.5" style={{ color: "var(--text-secondary)" }}>{comparison.brand}</p>
          )}
        </div>
        {savings > 0 && (
          <div
            className="flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-bold flex-shrink-0 ml-3"
            style={{ background: "rgba(3,199,90,0.1)", color: "var(--brand-green)" }}
          >
            <TrendingDown className="w-3 h-3" />
            {formatPrice(savings)} 절약
          </div>
        )}
      </div>

      {/* Items */}
      <div>
        {comparison.items.map((item, i) => {
          const isLowest = item.price === comparison.lowest_price;
          return (
            <a
              key={`${item.platform}-${item.product_id}`}
              href={item.product_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-3 px-4 py-3 hover:bg-[var(--bg-page)] transition-colors group"
              style={{ borderBottom: i < comparison.items.length - 1 ? "1px solid var(--border)" : "none" }}
            >
              <div className="w-14 h-14 rounded-lg overflow-hidden flex-shrink-0" style={{ background: "var(--border)" }}>
                <img src={item.image_url} alt="" className="w-full h-full object-cover" loading="lazy" />
              </div>

              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-1.5 mb-0.5">
                  <span
                    className="text-[9px] font-bold uppercase tracking-wide px-1.5 py-px rounded text-white"
                    style={{ background: PLATFORM_COLORS[item.platform] || "#666" }}
                  >
                    {platformLabel(item.platform)}
                  </span>
                  <span className="text-[10px]" style={{ color: "var(--text-muted)" }}>
                    {similarityToPercent(item.similarity_score)}% 일치
                  </span>
                </div>
                <p className="text-[12px] truncate" style={{ color: "var(--text-secondary)" }}>{item.name}</p>
              </div>

              <div className="text-right flex-shrink-0 flex items-center gap-2">
                <div>
                  <span
                    className="text-[14px] font-bold"
                    style={{ color: isLowest ? "var(--brand-green)" : "var(--price-color)" }}
                  >
                    {formatPrice(item.price)}
                  </span>
                  {isLowest && comparison.items.length > 1 && (
                    <span
                      className="ml-1 text-[9px] font-bold px-1 py-px rounded"
                      style={{ background: "rgba(3,199,90,0.1)", color: "var(--brand-green)" }}
                    >
                      최저가
                    </span>
                  )}
                  {item.original_price && item.discount_rate && item.discount_rate > 0 && (
                    <p className="text-[10px] line-through" style={{ color: "var(--text-muted)" }}>
                      {formatPrice(item.original_price)}
                    </p>
                  )}
                </div>
                <ExternalLink className="w-3.5 h-3.5 opacity-0 group-hover:opacity-60 transition-opacity" />
              </div>
            </a>
          );
        })}
      </div>
    </motion.div>
  );
}
