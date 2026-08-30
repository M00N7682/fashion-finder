export interface Product {
  id: string;
  platform: string;
  platform_product_id: string;
  name: string;
  brand: string | null;
  price: number;
  original_price: number | null;
  discount_rate: number | null;
  currency: string;
  category: string | null;
  sub_category: string | null;
  color: string | null;
  season: string | null;
  gender: string | null;
  image_url: string;
  thumbnail_url: string | null;
  product_url: string;
  description: string | null;
  rating: number | null;
  review_count: number | null;
  is_embedded: boolean;
  crawled_at: string;
  updated_at: string;
}

export interface SearchResult {
  product: Product;
  similarity_score: number;
  distance: number;
}

export interface SearchResponse {
  results: SearchResult[];
  total: number;
  query_text: string | null;
  has_image: boolean;
  processing_time_ms: number;
}

export interface PriceComparisonItem {
  platform: string;
  product_id: string;
  name: string;
  price: number;
  original_price: number | null;
  discount_rate: number | null;
  product_url: string;
  image_url: string;
  similarity_score: number;
}

export interface PriceComparison {
  product_name: string;
  brand: string | null;
  category: string | null;
  items: PriceComparisonItem[];
  lowest_price: number;
  highest_price: number;
  average_price: number;
}

export interface SearchFilters {
  text_query?: string;
  platforms?: string[];
  category?: string;
  min_price?: number;
  max_price?: number;
  gender?: string;
  color?: string;
  season?: string;
  top_k?: number;
}

export interface CrawlStatus {
  platform: string;
  total_products: number;
  embedded_products: number;
  last_crawl: string | null;
}

export interface HealthStatus {
  status: string;
  version: string;
  model_loaded: boolean;
  total_products: number;
  total_embedded: number;
  vector_store_count: number;
}
