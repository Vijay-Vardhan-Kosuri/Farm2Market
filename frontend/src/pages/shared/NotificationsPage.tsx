import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Bell, Check, CheckCheck } from 'lucide-react';
import { api, getApiErrorMessage } from '../../services/api';
import type { NotificationItem, PaginatedResponse } from '../../types';
import { formatDateTime } from '../../utils/format';

export function NotificationsPage() {
  const qc = useQueryClient();
  const [feedback, setFeedback] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null);
  const { data } = useQuery({
    queryKey: ['notifications'],
    queryFn: async () => (await api.get<PaginatedResponse<NotificationItem>>('/notifications/')).data,
  });

  const markAllRead = async () => {
    setFeedback(null);
    try {
      await api.post('/notifications/mark-all-read/');
      setFeedback({ type: 'ok', msg: 'All notifications marked as read.' });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    } catch (err: any) {
      setFeedback({ type: 'err', msg: getApiErrorMessage(err, 'Unable to update notifications.') });
    }
  };

  const markOneRead = async (id: number) => {
    setFeedback(null);
    try {
      await api.post(`/notifications/${id}/mark-read/`);
      qc.invalidateQueries({ queryKey: ['notifications'] });
    } catch (err: any) {
      setFeedback({ type: 'err', msg: getApiErrorMessage(err, 'Unable to mark notification as read.') });
    }
  };

  const rows = data?.results ?? [];

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-soil-900 flex items-center gap-2">
          <Bell className="h-5 w-5 text-forest-600" /> Notifications
        </h1>
        <button onClick={markAllRead} disabled={rows.length === 0} className="btn-secondary text-xs">
          <CheckCheck className="h-4 w-4" /> Mark all read
        </button>
      </div>
      {feedback && (
        <div className={`rounded-md px-4 py-2 text-sm border ${feedback.type === 'ok' ? 'bg-forest-50 border-forest-200 text-forest-800' : 'bg-red-50 border-red-200 text-red-800'}`}>
          {feedback.msg}
        </div>
      )}
      <div className="space-y-2">
        {rows.length === 0 ? (
          <div className="card p-8 text-center text-sm text-soil-700">No notifications yet.</div>
        ) : (
          rows.map((n) => (
            <div key={n.id} className={`card p-4 ${n.is_read ? 'opacity-75' : 'border-forest-500/60'}`}>
              <div className="flex items-center justify-between gap-2">
                <span className="font-semibold text-sm text-soil-900">{n.title}</span>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-olive-600">{formatDateTime(n.created_at)}</span>
                  {!n.is_read && (
                    <button onClick={() => markOneRead(n.id)} className="btn-secondary text-[11px] px-2 py-0.5">
                      <Check className="h-3 w-3" /> Read
                    </button>
                  )}
                </div>
              </div>
              <p className="mt-1 text-xs text-soil-700">{n.message}</p>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
