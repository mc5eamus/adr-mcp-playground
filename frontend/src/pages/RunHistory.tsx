import { useState } from "react";
import { useRunHistory } from "../api/run-history";
import { RunHistoryTable } from "../components/run/RunHistoryTable";
import { RunReviewDetail } from "../components/run/RunReviewDetail";
import type { Run } from "../types/run";

export default function RunHistory() {
  const { data: runs, isLoading, isError } = useRunHistory();
  const [selectedRun, setSelectedRun] = useState<Run | null>(null);

  if (isLoading) return <div className="text-gray-500">Loading run history…</div>;
  if (isError) return <div className="text-red-500">Failed to load runs.</div>;

  if (selectedRun) {
    return (
      <RunReviewDetail
        run={selectedRun}
        onClose={() => setSelectedRun(null)}
      />
    );
  }

  return (
    <div>
      <h2 className="mb-4 text-2xl font-bold text-gray-900">Run History</h2>
      <div className="rounded-lg border border-gray-200 bg-white">
        <RunHistoryTable runs={runs ?? []} onSelect={setSelectedRun} />
      </div>
    </div>
  );
}
