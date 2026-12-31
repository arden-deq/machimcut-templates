// Generate one printable, tagged A4 sheet with real, initially empty PDF checkboxes.
// Only static local assets are read. No customer documents or photos are inputs.
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { chromium } from "@playwright/test";
import { PDFDocument, rgb } from "pdf-lib";
import QRCode from "qrcode";
import assert from "node:assert/strict";

const areas = JSON.parse(await readFile("src/domain/areas.json", "utf8"));
assert.ok(
  Array.isArray(areas) &&
    areas.length === 12 &&
    areas.every(
      (row) =>
        Array.isArray(row) &&
        row.length === 2 &&
        row.every(
          (cell, i) =>
            typeof cell === "string" &&
            cell.length > 0 &&
            cell.length <= (i ? 30 : 9) &&
            !/[<>\r\n]/.test(cell),
        ),
    ),
  "Use 12 rows of short location names (up to 9 characters) and reminders (up to 30).",
);
const escapeText = (value) =>
  value.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
const defaultOrigin = "https://machimcut.jdnam.chatgpt.site";
const origin = new URL(process.env.MACHIM_ORIGIN || defaultOrigin).origin;
assert.ok(origin.startsWith("https://"), "Set a public HTTPS address for the printed link.");
const url = origin + "/photo-guide?from=qr#checklist";
const qr = await QRCode.toDataURL(url, {
  width: 328,
  margin: 3,
  errorCorrectionLevel: "Q",
  color: { dark: "#0c382bff", light: "#ffffffff" },
});
const file = async (path, type) =>
  "data:" + type + ";base64," + (await readFile("public/" + path)).toString("base64");
const mark = await file("mark.svg", "image/svg+xml");
const font = await file("fonts/pretendard.woff2", "font/woff2");
const labels = ["청소 전", "청소 후", "검수"];
const box = (name) => '<i data-check="' + name + '"></i>';
const table = areas
  .map(
    ([name, hint], index) =>
      "<tr><th><span>" +
      String(index + 1).padStart(2, "0") +
      "</span>" +
      escapeText(name) +
      "</th><td>" +
      escapeText(hint) +
      "</td>" +
      labels
        .map(
          (_, col) =>
            "<td>" + box("area_" + (index + 1) + "_" + ["before", "after", "check"][col]) + "</td>",
        )
        .join("") +
      "</tr>",
  )
  .join("");
