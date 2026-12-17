import { LucideIcon, Wheat } from 'lucide-react';

interface Props {
  icon?: LucideIcon;
  title: string;
  description: string;
  action?: React.ReactNode;
}

export function EmptyState({ icon: Icon = Wheat, title, description, action }: Props) {
  return (
    <div className="card flex flex-col items-center justify-center px-6 py-14 text-center">
      <div className="rounded-full bg-olive-100 p-3 text-olive-600">
        <Icon className="h-6 w-6" />
      </div>
      <h3 className="mt-4 text-base font-semibold text-soil-900">{title}</h3>
      <p className="mt-1 max-w-sm text-sm text-soil-700">{description}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}
