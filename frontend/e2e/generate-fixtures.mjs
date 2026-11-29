import { mkdir, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const fixtureDir = resolve(here, 'fixtures');
await mkdir(fixtureDir, { recursive: true });

const syntheticText = [
  'SYNTHETIC TEST FIXTURE — NOT A REAL JOB ADVERTISEMENT',
  'This fictional posting exists only to test the FAKE JOB TRAP upload workflow.',
  'It is not a real employer or vacancy and has no ground-truth fraud label.',
  'Role: Example Operations Assistant',
  'Description: Organize fictional office records and coordinate routine tasks.',
  'Requirements: Clear communication and basic spreadsheet skills.',
].join('\n');

await writeFile(resolve(fixtureDir, 'synthetic-job-description.txt'), `${syntheticText}\n`, 'utf8');

function escapePdfText(value) {
  return value.replaceAll('\\', '\\\\').replaceAll('(', '\\(').replaceAll(')', '\\)');
}

const lines = syntheticText.split('\n');
const textCommands = lines.map((line, index) =>
  `1 0 0 1 48 ${750 - index * 20} Tm (${escapePdfText(line)}) Tj`,
).join('\n');
const stream = `BT\n/F1 10 Tf\n${textCommands}\nET\n`;
const objects = [
  '<< /Type /Catalog /Pages 2 0 R >>',
  '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
  '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
  '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
  `<< /Length ${Buffer.byteLength(stream, 'ascii')} >>\nstream\n${stream}endstream`,
];
let pdf = '%PDF-1.4\n% synthetic test fixture\n';
const offsets = [0];
for (let index = 0; index < objects.length; index += 1) {
  offsets.push(Buffer.byteLength(pdf, 'ascii'));
  pdf += `${index + 1} 0 obj\n${objects[index]}\nendobj\n`;
}
const xrefOffset = Buffer.byteLength(pdf, 'ascii');
pdf += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n`;
for (const offset of offsets.slice(1)) pdf += `${String(offset).padStart(10, '0')} 00000 n \n`;
pdf += `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${xrefOffset}\n%%EOF\n`;
await writeFile(resolve(fixtureDir, 'synthetic-job-description.pdf'), Buffer.from(pdf, 'ascii'));
console.log('Generated clearly labelled synthetic TXT and text-based PDF fixtures.');
