// Slide báo cáo tổng kết với GVHD: 9 slide, cùng thiết kế slide bảo vệ; số liệu lấy từ Chương 5, 6 của báo cáo.
// Chạy từ gốc repo (cần pptxgenjs@3.12.0 qua NODE_PATH): node docs/defense/build_gvhd_slides.js "docs/defense/Slide báo cáo GVHD - ĐA127.pptx"
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..", "..");
const OUT = process.argv[2] || path.join(__dirname, "Slide báo cáo GVHD - ĐA127.pptx");
const png = (rel) => "image/png;base64," + fs.readFileSync(path.join(ROOT, rel)).toString("base64");
const LOGO = png("docs/managements/tools/logo.png");

const COL = { blue: "2C5EAD", sky: "1591DC", card: "EAF4FC", line: "BFDBFE", circle: "C4E2F5", text: "1F2937",
  muted: "6B7280", warnBg: "FEF3C7", warn: "B45309", red: "DC2626", redBg: "FEE2E2", green: "16A34A", greenBg: "DCFCE7", white: "FFFFFF" };
const FONT = "Arial";

// Lời nói từng slide (ghi chú thuyết trình); em = Đạt báo cáo với GVHD
const SCRIPT = [
  "Em chào thầy. Hôm nay em xin báo cáo tổng kết đề tài ĐA127 của nhóm em, gồm em là Đạt và bạn Hùng. Đề tài là hệ thống hỏi đáp pháp luật tiếng Việt theo hướng Agentic-RAG. Em sẽ đi qua vấn đề, hệ thống đã làm, kết quả thực nghiệm, hạn chế, và cuối cùng là tình trạng nộp bài. Tóm tắt trước: hệ thống đã đạt cả ba chỉ tiêu trong đề cương, và báo cáo, poster, mã nguồn đã sẵn sàng để nộp.",
  "Vấn đề đầu tiên là mô hình ngôn ngữ lớn trả lời câu hỏi pháp luật rất trôi chảy nhưng dễ bịa căn cứ, hoặc trích một điều luật không hỗ trợ nội dung nó nói. Vấn đề thứ hai là pháp luật có hiệu lực theo thời gian. Ví dụ một sự việc xảy ra năm 2019 thì phải áp dụng Bộ luật Lao động 2012, vì Bộ luật Lao động 2019 chỉ có hiệu lực từ 2021. Qua khảo sát ở Chương 2, nhóm em thấy các hệ thống hỏi đáp tiếng Việt gần nhất chưa chọn phiên bản văn bản theo thời điểm sự việc, và các bộ dữ liệu Zalo AI 2021, ALQAC 2025 cũng không ghi thời điểm này. Vì vậy đề tài tập trung vào hai việc: truy xuất căn cứ theo hiệu lực tại thời điểm sự việc, và kiểm chứng trích dẫn trước khi trả lời. Nhóm đặt bốn câu hỏi nghiên cứu: cách truy xuất, cách phân đoạn, đóng góp của từng thành phần tác tử, và chính sách lọc theo hiệu lực.",
  "Về hệ thống, em chia thành bốn tầng. Tầng dữ liệu gồm năm văn bản luật được tách thành Điều và Khoản, mỗi đoạn có ngày bắt đầu và ngày hết hiệu lực. Tầng truy xuất kết hợp BM25 và BGE-M3 bằng RRF, xếp hạng lại bằng cross-encoder, rồi lọc theo ngày sự việc. Tầng tác tử là đồ thị LangGraph gồm định tuyến, truy xuất, đánh giá bằng chứng, sinh câu trả lời và kiểm chứng trích dẫn. Kiểm chứng có hai lớp: lớp một gỡ các mã nằm ngoài ngữ cảnh, lớp hai dùng LLM kiểm từng cặp câu và đoạn luật. Tầng cuối là API FastAPI và giao diện web, có đóng gói Docker. Hệ thống chạy được trên CPU, và có 393 kiểm thử tự động đều đạt.",
  "Về kết quả, cả ba chỉ tiêu của đề cương đều đạt. Hit@5 là 0,844 so với mục tiêu 0,80. Recall@10 là 0,872 so với mục tiêu 0,75. Hai chỉ số này đo trên 77 câu Zalo với cấu hình lai kèm xếp hạng lại. Citation Precision của tác tử đầy đủ là 0,870 trên 209 câu, so với mục tiêu 0,85. Đóng góp rõ nhất của đề tài là truy xuất theo hiệu lực: tỷ lệ trích đúng phiên bản luật là 0,750, so với 0,500 của RAG một lượt và 0,438 của cách chỉ dùng văn bản còn hiệu lực. Ngoài ra nhóm có làm phép thử tiêm 97 trích dẫn sai, bước verify bắt được 96 và không gỡ nhầm mã đúng nào.",
  "Với câu hỏi nghiên cứu một và hai. Trên 77 câu Zalo, tìm kiếm ngữ nghĩa đạt Hit@5 0,844, hơn BM25 là 0,766. Gộp bằng RRF không làm tăng Hit@5. Phần lợi của kết hợp nằm ở bước xếp hạng lại, nâng MRR@10 từ 0,748 lên 0,807, nhưng đổi lại mất khoảng 6,8 giây mỗi câu trên CPU. Về phân đoạn, cắt theo cấu trúc luật hơn hẳn cắt cố định 200 từ: cấp Điều đạt 0,883, cấp Khoản kèm tiêu đề đạt 0,924 trên 157 câu có căn cứ chuẩn, còn cắt cố định chỉ 0,597. Hệ thống giữ cấp Khoản kèm tiêu đề vì trích dẫn tới Khoản cụ thể hơn cho người đọc.",
  "Với câu hỏi nghiên cứu ba, nhóm tắt từng thành phần của tác tử để so với cấu hình đầy đủ trên 209 câu. So với RAG một lượt, tác tử đầy đủ có Citation Precision cao hơn 0,060 và đúng phiên bản cao hơn 0,250, cả hai có ý nghĩa thống kê. Chi phí là khoảng 4 lượt LLM thay vì 1, trung vị độ trễ 15,9 giây thay vì 6,9 giây. Router có tác dụng rõ nhất: bỏ router thì đúng phiên bản giảm 0,250. Verify là lớp phòng vệ, đổi một chút recall lấy precision. Bước đánh giá bằng chứng thì chưa cho thấy lợi ích đo được, và báo cáo ghi trung thực điều này. Trên tập giữ riêng 30 câu, cấu hình đầy đủ có Precision 0,978 nhưng chỉ trả lời 23 câu, ít hơn 25 câu của bản không router, vì khi thiếu căn cứ đúng phiên bản thì hệ thống chọn từ chối.",
  "Với câu hỏi nghiên cứu bốn, trên 32 câu có mốc thời gian, lọc theo ngày sự việc đạt đúng phiên bản 0,750, so với 0,438 của cách chỉ dùng văn bản còn hiệu lực. Chênh lệch 0,312 có ý nghĩa thống kê, và trên 20 câu giữ riêng chênh 0,250. So với không lọc, kết quả cao hơn 0,188 nhưng khoảng tin cậy chạm 0, nên em chỉ kết luận giả thuyết này được ủng hộ một nửa. Ví dụ câu M_016: sự việc tháng 5 năm 2020, chính sách lọc theo ngày trích đúng Bộ luật Lao động 2012, còn chính sách chỉ dùng văn bản còn hiệu lực trích Bộ luật Lao động 2019, văn bản lúc đó chưa có hiệu lực.",
  "Về hạn chế, em xin nói trước để thầy thấy nhóm đã nhìn ra. Một, prompt được chỉnh trên tập kiểm thử, nên nhóm soạn thêm tập giữ riêng 30 câu sau khi chốt prompt, nhưng cách này chỉ giảm được một phần. Hai, bộ chấm tự động dễ dãi và chỉ có một người chấm tay, nên Faithfulness và Correctness chỉ là chỉ số phụ. Ba, cỡ mẫu nhỏ, nhiều chênh lệch mới là xu hướng. Bốn, kho chỉ có năm văn bản gốc, chưa hợp nhất sửa đổi, chưa có nghị định hay thông tư. Hướng phát triển nhắm vào đúng các hạn chế này: tách tập phát triển và tập kiểm thử, có nhiều người chấm trong đó có người học luật, mở rộng tập câu có mốc thời gian, đổi mô hình verify, và mở rộng kho văn bản.",
  "Cuối cùng là tình trạng nộp bài. Báo cáo sáu chương đã xong, Turnitin ra 3 phần trăm, dưới ngưỡng 20 phần trăm. Poster A1 theo mẫu của Khoa đã xong. Mã nguồn đã đóng gói kèm chỉ mục và readme, và bảng kế hoạch Tuần 1 đến 16 đã hoàn chỉnh. Em xin thầy ký xác nhận bảng kế hoạch để nhóm scan. Phần còn lại của nhóm là ghi ngày và ký trang cảm ơn, cam đoan rồi xuất PDF, hoàn tất video demo, và nộp trên ELIT một lần duy nhất, hạn là 23 giờ 59 ngày 4 tháng 12. Em xin cảm ơn thầy đã lắng nghe, và rất mong nhận được góp ý của thầy.",
];

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "Phạm Huỳnh Quốc Đạt, Hoàng Sinh Hùng";
pres.title = "Báo cáo tổng kết với GVHD — ĐA127";
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: COL.white },
  objects: [
    { image: { data: LOGO, x: 10.5, y: 0.18, w: 2.68, h: 1.08 } },
    { text: { text: "Hệ thống hỏi đáp pháp luật Việt Nam dựa trên Agentic-RAG — ĐA127", options: { x: 0.25, y: 7.05, w: 8.5, h: 0.3, fontFace: FONT, fontSize: 10.5, color: COL.sky, margin: 0 } } },
    { rect: { x: 12.45, y: 7.0, w: 0.6, h: 0.32, fill: { color: COL.circle } } },
  ],
  slideNumber: { x: 12.45, y: 7.0, w: 0.6, h: 0.32, fontFace: FONT, fontSize: 11, color: COL.blue, bold: true, align: "center", valign: "middle" },
});

