"""Sinh poster khổ A1 tinh gọn, thoáng mắt cho đề tài ĐA127 theo mẫu Khoa CNTT (TDTU).

Thiết kế ưu tiên khả năng đọc từ khoảng cách 1,5 - 2,5 m tại buổi bảo vệ:
- Nền trắng mở theo đúng mẫu Khoa (bỏ các khung hộp lồng nhau gây rối mắt).
- Tiêu đề mục 25,5 pt, thân bài 18 - 21 pt, bảng số liệu 17,5 pt, chỉ số KPI 28,5 pt.
- Giữ ~310 từ cô đọng cùng 3 hình trực quan lớn (Giao diện, Đồ thị tác tử, Biểu đồ RQ4) và 1 bảng tổng hợp.

Chạy từ thư mục gốc repo:
    python docs/poster/build_poster.py
"""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
import pptx
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Cm, Pt
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = (
    ROOT
    / "docs"
    / "report"
    / "HƯỚNG DẪN BÁO CÁO"
    / "3. Template báo cáo"
    / "DỰ ÁN CNTT"
    / "Mẫu_poster dự án CNTT.pptx"
)
OUT_PPTX = Path(__file__).resolve().parent / "Poster_DA127_52300098_52300106.pptx"
REPO_URL = "https://github.com/TheDestoroyah/vn-legal-qa"

# Bảng màu tinh gọn, độ tương phản cao, ăn khớp khung tím than - vàng đồng của Khoa CNTT
COL_NAVY = RGBColor(0x1B, 0x36, 0x5D)       # Xanh navy đậm cho tiêu đề mục & điểm nhấn chính
COL_BLUE = RGBColor(0x1E, 0x4E, 0x8C)       # Xanh lam viền nhãn công nghệ
COL_GOLD = RGBColor(0xD9, 0x77, 0x06)       # Vàng đồng nhấn gạch đầu tiêu đề
COL_GREEN = RGBColor(0x15, 0x80, 0x3D)      # Xanh lục chỉ số đạt chuẩn / đúng phiên bản
COL_GREEN_BG = RGBColor(0xEC, 0xFD, 0xF5)   # Nền xanh lục rất dịu
COL_RED = RGBColor(0xB9, 0x1C, 0x1C)        # Đỏ cảnh báo sai phiên bản
COL_SOFT_BG = RGBColor(0xF8, 0xFA, 0xFC)    # Nền xám băng cực nhẹ cho dải KPI
COL_TAG_BG = RGBColor(0xEF, 0xF6, 0xFF)     # Nền nhãn công nghệ
COL_BORDER = RGBColor(0xCB, 0xD5, 0xE1)     # Đường kẻ phân tách mảnh
COL_TEXT = RGBColor(0x1E, 0x29, 0x3B)       # Chữ chính
COL_MUTED = RGBColor(0x47, 0x55, 0x69)      # Chữ chú thích
COL_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COL_CREAM = RGBColor(0xFD, 0xE6, 0x8A)      # Vàng kem sáng trên nền tối phần đầu

FONT_REG = "SVN-Gilroy"
FONT_SEMI = "SVN-Gilroy SemiBold"
FONT_XBOLD = "SVN-Gilroy XBold"


