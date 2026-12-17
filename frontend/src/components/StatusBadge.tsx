import { statusBadgeClass } from '../utils/format';

export function StatusBadge({ status }: { status: string }) {
  const label = (status || '').replace(/_/g, ' ');
  return <span className={`badge ${statusBadgeClass(status)}`}>{label}</span>;
}
