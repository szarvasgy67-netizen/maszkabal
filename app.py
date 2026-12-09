import streamlit as st
import random
import io
import os
import csv
import urllib.request
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

st.set_page_config(page_title="Inkognitó – Talk & Game Show", page_icon="🎭", layout="centered")

# --- TARTALÉK KÁRTYÁK (HA MÉG NINCS FELTÖLTVE A KARTYAK.CSV) ---
FALLBACK_CARDS = [
    {"tipus": "szerep", "kategoria": "Altalanos", "szoveg": "Titkos lottónyertes, aki mindenáron szegénynek akar tűnni"},
    {"tipus": "szerep", "kategoria": "Altalanos", "szoveg": "Időutazó a 18. századból, aki próbál modernnek látszani"},
    {"tipus": "szerep", "kategoria": "Altalanos", "szoveg": "Hivatásos összeesküvés-elmélet gyártó (minden mögött a gyíkembereket látja)"},
    {"tipus": "szerep", "kategoria": "Altalanos", "szoveg": "Túlzóan pozitív életmód-tanácsadó, aki minden tragédiában a jót keresi"},
    {"tipus": "tema", "kategoria": "Altalanos", "szoveg": "Mi volt életed legkínosabb első randija, és hogyan menekültél el?"},
    {"tipus": "tema", "kategoria": "Altalanos", "szoveg": "Ha holnap reggel te lennél az ország miniszterelnöke, mi lenne az első 3 törvényed?"},
    {"tipus": "csavar", "kategoria": "Altalanos", "szoveg": "Mostantól minden mondatodban szerepelnie kell egy állat nevének!"},
    {"tipus": "csavar", "kategoria": "Altalanos", "szoveg": "Minden válaszodat egy kérdéssel kell kezdened!"}
]

# --- CSV ADATBANK BEOLVASÁSA ---
def load_card_database(csv_path="kartyak.csv"):
    cards = []
    if os.path.exists(csv_path):
        with open(csv_path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f, delimiter=";")
            for row in reader:
                if row.get("tipus") and row.get("szoveg"):
                    cards.append({
                        "tipus": row["tipus"].strip().lower(),
                        "kategoria": row.get("kategoria", "Altalanos").strip(),
                        "szoveg": row["szoveg"].strip()
                    })
    return cards if cards else FALLBACK_CARDS

# --- PDF GENERÁLÓ FÜGGVÉNY ---
def ensure_unicode_font():
    font_path = "DejaVuSans.ttf"
    if not os.path.exists(font_path):
        url = "https://github.com"
        urllib.request.urlretrieve(url, font_path)
    if "DejaVuSans" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("DejaVuSans", font_path))

def generate_cards_pdf(roles, topics, twists):
    ensure_unicode_font()
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    page_w, page_h = A4

    card_w = 63 * mm
    card_h = 88 * mm
    cols, rows = 3, 3
    margin_x = (page_w - cols * card_w) / 2
    margin_y = (page_h - rows * card_h) / 2

    all_cards = (
        [("SZEREPKÁRTYA", r, "#6A1B9A", "#F3E5F5") for r in roles] +
        [("TÉMAKÁRTYA", t, "#1565C0", "#E3F2FD") for t in topics] +
        [("CSAVARKÁRTYA", w, "#E65100", "#FFF3E0") for w in twists]
    )

    for idx, (category, text, border_hex, bg_hex) in enumerate(all_cards):
        pos_in_page = idx % (cols * rows)
        if idx > 0 and pos_in_page == 0:
            c.showPage()

        col = pos_in_page % cols
        row = pos_in_page // cols

        x = margin_x + col * card_w
        y = page_h - margin_y - (row + 1) * card_h

        c.setFillColor(HexColor(bg_hex))
        c.setStrokeColor(HexColor(border_hex))
        c.setLineWidth(2)
        c.roundRect(x + 2 * mm, y + 2 * mm, card_w - 4 * mm, card_h - 4 * mm, 4 * mm, fill=1, stroke=1)

        c.setStrokeColor(HexColor("#999999"))
        c.setLineWidth(0.5)
        mark = 3 * mm
        for cx, cy in [(x, y), (x + card_w, y), (x, y + card_h), (x + card_w, y + card_h)]:
            c.line(cx - mark, cy, cx + mark, cy)
            c.line(cx, cy - mark, cx, cy + mark)

        c.setFillColor(HexColor(border_hex))
        c.setFont("DejaVuSans", 9)
        c.drawCentredString(x + card_w / 2, y + card_h - 11 * mm, f"INKOGNITÓ - {category}")

        c.setFillColor(HexColor("#1A1A1A"))
        font_size = 10
        lines = simpleSplit(text, "DejaVuSans", font_size, card_w - 12 * mm)
        c.setFont("DejaVuSans", font_size)
        line_height = 14
        total_text_h = len(lines) * line_height
        start_y = y + (card_h / 2) + (total_text_h / 2) - 6 * mm

        for line in lines:
            c.drawCentredString(x + card_w / 2, start_y, line)
            start_y -= line_height

    c.save()
    buffer.seek(0)
    return buffer