const T = (s, text, o) => s.addText(text, { fontFace: FONT, color: COL.text, margin: 0, isTextBox: true, valign: "top", ...o });
const box = (s, x, y, w, h, o = {}) => s.addShape(pres.shapes.ROUNDED_RECTANGLE,
  { x, y, w, h, rectRadius: 0.1, fill: { color: o.fill || COL.card }, line: { color: o.line || COL.sky, width: 1, dashType: o.dash ? "dash" : "solid" } });
const num = (s, n, x, y, d = 0.48) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: COL.blue }, line: { color: COL.blue } });
  T(s, String(n), { x, y, w: d, h: d, fontSize: 16, bold: true, color: COL.white, align: "center", valign: "middle" });
};
const bullets = (items, gap = 6) => items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: gap } }));
const pill = (s, text, x, y, w, color, bg) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.36, rectRadius: 0.18, fill: { color: bg }, line: { color: bg } });
  T(s, text, { x, y, w, h: 0.36, fontSize: 11.5, bold: true, color, align: "center", valign: "middle" });
};
// ảnh có viền mảnh; w, h tính theo tỷ lệ ảnh gốc
const figure = (s, rel, x, y, w, ratio, caption) => {
  const h = w / ratio;
  s.addImage({ data: png(rel), x, y, w, h });
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: COL.white, transparency: 100 }, line: { color: COL.line, width: 1 } });
  if (caption) T(s, caption, { x, y: y + h + 0.06, w, h: 0.3, fontSize: 11, italic: true, color: COL.muted, align: "center" });
  return h;
};
const sidePanel = (s, title, items, o = {}) => {
  const x = o.x ?? 8.5, y = o.y ?? 1.6, w = o.w ?? 4.25, h = o.h ?? 5.2;
  box(s, x, y, w, h, { fill: COL.white });
  T(s, title, { x: x + 0.25, y: y + 0.15, w: w - 0.45, h: 0.4, fontSize: 16, bold: true, color: COL.blue });
  T(s, bullets(items, o.gap ?? 9), { x: x + 0.25, y: y + 0.65, w: w - 0.45, h: h - 0.8, fontSize: o.size ?? 13.5 });
};
const NOTES = [];
function slide(title, sub, note) {
  const s = pres.addSlide({ masterName: "CONTENT" });
  T(s, title, { x: 0.6, y: 0.32, w: 9.7, h: 0.6, fontSize: 27, bold: true, color: COL.blue, valign: "middle" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.62, y: 0.98, w: 0.08, h: 0.36, rectRadius: 0.04, fill: { color: COL.blue }, line: { color: COL.blue } });
  T(s, sub, { x: 0.8, y: 0.98, w: 9.5, h: 0.36, fontSize: 14, color: COL.sky, valign: "middle" });
  const text = SCRIPT[NOTES.length];
  s.addNotes(text);
  NOTES.push(text);
  return s;
}

