export function formatINR(amount: string | number | null | undefined): string {
  const num = Number(amount ?? 0);
  if (Number.isNaN(num)) return '₹0.00';
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(num);
}

export function formatDate(dateStr?: string | null): string {
  if (!dateStr) return '—';
  const d = new Date(dateStr);
  if (Number.isNaN(d.getTime())) return dateStr;
  return d.toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  });
}

export function formatDateTime(dateStr?: string | null): string {
  if (!dateStr) return '—';
  const d = new Date(dateStr);
  if (Number.isNaN(d.getTime())) return dateStr;
  return d.toLocaleString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function statusBadgeClass(status: string): string {
  const s = (status || '').toUpperCase();
  if (['APPROVED', 'COMPLETED', 'SETTLED', 'SUCCESS', 'DELIVERED', 'PASSED', 'LIVE', 'ACTIVE', 'PUBLISHED'].includes(s)) {
    return 'bg-forest-100 text-forest-700 border border-forest-200';
  }
  if (['PENDING', 'PENDING_PAYMENT', 'PENDING_APPROVAL', 'UNDER_REVIEW', 'REQUESTED', 'IN_PROGRESS', 'COUNTERED', 'PACKING', 'READY_FOR_PICKUP', 'IN_TRANSIT', 'ASSIGNED', 'OPEN'].includes(s)) {
    return 'bg-harvest-100 text-harvest-600 border border-harvest-400/30';
  }
  if (['REJECTED', 'FAILED', 'CANCELLED', 'SUSPENDED', 'DISPUTED', 'ESCALATED', 'DEACTIVATED'].includes(s)) {
    return 'bg-red-100 text-red-800 border border-red-200';
  }
  return 'bg-olive-100 text-olive-600 border border-olive-300/40';
}

export function gradeLabel(grade: string): string {
  switch (grade) {
    case 'A_PLUS': return 'Grade A+';
    case 'A': return 'Grade A';
    case 'B': return 'Grade B';
    case 'C': return 'Grade C';
    default: return grade;
  }
}
