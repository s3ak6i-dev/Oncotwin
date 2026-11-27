import { describe, expect, it } from 'vitest';
import { fmtNum, fmtPct, fmtPctInterval, fmtRange, pctChange } from './format';

describe('format', () => {
  it('uses a true minus sign and fixed precision', () => {
    expect(fmtNum(-3.14159, 1)).toBe('−3.1');
    expect(fmtNum(8.1, 1)).toBe('8.1');
    expect(fmtNum(-0.01, 1)).toBe('0.0');
  });

  it('formats ranges with an en dash', () => {
    expect(fmtRange({ median: 5.4, lower: 3.1, upper: 7.9 }, 1)).toBe('3.1–7.9');
  });

  it('formats percent change', () => {
    expect(pctChange(18.2, 8.1)).toBe(-55);
    expect(fmtPct(-55)).toBe('−55%');
    expect(fmtPct(4)).toBe('+4%');
    expect(fmtPct(0)).toBe('0%');
  });

  it('formats percent change of an interval', () => {
    expect(fmtPctInterval(18.2, { median: 5.4, lower: 3.1, upper: 7.9 })).toBe('−70% (−83 to −57)');
  });
});
