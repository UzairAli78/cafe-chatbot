"""Generates the printable Feane Cafe menu as a styled PDF."""

from fpdf import FPDF
from fpdf.enums import XPos, YPos

# ── Palette (mirrors the app theme) ───────────────────────────
CREAM = (250, 246, 238)
DARK = (30, 16, 5)
GOLD = (200, 134, 10)
BROWN = (139, 90, 0)
INK = (58, 40, 22)
MUTED = (140, 118, 96)

PAGE_W = 210
MARGIN = 18
CONTENT_W = PAGE_W - 2 * MARGIN

SECTIONS = [
    ("hot_drinks", "Hot Drinks", "Pulled fresh, served warm"),
    ("cold_drinks", "Cold Drinks", "Chilled, brewed slow"),
    ("food", "Kitchen", "Baked and made to order"),
]


def clean(text) -> str:
    """fpdf2 core fonts are latin-1 only — drop anything they cannot encode."""
    return str(text).encode("latin-1", "ignore").decode("latin-1")


class MenuPDF(FPDF):
    def __init__(self, data):
        super().__init__(format="A4")
        self.data = data
        self.set_auto_page_break(auto=True, margin=26)
        self.set_margins(MARGIN, MARGIN, MARGIN)

    def header(self):
        # Page background
        self.set_fill_color(*CREAM)
        self.rect(0, 0, PAGE_W, 297, style="F")

        if self.page_no() == 1:
            self._cover_header()
        else:
            self._running_header()

    def _cover_header(self):
        self.set_fill_color(*DARK)
        self.rect(0, 0, PAGE_W, 62, style="F")

        # Gold monogram ring
        cx, cy, r = PAGE_W / 2, 20, 9
        self.set_draw_color(*GOLD)
        self.set_line_width(0.8)
        self.circle(x=cx, y=cy, radius=r, style="D")
        self.set_line_width(0.3)
        self.circle(x=cx, y=cy, radius=r - 1.6, style="D")
        self.set_text_color(*GOLD)
        self.set_font("Times", "B", 15)
        self.set_xy(cx - 10, cy - 5.2)
        self.cell(20, 10, "F", align="C")

        # Name + tagline
        self.set_xy(MARGIN, 33)
        self.set_font("Times", "B", 30)
        self.set_text_color(*GOLD)
        self.cell(CONTENT_W, 12, clean(self.data["cafe_name"]).upper(), align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.set_font("Times", "I", 11)
        self.set_text_color(245, 230, 200)
        self.cell(CONTENT_W, 7, clean(self.data["tagline"]), align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        # Gold rule under the band
        self.set_draw_color(*GOLD)
        self.set_line_width(1.2)
        self.line(0, 62, PAGE_W, 62)
        self.set_y(74)

    def _running_header(self):
        self.set_fill_color(*DARK)
        self.rect(0, 0, PAGE_W, 22, style="F")
        self.set_font("Times", "B", 12)
        self.set_text_color(*GOLD)
        self.set_xy(MARGIN, 7)
        self.cell(CONTENT_W, 8, clean(self.data["cafe_name"]).upper(), align="C")
        self.set_draw_color(*GOLD)
        self.set_line_width(0.8)
        self.line(0, 22, PAGE_W, 22)
        self.set_y(34)

    def footer(self):
        self.set_y(-18)
        self.set_draw_color(*GOLD)
        self.set_line_width(0.4)
        self.line(MARGIN, self.get_y(), PAGE_W - MARGIN, self.get_y())

        loc = self.data["location"]
        self.set_y(-14)
        self.set_font("Times", "", 8)
        self.set_text_color(*MUTED)
        left = f"{loc['address']}, {loc['city']}  |  {self.data['contact']['phone']}"
        self.cell(CONTENT_W - 20, 6, clean(left), align="L")
        self.cell(20, 6, f"{self.page_no()}", align="R")

    # ── Building blocks ───────────────────────────────────────
    def _line_count(self, text, width, line_h):
        """How many lines `text` wraps to at the current font, without drawing."""
        lines = self.multi_cell(width, line_h, text, dry_run=True, output="LINES")
        return max(1, len(lines))

    def section_title(self, title, subtitle):
        if self.get_y() > 225:
            self.add_page()

        self.ln(3)
        y = self.get_y()
        self.set_fill_color(*DARK)
        self.rect(MARGIN, y, CONTENT_W, 13, style="F")
        self.set_fill_color(*GOLD)
        self.rect(MARGIN, y, 3, 13, style="F")

        self.set_xy(MARGIN + 8, y + 1.4)
        self.set_font("Times", "B", 14)
        self.set_text_color(*GOLD)
        self.cell(CONTENT_W - 10, 6, clean(title).upper(),
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.set_x(MARGIN + 8)
        self.set_font("Times", "I", 8)
        self.set_text_color(215, 195, 160)
        self.cell(CONTENT_W - 10, 4, clean(subtitle),
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_y(y + 18)

    def menu_item(self, item):
        name = clean(item["name"])
        price = f"${float(item['price']):.2f}"

        # Keep the name, price and description together on one page
        self.set_font("Times", "I", 9)
        desc_lines = self._line_count(clean(item["description"]), CONTENT_W, 4.4)
        if self.get_y() + 8 + desc_lines * 4.4 > 271 - 26:
            self.add_page()

        y = self.get_y()

        self.set_font("Times", "B", 11.5)
        self.set_text_color(*INK)
        self.set_xy(MARGIN, y)
        self.cell(self.get_string_width(name) + 2, 6, name)

        self.set_font("Times", "B", 11.5)
        self.set_text_color(*BROWN)
        price_w = self.get_string_width(price) + 2
        self.set_xy(PAGE_W - MARGIN - price_w, y)
        self.cell(price_w, 6, price, align="R")

        # Dotted leader between name and price
        name_end = MARGIN + self.get_string_width(name) + 4
        dots_end = PAGE_W - MARGIN - price_w - 2
        if dots_end > name_end:
            self.set_draw_color(205, 190, 170)
            self.set_line_width(0.3)
            self.set_dash_pattern(dash=0.4, gap=1.4)
            self.line(name_end, y + 4.4, dots_end, y + 4.4)
            self.set_dash_pattern()

        self.set_xy(MARGIN, y + 5.6)
        self.set_font("Times", "I", 9)
        self.set_text_color(*MUTED)
        self.multi_cell(CONTENT_W, 4.4, clean(item["description"]),
                        new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(2.2)

    def info_panel(self):
        if self.get_y() > 200:
            self.add_page()

        self.ln(4)
        y = self.get_y()
        rows = [
            ("Hours", f"Mon-Fri {self.data['hours']['monday_friday']}   |   "
                      f"Sat-Sun {self.data['hours']['saturday_sunday']}   |   "
                      f"Holidays {self.data['hours']['holidays']}"),
            ("Find us", f"{self.data['location']['address']}, {self.data['location']['city']}"
                        f"  -  {self.data['location']['parking']}"),
            ("Contact", f"{self.data['contact']['phone']}   |   {self.data['contact']['email']}"),
            ("Specialties", ", ".join(self.data["specialties"])),
            ("Facilities", ", ".join(self.data["facilities"])),
            ("Loyalty", self.data["policies"]["loyalty"]),
            ("Payment", self.data["policies"]["payment"]),
            ("Reservations", self.data["policies"]["reservations"]),
        ]
        self.set_font("Times", "", 9)
        panel_h = 15 + sum(self._line_count(clean(v), CONTENT_W - 38, 6) * 6
                           for _, v in rows)

        self.set_fill_color(243, 235, 220)
        self.rect(MARGIN, y, CONTENT_W, panel_h, style="F")
        self.set_fill_color(*GOLD)
        self.rect(MARGIN, y, CONTENT_W, 1.2, style="F")

        self.set_xy(MARGIN + 6, y + 4)
        self.set_font("Times", "B", 12)
        self.set_text_color(*BROWN)
        self.cell(CONTENT_W - 12, 7, "GOOD TO KNOW",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        for label, value in rows:
            self.set_x(MARGIN + 6)
            self.set_font("Times", "B", 9)
            self.set_text_color(*INK)
            self.cell(26, 6, clean(label))
            self.set_font("Times", "", 9)
            self.set_text_color(*MUTED)
            self.multi_cell(CONTENT_W - 38, 6, clean(value),
                            new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.set_y(y + panel_h + 6)
        self.set_font("Times", "I", 9)
        self.set_text_color(*BROWN)
        self.cell(CONTENT_W, 6, clean(f"Thank you for visiting {self.data['cafe_name']}"),
                  align="C")


def build_menu_pdf(data: dict) -> bytes:
    """Render the full cafe menu to PDF bytes, ready for st.download_button."""
    pdf = MenuPDF(data)
    pdf.add_page()

    for key, title, subtitle in SECTIONS:
        items = data["menu"].get(key, [])
        if not items:
            continue
        pdf.section_title(title, subtitle)
        for item in items:
            pdf.menu_item(item)

    pdf.info_panel()
    return bytes(pdf.output())
