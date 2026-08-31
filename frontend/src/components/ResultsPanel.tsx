import { FiDownload, FiArrowLeft } from "react-icons/fi";
import type { PreviewResult, ScrapeResult } from "../api";
import { downloadCsvUrl } from "../api";
import { DataTable } from "./DataTable";

interface ResultsPanelProps {
  result: ScrapeResult;
  preview: PreviewResult | null;
  onReset: () => void;
}

export function ResultsPanel({ result, preview, onReset }: ResultsPanelProps) {
  const {
    task_id,
    type,
    url,
    domain,
    count,
    duration_seconds,
    csv_filename,
    data,
  } = result;

  const columns =
    data.length > 0
      ? Object.keys(data[0])
      : result.type === "ecommerce"
      ? ["title", "price", "availability", "rating", "url"]
      : ["title", "company", "location", "tags", "url", "posted"];

  const csvUrl = downloadCsvUrl(csv_filename);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
        <button
          onClick={onReset}
          className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-4 transition-colors"
        >
          <FiArrowLeft className="text-lg" />
          <span className="text-sm font-medium">Back to selection</span>
        </button>

        <div className="flex items-center gap-4 mb-4 flex-wrap">
          <span
            className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
              type === "ecommerce"
                ? "bg-blue-100 text-blue-800"
                : "bg-indigo-100 text-indigo-800"
            }`}
          >
            {type === "ecommerce" ? "E-commerce" : "Jobs"}
          </span>

          <span className="inline-flex items-center gap-1 px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm font-medium">
            <span className="w-2 h-2 bg-green-500 rounded-full"></span>
            Scraped in {duration_seconds.toFixed(2)}s
          </span>

          <span className="text-sm text-gray-600">
            {count} records from{" "}
            <a
              href={url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:underline font-medium"
            >
              {domain}
            </a>
          </span>
        </div>

        {preview && (
          <p className="text-sm text-gray-500 mb-4">
            Preview estimated ~{preview.estimated_count} items; scraped {count}{" "}
            records (limited to your cap).
          </p>
        )}
      </div>

      <div className="bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden">
        <DataTable data={data} columns={columns} />
      </div>

      <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-semibold text-gray-900">CSV Download</h3>
            <p className="text-sm text-gray-600 mt-1">
              Task #{task_id} • {count} rows
            </p>
            <p className="text-sm text-gray-500 break-all">{csv_filename}</p>
          </div>
          <a
            href={csvUrl}
            download
            className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 transition-colors"
          >
            <FiDownload className="text-lg" />
            Download CSV
          </a>
        </div>
      </div>
    </div>
  );
}
