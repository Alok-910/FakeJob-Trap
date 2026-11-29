import { useEffect, useMemo, useRef, useState, type ChangeEvent, type FormEvent, type ReactNode } from 'react';
import { getHealth, predict, predictFile } from './api';
import {
  FIELD_NAMES,
  MAX_CHARACTERS,
  MAX_UPLOAD_BYTES,
  type HealthResponse,
  type JobField,
  type PredictionRequest,
  type PredictionResponse,
} from './types';

const INITIAL_FORM: PredictionRequest = {
  job_title: '',
  company_profile: '',
  job_description: '',
  requirements: '',
  benefits: '',
};

const FIELDS: { name: JobField; placeholder: string; rows: number }[] = [
  { name: 'job_title', placeholder: 'e.g. Customer Support Associate', rows: 1 },
  { name: 'company_profile', placeholder: 'What does the company do? Add the profile text if available.', rows: 3 },
  { name: 'job_description', placeholder: 'Paste the responsibilities, role overview, and application details…', rows: 6 },
  { name: 'requirements', placeholder: 'Experience, qualifications, skills, or other requirements…', rows: 4 },
  { name: 'benefits', placeholder: 'Salary, benefits, training, or other compensation details…', rows: 3 },
];

type Connection = 'checking' | 'online' | 'offline' | 'model-unavailable';
type InputMode = 'text' | 'file';