const stat = (s, x, y, w, h, big, label, o = {}) => {
  box(s, x, y, w, h, { fill: o.fill || COL.card, line: o.line || COL.sky });
  T(s, big, { x, y: y + 0.12, w, h: h * 0.5, fontSize: o.size || 28, bold: true, color: o.color || COL.blue, align: "center", valign: "middle" });
  T(s, label, { x: x + 0.15, y: y + h * 0.58, w: w - 0.3, h: h * 0.38, fontSize: 12.5, align: "center", valign: "top" });
};

// ---------- 1. Tiêu đề
{
  const s = pres.addSlide();
  s.background = { color: COL.white };
  s.addShape(pres.shapes.OVAL, { x: -1.0, y: 5.6, w: 3.0, h: 3.0, fill: { color: COL.circle }, line: { color: COL.circle } });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.55, y: 0.55, w: 12.2, h: 6.3, rectRadius: 0.2, fill: { color: COL.white, transparency: 100 }, line: { color: COL.sky, width: 1.25 } });
  s.addImage({ data: LOGO, x: 10.13, y: 0.61, w: 2.68, h: 1.08 });
  T(s, "BÁO CÁO TỔNG KẾT VỚI GIẢNG VIÊN HƯỚNG DẪN", { x: 0.9, y: 0.75, w: 9.0, h: 0.7, fontSize: 24, bold: true, color: COL.blue, valign: "middle" });
  T(s, "PHÁT TRIỂN HỆ THỐNG HỎI ĐÁP PHÁP LUẬT VIỆT NAM DỰA TRÊN AGENTIC-RAG VỚI TRUY XUẤT CĂN CỨ THEO HIỆU LỰC VÀ KIỂM CHỨNG TRÍCH DẪN",
    { x: 0.9, y: 1.6, w: 9.0, h: 1.6, fontSize: 20, bold: true, valign: "middle" });
  T(s, [
    { text: "Dự án Công nghệ thông tin (504091) · Mã đề tài ĐA127", options: { bold: true, breakLine: true } },
    { text: "Sinh viên: Phạm Huỳnh Quốc Đạt (52300098) – Hoàng Sinh Hùng (52300106)", options: { breakLine: true } },
    { text: "Giảng viên hướng dẫn: PGS.TS. Lê Anh Cường", options: { breakLine: true } },
    { text: "Ngày báo cáo: 02/12/2026" },
  ], { x: 0.95, y: 3.8, w: 8.0, h: 1.7, fontSize: 14, color: COL.blue, paraSpaceAfter: 4 });
  [["5 văn bản luật", "có Bộ luật Lao động 2012 đã hết hiệu lực", false], ["209 câu kiểm thử", "có tập giữ riêng 30 câu", false],
    ["Đạt cả 3 chỉ tiêu", "Hit@5 · Recall@10 · Citation Precision", true]].forEach(([h, d, solid], i) => {
    const x = 8.75 + 0.3 * i, y = 3.0 + 1.05 * i;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.35, h: 0.9, rectRadius: 0.1, fill: { color: solid ? COL.blue : COL.white }, line: { color: COL.sky, width: 1 } });
    T(s, h, { x: x + 0.15, y: y + 0.08, w: 3.1, h: 0.38, fontSize: 14, bold: true, color: solid ? COL.white : COL.blue, valign: "middle" });
    T(s, d, { x: x + 0.15, y: y + 0.45, w: 3.1, h: 0.35, fontSize: 11.5, color: solid ? COL.white : COL.muted, valign: "middle" });
  });
  s.addNotes(SCRIPT[0]); NOTES.push(SCRIPT[0]);
}

