import type { HealthResponse } from '@server/health/health.types';
import { useQuery } from '@tanstack/react-query';
import { apiRequest } from './api/api-request';

export function App() {
  const healthQuery = useQuery({
    queryKey: ['health'],
    queryFn: () => apiRequest<HealthResponse>('/health'),
  });

  if (healthQuery.isPending) {
    return <p>Loading…</p>;
  }
  if (healthQuery.isError) {
    return <p role="alert">{healthQuery.error.message}</p>;
  }
  return <p>API status: {healthQuery.data.status}</p>;
}
