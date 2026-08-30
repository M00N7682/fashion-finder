import type {
  SearchResponse,
  SearchFilters,
  PriceComparison,
  HealthStatus,
  CrawlStatus,
  Product,
} from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const API_PREFIX = "/api/v1";

function apiUrl(path: string): string {
  return `${API_BASE}${API_PREFIX}${path}`;
}

export async function searchProducts(
  filters: SearchFilters,
  imageFile?: File | null
): Promise<SearchResponse> {
  const formData = new FormData();

  if (imageFile) {
    formData.append("image", imageFile);
  }
  if (filters.text_query) {
    formData.append("text_query", filters.text_query);
  }
  if (filters.platforms?.length) {
    formData.append("platforms", filters.platforms.join(","));
  }
  if (filters.category) {
    formData.append("category", filters.category);
  }
  if (filters.min_price !== undefined) {
    formData.append("min_price", String(filters.min_price));
  }
  if (filters.max_price !== undefined) {
    formData.append("max_price", String(filters.max_price));
  }
  if (filters.gender) {
    formData.append("gender", filters.gender);
  }
  if (filters.color) {
    formData.append("color", filters.color);
  }
  if (filters.season) {
    formData.append("season", filters.season);
  }
  formData.append("top_k", String(filters.top_k || 30));

  const resp = await fetch(apiUrl("/search/"), {
    method: "POST",
    body: formData,
  });

  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || `Search failed: ${resp.status}`);
  }

  return resp.json();
}

export async function priceCompare(
  textQuery?: string,
  imageFile?: File | null,
  topK = 30
): Promise<PriceComparison[]> {
  const formData = new FormData();

  if (imageFile) {
    formData.append("image", imageFile);
  }
  if (textQuery) {
    formData.append("text_query", textQuery);
  }
  formData.append("top_k", String(topK));

  const resp = await fetch(apiUrl("/search/price-compare"), {
    method: "POST",
    body: formData,
  });

  if (!resp.ok) throw new Error(`Price compare failed: ${resp.status}`);
  return resp.json();
}

export async function getHealth(): Promise<HealthStatus> {
  const resp = await fetch(`${API_BASE}/health`);
  if (!resp.ok) throw new Error("Health check failed");
  return resp.json();
}

export async function getProductStats(): Promise<Record<string, unknown>> {
  const resp = await fetch(apiUrl("/products/stats"));
  if (!resp.ok) throw new Error("Stats fetch failed");
  return resp.json();
}

export async function startCrawl(
  platform: string,
  category?: string,
  maxPages = 5
): Promise<Record<string, unknown>> {
  const params = new URLSearchParams({
    platform,
    max_pages: String(maxPages),
    embed: "true",
  });
  if (category) params.set("category", category);

  const resp = await fetch(apiUrl(`/crawl/start?${params}`), {
    method: "POST",
  });
  if (!resp.ok) throw new Error("Crawl start failed");
  return resp.json();
}

export async function startCrawlAll(maxPages = 3): Promise<Record<string, unknown>> {
  const params = new URLSearchParams({
    max_pages: String(maxPages),
    embed: "true",
  });

  const resp = await fetch(apiUrl(`/crawl/start-all?${params}`), {
    method: "POST",
  });
  if (!resp.ok) throw new Error("Crawl all start failed");
  return resp.json();
}

export async function getCrawlStatus(): Promise<{
  jobs: Record<string, unknown>;
  database: CrawlStatus[];
}> {
  const resp = await fetch(apiUrl("/crawl/status"));
  if (!resp.ok) throw new Error("Crawl status fetch failed");
  return resp.json();
}
