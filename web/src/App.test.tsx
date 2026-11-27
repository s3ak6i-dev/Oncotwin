import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { App } from './App';
import { mockCase } from './mock/case';
import type { CaseData } from './domain/types';

const viewports = () => screen.getAllByTestId('viewport');

describe('case view', () => {
  it('opens on the latest acquired scan with no simulated labelling in viewports', () => {
    render(<App />);
    expect(screen.getByRole('radio', { name: /Acquired scan T2/ })).toBeChecked();
    expect(viewports()).toHaveLength(4);
    for (const vp of viewports()) {
      expect(vp).toHaveAttribute('data-provenance', 'acquired');
      expect(within(vp).queryByText(/Simulated/)).not.toBeInTheDocument();
    }
    expect(screen.getByTestId('volume-value')).toHaveTextContent('8.1');
  });

  it('labels every viewport as simulated when a projected timepoint is selected (SR-1)', async () => {
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('radio', { name: /Simulated \+28 d/ }));

    for (const vp of viewports()) {
      expect(vp).toHaveAttribute('data-provenance', 'simulated');
      expect(within(vp).getByText('Simulated · proj-0.1.0')).toBeInTheDocument();
    }
  });

  it('never shows a simulated value without its interval (SR-2)', async () => {
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('radio', { name: /Simulated \+56 d/ }));

    expect(screen.getByTestId('volume-value')).toHaveTextContent('3.6');
    expect(screen.getByTestId('volume-interval')).toHaveTextContent('(1.4–6.5)');
  });

  it('moves along the timeline with the keyboard', async () => {
    const user = userEvent.setup();
    render(<App />);
    const t2 = screen.getByRole('radio', { name: /Acquired scan T2/ });
    t2.focus();

    await user.keyboard('{ArrowRight}');
    const next = screen.getByRole('radio', { name: /Simulated \+28 d/ });
    expect(next).toBeChecked();
    expect(next).toHaveFocus();

    await user.keyboard('{Home}');
    expect(screen.getByRole('radio', { name: /Acquired scan T0/ })).toBeChecked();
  });

  it('selects a study from the left rail', async () => {
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('button', { name: /T1 Cycle 2/ }));
    expect(screen.getByRole('radio', { name: /Acquired scan T1/ })).toBeChecked();
    expect(screen.getByTestId('volume-value')).toHaveTextContent('12.6');
  });

  it('withholds the pCR projection when inputs are out of distribution (SR-4)', () => {
    const ood: CaseData = { ...mockCase, projection: { ...mockCase.projection, oodFlag: true } };
    render(<App data={ood} />);
    expect(screen.getByText(/outside the validated range/)).toBeInTheDocument();
    expect(screen.queryByText('0.41')).not.toBeInTheDocument();
  });
});
