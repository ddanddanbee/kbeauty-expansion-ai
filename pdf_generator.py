import os
import re
from datetime import datetime

from fpdf import FPDF

from config import REPORT_SECTIONS, PDF_COLORS

FONT_DIR = os.path.join(os.path.dirname(__file__), "assets", "fonts")
FONT_FILE = os.path.join(FONT_DIR, "NotoSansKR-Regular.ttf")


class ReportPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("NotoSans", "", FONT_FILE, uni=True)
        self.set_auto_page_break(auto=True, margin=20)

    def _set_color(self, name: str):
        r, g, b = PDF_COLORS[name]
        self.set_text_color(r, g, b)

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("NotoSans", "", 8)
        self._set_color("pink")
        self.cell(0, 8, "K-Beauty Global Expansion Report", align="R")
        self.ln(4)
        self._set_color("light_gray")
        self.set_draw_color(*PDF_COLORS["light_gray"])
        self.line(10, self.get_y(), self.w - 10, self.get_y())
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font("NotoSans", "", 8)
        self._set_color("dark_gray")
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")


def _render_cover(pdf: ReportPDF, inputs: dict):
    pdf.add_page()
    pdf.ln(50)

    # 타이틀
    pdf.set_font("NotoSans", "", 28)
    pdf._set_color("navy")
    pdf.cell(0, 15, "K-Beauty Global Expansion", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("NotoSans", "", 22)
    pdf._set_color("pink")
    pdf.cell(0, 12, "AI Strategy Report", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(20)

    # 조건 요약 테이블
    pdf.set_font("NotoSans", "", 11)
    pdf._set_color("dark_gray")

    rows = [
        ("Country", inputs["country"]),
        ("Category", inputs["category"]),
        ("Price Segment", inputs["price_segment"]),
        ("Channels", ", ".join(inputs["channels"])),
        ("Brand Type", inputs["brand_type"]),
    ]
    if inputs.get("brand_name"):
        rows.append(("Brand Name", inputs["brand_name"]))

    col_w = [55, 120]
    for label, value in rows:
        pdf.set_font("NotoSans", "", 10)
        pdf._set_color("navy")
        pdf.cell(col_w[0], 9, f"  {label}", border=1)
        pdf._set_color("dark_gray")
        pdf.cell(col_w[1], 9, f"  {value}", border=1, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(20)
    pdf.set_font("NotoSans", "", 10)
    pdf._set_color("dark_gray")
    pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", align="C")


def _render_markdown(pdf: ReportPDF, text: str):
    """경량 마크다운 파서 → PDF 렌더링"""
    lines = text.split("\n")
    in_table = False
    table_rows = []

    for line in lines:
        stripped = line.strip()

        # 빈 줄
        if not stripped:
            if in_table and table_rows:
                _flush_table(pdf, table_rows)
                table_rows = []
                in_table = False
            pdf.ln(3)
            continue

        # 테이블 구분선 (|---|---|)
        if re.match(r"^\|[\s\-:]+\|", stripped):
            in_table = True
            continue

        # 테이블 행
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            table_rows.append(cells)
            in_table = True
            continue

        # 테이블 끝
        if in_table and table_rows:
            _flush_table(pdf, table_rows)
            table_rows = []
            in_table = False

        # ## 헤더
        if stripped.startswith("### "):
            pdf.ln(4)
            pdf.set_font("NotoSans", "", 12)
            pdf._set_color("navy")
            _write_inline(pdf, stripped[4:])
            pdf.ln(6)
        elif stripped.startswith("## "):
            pdf.ln(5)
            pdf.set_font("NotoSans", "", 14)
            pdf._set_color("navy")
            _write_inline(pdf, stripped[3:])
            pdf.ln(7)
        elif stripped.startswith("# "):
            pdf.ln(6)
            pdf.set_font("NotoSans", "", 16)
            pdf._set_color("navy")
            _write_inline(pdf, stripped[2:])
            pdf.ln(8)
        # 불릿
        elif stripped.startswith(("- ", "* ", "• ")):
            pdf.set_font("NotoSans", "", 10)
            pdf._set_color("dark_gray")
            pdf.cell(8)
            _write_inline(pdf, f"\u2022  {stripped[2:]}", multi=True, indent=8)
            pdf.ln(2)
        # 넘버링
        elif re.match(r"^\d+\.\s", stripped):
            pdf.set_font("NotoSans", "", 10)
            pdf._set_color("dark_gray")
            pdf.cell(4)
            _write_inline(pdf, stripped, multi=True, indent=4)
            pdf.ln(2)
        # 일반 텍스트
        else:
            pdf.set_font("NotoSans", "", 10)
            pdf._set_color("dark_gray")
            _write_inline(pdf, stripped, multi=True)
            pdf.ln(2)

    # 남은 테이블 flush
    if table_rows:
        _flush_table(pdf, table_rows)


def _write_inline(pdf: ReportPDF, text: str, multi: bool = False, indent: int = 0):
    """**bold** 마크다운을 처리하여 출력"""
    parts = re.split(r"(\*\*.*?\*\*)", text)
    if multi:
        # multi_cell 대체: 단순 write로 줄바꿈 처리
        for part in parts:
            if part.startswith("**") and part.endswith("**"):
                pdf.set_font("NotoSans", "", 10)
                pdf.write(6, part[2:-2])
            else:
                pdf.set_font("NotoSans", "", 10)
                pdf.write(6, part)
        pdf.ln(4)
    else:
        for part in parts:
            if part.startswith("**") and part.endswith("**"):
                pdf.set_font("NotoSans", "", pdf.font_size_pt)
                pdf.write(6, part[2:-2])
            else:
                pdf.set_font("NotoSans", "", pdf.font_size_pt)
                pdf.write(6, part)
        pdf.ln(4)


def _flush_table(pdf: ReportPDF, rows: list):
    """테이블 행들을 PDF 테이블로 렌더링"""
    if not rows:
        return

    pdf.ln(3)
    num_cols = len(rows[0])
    available_w = pdf.w - 20  # 좌우 마진
    col_w = available_w / num_cols

    for i, row in enumerate(rows):
        is_header = (i == 0)
        if is_header:
            pdf.set_font("NotoSans", "", 9)
            pdf._set_color("white")
            pdf.set_fill_color(*PDF_COLORS["navy"])
        else:
            pdf.set_font("NotoSans", "", 9)
            pdf._set_color("dark_gray")
            if i % 2 == 0:
                pdf.set_fill_color(*PDF_COLORS["light_gray"])
            else:
                pdf.set_fill_color(255, 255, 255)

        for j, cell in enumerate(row):
            if j >= num_cols:
                break
            w = col_w
            pdf.cell(w, 7, f" {cell[:30]}", border=0, fill=True)
        pdf.ln()

    pdf.ln(3)


def _render_section(pdf: ReportPDF, section_num: int, title: str, content: str):
    pdf.add_page()

    # 섹션 번호 + 제목
    pdf.set_font("NotoSans", "", 18)
    pdf._set_color("pink")
    pdf.cell(12, 12, str(section_num))
    pdf._set_color("navy")
    pdf.set_font("NotoSans", "", 18)
    pdf.cell(0, 12, title, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # 구분선
    pdf.set_draw_color(*PDF_COLORS["pink"])
    pdf.set_line_width(0.5)
    pdf.line(10, pdf.get_y(), 80, pdf.get_y())
    pdf.ln(8)

    # 본문
    _render_markdown(pdf, content)


def _render_disclaimer(pdf: ReportPDF):
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("NotoSans", "", 12)
    pdf._set_color("navy")
    pdf.cell(0, 10, "Disclaimer", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    pdf.set_font("NotoSans", "", 10)
    pdf._set_color("dark_gray")
    disclaimer = (
        "이 리포트는 AI(OpenAI GPT)가 생성한 분석 자료입니다. "
        "포함된 데이터, 수치, 전략은 공개된 산업 벤치마크 및 AI 추정치에 기반하며, "
        "실제 비즈니스 의사결정에는 추가적인 시장 조사 및 전문가 검증이 필요합니다. "
        "본 자료는 참고 목적으로만 사용하시기 바랍니다."
    )
    pdf.multi_cell(0, 7, disclaimer, align="C")
    pdf.ln(10)
    pdf.set_font("NotoSans", "", 9)
    pdf.cell(0, 8, "Powered by Global K-Beauty Expansion AI", align="C")


def create_report_pdf(inputs: dict, sections: dict) -> bytes:
    pdf = ReportPDF()
    pdf.alias_nb_pages()

    _render_cover(pdf, inputs)

    for num, title in REPORT_SECTIONS.items():
        content = sections.get(num, "내용을 생성하지 못했습니다.")
        _render_section(pdf, num, title, content)

    _render_disclaimer(pdf)

    return bytes(pdf.output())
