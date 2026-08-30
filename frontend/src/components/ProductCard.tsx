"use client";

import { ExternalLink, Star } from "lucide-react";
import { formatPrice, formatDiscount, platformLabel, similarityToPercent } from "@/lib/utils";
import type { SearchResult } from "@/types";
import { motion } from "framer-motion";

const PLATFORM_COLORS: Record<string, string> = {
  musinsa: "#000",
  ably: "#ff4d6d",
  "29cm": "#ff6b35",
};

interface ProductCardProps {
  result: SearchResult;
  index: number;
}

export default function ProductCard({ result, index }: ProductCardProps) {
  const { product, similarity_score } = result;
  const hasDiscount = product.discount_rate && product.discount_rate > 0;
  const simPercent = similarityToPercent(similarity_score);

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.03 }}
    >
      <a
        href={product.product_url}
        target="_blank"
        rel="noopener noreferrer"
        className="group block rounded-xl overflow-hidden transition-shadow duration-200 h-full"
        style={{ background: "var(--bg-card)", boxShadow: "none" }}
        onMouseEnter={(e) => (e.currentTarget.style.boxShadow = "var(--shadow-card)")}
        onMouseLeave={(e) => (e.currentTarget.style.boxShadow = "none")}
      >
        {/* Image */}
        <div className="relative overflow-hidden" style={{ height: 300 }}>
          <img
            src={product.image_url || product.thumbnail_url || ""}
            alt={product.name}
            className="w-full h-full object-cover group-hover:scale-[1.03] transition-transform duration-500"
            loading="lazy"
            onError={(e) => {
              (e.target as HTMLImageElement).src =
                "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='400' fill='%23f0f0f0'%3E%3Crect width='300' height='400'/%3E%3Ctext x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' fill='%23a1a1aa' font-size='14'%3ENo Image%3C/text%3E%3C/svg%3E";
            }}
          />

          {/* Badges overlay */}
          <div className="absolute bottom-3 left-3 right-3 flex items-end justify-between">
            <div className="flex gap-1">
              <span
                className="text-[10px] font-bold uppercase tracking-wide px-2 py-0.5 rounded text-white"
                style={{ background: PLATFORM_COLORS[product.platform] || "#666" }}
              >
                {platformLabel(product.platform)}
              </span>
              {hasDiscount && (
                <span className="text-[10px] font-bold px-2 py-0.5 rounded text-white" style={{ background: "var(--discount)" }}>
                  {formatDiscount(product.discount_rate)}
                </span>
              )}
            </div>
            <span
              className="text-[10px] font-semibold px-2 py-0.5 rounded-sm backdrop-blur-sm"
              style={{
                background: simPercent >= 80 ? "rgba(3,199,90,0.85)" : simPercent >= 60 ? "rgba(10,77,200,0.8)" : "rgba(0,0,0,0.55)",
                color: "#fff",
              }}
            >
              {simPercent}%
            </span>
          </div>

          {/* Hover overlay */}
          <div className="absolute inset-0 bg-black/0 group-hover:bg-black/5 transition-colors" />
          <div className="absolute top-3 right-3 opacity-0 group-hover:opacity-100 transition-opacity">
            <div className="p-1.5 rounded-md bg-white/80 backdrop-blur-sm shadow-sm">
              <ExternalLink className="w-3.5 h-3.5 text-black/70" />
            </div>
          </div>
        </div>

        {/* Info */}
        <div className="p-3" style={{ borderTop: "1px solid var(--border)" }}>
          {product.brand && (
            <p className="text-[11px] font-medium uppercase tracking-wide mb-0.5 line-clamp-1" style={{ color: "var(--text-secondary)" }}>
              {product.brand}
            </p>
          )}
          <h3 className="text-[13px] leading-[1.4] line-clamp-2 mb-2" style={{ color: "var(--text-primary)" }}>
            {product.name}
          </h3>
          <div className="flex items-baseline gap-2">
            <span className="text-[16px] font-bold" style={{ color: "var(--price-color)" }}>
              {formatPrice(product.price)}
            </span>
            {hasDiscount && product.original_price && (
              <span className="text-[12px] line-through" style={{ color: "var(--text-muted)" }}>
                {formatPrice(product.original_price)}
              </span>
            )}
          </div>
          {product.rating != null && product.rating > 0 && (
            <div className="flex items-center gap-1 mt-1.5 text-[11px]" style={{ color: "var(--text-secondary)" }}>
              <Star className="w-3 h-3 fill-amber-400 text-amber-400" />
              {product.rating.toFixed(1)}
              {product.review_count != null && <span>({product.review_count.toLocaleString()})</span>}
            </div>
          )}
        </div>
      </a>
    </motion.div>
  );
}
