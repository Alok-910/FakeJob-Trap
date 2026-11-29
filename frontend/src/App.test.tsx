import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from './App';

const HEALTH = {
  api_status: 'ok',
  model_loaded: true,
  model_name: 'fake-job-trap-bilstm-pytorch-epoch-7',
  device: 'cuda:0 (NVIDIA GeForce RTX 4050 Laptop GPU)',
};

const PREDICTION = {
  label: 1 as const,
  prediction: 'potentially fraudulent' as const,
  score: 0.9713376760482788,
  score_interpretation: 'uncalibrated sigmoid score; not a calibrated probability' as const,
  advisory_message: 'Verify the employer independently.',
  model_identifier: 'fake-job-trap-bilstm-pytorch-epoch-7',
  disclaimer: 'This is an advisory screening result, not proof of fraud or legitimacy.',
};

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe('FAKE JOB TRAP dashboard', () => {
  it('shows the local backend as unavailable when health cannot be reached', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network error')));
    render(<App />);
    expect(await screen.findByText('Backend unavailable')).toBeInTheDocument();
  });

  it('requires meaningful text and does not fabricate a result', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network error')));
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('button', { name: /analyse posting/i }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Add text to at least one field');
    expect(screen.getByRole('heading', { name: /your screening/i })).toBeInTheDocument();
  });

  it('shows an actual API-shaped response only after a successful request', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(jsonResponse(HEALTH))
      .mockResolvedValueOnce(jsonResponse(PREDICTION));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    render(<App />);
    await user.type(screen.getByLabelText(/job description/i), 'Role details provided for this test.');
    await user.click(screen.getByRole('button', { name: /analyse posting/i }));
    expect(await screen.findByRole('heading', { name: 'potentially fraudulent' })).toBeInTheDocument();
    expect(screen.getByText('0.9713')).toBeInTheDocument();
    expect(screen.getByText(/not a calibrated probability/i)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(2);
    const [url, request] = fetchMock.mock.calls[1] as [string, RequestInit];
    expect(url).toBe('/api/predict');
    expect(JSON.parse(String(request.body))).toMatchObject({ job_description: 'Role details provided for this test.' });
  });

  it('blocks text above the backend character limit', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network error')));
    render(<App />);
    const input = screen.getByLabelText(/job title/i);
    fireEvent.change(input, { target: { value: 'a'.repeat(20_001) } });
    expect(screen.getByRole('button', { name: /analyse posting/i })).toBeDisabled();
    expect(screen.getByText(/20,000 character limit/i)).toBeInTheDocument();
  });

  it('keeps entered text and shows a backend error instead of a fabricated prediction', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(jsonResponse(HEALTH))
      .mockResolvedValueOnce(jsonResponse({ detail: 'The model is unavailable.' }, 503));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    render(<App />);
    const field = screen.getByLabelText(/job title/i);
    await user.type(field, 'Warehouse Assistant');
    await user.click(screen.getByRole('button', { name: /analyse posting/i }));
    expect(await screen.findByRole('alert')).toHaveTextContent('The model is unavailable.');
    expect(field).toHaveValue('Warehouse Assistant');
    expect(screen.getByRole('heading', { name: /your screening/i })).toBeInTheDocument();
  });

  it('selects a supported file and displays its name and size', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network error')));
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('button', { name: 'Upload a file' }));
    const file = new File(['A job description.'], 'posting.txt', { type: 'text/plain' });
    fireEvent.change(screen.getByLabelText(/select a job description file/i), { target: { files: [file] } });
    expect(screen.getByText('posting.txt')).toBeInTheDocument();
    expect(screen.getByText('18 bytes')).toBeInTheDocument();
  });

  it('rejects unsupported file formats in the browser', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network error')));
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('button', { name: 'Upload a file' }));
    const file = new File(['content'], 'posting.docx', { type: 'application/octet-stream' });
    fireEvent.change(screen.getByLabelText(/select a job description file/i), { target: { files: [file] } });
    expect(screen.getByRole('alert')).toHaveTextContent('Choose a .txt or .pdf file');
    expect(screen.queryByText('posting.docx')).not.toBeInTheDocument();
  });

  it('rejects files larger than 5 MB in the browser', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network error')));
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('button', { name: 'Upload a file' }));
    const file = new File([new Uint8Array(5 * 1024 * 1024 + 1)], 'large.pdf', { type: 'application/pdf' });
    fireEvent.change(screen.getByLabelText(/select a job description file/i), { target: { files: [file] } });
    expect(screen.getByRole('alert')).toHaveTextContent('exceeds the 5 MB upload limit');
    expect(screen.queryByText('large.pdf')).not.toBeInTheDocument();
  });

  it('removes a selected file', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network error')));
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('button', { name: 'Upload a file' }));
    const file = new File(['A job description.'], 'posting.txt', { type: 'text/plain' });
    fireEvent.change(screen.getByLabelText(/select a job description file/i), { target: { files: [file] } });
    await user.click(screen.getByRole('button', { name: 'Remove selected file' }));
    expect(screen.queryByText('posting.txt')).not.toBeInTheDocument();
  });

  it('renders the prediction returned by the file-upload endpoint', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(jsonResponse(HEALTH))
      .mockResolvedValueOnce(jsonResponse(PREDICTION));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('button', { name: 'Upload a file' }));
    const file = new File(['Actual uploaded job description.'], 'posting.txt', { type: 'text/plain' });
    fireEvent.change(screen.getByLabelText(/select a job description file/i), { target: { files: [file] } });
    await user.click(screen.getByRole('button', { name: /analyse posting/i }));
    expect(await screen.findByRole('heading', { name: 'potentially fraudulent' })).toBeInTheDocument();
    const [url, request] = fetchMock.mock.calls[1] as [string, RequestInit];
    expect(url).toBe('/api/predict/file');
    expect(request.headers).toEqual({ Accept: 'application/json' });
    expect((request.body as FormData).get('file')).toBeInstanceOf(File);
  });

  it('displays backend upload errors and keeps the selected file available', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(jsonResponse(HEALTH))
      .mockResolvedValueOnce(jsonResponse({ detail: 'The PDF contains no extractable text.' }, 422));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole('button', { name: 'Upload a file' }));
    const file = new File(['image-only placeholder'], 'scan.pdf', { type: 'application/pdf' });
    fireEvent.change(screen.getByLabelText(/select a job description file/i), { target: { files: [file] } });
    await user.click(screen.getByRole('button', { name: /analyse posting/i }));
    expect(await screen.findByRole('alert')).toHaveTextContent('The PDF contains no extractable text.');
    expect(screen.getByText('scan.pdf')).toBeInTheDocument();
  });
});
