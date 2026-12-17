import { useQuery } from '@tanstack/react-query';
import { api } from '../../services/api';
import { formatDateTime } from '../../utils/format';
import { StatusBadge } from '../../components/StatusBadge';

export function AuditLogsPage() {
  const { data: logs } = useQuery({
    queryKey: ['audit-logs'],
    queryFn: async () => (await api.get('/audit/logs/?page_size=40')).data,
  });

  const { data: events } = useQuery({
    queryKey: ['security-events'],
    queryFn: async () => (await api.get('/audit/security-events/?page_size=40')).data,
  });

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-soil-900">Security Monitoring & Audit Logs</h1>

      <div className="card overflow-x-auto">
        <div className="px-4 py-3 border-b border-beige-200 font-semibold text-sm">Security Events (401/403 & RBAC Escalation Attempts)</div>
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Time</th>
              <th className="table-header">Event</th>
              <th className="table-header">Severity</th>
              <th className="table-header">Resource</th>
              <th className="table-header">User</th>
            </tr>
          </thead>
          <tbody>
            {(events?.results ?? []).map((e: any) => (
              <tr key={e.id}>
                <td className="table-cell text-xs">{formatDateTime(e.created_at)}</td>
                <td className="table-cell font-mono text-xs">{e.event_type}</td>
                <td className="table-cell"><StatusBadge status={e.severity} /></td>
                <td className="table-cell font-mono text-xs">{e.resource}</td>
                <td className="table-cell text-xs">{e.user_email || 'Anonymous'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card overflow-x-auto">
        <div className="px-4 py-3 border-b border-beige-200 font-semibold text-sm">Audit Log History</div>
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Time</th>
              <th className="table-header">Actor</th>
              <th className="table-header">Action</th>
              <th className="table-header">Resource</th>
              <th className="table-header">Path</th>
            </tr>
          </thead>
          <tbody>
            {(logs?.results ?? []).map((l: any) => (
              <tr key={l.id}>
                <td className="table-cell text-xs">{formatDateTime(l.created_at)}</td>
                <td className="table-cell text-xs">{l.actor_email || 'System'}</td>
                <td className="table-cell font-mono text-xs">{l.action}</td>
                <td className="table-cell text-xs">{l.resource_type}</td>
                <td className="table-cell font-mono text-xs">{l.request_path}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
