/**
 * Suspense fallback — ADR-007.
 * Layout-stable placeholder preventing CLS during chunk loading.
 */
export function PageSkeleton() {
  return (
    <div className="flex h-full items-center justify-center p-8">
      <div className="flex flex-col items-center gap-4">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-lab-200 border-t-lab-600" />
        <span className="text-sm text-gray-500">Loading…</span>
      </div>
    </div>
  );
}
