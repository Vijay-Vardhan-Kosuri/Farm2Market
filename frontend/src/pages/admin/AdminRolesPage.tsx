import { useQuery } from '@tanstack/react-query';
import { api } from '../../services/api';

export function AdminRolesPage() {
  const { data } = useQuery({
    queryKey: ['rbac-roles'],
    queryFn: async () => (await api.get('/rbac/roles/?page_size=30')).data,
  });

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-soil-900">RBAC Role & Permission Matrix</h1>
        <p className="text-sm text-soil-700">All 14 backend-enforced roles and their granted capabilities.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        {(data?.results ?? []).map((r: any) => (
          <div key={r.id} className="card p-4 space-y-2">
            <div className="flex items-center justify-between">
              <h2 className="font-semibold text-soil-900">{r.name}</h2>
              {r.is_restricted && (
                <span className="badge bg-harvest-100 text-harvest-600">Restricted</span>
              )}
            </div>
            <p className="text-xs text-soil-700">{r.description}</p>
            <div className="flex flex-wrap gap-1 pt-1">
              {(r.permissions || []).map((p: string) => (
                <span key={p} className="rounded bg-olive-100 px-1.5 py-0.5 text-[11px] text-olive-600 font-mono">
                  {p}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
