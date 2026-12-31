export function DashboardSkeleton() {
  return (
    <div className="space-y-6">
      <div className="skeleton-shimmer h-12 w-80" />
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {[1, 2, 3, 4, 5].map((i) => <div key={i} className="skeleton-shimmer h-28 rounded-2xl" />)}
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="skeleton-shimmer lg:col-span-2 h-72 rounded-2xl" />
        <div className="skeleton-shimmer h-72 rounded-2xl" />
      </div>
    </div>
  );
}

export function TableSkeleton() {
  return (
    <div className="space-y-4">
      <div className="skeleton-shimmer h-10 w-64" />
      <div className="skeleton-shimmer h-80 w-full rounded-2xl" />
    </div>
  );
}