// ---------- 2. Vấn đề và mục tiêu
{
  const s = slide("VẤN ĐỀ VÀ MỤC TIÊU", "LLM dễ trích sai căn cứ, nhất là sai phiên bản luật theo thời điểm sự việc",
    "LLM trả lời pháp luật trôi chảy nhưng dễ bịa hoặc trích sai căn cứ. Pháp luật lại có hiệu lực theo thời gian: sự việc năm 2019 phải áp dụng Bộ luật Lao động 2012, không phải bản 2019. Các hệ thống tiếng Việt gần nhất đều chưa chọn phiên bản theo thời điểm sự việc. Đề tài giải quyết hai điểm: truy xuất theo hiệu lực và kiểm chứng trích dẫn.");
  box(s, 0.6, 1.6, 6.0, 5.2, { fill: COL.white });
  T(s, "Vấn đề", { x: 0.85, y: 1.75, w: 5.5, h: 0.4, fontSize: 17, bold: true, color: COL.blue });
  T(s, bullets(["LLM có thể bịa căn cứ hoặc trích điều luật không hỗ trợ nội dung trả lời",
    "Cùng một vấn đề, mỗi thời điểm có thể do một văn bản khác điều chỉnh",
    "Ví dụ: sự việc năm 2019 phải theo BLLĐ 2012 (Điều 37), không phải BLLĐ 2019 (Điều 35)",
    "Hai hệ thống hỏi đáp tiếng Việt gần nhất không chọn phiên bản theo thời điểm sự việc; Zalo AI 2021 và ALQAC 2025 cũng không ghi thời điểm này"], 12),
  { x: 0.85, y: 2.3, w: 5.55, h: 4.4, fontSize: 15 });
  box(s, 6.85, 1.6, 5.9, 5.2, { fill: COL.white });
  T(s, "Hướng giải quyết và câu hỏi nghiên cứu", { x: 7.1, y: 1.75, w: 5.4, h: 0.4, fontSize: 17, bold: true, color: COL.blue });
  T(s, bullets(["Truy xuất căn cứ theo hiệu lực tại thời điểm sự việc", "Kiểm chứng trích dẫn hai lớp trước khi trả lời"], 8),
    { x: 7.1, y: 2.3, w: 5.4, h: 1.2, fontSize: 15 });
  [["RQ1", "Cách truy xuất"], ["RQ2", "Cách phân đoạn"], ["RQ3", "Đóng góp từng thành phần tác tử"], ["RQ4", "Chính sách lọc theo hiệu lực"]].forEach(([k, v], i) => {
    const y = 3.7 + i * 0.7;
    pill(s, k, 7.1, y, 0.9, COL.white, COL.blue);
    T(s, v, { x: 8.15, y, w: 4.4, h: 0.36, fontSize: 15, valign: "middle" });
  });
}

