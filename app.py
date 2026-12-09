import streamlit as st
import os
import io
import csv
import matplotlib
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, A3
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

st.set_page_config(page_title="Maszkabál – Nyomdai Előkészítő", page_icon="🎭", layout="centered")

def ensure_unicode_font():
    for bad_file in ["DejaVuSans.ttf", "DejaVuSans-Bold.ttf"]:
        if os.path.exists(bad_file):
            os.remove(bad_file)

    mpl_font_dir = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
    reg_path = os.path.join(mpl_font_dir, "DejaVuSans.ttf")
    bold_path = os.path.join(mpl_font_dir, "DejaVuSans-Bold.ttf")

    if "DejaVuSans" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("DejaVuSans", reg_path))
    if "DejaVuSans-Bold" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", bold_path))

def load_cards_from_csv(csv_path="kartyak.csv"):
    cards = []
    if os.path.exists(csv_path):
        with open(csv_path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f, delimiter=";")
            for row in reader:
                if row.get("tipus") and row.get("cim"):
                    cards.append((
                        row["tipus"].strip().lower(),
                        row.get("kategoria", "").strip(),
                        row["cim"].strip(),
                        row.get("szoveg", "").strip(),
                        row.get("extra", "").strip()
                    ))
    return cards

def render_pdf_buffer(cards_list, use_a3=True):
    ensure_unicode_font()
    buffer = io.BytesIO()
    page_size = A3 if use_a3 else A4
    cols, rows = (6, 3) if use_a3 else (3, 3)
    c = canvas.Canvas(buffer, pagesize=page_size)
    page_w, page_h = page_size

    card_w = 63 * mm
    card_h = 88 * mm
    bleed = 2 * mm
    margin_x = (page_w - cols * card_w) / 2
    margin_y = (page_h - rows * card_h) / 2

    STYLES = {
        "szerep": ("SZEREPKÁRTYA", "#6A1B9A", "#F3E5F5"),
        "tema": ("TÉMAKÁRTYA", "#1565C0", "#E3F2FD"),
        "csavar": ("CSAVARKÁRTYA", "#E65100", "#FFF3E0"),
        "jellemvonas": ("TITKOS JELLEMVONÁS", "#2E7D32", "#E8F5E9"),
        "helyjelolo": ("ASZTALI HELY", "#37474F", "#ECEFF1"),
        "sorsolo": ("TITKOS SORSOLÓ", "#212121", "#FAFAFA"),
        "szabaly": ("JÁTÉKSZABÁLY", "#4E342E", "#EFEBE9"),
    }

    per_page = cols * rows
    for page_idx in range(0, len(cards_list), per_page):
        chunk = cards_list[page_idx:page_idx + per_page]

        # 1. ELŐLAP ÍV
        for idx, (tipus, kat, cim, szoveg, extra) in enumerate(chunk):
            col = idx % cols
            row = idx // cols
            x = margin_x + col * card_w
            y = page_h - margin_y - (row + 1) * card_h

            if tipus == "szavazo":
                border_hex, bg_hex = extra.split("|")
                label = f"SZAVAZÓ – {kat}"
            else:
                label, border_hex, bg_hex = STYLES.get(tipus, ("KÁRTYA", "#333333", "#FFFFFF"))

            # Kifutó (Bleed) háttér
            c.setFillColor(HexColor(bg_hex))
            c.rect(x - bleed, y - bleed, card_w + 2 * bleed, card_h + 2 * bleed, fill=1, stroke=0)

            # Belső keret
            c.setStrokeColor(HexColor(border_hex))
            c.setLineWidth(2)
            c.roundRect(x + 3 * mm, y + 3 * mm, card_w - 6 * mm, card_h - 6 * mm, 4 * mm, fill=0, stroke=1)

            # Fejléc
            c.setFillColor(HexColor(border_hex))
            c.setFont("DejaVuSans-Bold", 7.5)
            c.drawCentredString(x + card_w / 2, y + card_h - 10 * mm, f"MASZKABÁL • {label}")

            if tipus in ("helyjelolo", "sorsolo", "szavazo"):
                c.setFont("DejaVuSans-Bold", 48)
                c.drawCentredString(x + card_w / 2, y + card_h / 2 - 4 * mm, cim)
                c.setFillColor(HexColor("#333333"))
                c.setFont("DejaVuSans", 8)
                for s_i, s_line in enumerate(szoveg.split("\n")):
                    c.drawCentredString(x + card_w / 2, y + 18 * mm - s_i * 11, s_line)
            else:
                # Nagy, félkövér cím (pl. PISZKOS FRED, KÉTBALKEZES BŰVÉSZ)
                c.setFillColor(HexColor(border_hex))
                title_lines = simpleSplit(cim, "DejaVuSans-Bold", 11.5, card_w - 12 * mm)
                c.setFont("DejaVuSans-Bold", 11.5)
                ty = y + card_h - 21 * mm
                for tl in title_lines:
                    c.drawCentredString(x + card_w / 2, ty, tl)
                    ty -= 14

                # Elválasztó vonal
                c.setLineWidth(0.8)
                c.line(x + 10 * mm, ty + 4, x + card_w - 10 * mm, ty + 4)

                # Leírás szöveg
                c.setFillColor(HexColor("#1A1A1A"))
                font_sz = 8.0 if tipus == "szabaly" else 9.5
                body_lines = []
                for paragraph in szoveg.split("\n"):
                    body_lines.extend(simpleSplit(paragraph, "DejaVuSans", font_sz, card_w - 12 * mm))
                c.setFont("DejaVuSans", font_sz)
                by = ty - 10
                for bl in body_lines:
                    c.drawCentredString(x + card_w / 2, by, bl)
                    by -= (font_sz + 3.5)

                # Villámkérdés a Témakártya alján
                if tipus == "tema" and extra:
                    c.setFillColor(HexColor("#0D47A1"))
                    c.setFont("DejaVuSans-Bold", 7.5)
                    c.drawCentredString(x + card_w / 2, y + 19 * mm, "⚡ GYORSVILLÁM:")
                    c.setFont("DejaVuSans", 8)
                    v_lines = simpleSplit(extra, "DejaVuSans", 8, card_w - 12 * mm)
                    vy = y + 14 * mm
                    for vl in v_lines:
                        c.drawCentredString(x + card_w / 2, vy, vl)
                        vy -= 10

                # Kategória címke alul
                if kat not in ("Alap", "Szabaly", ""):
                    c.setFillColor(HexColor("#666666"))
                    c.setFont("DejaVuSans", 6.5)
                    c.drawCentredString(x + card_w / 2, y + 5.5 * mm, f"[{kat.replace('_', ' ')}]")

            # Vágójelek
            c.setStrokeColor(HexColor("#000000"))
            c.setLineWidth(0.4)
            mk = 2.5 * mm
            for cx, cy in [(x, y), (x + card_w, y), (x, y + card_h), (x + card_w, y + card_h)]:
                c.line(cx - mk, cy, cx + mk, cy)
                c.line(cx, cy - mk, cx, cy + mk)

        c.showPage()

        # 2. TÜKRÖZÖTT HÁTLAP ÍV (Csak pakli-megnevezés, nevek nélkül!)
        for idx, (tipus, kat, cim, szoveg, extra) in enumerate(chunk):
            col = (cols - 1) - (idx % cols)
            row = idx // cols
            x = margin_x + col * card_w
            y = page_h - margin_y - (row + 1) * card_h

            if tipus == "szavazo":
                border_hex, _ = extra.split("|")
                back_title = f"SZAVAZÓ\n{kat}"
            else:
                label, border_hex, _ = STYLES.get(tipus, ("KÁRTYA", "#333333", "#FFFFFF"))
                back_title = label

            c.setFillColor(HexColor(border_hex))
            c.rect(x - bleed, y - bleed, card_w + 2 * bleed, card_h + 2 * bleed, fill=1, stroke=0)

            c.setStrokeColor(HexColor("#FFFFFF"))
            c.setLineWidth(1.5)
            c.roundRect(x + 5 * mm, y + 5 * mm, card_w - 10 * mm, card_h - 10 * mm, 4 * mm, fill=0, stroke=1)

            c.setFillColor(HexColor("#FFFFFF"))
            c.setFont("DejaVuSans-Bold", 13)
            c.drawCentredString(x + card_w / 2, y + card_h / 2 + 6 * mm, "MASZKABÁL")
            c.setFont("DejaVuSans", 9)
            for b_i, b_line in enumerate(back_title.split("\n")):
                c.drawCentredString(x + card_w / 2, y + card_h / 2 - 6 * mm - b_i * 12, b_line)

        c.showPage()

    c.save()
    buffer.seek(0)
    return buffer