export default function App() {
  const [form, setForm] = useState<PredictionRequest>(INITIAL_FORM);
  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [error, setError] = useState('');
  const [validation, setValidation] = useState('');
  const [loading, setLoading] = useState(false);
  const [connection, setConnection] = useState<Connection>('checking');
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [inputMode, setInputMode] = useState<InputMode>('text');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [fileError, setFileError] = useState('');
  const submissionInProgress = useRef(false);

  const characterCount = useMemo(
    () => Object.values(form).reduce((sum, value) => sum + (value?.length ?? 0), 0),
    [form],
  );
  const overLimitMessage = characterCount > MAX_CHARACTERS
    ? `This text is over the ${MAX_CHARACTERS.toLocaleString()} character limit. Shorten one or more fields to continue.`
    : '';

  useEffect(() => {
    let active = true;
    const check = async () => {
      try {
        const current = await getHealth();
        if (!active) return;
        setHealth(current);
        setConnection(current.model_loaded ? 'online' : 'model-unavailable');
      } catch {
        if (!active) return;
        setHealth(null);
        setConnection('offline');
      }
    };
    void check();
    const interval = window.setInterval(() => void check(), 30_000);
    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  function updateField(name: JobField, value: string) {
    setForm((previous) => ({ ...previous, [name]: value }));
    setValidation('');
  }

  function changeMode(mode: InputMode) {
    setInputMode(mode);
    setResult(null);
    setError('');
    setValidation('');
    setFileError('');
  }

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const candidate = event.currentTarget.files?.[0] ?? null;
    // Reset the native control so choosing the same file again also fires change.
    event.currentTarget.value = '';
    if (!candidate) return;
    setInputMode('file');
    setResult(null);
    setError('');
    setValidation('');
    const extension = candidate.name.toLowerCase().split('.').pop();
    if (extension !== 'txt' && extension !== 'pdf') {
      setSelectedFile(null);
      setFileError('Choose a .txt or .pdf file. DOCX, images, and other formats are not supported.');
      return;
    }
    if (candidate.size === 0) {
      setSelectedFile(null);
      setFileError('This file is empty. Choose a non-empty job description file.');
      return;
    }
    if (candidate.size > MAX_UPLOAD_BYTES) {
      setSelectedFile(null);
      setFileError('This file exceeds the 5 MB upload limit. Choose a smaller file.');
      return;
    }
    setSelectedFile(candidate);
    setFileError('');
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submissionInProgress.current) return;
    setError('');
    setValidation('');
    setResult(null);
    if (inputMode === 'file') {
      if (!selectedFile) {
        setFileError('Choose a .txt or .pdf file before analysing.');
        return;
      }
    } else {
      if (!Object.values(form).some((value) => value?.trim())) {
        setValidation('Add text to at least one field before analysing this posting.');
        return;
      }
      if (characterCount > MAX_CHARACTERS) {
        setValidation(`This text is over the ${MAX_CHARACTERS.toLocaleString()} character limit. Shorten one or more fields to continue.`);
        return;
      }
    }
    submissionInProgress.current = true;
    setLoading(true);
    try {
      setResult(inputMode === 'file' ? await predictFile(selectedFile!) : await predict(form));
      setConnection('online');
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : 'Analysis failed. Please try again.');
      if (requestError instanceof Error && requestError.message.includes('Backend unavailable')) {
        setConnection('offline');
      }
    } finally {
      submissionInProgress.current = false;
      setLoading(false);
    }
  }

  function resetForm() {
    setForm(INITIAL_FORM);
    setSelectedFile(null);
    setFileError('');
    setInputMode('text');
    setResult(null);
    setError('');
    setValidation('');
  }

  const connectionLabel = {
    checking: 'Checking local service',
    online: 'Model ready · local API',
    offline: 'Backend unavailable',
    'model-unavailable': 'Model unavailable',
  }[connection];

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#top" aria-label="FAKE JOB TRAP home">
          <span className="brand-mark" aria-hidden="true"><ShieldIcon /></span>
          <span className="brand-name">FAKE JOB <b>TRAP</b></span>
        </a>
        <div className="topbar-right">
          <span className="prototype-pill"><span /> Academic prototype</span>
          <div className={`connection connection-${connection}`} role="status" aria-live="polite">
            <span className="connection-dot" />
            <span>{connectionLabel}</span>
          </div>
        </div>
      </header>

      <main id="top">
        <section className="hero">
          <div className="hero-copy">
            <div className="eyebrow"><span className="eyebrow-line" /> RECRUITMENT RISK SCREENING</div>
            <h1>Detect recruitment<br /><span>red flags</span> before you apply.</h1>
            <p className="hero-description">
              Review a job posting with a locally run BiLSTM model. Get an advisory screening signal and take a moment to verify the employer independently.
            </p>
            <a className="hero-cta" href="#analyze">Analyse a job posting <ArrowDownIcon /></a>
            <div className="hero-footnote"><LockIcon /> Text is processed locally and not stored by this application.</div>
          </div>
          <div className="hero-visual" aria-hidden="true">
            <div className="visual-orbit orbit-one" />
            <div className="visual-orbit orbit-two" />
            <div className="visual-core"><ShieldIcon /></div>
            <div className="visual-tag tag-top"><span className="tag-check">✓</span> Local analysis</div>
            <div className="visual-tag tag-bottom"><span className="tag-pulse" /> BiLSTM screening</div>
            <div className="visual-caption">A second look at the details<br /><span>before you share yours.</span></div>
          </div>
        </section>

        <section className="analysis-layout" id="analyze" aria-labelledby="analysis-title">
          <div className="section-heading">
            <div>
              <div className="eyebrow"><span className="eyebrow-line" /> START A SCREENING</div>
              <h2 id="analysis-title">Review a job posting</h2>
              <p>Enter the details available in the advertisement. Leave unknown fields blank.</p>
            </div>
            <span className="step-label"><span>01</span> INPUT</span>
          </div>

          <div className="analysis-grid">
            <form className="analysis-card" onSubmit={handleSubmit} noValidate>
              <div className="card-topline"><span className="card-icon"><DocumentIcon /></span><div><strong>Advertisement details</strong><small>All fields are optional; provide what you have.</small></div></div>
              <div className="input-mode" role="group" aria-label="Choose an input method">
                <button type="button" aria-pressed={inputMode === 'text'} className={inputMode === 'text' ? 'mode-button mode-active' : 'mode-button'} onClick={() => changeMode('text')}>Paste details</button>
                <button type="button" aria-pressed={inputMode === 'file'} className={inputMode === 'file' ? 'mode-button mode-active' : 'mode-button'} onClick={() => changeMode('file')}>Upload a file</button>
              </div>
              {inputMode === 'text' ? <div className="field-grid">
                {FIELDS.map(({ name, placeholder, rows }) => (
                  <label className={`field field-${name}`} key={name}>
                    <span>{FIELD_NAMES[name]}{name === 'job_description' && <em aria-hidden="true">Recommended</em>}</span>
                    {rows === 1 ? (
                      <input
                        value={form[name] ?? ''}
                        onChange={(event) => updateField(name, event.target.value)}
                        placeholder={placeholder}
                        autoComplete="off"
                      />
                    ) : (
                      <textarea
                        value={form[name] ?? ''}
                        onChange={(event) => updateField(name, event.target.value)}
                        placeholder={placeholder}
                        rows={rows}
                      />
                    )}
                  </label>
                ))}
              </div> : <div className="upload-panel">
                <label className="file-picker" htmlFor="job-file">
                  <input id="job-file" type="file" accept=".txt,.pdf,text/plain,application/pdf" onChange={handleFileChange} aria-describedby="file-guidance" />
                  <span className="upload-icon"><UploadIcon /></span>
                  <strong>Select a job description file</strong>
                  <span>TXT or text-based PDF · up to 5 MB</span>
                  <span className="file-picker-button">Browse files</span>
                </label>
                <p className="file-guidance" id="file-guidance">Scanned or image-only PDFs are not supported. OCR is not used. Extracted text must be no more than 20,000 characters.</p>
                {selectedFile && <div className="selected-file"><span className="selected-file-icon"><DocumentIcon /></span><span className="selected-file-info"><strong>{selectedFile.name}</strong><small>{formatFileSize(selectedFile.size)}</small></span><button type="button" onClick={() => { setSelectedFile(null); setFileError(''); }} aria-label="Remove selected file">Remove</button></div>}
                {fileError && <p className="inline-error" role="alert">{fileError}</p>}
              </div>}
              {inputMode === 'text' ? <div className={`form-meta ${characterCount > MAX_CHARACTERS ? 'over-limit' : ''}`}>
                <span aria-live="polite">Your text stays in this browser and is sent only to the local API.</span>
                <span className="counter" aria-label={`${characterCount} of ${MAX_CHARACTERS} characters`}>
                  {characterCount.toLocaleString()} <span>/ {MAX_CHARACTERS.toLocaleString()}</span>
                </span>
              </div> : <div className="form-meta"><span>File content is processed locally and not saved.</span><span className="counter">5 MB max</span></div>}
              {(validation || (inputMode === 'text' && overLimitMessage)) && <p className="inline-error" role="alert">{validation || overLimitMessage}</p>}
              {error && <div className="request-error" role="alert"><WarningIcon /><span>{error}</span></div>}
              <div className="form-actions">
                <button className="button button-primary" type="submit" disabled={loading || (inputMode === 'text' && characterCount > MAX_CHARACTERS)}>
                  {loading ? <><span className="spinner" /> {inputMode === 'file' ? 'Extracting & analysing…' : 'Analysing…'}</> : <>Analyse posting <ArrowRightIcon /></>}
                </button>
                <button className="button button-secondary" type="button" onClick={resetForm} disabled={loading}>Clear form</button>
                <span className="local-note"><LockIcon /> Local inference</span>
              </div>
            </form>

            <aside className="result-column" aria-label="Analysis result">
              {result ? <ResultCard result={result} onReset={resetForm} /> : <EmptyResult />}
              <div className="privacy-card"><LockIcon /><p><strong>Privacy by design</strong><br />Job descriptions are processed locally by the backend and are not stored by this application.</p></div>
              {health?.model_loaded && <div className="device-note"><span className="device-indicator" /> Running on {health.device}</div>}
            </aside>
          </div>
        </section>

        <section className="how-section" aria-labelledby="how-title">
          <div className="section-heading compact-heading">
            <div><div className="eyebrow"><span className="eyebrow-line" /> THE PROCESS</div><h2 id="how-title">A signal, not a verdict.</h2></div>
            <p>Use screening as one input in a careful verification process.</p>
          </div>
          <div className="steps-grid">
            <Step number="01" icon={<DocumentIcon />} title="Provide the details" text="Add the available job title, company profile, description, requirements, and benefits." />
            <div className="step-connector" aria-hidden="true">··········→</div>
            <Step number="02" icon={<NetworkIcon />} title="BiLSTM screening" text="Text is normalized and evaluated by the trained Bidirectional LSTM model." />
            <div className="step-connector" aria-hidden="true">··········→</div>
            <Step number="03" icon={<PulseIcon />} title="Review the result" text="See the model's advisory label and uncalibrated score, then verify independently." />
          </div>
        </section>

        <section className="metrics-section" aria-labelledby="metrics-title">
          <div className="metrics-intro">
            <div className="eyebrow"><span className="eyebrow-line" /> MODEL SNAPSHOT</div>
            <h2 id="metrics-title">Measured on held-out data.</h2>
            <p>These are evaluation results for this academic prototype, not a promise of performance on current job-market postings.</p>
          </div>
          <div className="metrics-panel">
            <Metric value="93.51%" label="Test accuracy" />
            <Metric value="95.10%" label="Fraud precision" />
            <Metric value="90.65%" label="Fraud recall" />
            <Metric value="92.82%" label="Fraud F1" />
            <Metric value="0.9610" label="ROC–AUC" />
          </div>
          <p className="metrics-caveat">Held-out results from a small, balanced, same-source dataset. External and current-market validation has not been established.</p>
        </section>

        <section className="technology-strip" aria-label="Technology stack">
          <div><span className="stack-kicker">BUILT WITH</span><strong>PyTorch</strong><span className="stack-separator">/</span><strong>BiLSTM</strong><span className="stack-separator">/</span><strong>FastAPI</strong><span className="stack-separator">/</span><strong>React + TypeScript</strong></div>
          <span className="stack-mode"><span /> Local-first prototype</span>
        </section>
      </main>

      <footer className="footer"><a className="brand footer-brand" href="#top"><span className="brand-mark"><ShieldIcon /></span><span className="brand-name">FAKE JOB <b>TRAP</b></span></a><p>Screen thoughtfully. Verify independently.</p><span>Academic prototype · Advisory use only</span></footer>
    </div>
  );
}