// ---------- 3. Hệ thống
{
  const s = slide("HỆ THỐNG ĐÃ XÂY DỰNG", "Bốn tầng: dữ liệu, truy xuất, tác tử, giao tiếp; chạy trên CPU, gọi LLM qua API",
    "Hệ thống gồm bốn tầng. Tầng dữ liệu là 5 văn bản được tách thành Điều, Khoản kèm khoảng hiệu lực. Tầng truy xuất kết hợp BM25 và BGE-M3 bằng RRF, xếp hạng lại bằng cross-encoder và lọc theo ngày sự việc. Tầng tác tử là đồ thị LangGraph gồm định tuyến, truy xuất, đánh giá bằng chứng, sinh câu trả lời và kiểm chứng trích dẫn. Tầng giao tiếp là API FastAPI và giao diện web NiceGUI, đóng gói Docker.");
  figure(s, "assets/diagrams/architecture.png", 0.6, 1.6, 7.7, 1.638, "Hình 4.1 trong báo cáo");
  sidePanel(s, "Thành phần chính", [
    "5 văn bản: BLDS 2015, BLLĐ 2012 và 2019, LDN 2020, LTM 2005",
    "BM25 + BGE-M3, gộp bằng RRF, rerank, lọc theo ngày hiệu lực",
    "Tác tử LangGraph: route, retrieve, grade, generate, verify",
    "Verify hai lớp: gỡ mã ngoài ngữ cảnh, LLM kiểm từng cặp câu–đoạn",
    "API FastAPI, giao diện web NiceGUI, Docker",
    "393 kiểm thử tự động đều pass"], { x: 8.5, y: 1.6, w: 4.25, h: 5.2, size: 13.5 });
}

