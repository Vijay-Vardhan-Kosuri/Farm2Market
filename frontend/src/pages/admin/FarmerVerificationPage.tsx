import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api, getApiErrorMessage } from '../../services/api';
import { StatusBadge } from '../../components/StatusBadge';

export function FarmerVerificationPage() {
  const qc = useQueryClient();
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null);
  const { data } = useQuery({
    queryKey: ['farmer-verifications'],
    queryFn: async () => (await api.get('/farmers/verification/?page_size=50')).data,
  });

  const decide = async (id: number, decision: string) => {
    setFeedback(null);
    try {
      await api.post(`/farmers/verification/${id}/decide/`, { decision, reason: `Reviewed by officer` });
      setFeedback({ type: 'ok', msg: `Farmer verification marked as ${decision}.` });
      qc.invalidateQueries({ queryKey: ['farmer-verifications'] });
    } catch (err: any) {
      setFeedback({ type: 'err', msg: getApiErrorMessage(err, 'Unable to update verification decision.') });
    }
  };

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-soil-900">Farmer Verification Queue</h1>
        <p className="text-sm text-soil-700">Review farmer KYC, land records, and bank settlement details.</p>
      </div>
      {feedback && (
        <div className={`rounded-md px-4 py-2 text-sm border ${feedback.type === 'ok' ? 'bg-forest-50 border-forest-200 text-forest-800' : 'bg-red-50 border-red-200 text-red-800'}`}>
          {feedback.msg}
        </div>
      )}
      <div className="card overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-header">Farm</th>
              <th className="table-header">Farmer</th>
              <th className="table-header">Location</th>
              <th className="table-header">Status</th>
              <th className="table-header">Decision</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results ?? []).map((f: any) => (
              <tr key={f.id}>
                <td className="table-cell font-medium">{f.farm_display_name}</td>
                <td className="table-cell">{f.full_name}<div className="text-xs text-soil-700">{f.email}</div></td>
                <td className="table-cell">{f.city}, {f.state}</td>
                <td className="table-cell"><StatusBadge status={f.verification_status} /></td>
                <td className="table-cell space-x-2">
                  <button onClick={() => decide(f.id, 'APPROVED')} className="btn-primary text-xs py-1">Approve</button>
                  <button onClick={() => decide(f.id, 'REJECTED')} className="btn-secondary text-xs py-1 text-red-700">Reject</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
