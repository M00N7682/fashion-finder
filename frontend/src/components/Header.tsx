"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Search, Settings2, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

export default function Header() {
  const pathname = usePathname();

  return (
    <header
      className="sticky top-0 z-50 bg-[var(--bg-card)] border-b"
      style={{ borderColor: "var(--border)", height: "var(--header-height)" }}
    >
      <div className="flex items-center justify-between h-full px-4 mx-auto" style={{ maxWidth: "var(--container-max)" }}>
        <Link href="/" className="flex items-center gap-2 group">
          <div className="flex items-center justify-center w-7 h-7 rounded-lg bg-[var(--text-primary)] text-[var(--bg-card)] group-hover:scale-105 transition-transform">
            <Sparkles className="w-3.5 h-3.5" />
          </div>
          <span className="text-[15px] font-bold tracking-tight">
            Fashion<span className="font-normal" style={{ color: "var(--text-muted)" }}>Finder</span>
          </span>
        </Link>

        <nav className="flex items-center gap-0.5">
          {[
            { href: "/", label: "검색", icon: Search },
            { href: "/admin", label: "관리", icon: Settings2 },
          ].map(({ href, label, icon: Icon }) => (
            <Link
              key={href}
              href={href}
              className={cn(
                "flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[13px] font-medium transition-all",
                pathname === href
                  ? "bg-[var(--text-primary)] text-[var(--bg-card)]"
                  : "hover:bg-[var(--border)]"
              )}
              style={pathname !== href ? { color: "var(--text-secondary)" } : undefined}
            >
              <Icon className="w-3.5 h-3.5" />
              {label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
