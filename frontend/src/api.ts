import type { HealthResponse, PredictionRequest, PredictionResponse } from './types';

const API_PREFIX = import.meta.env.VITE_API_BASE_URL ?? '/api';
const REQUEST_TIMEOUT_MS = 15_000;

async function fetchWithTimeout(path: string, init?: RequestInit): Promise<Response> {
  const controller = new AbortController();
  const timer = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  try {
    return await fetch(`${API_PREFIX}${path}`, { ...init, signal: controller.signal });
  } finally {
    window.clearTimeout(timer);
  }
}

async function readError(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json();
    if (typeof body === 'object' && body !== null && 'detail' in body) {
      const detail = (body as { detail?: unknown }).detail;
      if (typeof detail === 'string') return detail;
    }
  } catch {
    // Use a safe status-based message when the server does not return JSON.
  }
  if (response.status === 503) return 'The model is unavailable. Start or check the local backend.';
  if (response.status >= 500) return 'The backend could not complete this analysis. Try again shortly.';
  return `The request was rejected (HTTP ${response.status}). Review the text fields and try again.`;
}

export async function getHealth(): Promise<HealthResponse> {
  let response: Response;
  try {
    response = await fetchWithTimeout('/health');
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new Error('The backend health check timed out.');
    }
    throw new Error('Backend unavailable. Start the FastAPI service and retry.');
  }
  if (!response.ok) throw new Error(await readError(response));
  return (await response.json()) as HealthResponse;
}

export async function predict(request: PredictionRequest): Promise<PredictionResponse> {
  let response: Response;
  try {
    response = await fetchWithTimeout('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(request),
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new Error('Analysis timed out. Your text is still here; please retry.');
    }
    throw new Error('Backend unavailable. Your text is still here; start the local API and retry.');
  }
  if (!response.ok) throw new Error(await readError(response));
  return (await response.json()) as PredictionResponse;
}

export async function predictFile(file: File): Promise<PredictionResponse> {
  const body = new FormData();
  body.append('file', file, file.name);
  let response: Response;
  try {
    response = await fetchWithTimeout('/predict/file', {
      method: 'POST',
      headers: { Accept: 'application/json' },
      body,
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new Error('File analysis timed out. The selected file is still available; please retry.');
    }
    throw new Error('Backend unavailable. The selected file is still available; start the local API and retry.');
  }
  if (!response.ok) throw new Error(await readError(response));
  return (await response.json()) as PredictionResponse;
}
