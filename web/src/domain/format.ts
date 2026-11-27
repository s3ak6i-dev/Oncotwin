import type { Interval } from './types';

const MINUS = '−';
const EN_DASH = '–';

/** Fixed-precision number using a true minus sign. */
export function fmtNum(value: number, decimals: number): string {
  const s = Math.abs(value).toFixed(decimals);
  return value < 0 && Number(s) !== 0 ? MINUS + s : s;
}

/** "3.1–7.9" */
export function fmtRange(i: Interval, decimals: number): string {
  return `${fmtNum(i.lower, decimals)}${EN_DASH}${fmtNum(i.upper, decimals)}`;
}

/** Whole-percent change from `from` to `to`. */
export function pctChange(from: number, to: number): number {
  return Math.round(((to - from) / from) * 100);
}

/** "−55%", "+4%", "0%" */
export function fmtPct(p: number): string {
  if (p === 0) return '0%';
  return `${p < 0 ? MINUS : '+'}${Math.abs(p)}%`;
}

/** Percent change of an interval vs a baseline: "−70% (−83 to −57)". */
export function fmtPctInterval(baseline: number, i: Interval): string {
  const lo = pctChange(baseline, i.lower);
  const hi = pctChange(baseline, i.upper);
  const strip = (p: number) => fmtPct(p).replace('%', '');
  return `${fmtPct(pctChange(baseline, i.median))} (${strip(lo)} to ${strip(hi)})`;
}