const html = `<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>입주청소 검수 체크리스트 | 마침컷</title><style>
@font-face{font-family:P;src:url("${font}") format('woff2');font-weight:100 900}
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:210mm;font:500 15px/1.4 P,sans-serif;letter-spacing:-.02em;color:#172d26;word-break:keep-all;-webkit-print-color-adjust:exact;print-color-adjust:exact;}
main{width:210mm;height:296.6mm;padding:11mm 12.5mm 10.5mm;display:flex;flex-direction:column}
header,.fields,.end,footer,a{display:flex;align-items:center}
header{justify-content:space-between}
header div{display:flex;align-items:center;gap:7px;font-size:20px;font-weight:800;letter-spacing:-.05em}
header img{width:30px;height:30px}
header p{color:#356054;font-weight:640;font-size:14px}
h1{font-size:34px;letter-spacing:-.046em;line-height:1.25;margin:20px 0 6px}
.intro{color:#425951;font-size:15px}
.fields{gap:30px;margin:20px 0 18px;}
.fields p{font-weight:650;flex:1;display:flex;align-items:center;gap:13px}
.fields .line{flex:1;border-bottom:1px solid #83968e;min-height:23px;color:#6b8078;font-size:13px;font-weight:450;text-align:right;white-space:pre}
table{width:100%;border-collapse:collapse;table-layout:fixed;font-variant-numeric:tabular-nums}
col:first-child{width:155px}col.check{width:69px}
thead th{background:#115740;color:white;height:35px;font-size:14px;font-weight:650}
th:nth-child(-n+2){text-align:left;padding-left:10px}
tbody th,tbody td{height:40px;border-bottom:1px solid #c8d6d0}
tbody th{font-weight:650}th span{display:inline-block;color:#526e63;font-weight:530;font-size:13px;width:27px}
td:nth-child(2){text-align:left;padding-left:10px;font-size:14px;color:#3e574e}
td{text-align:center}
i{display:inline-block;width:17px;height:17px;vertical-align:middle}
h2{font-size:18px;margin:19px 0 1px;font-weight:740}
.notes{margin:0 0 13px}
.notes p{height:33px;border-bottom:1px solid #aabeb6}
.end{font-weight:600;gap:21px;font-size:14px}
.end div{display:flex;align-items:center;gap:8px}
footer{margin-top:auto;border-top:2px solid #145c46;padding-top:9px;justify-content:space-between}
footer h2{font-size:17px;line-height:1.4;margin:0 0 3px}
footer p{color:#486159;font-size:13px;line-height:1.5}
a{color:#006346;text-decoration:none;gap:12px;font-size:13.5px;font-weight:680;line-height:1.5}
a img{width:82px;height:82px}
</style></head><body><main>
<header><div><img src="${mark}" alt="">마침컷</div><p>작업 전 사진부터 마무리 확인까지</p></header>
<h1>입주청소 검수 체크리스트</h1>
<p class="intro">계약한 구역만 확인하세요. 같은 위치에서 청소 전후 사진을 찍고, 확인이 끝나면 표시하세요.</p>
<div class="fields"><p>현장 별칭<span class="line"></span></p><p>작업일<span class="line">년              월              일  </span></p></div>
<table><colgroup><col><col><col class="check"><col class="check"><col class="check"></colgroup>
<thead><tr><th>구역</th><th>확인할 곳</th>${labels.map((t) => "<th>" + t + "</th>").join("")}</tr></thead>
<tbody>${table}</tbody></table>
<h2>추가로 확인할 곳과 조치할 내용</h2>
<div class="notes"><p></p><p></p><p></p><p></p></div>
<div class="end">${["기존 하자 안내", "추가 작업과 금액 확인", "사진 속 개인정보 가리기"].map((t, i) => "<div>" + box("review_" + (i + 1)) + t + "</div>").join("")}</div>
<footer><div><h2>사진을 보내기 전, 한 번 더 확인하세요.</h2>
<p>다른 집 사진이 섞이지 않았는지 확인하세요.<br>추가 요금은 고객이 동의한 뒤 실제로 마친 작업만 더하세요.</p></div>
<a href="${url}">구역을 골라<br>전후 사진 만들기<img src="${qr}" alt="마침컷 사진 체크리스트로 이동"></a></footer>
</main></body></html>`;
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 794, height: 1123 }, locale: "ko-KR" });
  await page.route("**/*", (r) => r.abort());
  await page.setContent(html);
  await page.emulateMedia({ media: "print" });
  const layout = await page.evaluate(async () => {
    await document.fonts.ready;
    const rect = (el) => el.getBoundingClientRect().toJSON();
    const body = rect(document.querySelector("main"));
    return {
      width: body.width,
      fit: body.bottom - rect(document.querySelector("footer")).bottom,
      gap: rect(document.querySelector("footer")).top - rect(document.querySelector(".end")).bottom,
      boxes: [...document.querySelectorAll("[data-check]")].map((e) => ({
        id: e.dataset.check,
        ...rect(e),
      })),
    };
  });
  assert.ok(layout.fit > 25 && layout.gap >= 10, JSON.stringify([layout.fit, layout.gap]));
  assert.equal(layout.boxes.length, 39);
  const pdf = await PDFDocument.load(
    await page.pdf({ preferCSSPageSize: true, printBackground: true, tagged: true }),
  );
  assert.equal(pdf.getPageCount(), 1);
  const a4 = pdf.getPage(0),
    scale = a4.getWidth() / layout.width;
  pdf.setTitle("입주청소 검수 체크리스트 | 마침컷");
  pdf.setAuthor("마침컷");
  pdf.setCreator("마침컷");
  pdf.setProducer("마침컷");
  pdf.setCreationDate(new Date("2026-12-31T15:00:00Z"));
  pdf.setModificationDate(new Date("2026-12-31T15:00:00Z"));
  const form = pdf.getForm();
  for (const c of layout.boxes) {
    const check = form.createCheckBox(c.id);
    check.addToPage(a4, {
      x: c.left * scale,
      y: a4.getHeight() - c.bottom * scale,
      width: c.width * scale,
      height: c.height * scale,
      borderWidth: 0.85,
      borderColor: rgb(0.24, 0.4, 0.34),
      backgroundColor: rgb(1, 1, 1),
      textColor: rgb(0, 0.37, 0.22),
    });
    check.uncheck();
  }
  await mkdir("public/examples", { recursive: true });
  await writeFile("public/examples/checklist.pdf", await pdf.save());
  console.log(
    "A4 PDF ready. Verified",
    layout.boxes.length,
    "boxes and",
    layout.gap.toFixed(1),
    "px before the footer.",
  );
} finally {
  await browser.close();
}
