import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api, getApiErrorMessage } from '../../services/api';
import { StatusBadge } from '../../components/StatusBadge';

export function AdminUsersPage() {
  const qc = useQueryClient();
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null);
  const { data } = useQuery({
    queryKey: ['admin-users'],
    queryFn: async () => (await api.get('/auth/users/?page_size=50')).data,
  });

  const toggleStatus = async (user: any) => {
    setFeedback(null);
    const endpoint = user.account_status === 'SUSPENDED' ? 'activate' : 'suspend';
    try {
      await api.post(`/auth/users/${user.id}/${endpoint}/`, { reason: 'Admin moderation' });
      setFeedback({ type: 'ok', msg: `User ${user.email} ${endpoint === 'activate' ? 'activated' : 'suspended'}.` });
      qc.invalidateQueries({ queryKey: ['admin-users'] });
    } catch (err: any) {
      setFeedback({ type: 'err', msg: getApiErrorMessage(err, `Unable to ${endpoint} user.`) });
    }
  };

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-soil-900">User Management</h1>
      {feedback && (
        <div className={`rounded-md px-4 py-2 text-sm border ${feedback.type === 'ok' ? 'bg-forest-50 border-forest-200 text-forest-800' : 'bg-red-50 border-red-200 text-red-800'}`}>
          {feedback.msg}
        </div>
      )}
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Name</th>
              <th className="table-header">Email</th>
              <th className="table-header">Roles</th>
              <th className="table-header">State</th>
              <th className="table-header">Status</th>
              <th className="table-header">Action</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results ?? []).map((u: any) => (
              <tr key={u.id}>
                <td className="table-cell font-medium">{u.full_name}</td>
                <td className="table-cell text-xs">{u.email}</td>
                <td className="table-cell text-xs">{(u.roles || []).join(', ')}</td>
                <td className="table-cell">{u.state}</td>
                <td className="table-cell"><StatusBadge status={u.account_status} /></td>
                <td className="table-cell">
                  <button onClick={() => toggleStatus(u)} className="btn-secondary text-xs py-1">
                    {u.account_status === 'SUSPENDED' ? 'Activate' : 'Suspend'}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
