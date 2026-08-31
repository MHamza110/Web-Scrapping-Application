
interface DataTableProps {
  data: Record<string, string>[];
  columns?: string[];
}

export function DataTable({ data, columns }: DataTableProps) {
  const cols =
    columns ||
    (data.length > 0
      ? Object.keys(data[0])
      : []);

  if (!data.length) {
    return (
      <div className="text-center py-8 text-gray-500">
        No data to display.
      </div>
    );
  }

  return (
    <div className="overflow-x-auto max-h-96">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50 sticky top-0">
          <tr>
            {cols.map((col) => (
              <th
                key={col}
                className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
              >
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">
          {data.map((row, i) => (
            <tr key={i} className={i % 2 === 0 ? "bg-white" : "bg-gray-50"}>
              {cols.map((col) => (
                <td key={col} className="px-4 py-2.5 text-sm text-gray-900">
                  {col.toLowerCase() === "url" && String(row[col] || "") ? (
                    <a
                      href={
                        String(row[col]).startsWith("http")
                          ? String(row[col])
                          : undefined
                      }
                      onClick={(e) => {
                        if (!String(row[col]).startsWith("http")) e.preventDefault();
                      }}
                      className="text-blue-600 hover:underline"
                    >
                      {String(row[col])}
                    </a>
                  ) : (
                    String(row[col] ?? "")
                  )}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
