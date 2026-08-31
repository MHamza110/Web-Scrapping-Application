import { useState } from "react";
import { HomeCards } from "./components/HomeCards";
import { UrlForm } from "./components/UrlForm";
import { PreviewPanel } from "./components/PreviewPanel";
import { ResultsPanel } from "./components/ResultsPanel";
import { TaskHistory } from "./components/TaskHistory";
import type { PreviewResult, ScrapeResult } from "./api";

export type ScraperType = "ecommerce" | "jobs" | "scholarships";

export type AppStep = "home" | "preview" | "results";

const PRESET_URLS: Record<ScraperType, string> = {
  ecommerce: "http://books.toscrape.com/",
  jobs: "https://arbeitnow.com/api/",
  scholarships: "https://www.scholarshipportal.com/",
};

export default function App() {
  const [step, setStep] = useState<AppStep>("home");
  const [selectedType, setSelectedType] = useState<ScraperType | null>(null);
  const [url, setUrl] = useState("");
  const [limit, setLimit] = useState(20);
  const [preview, setPreview] = useState<PreviewResult | null>(null);
  const [result, setResult] = useState<ScrapeResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [keywords, setKeywords] = useState<string[]>([]);

  const handleSelectType = (type: ScraperType) => {
    setSelectedType(type);
    setUrl(PRESET_URLS[type]);
    setLimit(20);
    setPreview(null);
    setResult(null);
    setError(null);
    setKeywords([]);
    setStep("preview");
  };

  const handleBack = () => {
    setStep("home");
    setSelectedType(null);
    setUrl("");
    setPreview(null);
    setResult(null);
    setError(null);
    setKeywords([]);
  };

  const handleScrapeDone = (r: ScrapeResult) => {
    setResult(r);
    setStep("results");
  };

  const handlePreviewDone = (p: PreviewResult) => {
    setPreview(p);
  };

  const resetAfterScrape = () => {
    setStep("home");
    setSelectedType(null);
    setUrl("");
    setPreview(null);
    setResult(null);
    setError(null);
    setKeywords([]);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-4xl mx-auto px-6 py-4">
          <h1 className="text-2xl font-bold text-gray-900">Web Scraper</h1>
          <p className="text-sm text-gray-500">
            Scrape products, jobs, scholarships and internships from any public website
          </p>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-6 py-8">
        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-800">
            <strong>Error:</strong> {error}
          </div>
        )}

        {step === "home" && (
          <>
            <HomeCards onSelect={handleSelectType} />
            <TaskHistory />
          </>
        )}

        {step === "preview" && selectedType && (
          <>
            <UrlForm
              selectedType={selectedType}
              url={url}
              onUrlChange={setUrl}
              limit={limit}
              onLimitChange={setLimit}
              preview={preview}
              result={result}
              loading={loading}
              onLoadingChange={setLoading}
              onError={setError}
              onPreviewDone={handlePreviewDone}
              onScrapeDone={handleScrapeDone}
              onBack={handleBack}
              keywords={keywords}
              onKeywordsChange={setKeywords}
            />

            {preview && (
              <PreviewPanel preview={preview} onReset={() => setPreview(null)} />
            )}
          </>
        )}

        {step === "results" && selectedType && result && (
          <ResultsPanel
            result={result}
            preview={preview}
            onReset={resetAfterScrape}
          />
        )}
      </main>
    </div>
  );
}
