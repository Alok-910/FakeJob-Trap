import { expect, test } from '@playwright/test';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const fixtureDir = fileURLToPath(new URL('./fixtures/', import.meta.url));
const txtFixture = resolve(fixtureDir, 'synthetic-job-description.txt');
const pdfFixture = resolve(fixtureDir, 'synthetic-job-description.pdf');
const MODEL_ID = 'fake-job-trap-bilstm-pytorch-epoch-7';

async function openUpload(page: import('@playwright/test').Page) {
  await page.goto('/');
  await expect(page.getByRole('status')).toContainText('Model ready · local API');
  await page.getByRole('button', { name: 'Upload a file' }).click();
}

async function assertRealPrediction(page: import('@playwright/test').Page, filePath: string) {
  await page.locator('#job-file').setInputFiles(filePath);
  const filename = filePath.split(/[\\/]/).at(-1)!;
  await expect(page.locator('.selected-file-info strong')).toHaveText(filename);
  const responsePromise = page.waitForResponse((response) =>
    response.request().method() === 'POST' && response.url().includes('/api/predict/file'),
  );
  await page.getByRole('button', { name: 'Analyse posting' }).click();
  const response = await responsePromise;
  expect(response.status()).toBe(200);
  const body = await response.json();
  expect([0, 1]).toContain(body.label);
  expect(body.prediction).toBe(body.label === 1 ? 'potentially fraudulent' : 'potentially legitimate');
  expect(body.model_identifier).toBe(MODEL_ID);
  await expect(page.locator('.result-card')).toBeVisible();
  await expect(page.locator('.result-card h3')).toHaveText(body.prediction);
  await expect(page.locator('.model-id code')).toHaveText(body.model_identifier);
  console.log(`Actual ${filename} inference: ${body.prediction}; model=${body.model_identifier}; score=${body.score} (uncalibrated).`);
}

test('TXT upload reaches actual checkpoint inference and renders the returned result', async ({ page }) => {
  await openUpload(page);
  await assertRealPrediction(page, txtFixture);
});

test('text-based PDF is extracted and reaches actual checkpoint inference', async ({ page }) => {
  await openUpload(page);
  await assertRealPrediction(page, pdfFixture);
});

test('selected file can be removed and replaced', async ({ page }) => {
  await openUpload(page);
  await page.locator('#job-file').setInputFiles(txtFixture);
  await expect(page.locator('.selected-file-info strong')).toHaveText('synthetic-job-description.txt');
  await page.getByRole('button', { name: 'Remove selected file' }).click();
  await expect(page.locator('.selected-file-info strong')).toHaveCount(0);
  await page.locator('#job-file').setInputFiles(pdfFixture);
  await expect(page.locator('.selected-file-info strong')).toHaveText('synthetic-job-description.pdf');
});

test('unsupported extension is rejected before submission', async ({ page }) => {
  await openUpload(page);
  await page.locator('#job-file').setInputFiles({
    name: 'unsupported.docx', mimeType: 'application/octet-stream', buffer: Buffer.from('synthetic fixture'),
  });
  await expect(page.getByRole('alert')).toContainText('Choose a .txt or .pdf file');
  await expect(page.locator('.result-card')).toHaveCount(0);
});

test('oversized file is rejected before submission', async ({ page }) => {
  await openUpload(page);
  await page.locator('#job-file').setInputFiles({
    name: 'oversized.txt', mimeType: 'text/plain', buffer: Buffer.alloc(5 * 1024 * 1024 + 1, 65),
  });
  await expect(page.getByRole('alert')).toContainText('exceeds the 5 MB upload limit');
  await expect(page.locator('.result-card')).toHaveCount(0);
});

test('backend unavailable state is displayed', async ({ page }) => {
  await page.route('**/api/health', (route) => route.abort());
  await page.goto('/');
  await expect(page.getByRole('status')).toContainText('Backend unavailable');
});

test('a second form submission while inference is pending does not create another request', async ({ page }) => {
  let releaseRequest!: () => void;
  const releaseGate = new Promise<void>((resolveGate) => { releaseRequest = resolveGate; });
  let requestCount = 0;
  await page.addInitScript(() => {
    const originalFetch = window.fetch.bind(window);
    (window as Window & { __uploadPostCount?: number }).__uploadPostCount = 0;
    window.fetch = ((input: RequestInfo | URL, init?: RequestInit) => {
      if (init?.method === 'POST' && String(input).includes('/api/predict/file')) {
        (window as Window & { __uploadPostCount?: number }).__uploadPostCount! += 1;
      }
      return originalFetch(input, init);
    }) as typeof window.fetch;
  });
  await page.route('**/api/predict/file', async (route) => {
    requestCount += 1;
    await releaseGate;
    await route.continue();
  });
  await openUpload(page);
  await page.locator('#job-file').setInputFiles(txtFixture);
  await page.getByRole('button', { name: 'Analyse posting' }).click();
  await expect(page.getByRole('button', { name: /extracting & analysing/i })).toBeDisabled();
  await page.locator('form').evaluate((form: HTMLFormElement) => form.requestSubmit());
  await expect.poll(async () => page.evaluate(() => (window as Window & { __uploadPostCount?: number }).__uploadPostCount)).toBe(1);
  expect(requestCount).toBe(1);
  releaseRequest();
  await expect(page.locator('.result-card')).toBeVisible();
  expect(requestCount).toBe(1);
});
