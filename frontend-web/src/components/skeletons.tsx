export function CatalogSkeleton() {
  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div className="skeleton-shimmer h-56 w-full rounded-2xl" />
      <div className="flex gap-2">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="skeleton-shimmer h-9 w-28 rounded-full" />
        ))}
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {[1, 2, 3, 4, 5, 6].map((i) => (
          <div key={i} className="rounded-2xl border border-border bg-card p-4 space-y-3">
            <div className="skeleton-shimmer h-40 w-full" />
            <div className="skeleton-shimmer h-5 w-3/4" />
            <div className="skeleton-shimmer h-4 w-full" />
            <div className="skeleton-shimmer h-9 w-full" />
          </div>
        ))}
      </div>
    </div>
  );
}

export function PageSkeleton() {
  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-4">
      <div className="skeleton-shimmer h-10 w-64" />
      <div className="skeleton-shimmer h-48 w-full rounded-2xl" />
      <div className="skeleton-shimmer h-32 w-full rounded-2xl" />
    </div>
  );
}
