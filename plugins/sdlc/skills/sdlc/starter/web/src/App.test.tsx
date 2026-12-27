import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from './App';

function renderApp() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>,
  );
}

describe('App', () => {
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
  });

  it('shows the API status', async () => {
    vi.stubGlobal('fetch', () => Promise.resolve(Response.json({ status: 'ok' })));
    renderApp();
    expect(await screen.findByText('API status: ok')).toBeDefined();
  });

  it('shows the error message when the API fails', async () => {
    const errorResponse = Response.json({ message: 'Database unavailable' }, { status: 503 });
    vi.stubGlobal('fetch', () => Promise.resolve(errorResponse));
    renderApp();
    expect((await screen.findByRole('alert')).textContent).toBe('Database unavailable');
  });
});
