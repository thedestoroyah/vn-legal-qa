"""Ghép 6 chương Markdown (docs/report/chuong*_draft.md) thành báo cáo docx theo mẫu Dự án của khoa CNTT.

KHÔNG CHẠY NỮA (03/12/2026): từ 24/11 báo cáo cuối `LeAnhCuong_52300098_52300106.docx` được sửa tay thẳng
trên docx và đã nộp, các file .md không còn khớp. Script giữ lại để tham khảo cách dựng báo cáo.

Chạy từ thư mục gốc repo (cần lệnh `pandoc`):
    python docs/report/build_report.py            # ra docs/report/final_52300098_52300106.docx
    python docs/report/build_report.py --strict   # thoát mã 1 nếu còn cảnh báo (ảnh thiếu, ghi chú nháp)

Markdown là nguồn duy nhất: sửa nội dung trong .md rồi build lại; Word chỉ dùng để cập nhật trường
(mục lục, danh mục hình/bảng) và ký tên.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import mimetypes
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import unicodedata
import zipfile
from xml.sax.saxutils import escape

_FIGURE = re.compile(r"<!--\s*Hình (\d+\.\d+):\s*(\S+)[^>]*?-->")
# Comment chiếm trọn dòng thì xóa cả dòng; comment cuối dòng chữ chỉ xóa comment, giữ dấu xuống dòng (nếu xóa,
# dòng trống sau nó mất và tiêu đề kế tiếp bị nối vào đoạn trước)
_COMMENT = re.compile(r"^[ \t]*<!--(?:(?!-->).)*-->[ \t]*\n|<!--.*?-->", re.S | re.M)
_CAPTION = re.compile(r"^\*\*(Hình|Bảng) (\d+\.\d+)\.\*\*\s*(.+)$", re.M)
_HEADING_NUMBER = re.compile(r"^(#{1,4}) (?:CHƯƠNG \d+\. |\d+(?:\.\d+)+\.? |\d+\. )", re.M)
_DRAFT_MARK = re.compile(r"\[CẦN KIỂM TRA\]|\[CHỜ(?! HÌNH)|TODO")


MAX_WIDTH_CM = 15.0    # bề ngang vùng chữ của khung
MAX_HEIGHT_CM = 20.0   # chừa chỗ cho chú thích trên cùng trang
MIN_DPI = 150          # ảnh chụp màn hình độ phân giải thấp không bị phóng to quá mức này


def figure_md(rel: str, root: Path) -> str:
    """Cú pháp ảnh pandoc cho file `rel` (đường dẫn tính từ `root`), kèm chiều rộng.

    Rộng tối đa 15 cm, nhưng không vượt mức giữ ≥ 150 dpi (ảnh chụp điện thoại) và không cao quá 20 cm
    (sơ đồ dọc); làm tròn xuống 0,1 cm. File không phải PNG dùng 15 cm.
    """
    head = (root / rel).read_bytes()[:24]
    width = MAX_WIDTH_CM
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", head[16:24])
        width = min(MAX_WIDTH_CM, w / MIN_DPI * 2.54, MAX_HEIGHT_CM * w / h)
    return f"![]({rel}){{width={math.floor(width * 10) / 10:g}cm}}"


def _drop_preamble_quotes(md: str) -> str:
    # Ghi chú bản nháp nằm ở các dòng ">" giữa tiêu đề chương và tiêu đề "## " đầu tiên
    head, sep, rest = md.partition("\n## ")
    head = "\n".join(line for line in head.split("\n") if not line.startswith(">"))
    return head + sep + rest


def preprocess(md: str, root: Path) -> tuple[str, list[str]]:
    """Chuẩn hóa một chương Markdown cho pandoc.

    Bỏ ghi chú bản nháp đầu chương và comment nguồn; đổi comment hình thành ảnh (hoặc ô chờ nếu thiếu
    file); đổi dòng `**Hình X.Y.** …`/`**Bảng X.Y.** …` thành khối style Caption; bỏ số tiêu đề gõ tay
    (khung tự đánh số).

    Args:
        md: nội dung một file chuong*_draft.md.
        root: thư mục gốc để tìm ảnh (đường dẫn trong comment hình tính từ đây).

    Returns:
        (Markdown đã chuẩn hóa, danh sách cảnh báo như ảnh thiếu).
    """
    warnings: list[str] = []

    def figure(m: re.Match) -> str:
        num, rel = m.group(1), m.group(2)
        if (root / rel).is_file():
            return figure_md(rel, root) + "\n"
        warnings.append(f"thiếu ảnh Hình {num}: {rel}")
        return f"[CHỜ HÌNH {num}: {rel}]\n"

    md = _drop_preamble_quotes(md)
    md = _FIGURE.sub(figure, md)
    md = _COMMENT.sub("", md)
    md = _CAPTION.sub(lambda m: f'::: {{custom-style="Caption"}}\n{m.group(1)} {m.group(2)}. {m.group(3)}\n:::', md)
    md = _HEADING_NUMBER.sub(r"\1 ", md)
    return md, warnings


def draft_marks(md: str) -> list[str]:
    """Các dòng còn ghi chú nháp ([CẦN KIỂM TRA], [CHỜ …], TODO); ô chờ hình thiếu không tính."""
    return [line for line in md.split("\n") if _DRAFT_MARK.search(line)]


# ---------------------------------------------------------------- pandoc và hậu xử lý thân bài

@dataclass
class Part:
    """Một đoạn docx do pandoc sinh: thân bài và những gì thân bài tham chiếu."""

    body: str                                       # XML giữa <w:body> và <w:sectPr> cuối
    rels: list[tuple[str, str, str, str | None]]    # (id, type, target, targetMode) mà body dùng, theo thứ tự xuất hiện
    media: dict[str, bytes]                         # target ("media/x.png") -> nội dung
    numbering: str                                  # word/numbering.xml của pandoc
    styles: str                                     # word/styles.xml của pandoc
    namespaces: dict[str, str]                      # tiền tố -> URI khai báo ở thẻ gốc của pandoc (body dùng)


_BOOKMARK = re.compile(r"<w:bookmark(?:Start|End) [^>]*/>")
_RELATIONSHIP = re.compile(r"<Relationship [^>]*/>")
_PARAGRAPH = re.compile(r"<w:p>(?:(?!</w:p>).)*</w:p>", re.S)
_TABLE = re.compile(r"<w:tbl>.*?</w:tbl>", re.S)
_CAPTION_TEXT = re.compile(r"^(Hình|Bảng) (\d+)\.(\d+)\. (.*)$", re.S)


def _attrs(tag: str) -> dict[str, str]:
    return dict(re.findall(r'(\w+)="([^"]*)"', tag))


def _text(xml: str) -> str:
    return "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", xml))


def pandoc_part(md: str, reference: Path, root: Path) -> Part:
    """Chạy pandoc (style lấy từ `reference`) trên Markdown đã tiền xử lý, trả phần thân bài cần ghép.

    Bỏ bookmark của pandoc (Word tự tạo bookmark mục lục khi cập nhật, và id bookmark có thể trùng khung).

    Raises:
        subprocess.CalledProcessError: pandoc lỗi (ví dụ thiếu ảnh mà Markdown vẫn trỏ tới).
        ValueError: Markdown có chú thích chân trang (footnotes.xml không được ghép vào khung).
    """
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "part.docx"
        # Chương viết danh sách ngay sau dòng đoạn văn (không dòng trống): vẫn phải là danh sách
        subprocess.run(["pandoc", "-f", "markdown+lists_without_preceding_blankline", "-t", "docx",
                        f"--reference-doc={reference}",
                        f"--resource-path={root}", "-o", str(out)],
                       input=md, text=True, check=True, cwd=root)
        with zipfile.ZipFile(out) as z:
            doc = z.read("word/document.xml").decode("utf-8")
            rels_xml = z.read("word/_rels/document.xml.rels").decode("utf-8")
            numbering = z.read("word/numbering.xml").decode("utf-8") if "word/numbering.xml" in z.namelist() else ""
            numbering = re.sub(r"\s+/>", "/>", numbering)
            styles = z.read("word/styles.xml").decode("utf-8")
            namespaces = dict(re.findall(r'xmlns:(\w+)="([^"]+)"', doc[:doc.index(">", doc.index("<w:document")) + 1]))
            body = doc[doc.index("<w:body>") + len("<w:body>"):doc.rindex("<w:sectPr")]
            body = _BOOKMARK.sub("", re.sub(r"\s+/>", "/>", body))
            if "<w:footnoteReference" in body:
                raise ValueError("chưa hỗ trợ chú thích chân trang Markdown ([^n]): viết thành câu trong đoạn")
            by_id = {a["Id"]: a for a in map(_attrs, _RELATIONSHIP.findall(rels_xml))}
            used = dict.fromkeys(re.findall(r'r:(?:embed|id|link)="([^"]+)"', body))
            rels = [(i, by_id[i]["Type"], by_id[i]["Target"], by_id[i].get("TargetMode")) for i in used]
            media = {t: z.read("word/" + t) for _, _, t, mode in rels if mode is None and t.startswith("media/")}
    return Part(body, rels, media, numbering, styles, namespaces)


def _run(text: str) -> str:
    return f'<w:r><w:t xml:space="preserve">{text}</w:t></w:r>'


# Loại chú thích -> (styleId, tên style); tên ASCII vì TOC \t tra theo tên và mẫu khoa từng lệch dạng Unicode
CAPTION_STYLES = {"Hình": ("CaptionHinh", "Chu thich Hinh"), "Bảng": ("CaptionBang", "Chu thich Bang")}


def _caption(p: str) -> str:
    # "Hình 5.3: nội dung" ghi sẵn bằng chữ, style riêng cho từng loại để danh mục lấy theo style (TOC \t).
    # Không dùng trường số: OnlyOffice tính STYLEREF ra "Error!" và bỏ qua SEQ \r, đếm nối tiếp cả bài
    m = _CAPTION_TEXT.match(_text(p))
    if not m:
        return p
    kind, chapter, num, rest = m.groups()
    keep = "<w:keepNext/>" if kind == "Bảng" else ""      # chú thích bảng nằm trên, dính với bảng
    return (f'<w:p><w:pPr><w:pStyle w:val="{CAPTION_STYLES[kind][0]}"/>{keep}</w:pPr>'
            f'{_run(f"{kind} {chapter}.{num}: {rest}")}</w:p>')


def _paragraph(m: re.Match) -> str:
    p = m.group(0)
    if '<w:pStyle w:val="Caption"/>' in p:
        return _caption(p)
    if "<w:drawing>" in p:                                 # ảnh căn giữa, dính với chú thích bên dưới
        return re.sub(r'<w:pStyle w:val="[^"]*"/>', '<w:pStyle w:val="Caption"/><w:keepNext/>', p, count=1)
    return p


TABLE_WIDTH_TWIPS = 8504   # 15 cm
CHAR_TWIPS = 113           # bề rộng trung bình một ký tự Times New Roman 13pt (style BangNoiDung, ước lượng)
UPPER_TWIPS = 190          # chữ in hoa rộng hơn trung bình (TNR khoảng 0,7 em, "M" 0,89 em): "ALQAC", "LLM" tính theo mức này
WIDE_TWIPS = {"@": 240, "%": 210}   # ký tự rất rộng của TNR: "Hit@5", "MRR@10" không bị bẻ
DIGIT_TWIPS = 130          # chữ số TNR rộng 0,5 em: "0,895" phải vừa một dòng
CODE_TWIPS = 135           # một ký tự code 11pt (VerbatimChar): Consolas 0,55 em, font thay thế khi thiếu Consolas tới 0,6 em: "lookup_article" không bị bẻ
CELL_PAD_TWIPS = 230       # lề trái + phải của ô
PREFERRED_CHARS = 40       # ô dài hơn mức này thì chấp nhận xuống dòng


def _width(text: str) -> int:
    """Bề rộng ước lượng (twips) của chuỗi ở chữ bảng 13pt; chữ in hoa, chữ số, "@", "%" tính rộng hơn."""
    return sum(WIDE_TWIPS.get(ch) or (UPPER_TWIPS if ch.isupper() else DIGIT_TWIPS if ch.isdigit() else CHAR_TWIPS)
               for ch in text)


def _longest_word(text: str) -> int:
    """Bề rộng (twips) của từ dài nhất; khoảng trắng và gạch nối mềm (U+00AD) là chỗ được xuống dòng."""
    return max((_width(w) for w in re.split("[\\s\u00ad]+", text)), default=0)


def _cell_longest_word(cell: str) -> int:
    """Từ dài nhất của một ô (twips); chữ code (VerbatimChar) tính theo bề rộng Consolas."""
    code = re.findall(r'<w:rStyle w:val="VerbatimChar"/>.*?<w:t(?: [^>]*)?>([^<]*)</w:t>', cell, re.S)
    return max([_longest_word(_text(cell))] + [len(w) * CODE_TWIPS for c in code for w in c.split()])


def _fit_columns(tbl: str) -> str:
    """Chia bề rộng cột theo nội dung: mỗi cột đủ chứa từ dài nhất (không cắt "Faithful|ness"), phần dư theo độ dài ô.

    Bảng nhiều cột không đủ chỗ cho mọi từ thì ưu tiên thân bảng (số liệu không bị bẻ), hàng tiêu đề nhận phần còn lại.
    """
    grid = re.search(r"<w:tblGrid>(.*?)</w:tblGrid>", tbl, re.S)
    if not grid:
        return tbl
    n = len(re.findall(r"<w:gridCol ", grid.group(1)))
    longest, longest_body, total = [1] * n, [1] * n, [1] * n
    for row in re.findall(r"<w:tr\b.*?</w:tr>", tbl, re.S):
        header = "<w:tblHeader" in row
        for j, cell in enumerate(re.findall(r"<w:tc>.*?</w:tc>", row, re.S)[:n]):
            text = _text(cell)
            word = _cell_longest_word(cell)
            longest[j] = max(longest[j], word)
            if not header:
                longest_body[j] = max(longest_body[j], word)
            total[j] = max(total[j], _width(text))
    minimum = [width + CELL_PAD_TWIPS for width in longest]
    body_minimum = [width + CELL_PAD_TWIPS for width in longest_body]
    preferred = [max(m, min(t, PREFERRED_CHARS * CHAR_TWIPS) + CELL_PAD_TWIPS) for m, t in zip(minimum, total)]
    if sum(body_minimum) >= TABLE_WIDTH_TWIPS:
        widths = [m * TABLE_WIDTH_TWIPS / sum(body_minimum) for m in body_minimum]
    elif sum(minimum) > TABLE_WIDTH_TWIPS:
        # chỗ dư sau khi thân bảng đủ chỗ: tiêu đề thiếu ít nhận đủ trước ("LLM" vừa trọn),
        # phần còn lại chia đều cho tiêu đề không thể vừa ("Faithful-ness" xuống dòng ở gạch nối mềm)
        need = [m - b for m, b in zip(minimum, body_minimum)]
        extra = TABLE_WIDTH_TWIPS - sum(body_minimum)
        widths = list(body_minimum)
        order = sorted((j for j in range(n) if need[j] > 0), key=lambda j: need[j])
        while order and need[order[0]] <= extra:
            j = order.pop(0)
            widths[j] += need[j]
            extra -= need[j]
        for j in order or range(n):
            widths[j] += extra / len(order or range(n))
    else:
        room = [p - m for p, m in zip(preferred, minimum)]
        extra = TABLE_WIDTH_TWIPS - sum(minimum)
        widths = [m + (extra * r / sum(room) if sum(room) else extra / n) for m, r in zip(minimum, room)]
    widths = [int(w) for w in widths]
    widths[-1] += TABLE_WIDTH_TWIPS - sum(widths)
    tbl = tbl.replace(grid.group(1), "".join(f'<w:gridCol w:w="{w}"/>' for w in widths))
    layout = '<w:tblLayout w:type="fixed"/>'
    tbl = tbl.replace("<w:tblLook", layout + "<w:tblLook", 1) if "<w:tblLook" in tbl else tbl.replace("</w:tblPr>", layout + "</w:tblPr>", 1)

    def row(m: re.Match) -> str:
        cells = iter(widths)
        return re.sub(r"<w:tcPr/>", lambda _: f'<w:tcPr><w:tcW w:w="{next(cells, widths[-1])}" w:type="dxa"/></w:tcPr>', m.group(0))
    return re.sub(r"<w:tr\b.*?</w:tr>", row, tbl, flags=re.S)


def postprocess_body(body: str) -> str:
    """Đổi style của pandoc sang style của khung và gắn trường SEQ cho chú thích.

    FirstParagraph/BodyText/Compact → Nidungvnbn (ô bảng → BangNoiDung 13pt, không thụt dòng đầu); bảng → TableGrid,
    rộng hết trang, cột chia theo nội dung; đoạn ảnh → Caption (căn giữa); chú thích "Hình X.Y. …" → "Hình X.Y: …" (style CaptionHinh/CaptionBang, không trường số);
    tiêu đề chương (Heading1) sang trang mới.
    """
    body = _PARAGRAPH.sub(_paragraph, body)
    body = _TABLE.sub(lambda m: _fit_columns(m.group(0).replace('<w:pStyle w:val="Compact"/>', '<w:pStyle w:val="BangNoiDung"/>')), body)
    for old in ("FirstParagraph", "BodyText", "Compact"):
        body = body.replace(f'<w:pStyle w:val="{old}"/>', '<w:pStyle w:val="Nidungvnbn"/>')
    body = re.sub(r"<w:tblW [^>]*/>", '<w:tblW w:type="pct" w:w="5000"/>', body)          # bảng rộng hết trang
    # Tiêu đề dính với đoạn sau (khung không đặt keepNext): tránh lỗi "treo tiêu đề" cuối trang
    body = re.sub(r'(<w:pStyle w:val="Heading[1-4]"/>)', r"\1<w:keepNext/>", body)
    body = body.replace('<w:pStyle w:val="Heading1"/><w:keepNext/>', '<w:pStyle w:val="Heading1"/><w:keepNext/><w:pageBreakBefore/>')
    return body.replace('<w:tblStyle w:val="Table"/>', '<w:tblStyle w:val="TableGrid"/>')


# ---------------------------------------------------------------- ghép vào khung

REPORT_DIR = Path(__file__).resolve().parent
# Mẫu của khoa cho môn Dự án (đọc, không sửa); lề trang, bìa, style lấy từ đây
KHUNG = (REPORT_DIR / "HƯỚNG DẪN BÁO CÁO" / "3. Template báo cáo" / "DỰ ÁN CNTT"
         / "TemplateCacMonDuAnVaThucTap_KhoaCNTT.dotx")
FIRST_CHAPTER = "MỞ ĐẦU VÀ TỔNG QUAN ĐỀ TÀI"   # Heading1 đầu tiên của phần thân trong mẫu
OUT = REPORT_DIR / "final_52300098_52300106.docx"
DOCPR_START = 100000       # id ảnh (wp:docPr, pic:cNvPr) đánh lại từ đây, khung chỉ dùng id nhỏ hoặc ngẫu nhiên lớn
# APA: thụt treo 0,5"; chữ 13pt, giãn 1,5 dòng như thân bài (hướng dẫn QĐ 2284 mục 1); khung đang để kiểu IEEE "[1]"
BIBLIOGRAPHY_STYLE = ('<w:style w:type="paragraph" w:styleId="Bibliography"><w:name w:val="Bibliography"/>'
                      '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="37"/><w:unhideWhenUsed/>'
                      '<w:pPr><w:spacing w:before="0" w:after="0" w:line="360" w:lineRule="auto"/>'
                      '<w:ind w:left="720" w:hanging="720"/></w:pPr><w:rPr><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr></w:style>')
# Style pandoc dùng nhưng khung không có (pandoc chỉ lấy style từ khung): chữ code và khối code
FALLBACK_STYLES = {
    "VerbatimChar": ('<w:style w:type="character" w:customStyle="1" w:styleId="VerbatimChar">'
                     '<w:name w:val="Verbatim Char"/><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>'
                     '<w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>'),
    # Chữ trong bảng: 13pt như thân bài (Đạt yêu cầu 18/11), dòng đơn, không thụt đầu dòng
    "BangNoiDung": ('<w:style w:type="paragraph" w:customStyle="1" w:styleId="BangNoiDung">'
                    '<w:name w:val="Nội dung bảng"/><w:basedOn w:val="Normal"/><w:qFormat/>'
                    '<w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/></w:pPr>'
                    '<w:rPr><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr></w:style>'),
    "SourceCode": ('<w:style w:type="paragraph" w:customStyle="1" w:styleId="SourceCode">'
                   '<w:name w:val="Source Code"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="0" w:after="0"/>'
                   '<w:ind w:left="567"/></w:pPr><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>'
                   '<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>'),
}
# Hai style chú thích: giống Caption của mẫu, chỉ để danh mục hình/bảng (TOC \t) tách được hai loại
FALLBACK_STYLES.update({sid: (f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{name}"/>'
                              '<w:basedOn w:val="Caption"/><w:next w:val="Nidungvnbn"/><w:qFormat/></w:style>')
                        for sid, name in CAPTION_STYLES.values()})
_TOC_CAPTION = re.compile(r'\\c (?:"|&quot;)([^"&]*)(?:"|&quot;)')


def caption_lists_by_style(document: str) -> str:
    """Đổi danh mục hình/bảng của mẫu từ `TOC \\c "Hình"` (theo trường SEQ) sang `TOC \\t "Chu thich Hinh,1"` (theo style).

    So khớp tên sau khi chuẩn hóa NFC: mẫu khoa ghi "Bảng" ở dạng tổ hợp (a + U+0309).

    Raises:
        ValueError: không thấy đủ hai danh mục hình và bảng trong mẫu.
    """
    found = set()

    def swap(m: re.Match) -> str:
        kind = unicodedata.normalize("NFC", m.group(1))
        found.add(kind)
        return f'\\t "{CAPTION_STYLES[kind][1]},1"'

    document = re.sub(r"(<w:instrText[^>]*>[^<]*TOC[^<]*</w:instrText>)",
                      lambda m: _TOC_CAPTION.sub(swap, m.group(1)), document)
    if found != set(CAPTION_STYLES):
        raise ValueError(f"mẫu thiếu danh mục hình/bảng (TOC \\c), chỉ thấy: {sorted(found)}")
    return document


_KIND_ASCII = {"Hình": "Hinh", "Bảng": "Bang"}
_CAPTION_PARA = re.compile(r'<w:p>(?:(?!</w:p>).)*?<w:pStyle w:val="Caption(Hinh|Bang)"/>.*?</w:p>', re.S)
_CAPTION_LABEL = re.compile(r"^(Hình|Bảng) (\d+)\.(\d+):")
_LIST_PARA = re.compile(r'<w:p\b(?:(?!</w:p>).)*?\\t "Chu thich (Hinh|Bang),1"(?:(?!</w:p>).)*?</w:p>', re.S)


def bookmark_captions(document: str) -> str:
    """Đặt dấu trang `_Cap_<Hinh|Bang>_<chương>_<số>` quanh mỗi chú thích để danh mục tham chiếu bằng PAGEREF."""
    counter = iter(range(90000, 99999))

    def mark(m: re.Match) -> str:
        label = _CAPTION_LABEL.match(_text(m.group(0)))
        if not label:
            return m.group(0)
        kind, chapter, num = label.groups()
        name, bid = f"_Cap_{_KIND_ASCII[kind]}_{chapter}_{num}", next(counter)
        para = m.group(0)
        i = para.index("</w:pPr>") + len("</w:pPr>")
        return f'{para[:i]}<w:bookmarkStart w:id="{bid}" w:name="{name}"/>{para[i:-len("</w:p>")]}<w:bookmarkEnd w:id="{bid}"/></w:p>'

    return _CAPTION_PARA.sub(mark, document)


def static_caption_lists(document: str, pages: dict[str, str] | None = None) -> str:
    """Thay hai trường `TOC \\t "Chu thich ..."` bằng danh mục tĩnh: mỗi dòng là chữ chú thích, dấu chấm dẫn và trường PAGEREF.

    OnlyOffice không dựng được TOC theo style tùy chọn (F9 để trống), còn PAGEREF thì cập nhật được và đã có sẵn số trang.

    Args:
        document: XML thân bài đã qua `bookmark_captions`.
        pages: nhãn ("Hình 3.1") -> số trang in, ghi sẵn làm kết quả của trường; thiếu thì để trống.
    """
    pages = pages or {}
    entries = {"Hinh": [], "Bang": []}
    for m in _CAPTION_PARA.finditer(document):
        bm = re.search(r'w:name="(_Cap_(Hinh|Bang)_\d+_\d+)"', m.group(0))
        if bm:
            entries[bm.group(2)].append((bm.group(1), _text(m.group(0))))

    def row(name: str, text: str) -> str:
        label = _CAPTION_LABEL.match(text).group(0)[:-1]
        page = pages.get(label, "")
        fld = lambda kind: f'<w:r><w:fldChar w:fldCharType="{kind}"/></w:r>'
        return ('<w:p><w:pPr><w:pStyle w:val="TableofFigures"/><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9111"/></w:tabs></w:pPr>'
                f'{_run(text)}<w:r><w:tab/></w:r>{fld("begin")}'
                f'<w:r><w:instrText xml:space="preserve"> PAGEREF {name} \\h </w:instrText></w:r>{fld("separate")}{_run(page)}{fld("end")}</w:p>')

    return _LIST_PARA.sub(lambda m: "".join(row(*e) for e in entries[m.group(1)]), document)


def caption_pages(pdf_text: str, labels: list[str]) -> dict[str, str]:
    """Số trang in của từng chú thích, đọc từ chữ `pdftotext` (các trang ngăn bằng \\f).

    Số trang in là dòng chỉ gồm chữ số đầu mỗi trang. Danh mục (đứng trước thân bài) cũng chứa nhãn, nên lấy lần xuất hiện cuối.
    """
    found: dict[str, str] = {}
    for page in pdf_text.split("\f"):
        lines = [ln.strip() for ln in page.splitlines() if ln.strip()]
        if not lines or not lines[0].isdigit():
            continue
        for ln in lines[1:]:
            for label in labels:
                if ln.startswith(f"{label}:"):
                    found[label] = lines[0]
    return found


def _merge_numbering(base: str, part: Part, body: str) -> tuple[str, str]:
    """Chép numbering mà body dùng vào numbering của khung, id mới nối tiếp id lớn nhất đang có; trả (numbering, body)."""
    used = set(re.findall(r'<w:numId w:val="(\d+)"/>', body))
    if not used:
        return base, body
    nums = {m.group(1): m.group(0) for m in re.finditer(r'<w:num w:numId="(\d+)"[^>]*>.*?</w:num>', part.numbering, re.S)}
    abstracts = {m.group(1): m.group(0) for m in
                 re.finditer(r'<w:abstractNum [^>]*w:abstractNumId="(\d+)"[^>]*>.*?</w:abstractNum>', part.numbering, re.S)}
    # Mỗi lần ghép (chương, tóm tắt, tài liệu…) nối tiếp id lớn nhất hiện có, không dùng độ lệch cố định
    next_num = max(map(int, re.findall(r'<w:num w:numId="(\d+)"', base)), default=0) + 1
    next_abs = max(map(int, re.findall(r'w:abstractNumId="(\d+)"', base)), default=-1) + 1
    num_map, abs_map, new_nums, new_abstracts = {}, {}, [], []
    for nid in sorted(used, key=int):
        num = nums[nid]
        aid = re.search(r'<w:abstractNumId w:val="(\d+)"/>', num).group(1)
        if aid not in abs_map:
            abs_map[aid] = str(next_abs)
            next_abs += 1
            new_abstracts.append(abstracts[aid].replace(f'w:abstractNumId="{aid}"', f'w:abstractNumId="{abs_map[aid]}"', 1))
        num_map[nid] = str(next_num)
        next_num += 1
        new_nums.append(num.replace(f'w:numId="{nid}"', f'w:numId="{num_map[nid]}"', 1)
                        .replace(f'<w:abstractNumId w:val="{aid}"/>', f'<w:abstractNumId w:val="{abs_map[aid]}"/>'))
    body = re.sub(r'<w:numId w:val="(\d+)"/>', lambda m: f'<w:numId w:val="{num_map.get(m.group(1), m.group(1))}"/>', body)
    # Thứ tự bắt buộc trong numbering.xml: mọi abstractNum đứng trước mọi num
    first_num = base.index("<w:num ")
    base = base[:first_num] + "".join(new_abstracts) + base[first_num:]
    tail = base.find("<w:numIdMacAtCleanup")
    tail = base.index("</w:numbering>") if tail < 0 else tail
    return base[:tail] + "".join(new_nums) + base[tail:], body


def _declare_extension(files: dict[str, bytes], target: str) -> None:
    # Word báo hỏng file nếu phần mở rộng ảnh (svg, jpg…) chưa có trong [Content_Types].xml
    ext = target.rsplit(".", 1)[-1].lower()
    types = files["[Content_Types].xml"].decode("utf-8")
    if f'Extension="{ext}"' not in types and f"Extension='{ext}'" not in types:
        mime = mimetypes.types_map.get("." + ext, "application/octet-stream")
        files["[Content_Types].xml"] = types.replace(
            "</Types>", f'<Default Extension="{ext}" ContentType="{mime}"/></Types>').encode("utf-8")


def merge_part(files: dict[str, bytes], part: Part, tag: str) -> str:
    """Đưa quan hệ, ảnh, numbering, style mà `part.body` cần vào `files` (zip khung, sửa tại chỗ).

    Args:
        files: tên mục zip -> nội dung, của docx khung (bị sửa: rels, media, numbering, styles).
        part: phần do pandoc_part sinh, body đã qua postprocess_body.
        tag: tiền tố để id quan hệ ("rId{tag}{n}") và tên ảnh ("media/{tag}_…") không trùng khung.

    Returns:
        body đã đổi id quan hệ, id numbering.
    """
    body = part.body
    rels = files["word/_rels/document.xml.rels"].decode("utf-8")
    new_rels = []
    for n, (rid, rtype, target, mode) in enumerate(part.rels, start=1):
        new_id = f"rId{tag}{n}"
        if mode is None and target.startswith("media/"):
            new_target = f"media/{tag}_{target.split('/', 1)[1]}"
            files["word/" + new_target] = part.media[target]
            _declare_extension(files, new_target)
        else:
            new_target = target
        mode_attr = f' TargetMode="{mode}"' if mode else ""
        new_rels.append(f'<Relationship Id="{new_id}" Type="{rtype}" Target="{new_target}"{mode_attr}/>')
        body = re.sub(rf'(r:(?:embed|id|link)=")({re.escape(rid)})(")', rf"\g<1>{new_id}\g<3>", body)
    files["word/_rels/document.xml.rels"] = rels.replace("</Relationships>", "".join(new_rels) + "</Relationships>").encode("utf-8")
    numbering, body = _merge_numbering(files["word/numbering.xml"].decode("utf-8"), part, body)
    files["word/numbering.xml"] = numbering.encode("utf-8")
    styles = files["word/styles.xml"].decode("utf-8")
    for sid, definition in FALLBACK_STYLES.items():
        if f'w:styleId="{sid}"' not in styles and f'w:val="{sid}"' in body:
            styles = styles.replace("</w:styles>", definition + "</w:styles>")
    files["word/styles.xml"] = styles.encode("utf-8")
    return body


def _drop_unused_images(files: dict[str, bytes], document: str) -> None:
    """Bỏ quan hệ ảnh mà thân bài không còn dùng (ảnh chương cũ của khung) và file ảnh không còn ai trỏ tới."""
    used = set(re.findall(r'r:(?:embed|id|link)="([^"]+)"', document))
    rels = files["word/_rels/document.xml.rels"].decode("utf-8")
    for tag in _RELATIONSHIP.findall(rels):
        a = _attrs(tag)
        if a["Type"].endswith("/image") and a["Id"] not in used:
            rels = rels.replace(tag, "")
    files["word/_rels/document.xml.rels"] = rels.encode("utf-8")
    referenced = set()
    for name in [n for n in files if n.startswith("word/_rels/") and n.endswith(".rels")]:
        referenced |= {"word/" + t for t in re.findall(r'Target="(media/[^"]+)"', files[name].decode("utf-8"))}
    for name in [n for n in files if n.startswith("word/media/") and n not in referenced]:
        del files[name]


# Phần tử đứng sau updateFields trong CT_Settings (ECMA-376): chèn updateFields trước phần tử đầu tiên có mặt
_AFTER_UPDATE_FIELDS = ("<w:hdrShapeDefaults", "<w:footnotePr", "<w:endnotePr", "<w:compat", "<w:docVars", "<w:rsids",
                        "<m:mathPr", "<w:attachedSchema", "<w:themeFontLang", "<w:clrSchemeMapping",
                        "<w:doNotIncludeSubdocsInStats", "<w:doNotAutoCompressPictures", "<w:forceUpgrade", "<w:captions",
                        "<w:readModeInkLockDown", "<w:smartTagType", "<sl:schemaLibrary", "<w:shapeDefaults",
                        "<w:doNotEmbedSmartTags", "<w:decimalSymbol", "<w:listSeparator")


def _set_update_fields(settings: str) -> str:
    if "<w:updateFields" in settings:
        return settings
    found = [i for i in (settings.find(t) for t in _AFTER_UPDATE_FIELDS) if i >= 0]
    at = min(found) if found else settings.index("</w:settings>")
    return settings[:at] + '<w:updateFields w:val="true"/>' + settings[at:]


def _heading_span(document: str, text: str) -> tuple[int, int]:
    """(đầu, cuối) của đoạn Heading1 có chữ `text` (bỏ dòng mục lục vì không mang style Heading1)."""
    for m in re.finditer(r'<w:pStyle w:val="Heading1"/>', document):
        start = max(document.rfind("<w:p ", 0, m.start()), document.rfind("<w:p>", 0, m.start()))
        end = document.index("</w:p>", m.start()) + len("</w:p>")
        if _text(document[start:end]).strip() == text:
            return start, end
    raise ValueError(f"không thấy tiêu đề Heading1 '{text}' trong khung")


def splice(document: str, start_heading: str, end_heading: str, new_xml: str) -> str:
    """Thay từ đoạn Heading1 `start_heading` tới ngay trước đoạn Heading1 `end_heading` bằng `new_xml`.

    Raises:
        ValueError: không thấy một trong hai tiêu đề.
    """
    start = _heading_span(document, start_heading)[0]
    end = _heading_span(document, end_heading)[0]
    return document[:start] + new_xml + document[end:]


def _renumber_drawings(document: str) -> str:
    # Word báo hỏng file khi hai ảnh trùng id: đánh lại id mọi wp:docPr, pic:cNvPr theo thứ tự xuất hiện
    counter = iter(range(DOCPR_START, DOCPR_START + 100000))
    return re.sub(r'(<(?:wp:docPr|pic:cNvPr)\b[^>]*?\bid=")\d+(")',      # pandoc ghi id sau descr, title
                  lambda m: f"{m.group(1)}{next(counter)}{m.group(2)}", document)


def _declare_namespaces(document: str, namespaces: dict[str, str]) -> str:
    """Thêm vào thẻ gốc <w:document> các tiền tố mà phần ghép dùng nhưng khung chưa khai báo."""
    root_end = document.index(">", document.index("<w:document"))
    root = document[:root_end]
    missing = "".join(f' xmlns:{p}="{u}"' for p, u in namespaces.items() if f"xmlns:{p}=" not in root)
    return root + missing + document[root_end:]


# ---------------------------------------------------------------- phần đầu và tài liệu tham khảo

# Nguyên văn mục 1 đề cương, in hoa như mẫu
VI_TITLE = ("PHÁT TRIỂN HỆ THỐNG HỎI ĐÁP PHÁP LUẬT VIỆT NAM DỰA TRÊN AGENTIC-RAG VỚI TRUY XUẤT CĂN CỨ "
            "THEO HIỆU LỰC VÀ KIỂM CHỨNG TRÍCH DẪN")
EN_TITLE = ("DEVELOPING A VIETNAMESE LEGAL QUESTION ANSWERING SYSTEM BASED ON AGENTIC-RAG WITH "
            "TEMPORALLY-AWARE LEGAL RETRIEVAL AND CITATION VERIFICATION")
ADVISOR = "PGS.TS. Lê Anh Cường"
AUTHORS = "Phạm Huỳnh Quốc Đạt, Hoàng Sinh Hùng"   # tác giả trong thuộc tính file (mẫu ghi tên người soạn mẫu)
# Chữ mẫu (cả đoạn, sau strip) -> chữ thay; đọc từ mẫu ngày 11/11. Ngày, tháng để trống: ký tay ở bản nộp
FRONT_TEXT = {
    "HỌ VÀ TÊN SINH VIÊN 1 - MSSV": "PHẠM HUỲNH QUỐC ĐẠT - 52300098",
    "HỌ VÀ TÊN SINH VIÊN 2 - MSSV": "HOÀNG SINH HÙNG - 52300106",
    "TÊN ĐỀ TÀI": VI_TITLE,                       # bìa chính, bìa phụ, đầu trang Tóm tắt
    "TITLE": EN_TITLE,                            # đầu trang Abstract
    "TÊN CHUYÊN NGÀNH": "KHOA HỌC MÁY TÍNH",
    "TS. Nguyễn Văn A": ADVISOR,                  # dòng dưới "Người hướng dẫn" ở bìa phụ
    "THÀNH PHỐ HỒ CHÍ MINH, NĂM …": "THÀNH PHỐ HỒ CHÍ MINH, NĂM 2026",
    "TP. Hồ Chí Minh, ngày ... tháng … năm 20..": "TP. Hồ Chí Minh, ngày … tháng … năm 2026",   # trang cảm ơn
    "TP. Hồ Chí Minh, ngày … tháng … năm 20..": "TP. Hồ Chí Minh, ngày … tháng … năm 2026",    # trang cam đoan
}
_INNER_PARAGRAPH = re.compile(r"<w:p(?: [^>]*)?>(?:(?!<w:p[ >]).)*?</w:p>", re.S)
_NAME = r"[A-ZĐ][\w-]+(?: [A-Z][\w-]+)?"
_CITE_ETAL = re.compile(rf"({_NAME}) và cộng sự,? \(?(\d{{4}})\)?")
_CITE_TWO = re.compile(rf"([A-ZĐ][\w-]+) (?:và|&) {_NAME},? \(?(\d{{4}})\)?")
_CITE_ONE = re.compile(rf"\(({_NAME}), (\d{{4}})\)|({_NAME}) \((\d{{4}})\)")


def set_paragraph_text(p: str, text: str) -> str:
    """Thay toàn bộ chữ của đoạn `p` bằng `text` (đã escape XML); giữ thẻ mở, pPr, ngắt trang và rPr của run có chữ đầu tiên."""
    open_tag = p[:p.index(">") + 1]
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)
    # Mẫu hay mở đoạn bằng run rỗng hoặc chỉ có dấu cách mang định dạng khác: lấy định dạng của run đầu tiên có chữ
    rpr = re.search(r"<w:r(?: [^>]*)?>\s*(<w:rPr>(?:(?!</w:r>).)*?</w:rPr>)(?:(?!</w:r>).)*?<w:t(?: [^>]*)?>\s*[^<\s]",
                    p, re.S)
    page_break = '<w:r><w:br w:type="page"/></w:r>' if '<w:br w:type="page"/>' in p else ""   # ngắt trang cuối bìa
    return (f"{open_tag}{ppr.group(0) if ppr else ''}<w:r>{rpr.group(1) if rpr else ''}"
            f'<w:t xml:space="preserve">{text}</w:t></w:r>{page_break}</w:p>')


def replace_paragraphs(document: str, mapping: dict[str, str]) -> str:
    """Thay mọi đoạn có chữ (sau strip) đúng bằng một khóa của `mapping` bằng chữ tương ứng (tự escape XML).

    Thay cả đoạn vì chữ mẫu trong khung bị tách qua nhiều run; giữ định dạng run có chữ đầu tiên.

    Raises:
        ValueError: một khóa không khớp đoạn nào (mẫu đã đổi), để chữ mẫu không lọt vào bản nộp.
    """
    found = set()

    def swap(m: re.Match) -> str:
        key = _text(m.group(0)).strip()
        if key not in mapping:
            return m.group(0)
        found.add(key)
        return set_paragraph_text(m.group(0), escape(mapping[key]))

    document = _INNER_PARAGRAPH.sub(swap, document)
    for key in mapping:
        if key not in found:
            raise ValueError(f"không thấy đoạn mẫu '{key}' trong khung")
    return document


def drop_cover_spacers(document: str) -> str:
    """Bỏ các đoạn trống đệm ở bìa (trước section break đầu tiên) ngay sau dòng sinh viên thứ hai và sau dòng
    "DỰ ÁN CÔNG NGHỆ THÔNG TIN", để tên đề tài dài 5 dòng không đẩy bìa sang trang sau. Cỡ chữ mẫu giữ nguyên."""
    cover_end = document.index("<w:sectPr")
    after = {FRONT_TEXT["HỌ VÀ TÊN SINH VIÊN 2 - MSSV"], "DỰ ÁN CÔNG NGHỆ THÔNG TIN"}
    last = ""

    def drop(m: re.Match) -> str:
        nonlocal last
        text = _text(m.group(0)).strip()
        if text or "<w:drawing" in m.group(0):
            last = text
            return m.group(0)
        return "" if last in after else m.group(0)

    return _INNER_PARAGRAPH.sub(drop, document[:cover_end]) + document[cover_end:]


def _with_page_break_before(p: str) -> str:
    if "<w:pageBreakBefore/>" in p:
        return p
    if "<w:pPr>" not in p:
        at = p.index(">") + 1
        return p[:at] + "<w:pPr><w:pageBreakBefore/></w:pPr>" + p[at:]
    # Thứ tự trong pPr (ECMA-376): pStyle, keepNext, keepLines rồi mới tới pageBreakBefore
    head = re.match(r"<w:pPr>(?:<w:pStyle [^>]*/>)?(?:<w:keepNext/>)?(?:<w:keepLines/>)?", p[p.index("<w:pPr>"):])
    at = p.index("<w:pPr>") + head.end()
    return p[:at] + "<w:pageBreakBefore/>" + p[at:]


def page_breaks_to_before(document: str) -> str:
    """Thay đoạn chỉ chứa dấu ngắt trang (không chữ, không ảnh, không section break) bằng pageBreakBefore ở đoạn
    ngay sau. Đoạn ngắt trang đứng cuối một trang đầy sẽ tự sang trang mới rồi mới ngắt, sinh trang trắng
    (vd sau Abstract); pageBreakBefore không bị vậy. Đoạn ngay sau là bảng thì giữ nguyên."""
    out, pending, pos = [], False, 0
    for m in _INNER_PARAGRAPH.finditer(document):
        p = m.group(0)
        out.append(document[pos:m.start()])
        pos = m.end()
        if pending and m.start() == pending:
            p = _with_page_break_before(p)
        pending = False
        if ('<w:br w:type="page"/>' in p and not _text(p).strip() and "<w:sectPr" not in p and "<w:drawing" not in p
                and document.startswith(("<w:p>", "<w:p "), m.end())):
            pending = m.end()
            continue
        out.append(p)
    out.append(document[pos:])
    return "".join(out)


def citation_gaps(body_md: str, refs_md: str) -> tuple[list[str], list[str]]:
    """So trích dẫn tác giả–năm trong thân bài với danh mục tài liệu (khớp theo họ tác giả đầu và năm).

    Dạng trích được nhận: "X và cộng sự (2024)", "(X và cộng sự, 2024)", "X và Y (2009)", "X & Y (2009)", "(X, 2021)", "X (2021)".

    Returns:
        (tài liệu trong danh mục không được trích, trích dẫn không có trong danh mục), mỗi mục dạng "Họ (năm)".
    """
    refs = []
    for line in refs_md.replace("*", "").splitlines():
        m = re.match(r"(.+?)(?:, |\. \()", line)
        year = re.search(r"\((\d{4})\)", line)
        if m and year:
            refs.append((m.group(1), year.group(1)))
    cited, rest = set(), body_md
    for pattern in (_CITE_ETAL, _CITE_TWO):          # bắt dạng nhiều tác giả trước để "Zaragoza (2009)" không bị đếm lẻ
        cited |= {(m.group(1), m.group(2)) for m in pattern.finditer(rest)}
        rest = pattern.sub(" ", rest)
    for m in _CITE_ONE.finditer(rest):
        cited.add((m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4)))
    uncited = [f"{a} ({y})" for a, y in refs if (a, y) not in cited]
    missing = sorted(f"{a} ({y})" for a, y in cited if (a, y) not in set(refs))
    return uncited, missing


def _find_paragraph(document: str, phrase: str, start: int = 0) -> tuple[int, int]:
    for m in _INNER_PARAGRAPH.finditer(document, start):
        if phrase in _text(m.group(0)):
            return m.start(), m.end()
    raise ValueError(f"không thấy đoạn chứa '{phrase}' trong khung")


def _sections(md: str) -> dict[str, str]:
    """Tách phan_dau.md theo tiêu đề '## ' -> nội dung."""
    return {m.group(1).strip(): m.group(2) for m in re.finditer(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", md, re.M | re.S)}


def fill_front_matter(document: str, files: dict[str, bytes], khung: Path, root: Path) -> str:
    """Điền phần đầu của mẫu: bìa (FRONT_TEXT), lời cảm ơn, cam đoan, Tóm tắt, Abstract, bảng viết tắt.

    Nội dung lấy từ docs/report/phan_dau.md (mục "Lời cảm ơn", "Tóm tắt", "Abstract", "Viết tắt").

    Raises:
        ValueError: khung thiếu đoạn mẫu cần thay; KeyError: phan_dau.md thiếu mục.
    """
    sections = _sections((root / "docs" / "report" / "phan_dau.md").read_text(encoding="utf-8"))

    def converted(name: str, tag: str) -> str:
        part = pandoc_part(sections[name], khung, root)
        part.body = postprocess_body(part.body)
        return merge_part(files, part, tag)

    document = drop_cover_spacers(replace_paragraphs(document, FRONT_TEXT))
    # Đoạn mẫu "Chúng em xin chân thành cảm ơn ……": mỗi đoạn của mục Lời cảm ơn là một bản sao định dạng của nó
    s, e = _find_paragraph(document, "Chúng em xin chân thành cảm ơn")
    thanks = [" ".join(p.split()) for p in sections["Lời cảm ơn"].strip().split("\n\n")]
    # Bản sao thứ hai trở đi bỏ w14:paraId/textId: mã đoạn trùng có thể làm Word đòi sửa file
    copies = [set_paragraph_text(document[s:e], escape(t)) for t in thanks]
    copies[1:] = [re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", c) for c in copies[1:]]
    document = document[:s] + "".join(copies) + document[e:]
    # Cam đoan của nhóm hai người: "tôi" -> "chúng tôi", sửa trong từng run để giữ câu in đậm của mẫu
    s = _find_paragraph(document, "Tôi xin cam đoan")[0]
    e = _find_paragraph(document, "tôi xin hoàn toàn chịu trách nhiệm", s)[1]
    pledge = re.sub(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", lambda m: m.group(1) + re.sub(
        r"\b([Tt])ôi\b", lambda w: ("Chúng" if w.group(1) == "T" else "chúng") + " tôi",
        m.group(2).replace("TS. Nguyễn Văn A", ADVISOR)) + m.group(3), document[s:e])
    pledge = re.sub(r"<w:highlight [^>]*/>", "", pledge)          # mẫu tô vàng tên GVHD để nhắc thay
    document = document[:s] + pledge + document[e:]

    for name, tag in (("Tóm tắt", "S"), ("Abstract", "A")):       # hai ô mẫu theo thứ tự: Tóm tắt rồi Abstract
        s, e = _find_paragraph(document, "(Time New Romans")
        # Ô mẫu còn các đoạn dòng chấm (chỉ có tab, leader dot) ngay sau: bỏ cùng
        while (m := _INNER_PARAGRAPH.match(document, e)) and "<w:tab/>" in m.group(0) and not _text(m.group(0)).strip():
            e = m.end()
        document = document[:s] + converted(name, tag) + document[e:]
    head_end = _heading_span(document, "DANH MỤC CÁC CHỮ VIẾT TẮT")[1]
    s = document.index("<w:tbl>", head_end)
    e = document.index("</w:tbl>", s) + len("</w:tbl>")
    return document[:s] + converted("Viết tắt", "V") + document[e:]


TOC_PROMPT = ("Chưa cập nhật: mở bằng Word hoặc OnlyOffice, chọn toàn bộ (Ctrl+A) rồi nhấn F9 "
              "để cập nhật mục lục và danh mục.")
_FLDCHAR = re.compile(r'<w:fldChar\b[^>]*?w:fldCharType="(begin|separate|end)"[^>]*/>')


def clear_toc_results(document: str) -> str:
    """Thay phần kết quả lưu sẵn của các trường TOC (mục lục, danh mục hình, bảng) bằng dòng nhắc cập nhật.

    Kết quả lưu sẵn là mục lục của khung cũ (5 chương); nếu quên cập nhật trường thì dòng nhắc lộ ra
    thay vì một mục lục sai. Giữ nguyên lệnh trường để Word/OnlyOffice cập nhật được.
    """
    out, pos = [], 0
    for m in re.finditer(r"<w:instrText[^>]*> ?TOC ", document):
        sep = _FLDCHAR.search(document, m.end())
        sep_run_end = document.index("</w:r>", sep.end()) + len("</w:r>")
        depth, end = 0, None
        for f in _FLDCHAR.finditer(document, sep.end()):      # bỏ qua các trường PAGEREF lồng bên trong
            if f.group(1) == "begin":
                depth += 1
            elif f.group(1) == "end":
                if depth == 0:
                    end = f
                    break
                depth -= 1
        end_run_start = max(document.rfind("<w:r>", 0, end.start()), document.rfind("<w:r ", 0, end.start()))
        out.append(document[pos:sep_run_end] + _run(TOC_PROMPT))
        pos = end_run_start
    out.append(document[pos:])
    return "".join(out)


def chapters_md(root: Path) -> tuple[str, list[str]]:
    """Nối 6 chương đã tiền xử lý; trả (Markdown, cảnh báo: ảnh thiếu và ghi chú nháp còn sót)."""
    parts, warnings = [], []
    for path in sorted((root / "docs" / "report").glob("chuong*_draft.md")):
        md, warns = preprocess(path.read_text(encoding="utf-8"), root)
        parts.append(md)
        warnings += warns + [f"ghi chú nháp ({path.name}): {line[:80]}" for line in draft_marks(md)]
    return "\n\n".join(parts), warnings


def build(khung: Path, out: Path, root: Path, pages: dict[str, str] | None = None) -> list[str]:
    """Sinh báo cáo docx từ khung và 6 chương Markdown; khung không bị sửa.

    Args:
        khung: mẫu docx/dotx của khoa (bìa, phần đầu, style, lề trang, đánh số tiêu đề).
        out: file docx ra (ghi đè).
        root: thư mục gốc repo (chứa docs/report/chuong*_draft.md và ảnh).

    Returns:
        Danh sách cảnh báo (ảnh thiếu, ghi chú nháp, thiếu file tài liệu tham khảo).

    Raises:
        ValueError: khung không có tiêu đề cần thay; subprocess.CalledProcessError: pandoc lỗi.
    """
    with zipfile.ZipFile(khung) as z:
        names = z.namelist()
        files = {n: z.read(n) for n in names}
    # Khung là .dotx: đổi loại phần chính để Word mở file ra như docx, không phải template
    files["[Content_Types].xml"] = files["[Content_Types].xml"].replace(
        b"wordprocessingml.template.main+xml", b"wordprocessingml.document.main+xml")
    md, warnings = chapters_md(root)
    part = pandoc_part(md, khung, root)
    part.body = postprocess_body(part.body)
    body = merge_part(files, part, "B")
    document = splice(files["word/document.xml"].decode("utf-8"), FIRST_CHAPTER, "TÀI LIỆU THAM KHẢO", body)

    # Ngắt trang trước "TÀI LIỆU THAM KHẢO" của khung nằm trong đoạn vừa bị thay: gắn lại vào tiêu đề
    start, end = _heading_span(document, "TÀI LIỆU THAM KHẢO")
    if "<w:pageBreakBefore/>" not in document[start:end]:
        document = document[:start] + re.sub(r'(<w:pStyle w:val="Heading1"/>)', r"\1<w:pageBreakBefore/>",
                                             document[start:end], count=1) + document[end:]

    refs = root / "docs" / "report" / "tai_lieu_tham_khao.md"
    if refs.is_file():
        ref_part = pandoc_part(refs.read_text(encoding="utf-8"), khung, root)
        ref_part.body = postprocess_body(ref_part.body).replace('w:val="Nidungvnbn"', 'w:val="Bibliography"')
        ref_body = merge_part(files, ref_part, "R")
        styles = files["word/styles.xml"].decode("utf-8")
        files["word/styles.xml"] = re.sub(r'<w:style [^>]*w:styleId="Bibliography".*?</w:style>', BIBLIOGRAPHY_STYLE,
                                          styles, count=1, flags=re.S).encode("utf-8")
        head_end = _heading_span(document, "TÀI LIỆU THAM KHẢO")[1]
        document = document[:head_end] + ref_body + document[document.rindex("<w:sectPr"):]
    else:
        warnings.append("chưa có docs/report/tai_lieu_tham_khao.md: giữ danh mục cũ của khung")

    if (root / "docs" / "report" / "phan_dau.md").is_file():
        document = fill_front_matter(document, files, khung, root)
    else:
        warnings.append("chưa có docs/report/phan_dau.md: phần đầu giữ chữ mẫu của khung")
    document = caption_lists_by_style(page_breaks_to_before(clear_toc_results(document)))
    document = static_caption_lists(bookmark_captions(document), pages)
    document = _declare_namespaces(document, part.namespaces)
    document = _renumber_drawings(document)
    _drop_unused_images(files, document)
    files["word/document.xml"] = document.encode("utf-8")
    # Word/OnlyOffice hỏi cập nhật mục lục, danh mục khi mở file
    files["docProps/core.xml"] = re.sub(r"(<(dc:creator|cp:lastModifiedBy)>)[^<]*(</\2>)", rf"\g<1>{AUTHORS}\g<3>",
                                        files["docProps/core.xml"].decode("utf-8")).encode("utf-8")
    files["word/settings.xml"] = _set_update_fields(files["word/settings.xml"].decode("utf-8")).encode("utf-8")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in [n for n in names if n in files] + [n for n in files if n not in names]:
            z.writestr(name, files[name])
    return warnings


def render_page_numbers(docx: Path) -> dict[str, str]:
    """Render docx bằng OnlyOffice (topdf.sh) rồi đọc số trang in của mọi chú thích; rỗng nếu thiếu công cụ."""
    import subprocess
    import tempfile

    script = REPORT_DIR.parent / "managements" / "tools" / "topdf.sh"
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "r.pdf"
        try:
            subprocess.run(["bash", str(script), str(docx), str(pdf)], check=True, capture_output=True, timeout=300)
            text = subprocess.run(["pdftotext", str(pdf), "-"], check=True, capture_output=True, text=True).stdout
        except (OSError, subprocess.SubprocessError):
            return {}
    labels = [f"{k} {c}.{n}" for k, c, n in re.findall(r"^\*\*(Hình|Bảng) (\d+)\.(\d+)\.\*\*",
              "\n".join((REPORT_DIR / f"chuong{i}_draft.md").read_text() for i in range(1, 7)), re.M)]
    return caption_pages(text, labels)


def fill_caption_pages(rounds: int = 3) -> list[str]:
    """Điền số trang vào danh mục hình/bảng: danh mục dài hơn chỗ giữ cũ nên build lại tới khi số trang ổn định."""
    pages: dict[str, str] = {}
    for _ in range(rounds):
        new = render_page_numbers(OUT)
        if not new:
            return ["không render được PDF (topdf.sh, pdftotext): danh mục hình/bảng chưa có số trang, F9 sẽ điền"]
        if new == pages:
            return []
        pages = new
        build(KHUNG, OUT, REPORT_DIR.parents[1], pages)
    return [] if render_page_numbers(OUT) == pages else ["số trang danh mục hình/bảng chưa ổn định sau khi build lại"]


def main() -> None:
    """CLI: build báo cáo, in cảnh báo; --strict thoát mã 1 nếu còn cảnh báo."""
    import argparse
    import sys

    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--strict", action="store_true", help="thoát mã 1 nếu còn cảnh báo")
    args = parser.parse_args()
    warnings = build(KHUNG, OUT, REPORT_DIR.parents[1])
    warnings += fill_caption_pages()
    for w in warnings:
        print("CẢNH BÁO:", w)
    print(f"Đã ghi {OUT.relative_to(REPORT_DIR.parents[1])} ({len(warnings)} cảnh báo)")
    if args.strict and warnings:
        sys.exit(1)


if __name__ == "__main__":
    main()
