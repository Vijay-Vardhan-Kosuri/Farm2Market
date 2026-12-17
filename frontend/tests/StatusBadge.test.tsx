import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { StatusBadge } from '../src/components/StatusBadge';

describe('StatusBadge', () => {
  it('renders readable status text without underscores', () => {
    render(<StatusBadge status="READY_FOR_PICKUP" />);
    expect(screen.getByText('READY FOR PICKUP')).toBeInTheDocument();
  });

  it('renders APPROVED badge with forest styling', () => {
    render(<StatusBadge status="APPROVED" />);
    const el = screen.getByText('APPROVED');
    expect(el.className).toContain('bg-forest-100');
  });
});