def build_extras_list(all_csv_cards):
    extras = [c for c in all_csv_cards if c[0] == "jellemvonas"]

    for i in range(1, 8):
        extras.append(("helyjelolo", "Alap", f"{i}", "ASZTALI SZEREPHELY\nTedd ide a kihúzott szerepkártyát!", ""))
    for i in range(1, 8):
        extras.append(("sorsolo", "Alap", f"{i}", "TITKOS SORSOLÓKÁRTYA\nNézd meg, melyik számú szerep vagy!", ""))

    voter_colors = [
        ("PIROS", "#C62828", "#FFEBEE"),
        ("KÉK", "#1565C0", "#E3F2FD"),
        ("ZÖLD", "#2E7D32", "#E8F5E9"),
        ("SÁRGA", "#F57F17", "#FFFDE7")
    ]
    for cname, chex, cbg in voter_colors:
        for i in range(1, 8):
            extras.append(("szavazo", cname, f"{i}", f"SZAVAZÓKÁRTYA ({cname})\nTedd le képpel lefelé a tippelésnél!", f"{chex}|{cbg}"))

    extras.append((
        "szabaly", "Szabaly", "JÁTÉKMENET (4–5 FŐ)",
        "1. ELŐKÉSZÜLET: 7 szerep az asztalra (1–7). Színészek húznak 1-1 sorsolókártyát.\n"
        "2. SZTORIZÁS: Témakártya alapján mese, a műsorvezető provokál.\n"
        "3. CSAVAR: Kényszerhelyzet kártya bevezetése.\n"
        "4. VILLÁM: Gyors 1 mondatos válasz.\n"
        "5. SZAVAZÁS: Tippelés az 1–7 kártyákkal.", ""
    ))
    extras.append((
        "szabaly", "Szabaly", "PONTOZÁS & TIPPEK",
        "TIPPELÉS: +1 pont minden eltalált színészért.\n"
        "SZÍNÉSZ: +3 pont, ha legalább 1 ember, de NEM mindenki talált el. (+1 pont, ha mindenki; 0 pont, ha senki.)\n"
        "MŰSORVEZETŐ: +2 bónuszpont, ha valakit mindenki lebuktatott.\n"
        "KAMÉLEON MÓD: +1 pont a titkos jellemvonásért.", ""
    ))
    return extras

