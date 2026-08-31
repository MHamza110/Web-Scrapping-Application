import { useEffect, useState } from "react";
import { FiClock, FiDownload } from "react-icons/fi";
import { fetchTasks, downloadCsvUrl, type TaskOut } from "../api";

export function TaskHistory() {
  const [tasks, setTasks] = useState<TaskOut[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadTasks();
  }, []);

  const loadTasks = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchTasks();
      setTasks(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load tasks");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="mt-10 text-center text-gray-500">
        Loading history...
      </div>
    );
  }

  if (error) {
    return null;
  }

  if (!tasks.length) {
    return (
      <div className="mt-10 text-center text-gray-400">
        No previous tasks. Start scraping above!
      </div>
    );
  }

  const formatDate = (dateStr: string) => {
    const d = new Date(dateStr);
    return d.toLocaleString();
  };

  return (
    <div className="mt-10">
      <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
        <FiClock />
        Recent Tasks
      </h3>
      <div className="space-y-3">
        {tasks.map((task) => (
          <div
            key={task.id}
            className="bg-white rounded-lg border border-gray-200 p-4 flex items-center justify-between gap-4"
          >
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 flex-wrap">
                <span
                  className={`text-xs font-medium px-2 py-0.5 rounded ${
                    task.type === "ecommerce"
                      ? "bg-blue-100 text-blue-800"
                      : "bg-indigo-100 text-indigo-800"
                  }`}
                >
                  {task.type}
                </span>
                <span className="text-xs text-gray-500">
                  {formatDate(task.created_at)}
                </span>
              </div>
              <p className="text-sm text-gray-700 mt-1 truncate">
                {task.domain} • {task.count} records
              </p>
              <p className="text-xs text-gray-400">
                {task.duration_seconds.toFixed(2)}s • limit: {task.limit}
              </p>
            </div>
            <a
              href={downloadCsvUrl(task.csv_filename)}
              download
              className="flex items-center gap-1 px-3 py-1.5 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors text-sm font-medium"
            >
              <FiDownload />
              CSV
            </a>
          </div>
        ))}
      </div>
    </div>
  );
}
