import { useQuery } from '@tanstack/react-query';
import { api } from '../../services/api';
import { StatusBadge } from '../../components/StatusBadge';

export function LogisticsPage() {
  const { data } = useQuery({
    queryKey: ['shipments'],
    queryFn: async () => (await api.get('/shipments/?page_size=50')).data,
  });

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-soil-900">Logistics & Shipments</h1>
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Tracking #</th>
              <th className="table-header">Order #</th>
              <th className="table-header">Transporter</th>
              <th className="table-header">Vehicle</th>
              <th className="table-header">Delivery Partner</th>
              <th className="table-header">Status</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results ?? []).map((s: any) => (
              <tr key={s.id}>
                <td className="table-cell font-mono text-xs">{s.tracking_number}</td>
                <td className="table-cell font-mono text-xs">{s.order_number}</td>
                <td className="table-cell">{s.transporter_name || '—'}</td>
                <td className="table-cell font-mono text-xs">{s.vehicle_number || '—'}</td>
                <td className="table-cell">{s.assignment?.partner_name || 'Unassigned'}</td>
                <td className="table-cell"><StatusBadge status={s.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