# --- SESSION STATE INICIALIZÁLÁS ---
if "players" not in st.session_state:
    st.session_state.players = ["Anna", "Bence", "Csilla", "Dávid", "Eszter"]
if "scores" not in st.session_state:
    st.session_state.scores = {}
if "round_num" not in st.session_state:
    st.session_state.round_num = 1
if "phase" not in st.session_state:
    st.session_state.phase = "setup"
if "assignments" not in st.session_state:
    st.session_state.assignments = {}
if "host" not in st.session_state:
    st.session_state.host = ""
if "reveal_index" not in st.session_state:
    st.session_state.reveal_index = 0
if "show_secret" not in st.session_state:
    st.session_state.show_secret = False
if "current_topic" not in st.session_state:
    st.session_state.current_topic = ""
if "current_twist" not in st.session_state:
    st.session_state.current_twist = ""

# --- ADATBANK BETÖLTÉSE ---
db_cards = load_card_database("kartyak.csv")
all_categories = sorted(list(set(c["kategoria"] for c in db_cards)))

# --- OLDALSÁV: PAKLI VÁLASZTÁS, SZERKESZTÉS ÉS PDF LETÖLTÉS ---
with st.sidebar:
    st.header("📚 Kártya Adatbank")
    if os.path.exists("kartyak.csv"):
        st.success(f"Betöltve: kartyak.csv ({len(db_cards)} kártya)")
    else:
        st.warning("A kartyak.csv még nincs feltöltve, alap pakli fut.")

    selected_categories = st.multiselect(
        "Melyik paklik legyenek játékban?",
        options=all_categories,
        default=all_categories
    )

    filtered_cards = [c for c in db_cards if c["kategoria"] in selected_categories]
    db_roles = [c["szoveg"] for c in filtered_cards if c["tipus"] == "szerep"]
    db_topics = [c["szoveg"] for c in filtered_cards if c["tipus"] == "tema"]
    db_twists = [c["szoveg"] for c in filtered_cards if c["tipus"] == "csavar"]

    with st.expander("✏️ Kártyák megtekintése / bővítése"):
        roles_text = st.text_area("Szerepkártyák:", "\n".join(db_roles), height=140)
        topics_text = st.text_area("Témakártyák:", "\n".join(db_topics), height=120)
        twists_text = st.text_area("Csavarkártyák:", "\n".join(db_twists), height=120)

    roles_list = [r.strip() for r in roles_text.split("\n") if r.strip()]
    topics_list = [t.strip() for t in topics_text.split("\n") if t.strip()]
    twists_list = [w.strip() for w in twists_text.split("\n") if w.strip()]

    st.caption(f"Aktív pakli: {len(roles_list)} szerep | {len(topics_list)} téma | {len(twists_list)} csavar")

    st.divider()
    st.subheader("🖨️ Nyomdai / Otthoni PDF")
    if st.button("📄 Kártyapakli PDF generálása", use_container_width=True):
        pdf_bytes = generate_cards_pdf(roles_list, topics_list, twists_list)
        st.download_button(
            label="⬇️ PDF letöltése (A4, vágójelekkel)",
            data=pdf_bytes,
            file_name="inkognito_kartyak.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    st.divider()
    if st.session_state.scores:
        st.subheader("🏆 Állás")
        sorted_scores = sorted(st.session_state.scores.items(), key=lambda x: x[1], reverse=True)
        for p, s in sorted_scores:
            st.write(f"**{p}**: {s} pont")

# --- FŐKÉPERNYŐ ---
st.title("🎭 Inkognitó – Talk & Game Show")

if st.session_state.phase == "setup":
    st.subheader("1. Játékosok megadása (min. 4 fő)")
    new_player = st.text_input("Új játékos neve:", placeholder="Pl. Gábor")
    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("➕ Hozzáadás") and new_player.strip():
            if new_player.strip() not in st.session_state.players:
                st.session_state.players.append(new_player.strip())
                st.rerun()
    with col2:
        if st.button("🗑️ Lista törlése"):
            st.session_state.players = []
            st.rerun()

    st.write("**Jelenlegi játékosok:**", ", ".join(st.session_state.players) if st.session_state.players else "Nincs még játékos")

    if len(st.session_state.players) >= 4:
        if len(roles_list) < len(st.session_state.players) - 1:
            st.error("Nincs elég szerepkártya a kiválasztott pakliban ennyi játékoshoz! Válassz ki több kategóriát.")
        elif st.button("🚀 Játék indítása", type="primary", use_container_width=True):
            for p in st.session_state.players:
                st.session_state.scores.setdefault(p, 0)
            st.session_state.host = st.session_state.players[(st.session_state.round_num - 1) % len(st.session_state.players)]
            actors = [p for p in st.session_state.players if p != st.session_state.host]
            chosen_roles = random.sample(roles_list, len(actors))
            st.session_state.assignments = dict(zip(actors, chosen_roles))
            st.session_state.reveal_index = 0
            st.session_state.show_secret = False
            st.session_state.current_topic = random.choice(topics_list) if topics_list else "Szabad beszélgetés!"
            st.session_state.current_twist = ""
            st.session_state.phase = "reveal"
            st.rerun()
    else:
        st.warning("Legalább 4 játékos szükséges a kezdéshez!")

elif st.session_state.phase == "reveal":
    actors = list(st.session_state.assignments.keys())
    st.info(f"🎙️ **A {st.session_state.round_num}. kör műsorvezetője:** {st.session_state.host}")

    if st.session_state.reveal_index < len(actors):
        current_actor = actors[st.session_state.reveal_index]
        st.subheader(f"Add át az eszközt neki: **{current_actor}**")
        st.write("Győződj meg róla, hogy senki más nem nézi a képernyőt!")

        if not st.session_state.show_secret:
            if st.button("👀 Szerepem megtekintése", type="primary", use_container_width=True):
                st.session_state.show_secret = True
                st.rerun()
        else:
            st.success(f"🎭 **A te titkos szereped:**\n\n### {st.session_state.assignments[current_actor]}")
            if st.button("🙈 Megjegyeztem, elrejtés és továbbadás", use_container_width=True):
                st.session_state.show_secret = False
                st.session_state.reveal_index += 1
                st.rerun()
    else:
        st.success("✅ Minden színész megkapta a titkos szerepét!")
        if st.button("🎬 A Talk Show indítása!", type="primary", use_container_width=True):
            st.session_state.phase = "play"
            st.rerun()

elif st.session_state.phase == "play":
    st.subheader(f"🎙️ Műsorvezető: {st.session_state.host} | {st.session_state.round_num}. kör")

    st.markdown("### 💬 Beszélgetési téma:")
    st.info(f"#### {st.session_state.current_topic}")
    if st.button("🔄 Másik témakártya húzása") and topics_list:
        st.session_state.current_topic = random.choice(topics_list)
        st.rerun()

    st.divider()
    st.markdown("### ⚡ Műsorvezetői csavarok:")
    if st.session_state.current_twist:
        st.warning(f"#### ⚡ CSAVAR: {st.session_state.current_twist}")
    if st.button("🎲 Csavarkártya bedobása!", type="primary") and twists_list:
        st.session_state.current_twist = random.choice(twists_list)
        st.rerun()

    st.divider()
    if st.button("🛑 Kör lezárása és Leleplezés", use_container_width=True):
        st.session_state.phase = "scoring"
        st.rerun()

elif st.session_state.phase == "scoring":
    st.subheader("🕵️ Leleplezés és Pontozás")
    st.write("Tippeljétek meg, ki kicsoda volt, majd fedjétek fel a szerepeket!")

    with st.expander("🎭 Kattints ide a titkos szerepek felfedéséhez!"):
        for actor, role in st.session_state.assignments.items():
            st.write(f"- **{actor}**: {role}")

    st.markdown("### Pontok kiosztása ebben a körben:")
    st.caption("Tipp: +2 pont annak, akit néhányan kitaláltak (de nem mindenki), +1 pont minden eltalált szerepért!")
    round_points = {}
    for p in st.session_state.players:
        round_points[p] = st.number_input(f"{p} pontjai ebben a körben:", min_value=0, max_value=10, value=0, key=f"pts_{p}")

    if st.button("💾 Pontok mentése és Következő kör", type="primary", use_container_width=True):
        for p, pts in round_points.items():
            st.session_state.scores[p] += pts
        st.session_state.round_num += 1
        st.session_state.host = st.session_state.players[(st.session_state.round_num - 1) % len(st.session_state.players)]
        actors = [p for p in st.session_state.players if p != st.session_state.host]
        chosen_roles = random.sample(roles_list, len(actors))
        st.session_state.assignments = dict(zip(actors, chosen_roles))
        st.session_state.reveal_index = 0
        st.session_state.show_secret = False
        st.session_state.current_topic = random.choice(topics_list) if topics_list else "Szabad beszélgetés!"
        st.session_state.current_twist = ""
        st.session_state.phase = "reveal"
        st.rerun()
