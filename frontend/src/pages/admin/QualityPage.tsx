import { useQuery } from '@tanstack/react-query';
import { api } from '../../services/api';
import { formatDate, gradeLabel } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function QualityPage() {
  const { data } = useQuery({
    queryKey: ['quality-inspections'],
    queryFn: async () => (await api.get('/quality/inspections/?page_size=50')).data,
  });

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-soil-900">Quality Inspections & Reports</h1>
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Product</th>
              <th className="table-header">Inspector</th>
              <th className="table-header">Scheduled</th>
              <th className="table-header">Grade</th>
              <th className="table-header">Status</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results ?? []).map((q: any) => (
              <tr key={q.id}>
                <td className="table-cell font-medium">{q.product_name}</td>
                <td className="table-cell">{q.inspector_name || 'Unassigned'}</td>
                <td className="table-cell">{formatDate(q.scheduled_date)}</td>
                <td className="table-cell">{q.report ? gradeLabel(q.report.assigned_grade) : '—'}</td>
                <td className="table-cell"><StatusBadge status={q.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
