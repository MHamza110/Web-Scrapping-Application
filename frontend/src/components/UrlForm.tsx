import { ScraperType } from "../App";
import { preview, scrape, type PreviewResult, type ScrapeResult } from "../api";
import { FiSearch, FiDownload, FiLoader, FiArrowLeft } from "react-icons/fi";

interface UrlFormProps {
  selectedType: ScraperType;
  url: string;
  onUrlChange: (v: string) => void;
  limit: number;
  onLimitChange: (v: number) => void;
  preview: PreviewResult | null;
  result: ScrapeResult | null;
  loading: boolean;
  onLoadingChange: (v: boolean) => void;
  onError: (v: string | null) => void;
  onPreviewDone: (v: PreviewResult) => void;
  onScrapeDone: (v: ScrapeResult) => void;
  onBack: () => void;
}

const TYPE_LABELS: Record<ScraperType, string> = {
  ecommerce: "E-commerce Products",
  jobs: "Job Listings",
};

const LIMIT_MAX = 200;

export function UrlForm({
  selectedType,
  url,
  onUrlChange,
  limit,
  onLimitChange,
  preview: previewResult,
  result,
  loading,
  onLoadingChange,
  onError,
  onPreviewDone,
  onScrapeDone,
  onBack,
}: UrlFormProps) {
  const clampLimit = (v: number) => Math.max(1, Math.min(LIMIT_MAX, v));

  const handlePreview = async () => {
    if (!url) {
      onError("Please enter a URL");
      return;
    }
    onLoadingChange(true);
    onError(null);
    try {
      const data = await preview(selectedType, url);
      onPreviewDone(data);
    } catch (e) {
      onError(e instanceof Error ? e.message : "Preview failed");
    } finally {
      onLoadingChange(false);
    }
  };

  const handleScrape = async () => {
    if (!previewResult) return;
    const validLimit = clampLimit(limit);
    onLimitChange(validLimit);
    onLoadingChange(true);
    onError(null);
    try {
      const data = await scrape(selectedType, url, validLimit);
      onScrapeDone(data);
    } catch (e) {
      onError(e instanceof Error ? e.message : "Scrape failed");
    } finally {
      onLoadingChange(false);
    }
  };

  const showScrapeStep = !!previewResult && !result;

  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6 mb-6">
      <button
        onClick={onBack}
        className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-4 transition-colors"
      >
        <FiArrowLeft className="text-lg" />
        <span className="text-sm font-medium">Back to selection</span>
      </button>

      <h2 className="text-lg font-semibold text-gray-900 mb-1">
        {TYPE_LABELS[selectedType]}
      </h2>
      <p className="text-sm text-gray-500 mb-4">
        Auto-detects data from any public page. Just paste a URL and preview.
      </p>

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Website URL
          </label>
          <input
            type="url"
            value={url}
            onChange={(e) => onUrlChange(e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-colors"
            placeholder="https://example.com"
          />
        </div>

        {!previewResult && (
          <button
            onClick={handlePreview}
            disabled={loading || !url}
            className="w-full flex items-center justify-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg font-medium transition-all disabled:opacity-50 disabled:cursor-not-allowed hover:bg-blue-700"
          >
            {loading ? (
              <FiLoader className="animate-spin text-lg" />
            ) : (
              <FiSearch className="text-lg" />
            )}
            {loading ? "Previewing..." : "Preview"}
          </button>
        )}
      </div>

      {showScrapeStep && (
        <div className="mt-6 pt-6 border-t border-gray-200 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Scrape limit (max {LIMIT_MAX})
            </label>
            <div className="flex items-center gap-4">
              <input
                type="number"
                min={1}
                max={LIMIT_MAX}
                value={limit}
                onChange={(e) => onLimitChange(clampLimit(parseInt(e.target.value, 10) || 1))}
                className="w-24 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
              <span className="text-sm text-gray-500">
                Records to fetch (first page only, no pagination)
              </span>
            </div>
          </div>

          <button
            onClick={handleScrape}
            disabled={loading}
            className="w-full flex items-center justify-center gap-2 px-6 py-3 bg-indigo-600 text-white rounded-lg font-medium transition-all disabled:opacity-50 hover:bg-indigo-700"
          >
            {loading ? (
              <FiLoader className="animate-spin text-lg" />
            ) : (
              <FiDownload className="text-lg" />
            )}
            {loading ? "Scraping..." : "Scrape & Save"}
          </button>
        </div>
      )}
    </div>
  );
}
