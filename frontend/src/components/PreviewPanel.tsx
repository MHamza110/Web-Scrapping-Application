import { FiInfo } from "react-icons/fi";
import type { PreviewResult } from "../api";

interface PreviewPanelProps {
  preview: PreviewResult;
  onReset: () => void;
}

export function PreviewPanel({ preview }: PreviewPanelProps) {
  const { domain, estimated_count, fields, sample } = preview;

  return (
    <div className="bg-blue-50 border border-blue-200 rounded-xl p-6">
      <div className="flex items-start gap-3 mb-3">
        <FiInfo className="text-blue-600 text-xl mt-0.5 flex-shrink-0" />
        <div>
          <h3 className="font-semibold text-blue-900">Preview Results</h3>
          <p className="text-blue-800 text-sm">
            Site <strong className="font-medium">{domain}</strong> has approximately{" "}
            <strong>{estimated_count}</strong> items on the first page.
          </p>
        </div>
      </div>

      <div className="mb-3">
        <span className="text-xs font-medium text-blue-700 uppercase tracking-wider">
          Fields
        </span>
        <div className="flex flex-wrap gap-2 mt-1">
          {fields.map((f) => (
            <span
              key={f}
              className="px-2.5 py-1 bg-blue-100 text-blue-800 rounded text-xs font-medium"
            >
              {f}
            </span>
          ))}
        </div>
      </div>

      {sample.length > 0 ? (
        <div>
          <span className="text-xs font-medium text-blue-700 uppercase tracking-wider">
            Sample rows (first {sample.length})
          </span>
          <div className="mt-2 overflow-x-auto">
            <table className="min-w-full text-sm">
              <thead>
                <tr>
                  {fields.map((f) => (
                    <th
                      key={f}
                      className="text-left py-1.5 px-2 text-blue-800 font-medium"
                    >
                      {f}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {sample.map((row, i) => (
                  <tr key={i} className="border-t border-blue-100">
                    {fields.map((f) => (
                      <td key={f} className="py-1.5 px-2 text-blue-900">
                        {String(row[f] ?? "")}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <p className="text-blue-700 text-sm">No sample rows available.</p>
      )}
    </div>
  );
}
