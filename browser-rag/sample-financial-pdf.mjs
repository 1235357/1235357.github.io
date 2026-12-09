// Deterministically constructs an in-memory 3-page synthetic financial demo PDF
// so visitors without a local financial PDF can run the real PDF.js pipeline.

export const SAMPLE_FINANCIAL_PDF_NAME = 'synthetic-financial-demo.pdf';
export const SAMPLE_FINANCIAL_PDF_DISCLAIMER =
  'Synthetic Demo Financial Excerpt — Not an official SEC filing';

const SYNTHETIC_PAGES = Object.freeze([
  Object.freeze([
    { font: 'F2', size: 10, x: 48, y: 742, text: 'SYNTHETIC DEMO FINANCIAL EXCERPT - NOT AN OFFICIAL SEC FILING' },
    { font: 'F2', size: 15, x: 48, y: 712, text: 'Horizon Photonics Corp. - Synthetic FY2025 Financial Highlights' },
    { font: 'F1', size: 10, x: 48, y: 692, text: 'Fiscal Year Ended January 26, 2025 (Synthetic Demo Dataset - Not an official SEC filing)' },
    { font: 'F1', size: 10, x: 48, y: 664, text: 'Horizon Photonics Corp. designs photonic interconnects and compute acceleration modules.' },
    { font: 'F1', size: 10, x: 48, y: 648, text: 'All figures below are synthetic values created for browser-local RAG inspection.' },
    { font: 'F2', size: 12, x: 48, y: 616, text: 'Condensed Consolidated Statements of Income (Synthetic Demo, In millions)' },
    { font: 'F2', size: 10, x: 48, y: 594, text: 'Line Item                              FY2025        FY2024        YoY Change' },
    { font: 'F1', size: 10, x: 48, y: 576, text: 'Consolidated revenue                   $14,820        $9,410       +57.5%' },
    { font: 'F1', size: 10, x: 48, y: 558, text: 'Cost of revenue                         $4,150        $3,090       +34.3%' },
    { font: 'F1', size: 10, x: 48, y: 540, text: 'Gross profit                           $10,670        $6,320       +68.8%' },
    { font: 'F1', size: 10, x: 48, y: 522, text: 'Research and development                $1,840        $1,380       +33.3%' },
    { font: 'F1', size: 10, x: 48, y: 504, text: 'Operating income                        $6,420        $3,650       +75.9%' },
    { font: 'F2', size: 10, x: 48, y: 486, text: 'Net income                              $5,310        $3,020       +75.8%' },
    { font: 'F1', size: 10, x: 48, y: 468, text: 'Diluted net income per share             $4.18         $2.41       +73.4%' },
    { font: 'F1', size: 10, x: 48, y: 432, text: 'Consolidated gross margin expanded to 72.0 percent in FY2025 from 67.2 percent in FY2024,' },
    { font: 'F1', size: 10, x: 48, y: 416, text: 'driven by higher shipments of Co-Packaged Optical Switch Assemblies across partner foundries.' },
    { font: 'F1', size: 10, x: 48, y: 400, text: 'Note that both FY2025 ($14,820 million) and comparative FY2024 ($9,410 million) share one table.' },
    { font: 'F1', size: 9, x: 48, y: 48, text: 'Synthetic Demo Financial Excerpt - Horizon Photonics Corp. | Physical PDF Page 1 of 3' },
  ]),
  Object.freeze([
    { font: 'F2', size: 10, x: 48, y: 742, text: 'SYNTHETIC DEMO FINANCIAL EXCERPT - NOT AN OFFICIAL SEC FILING' },
    { font: 'F2', size: 15, x: 48, y: 712, text: 'Segment Revenue Breakdown and Compute Commentary' },
    { font: 'F2', size: 10, x: 48, y: 682, text: 'Operating Segment ($ in millions)      FY2025        FY2024        Revenue Share' },
    { font: 'F1', size: 10, x: 48, y: 664, text: 'Data Center Compute                    $11,240        $6,530       75.8%' },
    { font: 'F1', size: 10, x: 48, y: 646, text: 'Edge and Campus Networking              $2,190        $1,810       14.8%' },
    { font: 'F1', size: 10, x: 48, y: 628, text: 'Sovereign Cloud Systems                 $1,390        $1,070        9.4%' },
    { font: 'F2', size: 10, x: 48, y: 610, text: 'Total segment revenue                  $14,820        $9,410      100.0%' },
    { font: 'F2', size: 11, x: 48, y: 574, text: 'Data Center Compute Segment Notes (Synthetic Demo)' },
    { font: 'F1', size: 10, x: 48, y: 554, text: 'Data Center Compute revenue reached $11,240 million in FY2025 (+72.1 percent year over year),' },
    { font: 'F1', size: 10, x: 48, y: 538, text: 'paced by 800-gigabit optical transceiver clusters and liquid-cooled compute interconnect trays.' },
    { font: 'F1', size: 10, x: 48, y: 522, text: 'Because segment tables state Data Center Compute ($11,240 million) separately from consolidated' },
    { font: 'F1', size: 10, x: 48, y: 506, text: 'revenue ($14,820 million), retrieval checks must verify scope before quoting a dollar total.' },
    { font: 'F2', size: 11, x: 48, y: 472, text: 'Edge Networking, Sovereign Cloud, and Research Investment' },
    { font: 'F1', size: 10, x: 48, y: 452, text: 'Edge and Campus Networking added $2,190 million (+21.0 percent YoY) on enterprise upgrades.' },
    { font: 'F1', size: 10, x: 48, y: 436, text: 'Sovereign Cloud Systems contributed $1,390 million (+29.9 percent YoY) across multi-year builds.' },
    { font: 'F1', size: 10, x: 48, y: 420, text: 'Research and development spending rose to $1,840 million for 1.6-terabit silicon photonics.' },
    { font: 'F1', size: 9, x: 48, y: 48, text: 'Synthetic Demo Financial Excerpt - Horizon Photonics Corp. | Physical PDF Page 2 of 3' },
  ]),
  Object.freeze([
    { font: 'F2', size: 10, x: 48, y: 742, text: 'SYNTHETIC DEMO FINANCIAL EXCERPT - NOT AN OFFICIAL SEC FILING' },
    { font: 'F2', size: 15, x: 48, y: 712, text: 'Liquidity, Cash Flow, and Concentration Risk Disclosures' },
    { font: 'F2', size: 10, x: 48, y: 682, text: 'Balance Sheet & Cash Flow (Synthetic)  FY2025        FY2024        Unit' },
    { font: 'F1', size: 10, x: 48, y: 664, text: 'Cash and marketable securities          $8,950        $5,420       USD millions' },
    { font: 'F1', size: 10, x: 48, y: 646, text: 'Long-term debt obligations              $1,620        $1,890       USD millions' },
    { font: 'F1', size: 10, x: 48, y: 628, text: 'Operating cash flow                     $5,610        $3,480       USD millions' },
    { font: 'F2', size: 10, x: 48, y: 610, text: 'Free cash flow (non-GAAP demo)          $4,790        $2,960       USD millions' },
    { font: 'F2', size: 11, x: 48, y: 574, text: 'Customer Concentration and Supply Chain Sensitivity' },
    { font: 'F1', size: 10, x: 48, y: 554, text: 'Customer Concentration Risk: Two hyperscale cloud infrastructure buyers represented 38 percent' },
    { font: 'F1', size: 10, x: 48, y: 538, text: 'of synthetic consolidated revenue in FY2025 (22 percent and 16 percent), up from 31 percent.' },
    { font: 'F1', size: 10, x: 48, y: 522, text: 'Qualification delays or export-control changes could shift quarterly shipments across periods.' },
    { font: 'F2', size: 11, x: 48, y: 488, text: 'Verification Guardrail for Browser RAG Inspection' },
    { font: 'F1', size: 10, x: 48, y: 468, text: 'Lexical BM25 and dense cosine rank passages inside this PDF only. Always trace any chunk' },
    { font: 'F1', size: 10, x: 48, y: 452, text: 'to its physical PDF page number, verify fiscal year column (FY2025 vs FY2024), confirm' },
    { font: 'F1', size: 10, x: 48, y: 436, text: 'consolidated versus segment metric scope, and preserve the million-dollar unit.' },
    { font: 'F1', size: 9, x: 48, y: 48, text: 'Synthetic Demo Financial Excerpt - Horizon Photonics Corp. | Physical PDF Page 3 of 3' },
  ]),
]);

