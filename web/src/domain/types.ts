/**
 * Core domain types for the client.
 *
 * Real and simulated data are distinct types end to end (TRD §2, §6.2; PRD SR-1).
 * A simulated value can only be expressed as an Interval, so a point estimate
 * without uncertainty cannot be represented (SR-2).
 */

export type IsoDate = string;

export interface Interval {
  median: number;
  lower: number;
  upper: number;
}

export type Confidence = 'high' | 'medium' | 'low';

export interface AcquiredTimepoint {
  kind: 'acquired';
  id: string;
  label: string;
  description: string;
  date: IsoDate;
  dayOffset: number;
  qc: 'passed' | 'failed';
  measurements: {
    volumeMl: number;
    longestDiameterMm: number;
  };
  segmentation: {
    modelVersion: string;
    confidence: Confidence;
    approved: boolean;
  };
  registrationVersion: string;
}

export interface SimulatedTimepoint {
  kind: 'simulated';
  id: string;
  label: string;
  date: IsoDate;
  dayOffset: number;
  modelVersion: string;
  projection: {
    volumeMl: Interval;
    longestDiameterMm: Interval;
  };
}

export type Timepoint = AcquiredTimepoint | SimulatedTimepoint;

export interface Projection {
  kind: 'simulated';
  id: string;
  modelVersion: string;
  basedOn: string[];
  regimen: string;
  horizonDays: number;
  uncertaintyMethod: string;
  coverage: number;
  endpoint: { name: 'pCR'; probability: Interval };
  oodFlag: boolean;
  limitations: string[];
}

export interface CaseData {
  patient: {
    pseudoId: string;
    sex: 'F' | 'M' | 'X';
    birthYear: number;
    summary: string;
    isMock: boolean;
  };
  clinical: {
    histology: string;
    receptors: string;
    regimen: string;
    cycle: { current: number; total: number };
  };
  timepoints: Timepoint[];
  projection: Projection;
}

export const isAcquired = (t: Timepoint): t is AcquiredTimepoint => t.kind === 'acquired';
export const isSimulated = (t: Timepoint): t is SimulatedTimepoint => t.kind === 'simulated';

/** Tumour volume used for drawing; the median for simulated timepoints. */
export function drawnVolume(t: Timepoint): number {
  return t.kind === 'acquired' ? t.measurements.volumeMl : t.projection.volumeMl.median;
}
