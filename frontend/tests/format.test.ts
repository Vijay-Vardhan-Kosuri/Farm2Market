import { describe, expect, it } from 'vitest';
import { formatDate, formatINR, gradeLabel, statusBadgeClass } from '../src/utils/format';

describe('format utilities', () => {
  it('formats INR currency properly', () => {
    expect(formatINR(1250)).toContain('1,250');
    expect(formatINR('0')).toContain('0');
    expect(formatINR(null)).toContain('0');
  });

  it('formats dates safely', () => {
    expect(formatDate(null)).toBe('—');
    expect(formatDate('2026-01-15')).toContain('2026');
  });

  it('maps quality grade codes to labels', () => {
    expect(gradeLabel('A_PLUS')).toBe('Grade A+');
    expect(gradeLabel('A')).toBe('Grade A');
    expect(gradeLabel('B')).toBe('Grade B');
    expect(gradeLabel('C')).toBe('Grade C');
  });

  it('returns semantic badge classes for statuses', () => {
    expect(statusBadgeClass('APPROVED')).toContain('forest');
    expect(statusBadgeClass('PENDING')).toContain('harvest');
    expect(statusBadgeClass('REJECTED')).toContain('red');
  });
});
