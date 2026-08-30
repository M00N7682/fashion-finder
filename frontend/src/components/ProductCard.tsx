"use client";

import { ExternalLink, Star } from "lucide-react";
import { cn, formatPrice, formatDiscount, platformLabel, platformColor, similarityToPercent } from "@/lib/utils";
import type { SearchResult } from "@/types";
import { motion } from "framer-motion";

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
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.04 }}
    >
      <a
        href={product.product_url}
        target="_blank"
        rel="noopener noreferrer"
        className="group block rounded-xl overflow-hidden border border-border bg-card hover:shadow-xl hover:shadow-black/5 dark:hover:shadow-white/5 transition-all duration-300 hover:-translate-y-1"
      >
        <div className="relative aspect-[3/4] overflow-hidden bg-muted">
          <img
            src={product.image_url || product.thumbnail_url || ""}
            alt={product.name}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
            loading="lazy"
            onError={(e) => {
              (e.target as HTMLImageElement).src =
                "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='267' fill='%23e4e4e7'%3E%3Crect width='200' height='267'/%3E%3Ctext x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' fill='%23a1a1aa' font-size='14'%3ENo Image%3C/text%3E%3C/svg%3E";
            }}
          />

          <div className="absolute top-2 left-2 flex gap-1.5">
            <span
              className="px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider rounded-md text-white"
              style={{ backgroundColor: platformColor(product.platform) }}
            >
              {platformLabel(product.platform)}
            </span>
            {hasDiscount && (
              <span className="px-2 py-0.5 text-[10px] font-bold rounded-md bg-red-500 text-white">
                {formatDiscount(product.discount_rate)}
              </span>
            )}
          </div>

          <div className="absolute top-2 right-2">
            <div
              className={cn(
                "px-2 py-0.5 text-[10px] font-bold rounded-md backdrop-blur-sm",
                simPercent >= 80
                  ? "bg-emerald-500/90 text-white"
                  : simPercent >= 60
                  ? "bg-blue-500/90 text-white"
                  : "bg-black/50 text-white"
              )}
            >
              {simPercent}% 일치
            </div>
          </div>

          <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
          <div className="absolute bottom-3 right-3 opacity-0 group-hover:opacity-100 transition-all transform translate-y-2 group-hover:translate-y-0">
            <div className="p-2 rounded-full bg-white/90 dark:bg-black/90 shadow-lg">
              <ExternalLink className="w-4 h-4" />
            </div>
          </div>
        </div>

        <div className="p-3 space-y-1.5">
          {product.brand && (
            <p className="text-[11px] font-medium text-muted-foreground uppercase tracking-wider truncate">
              {product.brand}
            </p>
          )}
          <h3 className="text-sm font-medium leading-snug line-clamp-2 group-hover:text-foreground/80 transition-colors">
            {product.name}
          </h3>
          <div className="flex items-baseline gap-2">
            <span className="text-base font-bold">
              {formatPrice(product.price)}
            </span>
            {hasDiscount && product.original_price && (
              <span className="text-xs text-muted-foreground line-through">
                {formatPrice(product.original_price)}
              </span>
            )}
          </div>
          {product.rating && (
            <div className="flex items-center gap-1 text-xs text-muted-foreground">
              <Star className="w-3 h-3 fill-yellow-400 text-yellow-400" />
              <span>{product.rating.toFixed(1)}</span>
              {product.review_count != null && (
                <span>({product.review_count.toLocaleString()})</span>
              )}
            </div>
          )}
        </div>
      </a>
    </motion.div>
  );
}
