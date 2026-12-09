import test from 'node:test';
import assert from 'node:assert/strict';
import * as pdfjs from '../node_modules/pdfjs-dist/legacy/build/pdf.mjs';
import { extractPdf } from '../pdf-source.mjs';
import { chunkSource } from '../chunking.mjs';
import {
  SAMPLE_FINANCIAL_PDF_DISCLAIMER,
  SAMPLE_FINANCIAL_PDF_NAME,
  buildSampleFinancialPdfBytes,
  createSampleFinancialPdfFile,
} from '../sample-financial-pdf.mjs';

function mockWorkerFactory() {
  const port = new EventTarget();
  port.postMessage = () => {};
  port.terminate = () => {};
  queueMicrotask(() => {
    port.dispatchEvent(
      new MessageEvent('message', {
        data: { sourceName: 'worker', targetName: 'main', action: 'ready', data: new Uint8Array() },
      }),
    );
  });
  return port;
}

test('buildSampleFinancialPdfBytes is deterministic and emits valid multi-page PDF 1.4', () => {
  const first = buildSampleFinancialPdfBytes();
  const second = buildSampleFinancialPdfBytes();
  assert.ok(first instanceof Uint8Array);
  assert.ok(first.byteLength > 2000);
  assert.deepEqual(first, second);

  const ascii = new TextDecoder('ascii').decode(first);
  assert.ok(ascii.startsWith('%PDF-1.4\n'));
  assert.ok(ascii.endsWith('%%EOF\n'));
  assert.ok(ascii.includes('/Count 3'));
  assert.ok(ascii.includes('NOT AN OFFICIAL SEC FILING'));
  assert.ok(!/NVIDIA/i.test(ascii));
});

test('createSampleFinancialPdfFile creates a real File accepted by extractPdf and chunkSource', async () => {
  assert.throws(() => createSampleFinancialPdfFile(null), TypeError);
  const file = createSampleFinancialPdfFile();
  assert.equal(file.name, SAMPLE_FINANCIAL_PDF_NAME);
  assert.equal(file.type, 'application/pdf');
  assert.ok(file.size > 2000);
  assert.match(SAMPLE_FINANCIAL_PDF_DISCLAIMER, /Synthetic Demo/i);

  const doc = await extractPdf(file, {
    pdfjs: {
      version: pdfjs.version,
      getDocument: (args) => pdfjs.getDocument({ ...args, disableWorker: true, verbosity: 0 }),
      PDFWorker: { create: () => ({ destroy() {} }) },
    },
    workerFactory: mockWorkerFactory,
    assetBaseUrl: 'http://localhost/browser-rag/vendor/',
  });

  assert.equal(doc.numPages, 3);
  for (const page of doc.pages) {
    assert.equal(page.status, 'text');
    assert.ok(page.textItems.length > 0);
  }

  const chunkArtifact = chunkSource(doc);
  assert.ok(chunkArtifact.chunks.length >= 6);
  const allText = chunkArtifact.chunks.map((c) => c.text).join('\n');
  assert.ok(allText.includes('$14,820'));
  assert.ok(allText.includes('$11,240'));
  assert.ok(allText.includes('Customer Concentration Risk'));
  assert.ok(chunkArtifact.chunks.every((c) => c.text.length <= 512));
});