function ResultCard({ result, onReset }: { result: PredictionResponse; onReset: () => void }) {
  const fraudulent = result.label === 1;
  return (
    <section className={`result-card ${fraudulent ? 'result-risk' : 'result-safe'}`} aria-live="polite" aria-labelledby="result-title">
      <div className="result-top"><span className="result-icon">{fraudulent ? <WarningIcon /> : <CheckIcon />}</span><span className="result-kicker">MODEL SCREENING RESULT</span><span className="result-live"><span /> Actual inference</span></div>
      <h3 id="result-title">{result.prediction}</h3>
      <p className="result-advisory">{result.advisory_message}</p>
      <div className="score-block">
        <div className="score-heading"><span>Uncalibrated model score</span><strong>{result.score.toFixed(4)}</strong></div>
        <div className="score-track" role="meter" aria-label="Uncalibrated sigmoid score" aria-valuemin={0} aria-valuemax={1} aria-valuenow={result.score}>
          <span style={{ width: `${Math.max(0, Math.min(1, result.score)) * 100}%` }} />
        </div>
        <small>{result.score_interpretation}</small>
      </div>
      <div className="model-id"><span>MODEL</span><code>{result.model_identifier}</code></div>
      <div className="disclaimer"><WarningIcon /><p>{result.disclaimer}</p></div>
      <button type="button" className="button button-secondary result-reset" onClick={onReset}>Analyse another posting <ArrowRightIcon /></button>
    </section>
  );
}

