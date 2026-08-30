"use client";

import { ArrowRight, TrendingDown } from "lucide-react";
import { formatPrice, platformLabel, platformColor, formatDiscount, similarityToPercent } from "@/lib/utils";
import type { PriceComparison } from "@/types";
import { motion } from "framer-motion";

interface PriceCompareCardProps {
  comparison: PriceComparison;
  index: number;
}

export default function PriceCompareCard({ comparison, index }: PriceCompareCardProps) {
  const savings = comparison.highest_price - comparison.lowest_price;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.06 }}
      className="rounded-xl border border-border bg-card overflow-hidden"
    >
      <div className="p-4 border-b border-border bg-accent/30">
        <div className="flex items-start justify-between">
          <div>
            <h3 className="font-semibold text-sm">{comparison.product_name}</h3>
            {comparison.brand && (
              <p className="text-xs text-muted-foreground mt-0.5">
                {comparison.brand}
              </p>
            )}
          </div>
          {savings > 0 && (
            <div className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-emerald-500/10 text-emerald-600 dark:text-emerald-400">
              <TrendingDown className="w-3.5 h-3.5" />
              <span className="text-xs font-bold">
                최대 {formatPrice(savings)} 절약
              </span>
            </div>
          )}
        </div>
      </div>

      <div className="divide-y divide-border">
        {comparison.items.map((item, i) => {
          const isLowest = item.price === comparison.lowest_price;
          return (
            <a
              key={`${item.platform}-${item.product_id}`}
              href={item.product_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-3 p-3 hover:bg-accent/50 transition-colors group"
            >
              <div className="w-16 h-16 rounded-lg overflow-hidden bg-muted flex-shrink-0">
                <img
                  src={item.image_url}
                  alt={item.name}
                  className="w-full h-full object-cover"
                  loading="lazy"
                />
              </div>

              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <span
                    className="px-1.5 py-0.5 text-[10px] font-bold rounded text-white"
                    style={{ backgroundColor: platformColor(item.platform) }}
                  >
                    {platformLabel(item.platform)}
                  </span>
                  <span className="text-[10px] text-muted-foreground">
                    {similarityToPercent(item.similarity_score)}% 일치
                  </span>
                </div>
                <p className="text-xs text-muted-foreground mt-1 truncate">
                  {item.name}
                </p>
              </div>

              <div className="text-right flex-shrink-0">
                <div className="flex items-center gap-2">
                  <span className={`text-sm font-bold ${isLowest ? "text-emerald-600 dark:text-emerald-400" : ""}`}>
                    {formatPrice(item.price)}
                  </span>
                  {isLowest && comparison.items.length > 1 && (
                    <span className="text-[10px] font-bold text-emerald-600 dark:text-emerald-400 bg-emerald-500/10 px-1.5 py-0.5 rounded">
                      최저가
                    </span>
                  )}
                </div>
                {item.discount_rate != null && item.discount_rate > 0 && item.original_price && (
                  <p className="text-[10px] text-muted-foreground line-through">
                    {formatPrice(item.original_price)}
                  </p>
                )}
              </div>

              <ArrowRight className="w-4 h-4 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0" />
            </a>
          );
        })}
      </div>
    </motion.div>
  );
}
