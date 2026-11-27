import type { CaseData } from '../domain/types';

/**
 * Mock case for UI development. Not derived from any real patient.
 * Replaced by the API (`GET /patients/{id}/timeline`, `/projections`) later.
 */
export const mockCase: CaseData = {
  patient: {
    pseudoId: 'P-0142',
    sex: 'F',
    birthYear: 1974,
    summary: 'Left breast IDC',
    isMock: true,
  },
  clinical: {
    histology: 'Invasive ductal carcinoma',
    receptors: 'ER+ PR+ HER2−',
    regimen: 'AC-T, neoadjuvant',
    cycle: { current: 4, total: 8 },
  },
  timepoints: [
    {
      kind: 'acquired',
      id: 'T0',
      label: 'T0',
      description: 'Baseline',
      date: '2026-09-28',
      dayOffset: 0,
      qc: 'passed',
      measurements: { volumeMl: 18.2, longestDiameterMm: 41 },
      segmentation: { modelVersion: 'seg-0.3.1', confidence: 'high', approved: true },
      registrationVersion: 'reg-0.2.0',
    },
    {
      kind: 'acquired',
      id: 'T1',
      label: 'T1',
      description: 'Cycle 2',
      date: '2026-10-26',
      dayOffset: 28,
      qc: 'passed',
      measurements: { volumeMl: 12.6, longestDiameterMm: 35 },
      segmentation: { modelVersion: 'seg-0.3.1', confidence: 'high', approved: true },
      registrationVersion: 'reg-0.2.0',
    },
    {
      kind: 'acquired',
      id: 'T2',
      label: 'T2',
      description: 'Cycle 4',
      date: '2026-11-23',
      dayOffset: 56,
      qc: 'passed',
      measurements: { volumeMl: 8.1, longestDiameterMm: 27 },
      segmentation: { modelVersion: 'seg-0.3.1', confidence: 'high', approved: false },
      registrationVersion: 'reg-0.2.0',
    },
    {
      kind: 'simulated',
      id: 'P1',
      label: '+28 d',
      date: '2026-12-21',
      dayOffset: 84,
      modelVersion: 'proj-0.1.0',
      projection: {
        volumeMl: { median: 5.4, lower: 3.1, upper: 7.9 },
        longestDiameterMm: { median: 23, lower: 19, upper: 28 },
      },
    },
    {
      kind: 'simulated',
      id: 'P2',
      label: '+56 d',
      date: '2027-01-18',
      dayOffset: 112,
      modelVersion: 'proj-0.1.0',
      projection: {
        volumeMl: { median: 3.6, lower: 1.4, upper: 6.5 },
        longestDiameterMm: { median: 19, lower: 14, upper: 25 },
      },
    },
    {
      kind: 'simulated',
      id: 'P3',
      label: '+84 d',
      date: '2027-02-15',
      dayOffset: 140,
      modelVersion: 'proj-0.1.0',
      projection: {
        volumeMl: { median: 2.6, lower: 0.6, upper: 5.6 },
        longestDiameterMm: { median: 16, lower: 9, upper: 23 },
      },
    },
  ],
  projection: {
    kind: 'simulated',
    id: 'prj_mock_001',
    modelVersion: 'proj-0.1.0',
    basedOn: ['T0', 'T1', 'T2'],
    regimen: 'AC-T',
    horizonDays: 84,
    uncertaintyMethod: 'ensemble + conformal',
    coverage: 0.9,
    endpoint: { name: 'pCR', probability: { median: 0.41, lower: 0.27, upper: 0.56 } },
    oodFlag: false,
    limitations: [
      'Mock projection for interface development. Not a validated model.',
      'Research use only. Not for clinical decisions.',
    ],
  },
};