// ---------- 4. Kết quả chỉ tiêu
{
  const s = slide("KẾT QUẢ: ĐẠT CẢ BA CHỈ TIÊU", "Chỉ tiêu đặt ra ở mục 1.2.2 của báo cáo",
    "Cả ba chỉ tiêu của đề cương đều đạt. Hit@5 là 0,844 so với mục tiêu 0,80. Recall@10 là 0,872 so với mục tiêu 0,75, cùng đo trên 77 câu Zalo với cấu hình lai kèm xếp hạng lại. Citation Precision của tác tử đầy đủ là 0,870 trên 209 câu, so với mục tiêu 0,85.");
  [["0,844", "Hit@5 (mục tiêu ≥ 0,80)", "Hybrid + rerank, 77 câu Zalo"], ["0,872", "Recall@10 (mục tiêu ≥ 0,75)", "Hybrid + rerank, 77 câu Zalo"],
    ["0,870", "Citation Precision (mục tiêu ≥ 0,85)", "cấu hình đầy đủ, 209 câu"]].forEach(([big, h, d], i) => {
    const x = 0.6 + i * 4.1;
    box(s, x, 1.7, 3.9, 2.6, { fill: COL.greenBg, line: COL.green });
    T(s, big, { x, y: 1.85, w: 3.9, h: 1.0, fontSize: 44, bold: true, color: COL.green, align: "center", valign: "middle" });
    T(s, h, { x: x + 0.2, y: 2.95, w: 3.5, h: 0.5, fontSize: 14, bold: true, align: "center" });
    T(s, d, { x: x + 0.2, y: 3.5, w: 3.5, h: 0.5, fontSize: 12.5, color: COL.muted, align: "center" });
  });
  box(s, 0.6, 4.6, 12.15, 2.2, { fill: COL.white });
  T(s, "Đóng góp rõ nhất: truy xuất theo hiệu lực tại thời điểm sự việc", { x: 0.85, y: 4.72, w: 11.6, h: 0.4, fontSize: 16, bold: true, color: COL.blue });
  T(s, bullets(["Tỷ lệ trích đúng phiên bản luật: 0,750, so với 0,500 của RAG một lượt và 0,438 của chính sách chỉ dùng văn bản còn hiệu lực",
    "Phép thử tiêm 97 trích dẫn sai: verify bắt được 96, không gỡ nhầm mã đúng nào"], 8),
  { x: 0.85, y: 5.25, w: 11.6, h: 1.4, fontSize: 15 });
}

// ---------- 5. RQ1, RQ2
{
  const s = slide("RQ1, RQ2: TRUY XUẤT VÀ PHÂN ĐOẠN", "Phần lợi của hybrid nằm ở bước xếp hạng lại; phân đoạn theo cấu trúc luật hơn hẳn cắt cố định",
    "Về RQ1, trên 77 câu Zalo, tìm kiếm ngữ nghĩa Hit@5 0,844, hơn BM25 là 0,766. Gộp bằng RRF không tăng Hit@5, nhưng bước xếp hạng lại nâng MRR@10 từ 0,748 lên 0,807, đổi lại mất khoảng 6,8 giây mỗi câu trên CPU. Về RQ2, phân đoạn theo cấu trúc luật hơn cắt cố định 200 từ, Hit@5 cao hơn 0,25 đến 0,29. Hệ thống giữ cấp Khoản kèm tiêu đề vì trích dẫn tới Khoản cụ thể hơn.");
  figure(s, "docs/report/figures/rq1.png", 0.6, 1.6, 6.0, 1.875, "Hình RQ1 trong báo cáo");
  figure(s, "docs/report/figures/rq2.png", 6.75, 1.6, 6.0, 1.875, "Hình RQ2 trong báo cáo");
  box(s, 0.6, 5.2, 6.0, 1.6, { fill: COL.white });
  T(s, bullets(["BM25 Hit@5 0,766, Dense 0,844", "RRF không tăng Hit@5 (0,805)", "Rerank: MRR@10 từ 0,748 lên 0,807, mất khoảng 6,8 s mỗi câu"], 5), { x: 0.8, y: 5.3, w: 5.6, h: 1.4, fontSize: 13.5 });
  box(s, 6.75, 5.2, 6.0, 1.6, { fill: COL.white });
  T(s, bullets(["Cấp Điều 0,883, Khoản kèm tiêu đề 0,924 (157 câu có căn cứ chuẩn)", "Cắt cố định chỉ 0,597", "Giữ Khoản kèm tiêu đề làm mặc định"], 5), { x: 6.95, y: 5.3, w: 5.6, h: 1.4, fontSize: 13.5 });
}