def make_qr_png(url: str, box_px: int = 16, border: int = 2) -> BytesIO:
    """Sinh ảnh PNG mã QR chuẩn ISO/IEC 18004 (Version 3-L, 29x29)."""
    payload = url.encode("utf-8")
    if len(payload) > 53:
        raise ValueError("QR Version 3-L chỉ hỗ trợ tối đa 53 byte.")

    bits: list[int] = [0, 1, 0, 0]
    bits.extend((len(payload) >> i) & 1 for i in range(7, -1, -1))
    for b in payload:
        bits.extend((b >> i) & 1 for i in range(7, -1, -1))
    bits.extend([0] * min(4, 55 * 8 - len(bits)))
    while len(bits) % 8 != 0:
        bits.append(0)
    data = [sum(bits[i + j] << (7 - j) for j in range(8)) for i in range(0, len(bits), 8)]
    pads = [0xEC, 0x11]
    while len(data) < 55:
        data.append(pads[(len(data) - len(payload) - 2) % 2])

    exp = [0] * 512
    log = [0] * 256
    v = 1
    for i in range(255):
        exp[i] = v
        log[v] = i
        v <<= 1
        if v & 0x100:
            v ^= 0x11D
    for i in range(255, 512):
        exp[i] = exp[i - 255]

    def gf_mul(a: int, b: int) -> int:
        return 0 if (a == 0 or b == 0) else exp[log[a] + log[b]]

    gen = [1]
    for i in range(15):
        nxt = [0] * (len(gen) + 1)
        for j, c in enumerate(gen):
            nxt[j] ^= c
            nxt[j + 1] ^= gf_mul(c, exp[i])
        gen = nxt

    rem = [0] * 15
    for b in data:
        factor = b ^ rem.pop(0)
        rem.append(0)
        for j in range(15):
            rem[j] ^= gf_mul(gen[j + 1], factor)

    codewords = data + rem
    cw_bits = [(cw >> i) & 1 for cw in codewords for i in range(7, -1, -1)] + [0] * 7

    n = 29
    mat: list[list[int | None]] = [[None] * n for _ in range(n)]
    reserved = [[False] * n for _ in range(n)]

    def set_mod(r: int, c: int, val: int) -> None:
        if 0 <= r < n and 0 <= c < n:
            mat[r][c] = val
            reserved[r][c] = True

    def place_finder(r0: int, c0: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                rr, cc = r0 + dr, c0 + dc
                if 0 <= rr < n and 0 <= cc < n:
                    in_outer = 0 <= dr <= 6 and 0 <= dc <= 6
                    on_ring = dr in (0, 6) or dc in (0, 6)
                    in_core = 2 <= dr <= 4 and 2 <= dc <= 4
                    set_mod(rr, cc, 1 if (in_outer and (on_ring or in_core)) else 0)

    place_finder(0, 0)
    place_finder(0, n - 7)
    place_finder(n - 7, 0)

    for dr in range(-2, 3):
        for dc in range(-2, 3):
            set_mod(22 + dr, 22 + dc, 1 if (max(abs(dr), abs(dc)) in (0, 2)) else 0)

    for i in range(8, n - 8):
        if not reserved[6][i]:
            set_mod(6, i, 1 if i % 2 == 0 else 0)
        if not reserved[i][6]:
            set_mod(i, 6, 1 if i % 2 == 0 else 0)

    set_mod(21, 8, 1)
    fmt_tl = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
              (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
    fmt_tr_bl = [(28, 8), (27, 8), (26, 8), (25, 8), (24, 8), (23, 8), (22, 8),
                 (8, 21), (8, 22), (8, 23), (8, 24), (8, 25), (8, 26), (8, 27), (8, 28)]
    for r, c in fmt_tl + fmt_tr_bl:
        reserved[r][c] = True

    bit_idx = 0
    upward = True
    col = n - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(n - 1, -1, -1) if upward else range(n)
        for r in rows:
            for c in (col, col - 1):
                if not reserved[r][c]:
                    b = cw_bits[bit_idx]
                    bit_idx += 1
                    if (r + c) % 2 == 0:
                        b ^= 1
                    mat[r][c] = b
        upward = not upward
        col -= 2

    fmt_data = (0b01 << 3) | 0b000
    rem_bch = fmt_data << 10
    for i in range(14, 9, -1):
        if (rem_bch >> i) & 1:
            rem_bch ^= 0x537 << (i - 10)
    fmt_word = ((fmt_data << 10) | rem_bch) ^ 0x5412
    for i in range(15):
        bit = (fmt_word >> (14 - i)) & 1
        r1, c1 = fmt_tl[i]
        r2, c2 = fmt_tr_bl[i]
        mat[r1][c1] = bit
        mat[r2][c2] = bit

    total_px = (n + 2 * border) * box_px
    img = Image.new("RGB", (total_px, total_px), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    navy_px = (27, 54, 93)
    for r in range(n):
        for c in range(n):
            if mat[r][c]:
                x0 = (c + border) * box_px
                y0 = (r + border) * box_px
                draw.rectangle([x0, y0, x0 + box_px - 1, y0 + box_px - 1], fill=navy_px)

    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def crop_image_bytes(rel_path: str, top_px: int = 0, bottom_px: int | None = None,
                     left_px: int = 0, right_px: int | None = None) -> tuple[BytesIO, float]:
    """Cắt bỏ phần lề/tiêu đề thừa của ảnh để nhúng trực tiếp vào poster kèm tỷ lệ rộng/cao."""
    img = Image.open(ROOT / rel_path)
    w, h = img.size
    cropped = img.crop((left_px, top_px, right_px or w, bottom_px or h))
    cw, ch = cropped.size
    buf = BytesIO()
    cropped.save(buf, format="PNG")
    buf.seek(0)
    return buf, cw / ch


def set_superscript(run: pptx.text.text._Run, baseline: int = 32000) -> None:
    """Thiết lập chỉ số trên (superscript) trong OOXML cho run văn bản."""
    rPr = run._r.get_or_add_rPr()
    rPr.set("baseline", str(baseline))


def style_run(run: pptx.text.text._Run, text: str, size: float, *,
              font: str = FONT_REG, bold: bool = False, italic: bool = False,
              color: RGBColor = COL_TEXT, sup: bool = False) -> None:
    """Gán nội dung và định dạng phông chữ cho run."""
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    if sup:
        set_superscript(run)


def add_box(slide: pptx.slide.Slide, x_cm: float, y_cm: float, w_cm: float, h_cm: float, *,
            fill: RGBColor = COL_SOFT_BG, border: RGBColor | None = COL_BORDER,
            border_pt: float = 1.0, radius: float = 0.04, rect: bool = False):
    """Tạo khối nền nhẹ hoặc đường kẻ mảnh không đổ bóng."""
    shape_type = MSO_SHAPE.RECTANGLE if rect else MSO_SHAPE.ROUNDED_RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Cm(x_cm), Cm(y_cm), Cm(w_cm), Cm(h_cm))
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = border
        sh.line.width = Pt(border_pt)
    if not rect and len(sh.adjustments) > 0:
        sh.adjustments[0] = radius
    return sh


def add_textbox(slide: pptx.slide.Slide, x_cm: float, y_cm: float, w_cm: float, h_cm: float, *,
                valign: MSO_ANCHOR = MSO_ANCHOR.TOP):
    """Tạo hộp văn bản không lề thừa."""
    tb = slide.shapes.add_textbox(Cm(x_cm), Cm(y_cm), Cm(w_cm), Cm(h_cm))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Cm(0)
    tf.margin_right = Cm(0)
    tf.margin_top = Cm(0)
    tf.margin_bottom = Cm(0)
    tf.vertical_anchor = valign
    return tf


def add_heading(slide: pptx.slide.Slide, x_cm: float, y_cm: float, w_cm: float, title: str) -> float:
    """Tạo tiêu đề mục lớn (25,5 pt) thoáng mắt trực tiếp trên nền trắng kèm vạch nhấn vàng đồng."""
    add_box(slide, x_cm, y_cm + 0.08, 0.24, 0.88, fill=COL_GOLD, border=None, rect=True)
    tf = add_textbox(slide, x_cm + 0.50, y_cm, w_cm - 0.50, 1.05, valign=MSO_ANCHOR.MIDDLE)
    style_run(tf.paragraphs[0].add_run(), title, 25.5, font=FONT_XBOLD, bold=True, color=COL_NAVY)
    add_box(slide, x_cm, y_cm + 1.12, w_cm, 0.04, fill=COL_BORDER, border=None, rect=True)
    return y_cm + 1.42


def set_cell_border(cell, color_hex: str = "CBD5E1", width_emu: int = 9525) -> None:
    """Thiết lập đường viền mảnh cho ô bảng."""
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(qn(f"a:{edge}"))
        if old is not None:
            tcPr.remove(old)
        ln = OxmlElement(f"a:{edge}")
        ln.set("w", str(width_emu))
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        solid = OxmlElement("a:solidFill")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", color_hex)
        solid.append(srgb)
        ln.append(solid)
        tcPr.append(ln)


def add_clean_table(slide: pptx.slide.Slide, x_cm: float, y_cm: float, col_widths_cm: list[float],
                    row_h_cm: float, headers: list[str], rows: list[list[str]], *,
                    highlight_row: int = 0, font_size: float = 17.5):
    """Dựng bảng số liệu chữ lớn, thoáng dòng, dễ đọc từ xa."""
    n_rows = len(rows) + 1
    n_cols = len(headers)
    gf = slide.shapes.add_table(
        n_rows, n_cols, Cm(x_cm), Cm(y_cm), Cm(sum(col_widths_cm)), Cm(row_h_cm * n_rows)
    )
    tbl = gf.table
    for ci, cw in enumerate(col_widths_cm):
        tbl.columns[ci].width = Cm(cw)

    for ri in range(n_rows):
        tbl.rows[ri].height = Cm(row_h_cm)
        is_hdr = ri == 0
        is_hi = (ri - 1) == highlight_row
        vals = headers if is_hdr else rows[ri - 1]
        for ci, val in enumerate(vals):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Cm(0.22)
            cell.margin_right = Cm(0.22)
            cell.margin_top = Cm(0.08)
            cell.margin_bottom = Cm(0.08)
            cell.fill.solid()
            if is_hdr:
                cell.fill.fore_color.rgb = COL_NAVY
            elif is_hi:
                cell.fill.fore_color.rgb = COL_GREEN_BG
            else:
                cell.fill.fore_color.rgb = COL_WHITE if ri % 2 == 1 else COL_SOFT_BG
            set_cell_border(cell, "94A3B8" if is_hdr else "CBD5E1")

            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
            c_txt = COL_WHITE if is_hdr else (COL_GREEN if is_hi else COL_TEXT)
            style_run(
                p.add_run(),
                val,
                font_size,
                font=FONT_SEMI if (is_hdr or is_hi) else FONT_REG,
                bold=(is_hdr or is_hi),
                color=c_txt,
            )
    return gf


def clean_template_slide(prs: pptx.presentation.Presentation) -> pptx.slide.Slide:
    """Xóa toàn bộ shape mẫu và ảnh thừa trên slide mẫu, giữ nguyên ảnh nền và phông nhúng."""
    slide = prs.slides[0]
    for sh in list(slide.shapes):
        sp = sh._element
        sp.getparent().remove(sp)

    bg_blip = slide._element.find(".//" + qn("a:blip"))
    bg_rid = bg_blip.get(qn("r:embed")) if bg_blip is not None else None
    for r_id, rel in list(slide.part.rels.items()):
        if "image" in rel.reltype and r_id != bg_rid:
            slide.part.rels.pop(r_id)

    if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
        slide.notes_slide.notes_text_frame.text = ""
    return slide


def build_poster(out_path: Path = OUT_PPTX) -> Path:
    """Dựng poster khổ A1 phiên bản thoáng mắt, chữ lớn."""
    prs = pptx.Presentation(str(TEMPLATE))
    slide = clean_template_slide(prs)

    # =========================================================================
    # PHẦN ĐẦU POSTER (Giữ bố cục chuẩn của Khoa CNTT)
    # =========================================================================
    tf_course = add_textbox(slide, 3.42, 2.35, 36.0, 1.95, valign=MSO_ANCHOR.MIDDLE)
    style_run(tf_course.paragraphs[0].add_run(), "DỰ ÁN CÔNG NGHỆ THÔNG TIN", 46,
              font=FONT_XBOLD, bold=True, color=COL_WHITE)

    tf_year = add_textbox(slide, 3.42, 4.55, 36.0, 1.55, valign=MSO_ANCHOR.MIDDLE)
    style_run(tf_year.paragraphs[0].add_run(), "Năm triển khai: 2026  ·  Mã đề tài: ĐA127", 31,
              font=FONT_SEMI, italic=True, color=COL_CREAM)

    tf_title = add_textbox(slide, 3.42, 6.65, 42.30, 6.20, valign=MSO_ANCHOR.MIDDLE)
    p_title = tf_title.paragraphs[0]
    p_title.line_spacing = 1.14
    style_run(p_title.add_run(), "Đề tài: ", 32, font=FONT_XBOLD, bold=True, color=COL_CREAM)
    # xuống dòng chủ động sau "Agentic-RAG": để tự ngắt thì PowerPoint bẻ ở dấu gạch nối
    style_run(p_title.add_run(), "Phát triển hệ thống hỏi đáp pháp luật Việt Nam dựa trên Agentic-RAG",
              32, font=FONT_SEMI, bold=True, color=COL_WHITE)
    p_title.add_line_break()
    style_run(p_title.add_run(), "với truy xuất căn cứ theo hiệu lực và kiểm chứng trích dẫn",
              32, font=FONT_SEMI, bold=True, color=COL_WHITE)

    tf_authors = add_textbox(slide, 3.42, 13.45, 42.50, 1.85, valign=MSO_ANCHOR.MIDDLE)
    p_auth = tf_authors.paragraphs[0]
    style_run(p_auth.add_run(), "Phạm Huỳnh Quốc Đạt", 32, italic=True, color=COL_WHITE)
    style_run(p_auth.add_run(), "1", 32, italic=True, color=COL_CREAM, sup=True)
    style_run(p_auth.add_run(), ", Hoàng Sinh Hùng", 32, italic=True, color=COL_WHITE)
    style_run(p_auth.add_run(), "1", 32, italic=True, color=COL_CREAM, sup=True)
    style_run(p_auth.add_run(), ", PGS.TS. Lê Anh Cường", 32, italic=True, color=COL_WHITE)
    style_run(p_auth.add_run(), "*", 32, italic=True, color=COL_CREAM, sup=True)

    tf_aff = add_textbox(slide, 3.42, 15.85, 43.00, 1.35, valign=MSO_ANCHOR.MIDDLE)
    p_aff = tf_aff.paragraphs[0]
    style_run(p_aff.add_run(), "1", 23, italic=True, color=COL_CREAM, sup=True)
    style_run(p_aff.add_run(), "Sinh viên ngành Khoa học Máy tính (52300098 – 52300106),   ",
              23, italic=True, color=COL_WHITE)
    style_run(p_aff.add_run(), "*", 23, italic=True, color=COL_CREAM, sup=True)
    style_run(p_aff.add_run(), "GVHD Khoa Công nghệ Thông tin", 23, italic=True, color=COL_WHITE)

    slide.shapes.add_picture(make_qr_png(REPO_URL), Cm(47.68), Cm(9.58), width=Cm(7.80), height=Cm(7.80))

    # =========================================================================
    # VÙNG TRẮNG TRUNG TÂM (Lề thoáng 1,35 cm: x = 5,56 .. 53,76 cm, tổng rộng 48,20 cm)
    # =========================================================================
    X_L = 5.56
    COL_W = 23.20
    X_R = 5.56 + COL_W + 1.80  # Khoảng trắng giữa 2 cột rộng 1,80 cm
    FULL_W = 48.20

    # -------------------------------------------------------------------------
    # TẦNG 1 (y = 21,95 -> 35,90 cm): TÓM TẮT ĐỀ TÀI  |  GIAO DIỆN HỆ THỐNG
    # -------------------------------------------------------------------------
    y1 = 21.95
    cy_l1 = add_heading(slide, X_L, y1, COL_W, "TÓM TẮT & MỤC TIÊU")

    tf_abs = add_textbox(slide, X_L, cy_l1 + 0.15, COL_W, 7.60)
    p_a1 = tf_abs.paragraphs[0]
    p_a1.alignment = PP_ALIGN.JUSTIFY
    p_a1.line_spacing = 1.26
    style_run(
        p_a1.add_run(),
        "Mô hình ngôn ngữ lớn dễ trích sai điều khoản hoặc áp dụng văn bản hết hiệu lực "
        "tại thời điểm xảy ra sự việc. Đề tài xây dựng hệ thống hỏi đáp pháp luật Việt Nam dựa trên ",
        20.0,
    )
    style_run(p_a1.add_run(), "Agentic-RAG", 20.0, font=FONT_SEMI, bold=True, color=COL_NAVY)
    style_run(p_a1.add_run(), " trên ", 20.0)
    style_run(p_a1.add_run(), "5 văn bản luật", 20.0, font=FONT_SEMI, bold=True, color=COL_NAVY)
    style_run(
        p_a1.add_run(),
        " (BLDS 2015, BLLĐ 2012 hết hiệu lực, BLLĐ 2019, LDN 2020, LTM 2005), tập trung vào "
        "lọc căn cứ theo ngày sự việc và kiểm chứng trích dẫn tới từng Khoản. ",
        20.0,
    )
    style_run(p_a1.add_run(), "Điểm mới: ", 20.0, font=FONT_SEMI, bold=True, color=COL_NAVY)
    style_run(p_a1.add_run(), "chọn phiên bản luật theo ngày sự việc và đo riêng từng thành phần tác tử.", 20.0)

    # Ví dụ ngắn gọn BLLĐ 2012 vs 2019 ngay dưới phần tóm tắt
    ex_box_y = cy_l1 + 8.00
    add_box(slide, X_L, ex_box_y, COL_W, 4.70, fill=COL_SOFT_BG, border=COL_BORDER, border_pt=1.0, radius=0.05)
    add_box(slide, X_L, ex_box_y, 0.22, 4.70, fill=COL_NAVY, border=None, rect=True)
    tf_ex = add_textbox(slide, X_L + 0.55, ex_box_y + 0.24, COL_W - 0.85, 4.22, valign=MSO_ANCHOR.MIDDLE)
    pe0 = tf_ex.paragraphs[0]
    style_run(pe0.add_run(), "Ví dụ sự việc tháng 05/2020 (hợp đồng mùa vụ 6 tháng):", 18.2,
              font=FONT_SEMI, bold=True, color=COL_NAVY)
    pe1 = tf_ex.add_paragraph()
    pe1.space_before = Pt(5)
    style_run(pe1.add_run(), "• Lọc ngày sự việc (Đúng): ", 17.8, font=FONT_SEMI, bold=True, color=COL_GREEN)
    style_run(pe1.add_run(), "Áp dụng BLLĐ 2012, Điều 22 (còn hiệu lực năm 2020).", 17.8)
    pe2 = tf_ex.add_paragraph()
    pe2.space_before = Pt(4)
    style_run(pe2.add_run(), "• Chỉ lấy luật hiện hành (Sai): ", 17.8, font=FONT_SEMI, bold=True, color=COL_RED)
    style_run(pe2.add_run(), "Áp dụng nhầm BLLĐ 2019, Điều 20 (từ 01/01/2021).", 17.8)

    # Cột phải Tầng 1: Ảnh giao diện lớn, sắc nét
    cy_r1 = add_heading(slide, X_R, y1, COL_W, "GIAO DIỆN ĐỐI CHIẾU CĂN CỨ")
    ui_h = 12.15
    ui_w = ui_h * 1.60  # 19,44 cm
    ui_x = X_R + (COL_W - ui_w) / 2
    add_box(slide, ui_x - 0.10, cy_r1 + 0.12, ui_w + 0.20, ui_h + 0.20,
            fill=COL_WHITE, border=COL_BORDER, border_pt=1.0, rect=True)
    slide.shapes.add_picture(
        str(ROOT / "assets" / "screenshots_nicegui" / "nicegui_02_answered_citations.png"),
        Cm(ui_x),
        Cm(cy_r1 + 0.22),
        width=Cm(ui_w),
        height=Cm(ui_h),
    )

    # -------------------------------------------------------------------------
    # DẢI SỐ LIỆU TRUNG TÂM (y = 36,65 -> 39,95 cm, h = 3,30 cm)
    # -------------------------------------------------------------------------
    y_kpi = 36.65
    kpis = [
        ("4.853 Khoản", "1.693 Điều từ 5 bộ luật, luật", COL_NAVY),
        ("0,844  Hit@5", "Truy xuất lai (chỉ tiêu ≥ 0,80)", COL_GREEN),
        ("0,870  Citation P", "Độ chính xác trích dẫn (≥ 0,85)", COL_GREEN),
        ("96 / 97  bị chặn", "Trích dẫn sai cố ý chèn vào", COL_GOLD),
    ]
    kgap = 0.70
    kw = (FULL_W - 3 * kgap) / 4
    for idx, (k_val, k_lbl, k_col) in enumerate(kpis):
        kx = X_L + idx * (kw + kgap)
        add_box(slide, kx, y_kpi, kw, 3.25, fill=COL_SOFT_BG, border=COL_BORDER, border_pt=1.0, radius=0.08)
        add_box(slide, kx, y_kpi, kw, 0.16, fill=k_col, border=None, rect=True)
        ktf = add_textbox(slide, kx + 0.25, y_kpi + 0.28, kw - 0.50, 2.75, valign=MSO_ANCHOR.MIDDLE)
        kp1 = ktf.paragraphs[0]
        kp1.alignment = PP_ALIGN.CENTER
        style_run(kp1.add_run(), k_val, 28.5, font=FONT_XBOLD, bold=True, color=k_col)
        kp2 = ktf.add_paragraph()
        kp2.alignment = PP_ALIGN.CENTER
        kp2.space_before = Pt(4)
        style_run(kp2.add_run(), k_lbl, 16.5, color=COL_MUTED)

    # -------------------------------------------------------------------------
    # TẦNG 2 (y = 40,85 -> 56,55 cm): PHƯƠNG PHÁP & CÔNG NGHỆ  |  LUỒNG TÁC TỬ
    # -------------------------------------------------------------------------
    y2 = 40.85
    cy_l2 = add_heading(slide, X_L, y2, COL_W, "PHƯƠNG PHÁP & CÔNG NGHỆ")

    steps = [
        ("1. Phân đoạn gắn hiệu lực: ", "Tách cấu trúc Chương – Điều – Khoản, gắn khoảng ngày hiệu lực cho từng đoạn."),
        ("2. Truy xuất lai trên CPU: ", "Kết hợp BM25 và vector BGE-M3 (ChromaDB), gộp RRF và xếp hạng lại bằng cross-encoder."),
        ("3. Tác tử LangGraph 7 nút: ", "Định tuyến câu hỏi, trích ngày sự việc, đánh giá bằng chứng và sinh câu trả lời bằng Gemini."),
        ("4. Kiểm chứng 2 lớp: ", "Regex gỡ mã ngoài ngữ cảnh; LLM kiểm từng cặp (câu, Khoản) trước khi trả kết quả."),
    ]
    tf_steps = add_textbox(slide, X_L, cy_l2 + 0.15, COL_W, 11.40)
    for si, (sh_txt, sd_txt) in enumerate(steps):
        p = tf_steps.paragraphs[0] if si == 0 else tf_steps.add_paragraph()
        if si > 0:
            p.space_before = Pt(9)
        p.line_spacing = 1.20
        style_run(p.add_run(), sh_txt, 19.5, font=FONT_SEMI, bold=True, color=COL_NAVY)
        style_run(p.add_run(), sd_txt, 19.5, color=COL_TEXT)

    # Hàng nhãn công nghệ thoáng rộng
    tags = ["Python", "LangGraph", "BGE-M3", "ChromaDB", "FastAPI", "NiceGUI", "Docker"]
    t_gap = 0.28
    t_w = (COL_W - (len(tags) - 1) * t_gap) / len(tags)
    tag_y = cy_l2 + 12.15
    for ti, t_label in enumerate(tags):
        tx = X_L + ti * (t_w + t_gap)
        tbox = add_box(slide, tx, tag_y, t_w, 1.05, fill=COL_TAG_BG, border=COL_BLUE, border_pt=0.9, radius=0.25)
        ttf = tbox.text_frame
        ttf.margin_left = ttf.margin_right = ttf.margin_top = ttf.margin_bottom = Cm(0)
        ttf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tp = ttf.paragraphs[0]
        tp.alignment = PP_ALIGN.CENTER
        style_run(tp.add_run(), t_label, 15.0, font=FONT_SEMI, bold=True, color=COL_NAVY)

    # Cột phải Tầng 2: Đồ thị tác tử LangGraph
    cy_r2 = add_heading(slide, X_R, y2, COL_W, "ĐỒ THỊ TÁC TỬ AGENTIC-RAG")
    ag_buf, ag_ratio = crop_image_bytes("assets/diagrams/agent_graph.png", top_px=195, bottom_px=1680)
    ag_w = COL_W
    ag_h = ag_w / ag_ratio  # ~10,52 cm
    add_box(slide, X_R - 0.08, cy_r2 + 0.35, ag_w + 0.16, ag_h + 0.16,
            fill=COL_WHITE, border=COL_BORDER, border_pt=0.9, rect=True)
    slide.shapes.add_picture(ag_buf, Cm(X_R), Cm(cy_r2 + 0.43), width=Cm(ag_w), height=Cm(ag_h))

    tf_ag_note = add_textbox(slide, X_R, cy_r2 + ag_h + 0.85, COL_W, 1.80)
    pan = tf_ag_note.paragraphs[0]
    pan.alignment = PP_ALIGN.CENTER
    pan.line_spacing = 1.20
    style_run(
        pan.add_run(),
        "Cùng một đồ thị phục vụ 5 cấu hình thực nghiệm; câu ngoài phạm vi hoặc thiếu căn cứ được từ chối minh bạch.",
        17.5,
        italic=True,
        color=COL_MUTED,
    )

    # -------------------------------------------------------------------------
    # TẦNG 3 (y = 57,35 -> 75,35 cm): KẾT QUẢ THỰC NGHIỆM (RQ3)  |  HIỆU LỰC THỜI GIAN (RQ4)
    # -------------------------------------------------------------------------
    y3 = 57.35
    cy_l3 = add_heading(slide, X_L, y3, COL_W, "ĐÁNH GIÁ TÁC TỬ (209 CÂU)")

    tf_rq3_sub = add_textbox(slide, X_L, cy_l3 + 0.05, COL_W, 0.90, valign=MSO_ANCHOR.MIDDLE)
    ps3 = tf_rq3_sub.paragraphs[0]
    style_run(
        ps3.add_run(),
        "Đối chiếu 5 cấu hình tác tử (* = lệch có ý nghĩa thống kê bootstrap 95% so với full):",
        17.2,
        color=COL_MUTED,
    )

    add_clean_table(
        slide,
        X_L,
        cy_l3 + 1.12,
        [6.80, 4.10, 3.80, 4.50, 4.00],
        1.18,
        ["Cấu hình", "Citation P", "Citation R", "Đúng phiên bản (32)", "Correctness (132)"],
        [
            ["full (Đầy đủ)", "0,870", "0,825", "0,750", "0,871"],
            ["baseline (RAG)", "0,795*", "0,810", "0,500*", "0,826"],
            ["no_router", "0,833", "0,791", "0,500*", "0,830"],
            ["no_verify", "0,859*", "0,859*", "0,750", "0,867"],
            ["no_grading", "0,868", "0,810", "0,750", "0,871"],
        ],
        highlight_row=0,
        font_size=17.5,
    )

    # Kết luận ngắn gọn ngay dưới bảng
    tf_conc = add_textbox(slide, X_L, cy_l3 + 8.85, COL_W, 6.80)
    conc_items = [
        ("Kết luận: ", "router tăng đúng phiên bản 0,250*; verify đổi recall lấy precision; grade chưa có lợi ích đo được."),
        ("Tập giữ riêng 30 câu: ", "soạn sau khi chốt prompt, Citation P = 0,978."),
        ("Hạn chế: ", "prompt chỉnh trên tập kiểm thử, bộ chấm tự động dễ dãi, cỡ mẫu nhỏ."),
        ("Đóng gói: ", "Docker Compose (api, ui), 393 kiểm thử tự động đạt."),
        ("Hướng phát triển: ", "thêm Nghị định, Thông tư; quản lý hiệu lực tới cấp Điều, Khoản."),
    ]
    for ci_idx, (c_head, c_body) in enumerate(conc_items):
        p = tf_conc.paragraphs[0] if ci_idx == 0 else tf_conc.add_paragraph()
        if ci_idx > 0:
            p.space_before = Pt(5)
        p.line_spacing = 1.15
        style_run(p.add_run(), "• " + c_head, 17.5, font=FONT_SEMI, bold=True, color=COL_NAVY)
        style_run(p.add_run(), c_body, 17.5, color=COL_TEXT)

    # Cột phải Tầng 3: Biểu đồ RQ4 lớn + nhận xét cô đọng
    cy_r3 = add_heading(slide, X_R, y3, COL_W, "LỌC THEO HIỆU LỰC THỜI GIAN (RQ4)")
    rq4_buf, rq4_ratio = crop_image_bytes("docs/report/figures/rq4.png", top_px=85, bottom_px=780)
    rq4_w = COL_W - 0.60
    rq4_h = rq4_w / rq4_ratio  # ~10,47 cm
    slide.shapes.add_picture(
        rq4_buf,
        Cm(X_R + 0.30),
        Cm(cy_r3 + 0.15),
        width=Cm(rq4_w),
        height=Cm(rq4_h),
    )

    rq4_box_y = cy_r3 + rq4_h + 0.60
    add_box(slide, X_R, rq4_box_y, COL_W, 5.20, fill=COL_GREEN_BG, border=COL_GREEN, border_pt=1.2, radius=0.06)
    tf_rq4 = add_textbox(slide, X_R + 0.55, rq4_box_y + 0.25, COL_W - 1.10, 4.70, valign=MSO_ANCHOR.MIDDLE)
    pr4 = tf_rq4.paragraphs[0]
    pr4.line_spacing = 1.24
    style_run(pr4.add_run(), "Kết luận chính trên 32 câu có mốc thời gian: ", 19.0,
              font=FONT_SEMI, bold=True, color=COL_GREEN)
    style_run(
        pr4.add_run(),
        "Chính sách lọc theo ngày sự việc (event) đạt tỷ lệ đúng phiên bản ",
        19.0,
    )
    style_run(pr4.add_run(), "0,750", 19.5, font=FONT_XBOLD, bold=True, color=COL_GREEN)
    style_run(
        pr4.add_run(),
        ", vượt có ý nghĩa thống kê (+0,312*) so với chỉ dùng văn bản hiện hành (current: 0,438) "
        "và cao hơn không lọc (any: 0,562), nhưng chênh lệch với any chưa có ý nghĩa thống kê.",
        19.0,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return out_path


if __name__ == "__main__":
    import sys

    target = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT_PPTX
    saved = build_poster(target)
    print(f"Đã tạo poster: {saved} ({saved.stat().st_size / (1024 * 1024):.2f} MB)")
