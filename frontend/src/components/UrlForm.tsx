import { ScraperType } from "../App";
import { preview, scrape, scrapeScholarships, type PreviewResult, type ScrapeResult, type ScholarshipRequest } from "../api";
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
  keywords: string[];
  onKeywordsChange: (v: string[]) => void;
}

const TYPE_LABELS: Record<ScraperType, string> = {
  ecommerce: "E-commerce Products",
  jobs: "Job Listings",
  scholarships: "Scholarships & Internships",
};

const PRESET_KEYWORDS = [
  { id: "scholarship", label: "Scholarship", value: "scholarship" },
  { id: "fully-funded", label: "Fully Funded", value: "fully funded" },
  { id: "partial-funded", label: "Partial Funded", value: "partial funded" },
  { id: "internship", label: "Internship", value: "internship" },
  { id: "paid-internship", label: "Paid Internship", value: "paid internship" },
  { id: "grant", label: "Grant", value: "grant" },
  { id: "fellowship", label: "Fellowship", value: "fellowship" },
  { id: "stipend", label: "Stipend", value: "stipend" },
  { id: "financial-aid", label: "Financial Aid", value: "financial aid" },
  { id: "tuition-waiver", label: "Tuition Waiver", value: "tuition waiver" },
  { id: "exchange-program", label: "Exchange Program", value: "exchange program" },
  { id: "research-assistant", label: "Research Assistant", value: "research assistant" },
  { id: "teaching-assistant", label: "Teaching Assistant", value: "teaching assistant" },
  { id: "study-abroad", label: "Study Abroad", value: "study abroad" },
  { id: "summer-program", label: "Summer Program", value: "summer program" },
  { id: "volunteer", label: "Volunteer", value: "volunteer program" },
  { id: "trainee", label: "Trainee", value: "trainee" },
  { id: "apprentice", label: "Apprentice", value: "apprentice" },
  { id: "placement", label: "Placement", value: "placement" },
  { id: "award", label: "Award", value: "award" },
  { id: "funding", label: "Funding", value: "funding" },
  { id: "sponsorship", label: "Sponsorship", value: "sponsorship" },
  { id: "opportunity", label: "Opportunity", value: "opportunity" },
];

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
  keywords,
  onKeywordsChange,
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
      let data: ScrapeResult;
      if (selectedType === "scholarships") {
        const req: ScholarshipRequest = {
          url,
          limit: validLimit,
          keywords: keywords.length > 0 ? keywords.join(", ") : undefined,
        };
        data = await scrapeScholarships(req);
      } else {
        data = await scrape(selectedType, url, validLimit);
      }
      onScrapeDone(data);
    } catch (e) {
      onError(e instanceof Error ? e.message : "Scrape failed");
    } finally {
      onLoadingChange(false);
    }
  };

  const toggleKeyword = (value: string) => {
    if (keywords.includes(value)) {
      onKeywordsChange(keywords.filter((k) => k !== value));
    } else {
      onKeywordsChange([...keywords, value]);
    }
  };

  const selectAllKeywords = () => {
    onKeywordsChange(PRESET_KEYWORDS.map((k) => k.value));
  };

  const clearAllKeywords = () => {
    onKeywordsChange([]);
  };

  const showScrapeStep = !!previewResult && !result;
  const isScholarships = selectedType === "scholarships";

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

        {isScholarships && (
          <div className="p-4 bg-purple-50 border border-purple-200 rounded-lg">
            <div className="flex items-center justify-between mb-3">
              <label className="block text-sm font-medium text-gray-700">
                Select Keywords to Filter
              </label>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={selectAllKeywords}
                  className="text-xs px-2 py-1 bg-purple-600 text-white rounded hover:bg-purple-700 transition-colors"
                >
                  Select All
                </button>
                <button
                  type="button"
                  onClick={clearAllKeywords}
                  className="text-xs px-2 py-1 bg-gray-500 text-white rounded hover:bg-gray-600 transition-colors"
                >
                  Clear
                </button>
              </div>
            </div>
            <div className="flex flex-wrap gap-2">
              {PRESET_KEYWORDS.map((kw) => (
                <button
                  key={kw.id}
                  type="button"
                  onClick={() => toggleKeyword(kw.value)}
                  className={`px-3 py-1.5 text-sm rounded-full border transition-all ${
                    keywords.includes(kw.value)
                      ? "bg-purple-600 text-white border-purple-600"
                      : "bg-white text-gray-700 border-gray-300 hover:border-purple-400 hover:bg-purple-100"
                  }`}
                >
                  {kw.label}
                </button>
              ))}
            </div>
            <p className="text-xs text-gray-500 mt-3">
              {keywords.length === 0
                ? "No keywords selected - will show all scholarship/internship content"
                : `${keywords.length} keyword(s) selected`}
            </p>
          </div>
        )}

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