function escapePdfLiteral(text) {
  return String(text)
    .replaceAll('\\', '\\\\')
    .replaceAll('(', '\\(')
    .replaceAll(')', '\\)');
}

function encodeAscii(str) {
  const bytes = new Uint8Array(str.length);
  for (let i = 0; i < str.length; i++) {
    const code = str.charCodeAt(i);
    if (code > 0x7f) {
      throw new RangeError(`Expected pure ASCII PDF content; got char code ${code}`);
    }
    bytes[i] = code;
  }
  return bytes;
}

function buildPageStream(lines) {
  const parts = [];
  for (const line of lines) {
    parts.push(`BT /${line.font} ${line.size} Tf 1 0 0 1 ${line.x} ${line.y} Tm (${escapePdfLiteral(line.text)}) Tj ET`);
  }
  return `${parts.join('\n')}\n`;
}

export function buildSampleFinancialPdfBytes() {
  const pageCount = SYNTHETIC_PAGES.length;
  // Object layout:
  // 1: Catalog
  // 2: Pages
  // 3: Font Helvetica (/F1)
  // 4: Font Helvetica-Bold (/F2)
  // 5..4+2*pageCount: pairs of (Page object, Content stream object)
  const pageRefs = [];
  const objects = [];

  for (let i = 0; i < pageCount; i++) {
    const pageId = 5 + i * 2;
    const streamId = pageId + 1;
    pageRefs.push(`${pageId} 0 R`);
    const stream = buildPageStream(SYNTHETIC_PAGES[i]);
    objects.push({
      id: pageId,
      body:
        `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] ` +
        `/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents ${streamId} 0 R >>`,
    });
    objects.push({
      id: streamId,
      body: `<< /Length ${stream.length} >>\nstream\n${stream}endstream`,
    });
  }

  const ordered = [
    { id: 1, body: '<< /Type /Catalog /Pages 2 0 R >>' },
    { id: 2, body: `<< /Type /Pages /Count ${pageCount} /Kids [${pageRefs.join(' ')}] >>` },
    { id: 3, body: '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>' },
    { id: 4, body: '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>' },
    ...objects,
  ];

  const chunks = ['%PDF-1.4\n'];
  const offsets = [0];
  let cursor = chunks[0].length;

  for (const obj of ordered) {
    offsets.push(cursor);
    const entry = `${obj.id} 0 obj\n${obj.body}\nendobj\n`;
    chunks.push(entry);
    cursor += entry.length;
  }

  const xrefOffset = cursor;
  const xrefLines = [`xref\n0 ${ordered.length + 1}\n0000000000 65535 f \n`];
  for (let i = 1; i < offsets.length; i++) {
    xrefLines.push(`${String(offsets[i]).padStart(10, '0')} 00000 n \n`);
  }
  const infoTitle = escapePdfLiteral(SAMPLE_FINANCIAL_PDF_DISCLAIMER);
  const trailer =
    `trailer\n<< /Size ${ordered.length + 1} /Root 1 0 R >>\n` +
    `startxref\n${xrefOffset}\n%%EOF\n`;
  // Embed title comment near header for easy binary inspection without needing separate Info dates
  void infoTitle;

  return encodeAscii(chunks.join('') + xrefLines.join('') + trailer);
}

export function createSampleFinancialPdfFile(FileCtor = globalThis.File) {
  if (typeof FileCtor !== 'function') {
    throw new TypeError('A File constructor is required to build the synthetic demo PDF File');
  }
  const bytes = buildSampleFinancialPdfBytes();
  return new FileCtor([bytes], SAMPLE_FINANCIAL_PDF_NAME, { type: 'application/pdf' });
}