# --- STREAMLIT FELÜLET ---
st.title("🎭 Maszkabál – Nyomdakész Kártyagenerátor")
all_csv_cards = load_cards_from_csv("kartyak.csv")
base_cards = [c for c in all_csv_cards if c[0] in ("szerep", "tema", "csavar")]
extra_cards = build_extras_list(all_csv_cards)

st.info(f"Beolvasva: **{len(base_cards)} alapkártya** (Szerep, Téma+Villám, Csavar) + **{len(extra_cards)} kiegészítő & technikai kártya**.")

paper_format = st.radio(
    "Nyomdai ívméret választása:",
    ["A3 (18 kártya / ív – Nyomdába ajánlott)", "A4 (9 kártya / ív – Otthoni próbanyomtatáshoz)"]
)
use_a3 = paper_format.startswith("A3")

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Alappakli (100 lap)")
    st.caption("Szerepek (nagy címmel), Témák + Villámkérdések, Csavarok + tükrözött hátlapok.")
    if st.button("📄 1. Alappakli PDF generálása", type="primary", use_container_width=True):
        pdf1 = render_pdf_buffer(base_cards, use_a3=use_a3)
        st.download_button(
            label="⬇️ 1. Alappakli PDF letöltése",
            data=pdf1,
            file_name="Maszkabal_1_Alappakli.pdf",
            mime="application/pdf",
            use_container_width=True
        )

with col2:
    st.subheader("2. Kiegészítők (62 lap)")
    st.caption("Titkos Jellemvonások, 1–7 Helyjelölők, Sorsolók, Szavazókártyák, Szabályok.")
    if st.button("📄 2. Kiegészítők PDF generálása", type="primary", use_container_width=True):
        pdf2 = render_pdf_buffer(extra_cards, use_a3=use_a3)
        st.download_button(
            label="⬇️ 2. Kiegészítők PDF letöltése",
            data=pdf2,
            file_name="Maszkabal_2_Kiegeszitok.pdf",
            mime="application/pdf",
            use_container_width=True
        )
