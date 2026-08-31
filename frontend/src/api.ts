export interface SelectorsConfig {
  item: string;
  title?: string;
  price?: string;
  availability?: string;
  rating?: string;
  url?: string;
  company?: string;
  location?: string;
  tags?: string;
  posted?: string;
}

export interface PreviewResult {
  domain: string;
  estimated_count: number;
  fields: string[];
  sample: Record<string, string>[];
}

export interface ScrapeResult {
  task_id: number;
  type: string;
  url: string;
  domain: string;
  count: number;
  duration_seconds: number;
  csv_filename: string;
  data: Record<string, string>[];
}

export interface TaskOut {
  id: number;
  type: string;
  url: string;
  domain: string;
  csv_filename: string;
  count: number;
  limit: number;
  duration_seconds: number;
  created_at: string;
}

export interface ScholarshipRequest {
  url: string;
  limit: number;
  keywords?: string;
}

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function preview(
  type: string,
  url: string,
  selectors?: SelectorsConfig
): Promise<PreviewResult> {
  const resp = await fetch(`${API_BASE}/api/preview/${type}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url, selectors }),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(err.detail || "Preview failed");
  }
  return resp.json();
}

export async function scrape(
  type: string,
  url: string,
  limit: number,
  selectors?: SelectorsConfig
): Promise<ScrapeResult> {
  const resp = await fetch(`${API_BASE}/api/scrape/${type}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url, limit, selectors }),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(err.detail || "Scrape failed");
  }
  return resp.json();
}

export async function fetchTasks(): Promise<TaskOut[]> {
  const resp = await fetch(`${API_BASE}/api/tasks`);
  if (!resp.ok) throw new Error("Failed to fetch tasks");
  return resp.json();
}

export function downloadCsvUrl(filename: string): string {
  return `${API_BASE}/api/download/${encodeURIComponent(filename)}`;
}

export async function scrapeScholarships(
  req: ScholarshipRequest
): Promise<ScrapeResult> {
  const resp = await fetch(`${API_BASE}/api/scrape/scholarships/advanced`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(err.detail || "Scrape failed");
  }
  return resp.json();
}