// ---------- 6. RQ3
{
  const s = slide("RQ3: ĐÓNG GÓP CỦA CÁC THÀNH PHẦN TÁC TỬ", "So với cấu hình đầy đủ (209 câu): router có tác dụng rõ nhất, verify đổi recall lấy precision",
    "Với RQ3, so với RAG một lượt, tác tử đầy đủ có Citation Precision cao hơn 0,060 và đúng phiên bản cao hơn 0,250, cả hai có ý nghĩa thống kê, đổi lại 4 lượt LLM thay vì 1 và trung vị độ trễ 15,9 giây thay vì 6,9 giây. Bỏ router thì đúng phiên bản giảm 0,250. Bỏ verify thì recall tăng 0,034 nhưng precision giảm 0,016. Bước grade chưa cho thấy lợi ích đo được. Trên tập giữ riêng 30 câu, full trả lời 23 câu, ít hơn no_router là 25 câu, vì thiếu căn cứ đúng phiên bản thì từ chối.");
  figure(s, "docs/report/figures/rq3_diff.png", 0.6, 1.55, 8.0, 3.125);
  box(s, 8.85, 1.6, 3.9, 3.05, { fill: COL.white });
  T(s, "Từng thành phần", { x: 9.05, y: 1.72, w: 3.5, h: 0.4, fontSize: 15, bold: true, color: COL.blue });
  T(s, bullets(["Router: bỏ đi thì đúng phiên bản giảm 0,250", "Verify: recall +0,034, precision −0,016", "Grade: chưa thấy lợi ích đo được"], 6), { x: 9.05, y: 2.2, w: 3.55, h: 2.4, fontSize: 13.5 });
  stat(s, 0.6, 5.0, 3.9, 1.8, "+0,250", "đúng phiên bản của full so với baseline (có ý nghĩa)", { fill: COL.greenBg, line: COL.green, color: COL.green });
  stat(s, 4.7, 5.0, 3.9, 1.8, "15,9 s", "trung vị mỗi câu, so với 6,9 s của baseline; khoảng 4 lượt LLM", { fill: COL.warnBg, line: COL.warn, color: COL.warn });
  box(s, 8.85, 5.0, 3.9, 1.8, { fill: COL.white });
  T(s, [{ text: "Tập giữ riêng 30 câu", options: { bold: true, color: COL.blue, breakLine: true, paraSpaceAfter: 4 } },
    { text: "Precision 0,978; full trả lời 23/30 câu, ít hơn no_router (25/30) vì từ chối khi thiếu căn cứ đúng phiên bản" }], { x: 9.05, y: 5.1, w: 3.55, h: 1.6, fontSize: 12.5 });
}

// ---------- 7. RQ4
{
  const s = slide("RQ4: LỌC THEO HIỆU LỰC", "32 câu có mốc thời gian: event hơn current có ý nghĩa; hơn any nhưng chưa đủ mạnh",
    "Trên 32 câu có mốc thời gian, lọc theo ngày sự việc, gọi là event, đạt đúng phiên bản 0,750, so với 0,438 của chính sách chỉ dùng văn bản còn hiệu lực. Chênh 0,312 có ý nghĩa thống kê, và trên 20 câu giữ riêng chênh 0,250. So với không lọc, event cao hơn 0,188 nhưng khoảng tin cậy chạm 0, nên giả thuyết H2 mới được ủng hộ một nửa.");
  figure(s, "docs/report/figures/rq4.png", 0.6, 1.6, 6.6, 1.875, "Hình 5.4 trong báo cáo");
  [["event", "0,750"], ["current", "0,438"], ["any", "0,562"]].forEach(([k, v], i) => {
    const x = 0.6 + i * 2.25;
    box(s, x, 5.55, 2.1, 1.25, { fill: i === 0 ? COL.greenBg : COL.card, line: i === 0 ? COL.green : COL.sky });
    T(s, v, { x, y: 5.6, w: 2.1, h: 0.65, fontSize: 24, bold: true, color: i === 0 ? COL.green : COL.blue, align: "center", valign: "middle" });
    T(s, `${k}: đúng phiên bản`, { x, y: 6.25, w: 2.1, h: 0.45, fontSize: 12, align: "center", valign: "middle" });
  });
  sidePanel(s, "Đọc kết quả", [
    "event hơn current: +0,312, có ý nghĩa (20 câu giữ riêng: +0,250)",
    "event hơn any: +0,188, khoảng tin cậy chạm 0, chưa kết luận",
    "Giả thuyết H2 được ủng hộ một nửa",
    "Ví dụ M_016: event trích BLLĐ 2012 Điều 22, current trích BLLĐ 2019 Điều 20"], { x: 7.45, y: 1.6, w: 5.3, h: 5.2, size: 14 });
}

