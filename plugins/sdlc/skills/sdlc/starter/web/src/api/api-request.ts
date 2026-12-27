export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { message?: unknown };
    if (typeof body.message === 'string') {
      return body.message;
    }
  } catch {
    // The body isn't JSON, for example when a proxy answers instead of the API.
  }
  return `Request failed with status ${response.status}`;
}

/** The caller names the response type. It is trusted, not checked, because we own the API. */
export async function apiRequest<ResponseBody>(
  path: string,
  options?: RequestInit,
): Promise<ResponseBody> {
  const headers = new Headers(options?.headers);
  headers.set('Content-Type', 'application/json');
  const response = await fetch(`/api${path}`, { ...options, headers });
  if (!response.ok) {
    throw new ApiError(response.status, await readErrorMessage(response));
  }
  return (await response.json()) as ResponseBody;
}