function EmptyResult() {
  return (
    <div className="empty-result">
      <div className="empty-art"><span className="empty-ring ring-a" /><span className="empty-ring ring-b" /><span className="empty-shield"><ShieldIcon /></span><span className="empty-spark spark-a">✳</span><span className="empty-spark spark-b">✳</span></div>
      <div className="empty-kicker"><span /> READY WHEN YOU ARE</div>
      <h3>Your screening<br />will appear here.</h3>
      <p>Enter the available advertisement details and run a local analysis to see the model's advisory result.</p>
      <div className="empty-hint"><LockIcon /> No prediction is shown until the API returns one.</div>
    </div>
  );
}

function Step({ number, icon, title, text }: { number: string; icon: ReactNode; title: string; text: string }) {
  return <article className="step-card"><div className="step-card-top"><span className="step-number">{number}</span><span className="step-icon">{icon}</span></div><h3>{title}</h3><p>{text}</p></article>;
}

function Metric({ value, label }: { value: string; label: string }) {
  return <div className="metric"><strong>{value}</strong><span>{label}</span></div>;
}

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} bytes`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function ShieldIcon() { return <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3.2 20 6v5.2c0 5.1-3.4 8.1-8 9.8-4.6-1.7-8-4.7-8-9.8V6l8-2.8Z" stroke="currentColor" strokeWidth="1.6"/><path d="m8.7 12 2.1 2.1 4.7-4.8" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"/></svg>; }
function ArrowDownIcon() { return <svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M10 3v13m0 0 5-5m-5 5-5-5" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"/></svg>; }
function ArrowRightIcon() { return <svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M3.5 10h12m0 0-5-5m5 5-5 5" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"/></svg>; }
function LockIcon() { return <svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><rect x="4" y="8" width="12" height="9" rx="2" stroke="currentColor" strokeWidth="1.4"/><path d="M6.5 8V6a3.5 3.5 0 1 1 7 0v2" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round"/><circle cx="10" cy="12" r="1" fill="currentColor"/></svg>; }
function DocumentIcon() { return <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M7 3.8h7l4 4V20H7a2 2 0 0 1-2-2V5.8a2 2 0 0 1 2-2Z" stroke="currentColor" strokeWidth="1.5"/><path d="M14 4v4h4M8.5 12h7M8.5 15.5h7" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/></svg>; }
function UploadIcon() { return <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 15V4m0 0L8 8m4-4 4 4M5 14v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"/></svg>; }
function WarningIcon() { return <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="m12 3.6 9 16H3l9-16Z" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round"/><path d="M12 9v4.5m0 3h.01" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round"/></svg>; }
function CheckIcon() { return <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>; }
function NetworkIcon() { return <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="6" cy="7" r="2.2" stroke="currentColor" strokeWidth="1.5"/><circle cx="18" cy="6" r="2.2" stroke="currentColor" strokeWidth="1.5"/><circle cx="12" cy="17" r="2.2" stroke="currentColor" strokeWidth="1.5"/><path d="m8 8 2.8 6.8M16 8l-2.8 6.8m-5-7.2 7.5-1.2" stroke="currentColor" strokeWidth="1.5"/></svg>; }
function PulseIcon() { return <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M3 12h4l2.2-6 4.1 12 2.1-6H21" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"/></svg>; }