// ---------- 8. Hạn chế và hướng phát triển
{
  const s = slide("HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN", "Hạn chế chính ghi trung thực trong báo cáo; mỗi hướng phát triển nhắm vào một hạn chế",
    "Bốn hạn chế chính. Một, prompt được chỉnh trên tập kiểm thử, tập giữ riêng 30 câu giảm nhưng không loại bỏ. Hai, bộ chấm tự động dễ dãi và chỉ có một người chấm tay, nên Faithfulness và Correctness chỉ là chỉ số phụ. Ba, cỡ mẫu nhỏ nên nhiều chênh lệch mới là xu hướng. Bốn, kho chỉ có 5 văn bản gốc, chưa hợp nhất sửa đổi, chưa có nghị định hay thông tư. Hướng phát triển: tách tập phát triển và kiểm thử, nhiều người chấm có người học luật, mở rộng tập câu có mốc thời gian, đổi mô hình verify, mở rộng kho văn bản.");
  box(s, 0.6, 1.6, 6.0, 5.2, { fill: COL.white });
  T(s, "Hạn chế", { x: 0.85, y: 1.75, w: 5.5, h: 0.4, fontSize: 17, bold: true, color: COL.warn });
  T(s, bullets(["Prompt chỉnh trên tập kiểm thử; tập giữ riêng 30 câu chỉ giảm được một phần",
    "Bộ chấm dễ dãi (kappa bằng 0), một người chấm tay; Faithfulness và Correctness chỉ là chỉ số phụ",
    "Cỡ mẫu nhỏ, nhiều chênh lệch mới là xu hướng",
    "Kho 5 văn bản gốc, chưa hợp nhất sửa đổi, chưa có nghị định, thông tư",
    "Router xếp nhầm 3/204 câu; 13% mã trích dẫn nằm ngoài căn cứ chuẩn"], 10), { x: 0.85, y: 2.3, w: 5.5, h: 4.4, fontSize: 14 });
  box(s, 6.85, 1.6, 5.9, 5.2, { fill: COL.white });
  T(s, "Hướng phát triển", { x: 7.1, y: 1.75, w: 5.4, h: 0.4, fontSize: 17, bold: true, color: COL.green });
  T(s, bullets(["Tách tập phát triển và tập kiểm thử", "Nhiều người chấm độc lập, có người học luật",
    "Mở rộng tập câu có mốc thời gian lên vài trăm câu", "Đổi mô hình verify để không vừa sinh vừa kiểm",
    "Mở rộng kho: hợp nhất sửa đổi, thêm nghị định, thông tư", "Thử mô hình lớn hơn và reranker chia cửa sổ cho Điều dài"], 10),
  { x: 7.1, y: 2.3, w: 5.4, h: 4.4, fontSize: 14 });
}

// ---------- 9. Tình trạng nộp bài
{
  const s = slide("TÌNH TRẠNG NỘP BÀI", "Hạn nộp trên ELIT: 23:59 ngày 04/12/2026, nộp một lần cho cả nhóm",
    "Báo cáo sáu chương đã xong, Turnitin 3 phần trăm, dưới ngưỡng 20 phần trăm. Poster A1 đã xong. Mã nguồn đã đóng gói gồm chỉ mục chroma_db và readme. Bảng kế hoạch xin thầy ký. Còn lại: video demo, ghi ngày và ký báo cáo, xuất PDF, và nộp ELIT.");
  box(s, 0.6, 1.6, 6.0, 5.2, { fill: COL.greenBg, line: COL.green });
  T(s, "Đã xong", { x: 0.85, y: 1.75, w: 5.5, h: 0.4, fontSize: 17, bold: true, color: COL.green });
  T(s, bullets(["Báo cáo 6 chương; Turnitin 3% (ngưỡng 20%)", "Poster A1 theo mẫu của Khoa",
    "Mã nguồn: 393 test pass, chroma_db.zip, readme.txt", "Bảng kế hoạch Tuần 1–16 hoàn chỉnh, chờ GVHD ký",
    "Slide bảo vệ 17 slide, lời thuyết trình khoảng 12 phút"], 10), { x: 0.85, y: 2.3, w: 5.5, h: 4.4, fontSize: 14.5 });
  box(s, 6.85, 1.6, 5.9, 5.2, { fill: COL.warnBg, line: COL.warn });
  T(s, "Còn lại", { x: 7.1, y: 1.75, w: 5.4, h: 0.4, fontSize: 17, bold: true, color: COL.warn });
  T(s, bullets(["Thầy ký xác nhận bảng kế hoạch, scan thành kehoach.pdf", "Ghi ngày, ký trang cảm ơn và cam đoan; xuất PDF báo cáo",
    "Hoàn tất video demo 4 kịch bản", "Đóng gói và nộp ELIT (một lần duy nhất)", "Tập thuyết trình bảo vệ, giới hạn 15 phút"], 10),
  { x: 7.1, y: 2.3, w: 5.4, h: 4.4, fontSize: 14.5 });
}

const words = NOTES.join(" ").split(/\s+/).length;
console.log(`${NOTES.length} slide, lời nói ${words} từ ≈ ${(words / 130).toFixed(1)} phút`);
pres.writeFile({ fileName: OUT }).then(() => console.log("saved", OUT));
