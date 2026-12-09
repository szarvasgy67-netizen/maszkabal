import streamlit as st
import pandas as pd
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

st.set_page_config(page_title="Maszkabál – Családi Talk & Game Show", page_icon="🎭", layout="centered")

FALLBACK_CARDS = [
    {"tipus": "szerep", "kategoria": "Csaladi_Humor", "szoveg": "Kétbalkezes bűvész, akinek minden trükkje balul sül el, de úgy tesz, mintha így tervezte volna"},
    {"tipus": "szerep", "kategoria": "Csaladi_Humor", "szoveg": "Időutazó a kőkorszakból, aki próbál modern embernek látszani, de minden kütyütől megijed"},
    {"tipus": "szerep", "kategoria": "Csaladi_Humor", "szoveg": "Titkos szuperhős, aki megpróbálja eltitkolni a szupererejét, de néha véletlenül elszólja magát"},
    {"tipus": "szerep", "kategoria": "Csaladi_Humor", "szoveg": "Félénk szellem, aki megpróbál ijesztő lenni, de valójában mindentől megriad"},
    {"tipus": "szerep", "kategoria": "Csaladi_Humor", "szoveg": "Királyi fenség egy mesebeli országból, aki nem érti, miért nem hajol meg előtte senki"},
    {"tipus": "szerep", "kategoria": "Csaladi_Humor", "szoveg": "Ufó-kutató, aki meg van győződve róla, hogy a szobában mindenki földönkívüli álruhában"},
    {"tipus": "tema", "kategoria": "Csaladi_Humor", "szoveg": "Hogyan élnél túl egy lakatlan szigeten csak azokkal a tárgyakkal, amik most a zsebedben vannak?"},
    {"tipus": "tema", "kategoria": "Csaladi_Humor", "szoveg": "Ha holnap reggel te lennél az ország királya/királynője, mi lenne az első 3 vicces törvényed?"},
    {"tipus": "tema", "kategoria": "Csaladi_Humor", "szoveg": "Milyen szupererőt választanál, ha csak egy teljesen haszontalan képességet kaphatnál?"},
    {"tipus": "csavar", "kategoria": "Kenyszerhelyzet", "szoveg": "Mostantól minden mondatodban szerepelnie kell egy állat nevének!"},
    {"tipus": "csavar", "kategoria": "Kenyszerhelyzet", "szoveg": "Minden válaszodat egy kérdéssel kell kezdened!"},
    {"tipus": "csavar", "kategoria": "Kenyszerhelyzet", "szoveg": "Mostantól mindenki csak suttogva beszélhet, mintha titkos küldetésen lennétek!"}
]

DEFAULT_RAPID_QUESTIONS = [
    "VILLÁMKÉRDÉS: Mit rendelsz egy puccos étteremben? (Csak 1 mondat!)",
    "VILLÁMKÉRDÉS: Mi az a tárgy, ami nélkül ki sem lépsz az ajtón reggel?",
    "VILLÁMKÉRDÉS: Ha csak egyetlen állatot tarthatnál otthon a szobádban, mi lenne az?",
    "VILLÁMKÉRDÉS: Mi a legfurcsább étel, amit valaha ettél vagy főztél?",
    "VILLÁMKÉRDÉS: Mire költenél el azonnal egy láda aranyat 5 perc alatt?",
    "VILLÁMKÉRDÉS: Mi a titkos szuperképességed, amiről senki sem tud?",
    "VILLÁMKÉRDÉS: Milyen nevet adnál egy újonnan felfedezett bolygónak?",
    "VILLÁMKÉRDÉS: Mit csinálsz, ha szembejön veled egy beszélő pingvin az utcán?",
    "VILLÁMKÉRDÉS: Mi volt a legviccesebb ajándék, amit valaha kaptál?",
    "VILLÁMKÉRDÉS: Ha holnap egy varázspálcára ébrednél, mit varázsolnál először?",
    "VILLÁMKÉRDÉS: Mi az a hang vagy zaj, amitől azonnal frászt kapsz?",
    "VILLÁMKÉRDÉS: Melyik mesehőssel cserélnél életet egyetlen napra?"
]

def load_card_database(csv_path="kartyak.csv"):
    cards = []
    if os.path.exists(csv_path):
        with open(csv_path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f, delimiter=";")
            for row in reader:
                if row.get("tipus") and row.get("szoveg"):
                    cards.append({
                        "tipus": row["tipus"].strip().lower(),
                        "kategoria": row.get("kategoria", "Csaladi_Humor").strip(),
                        "szoveg": row["szoveg"].strip()
                    })
    return cards if cards else FALLBACK_CARDS

def ensure_unicode_font():
    font_path = "DejaVuSans.ttf"
    if not os.path.exists(font_path):
        url = "https://github.com"
        urllib.request.urlretrieve(url, font_path)
    if "DejaVuSans" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("DejaVuSans", font_path))

def generate_cards_pdf(roles, topics, twists, rapids):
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
        [("CSAVARKÁRTYA", w, "#E65100", "#FFF3E0") for w in twists] +
        [("VILLÁMKÁRTYA", q.replace("VILLÁMKÉRDÉS: ", ""), "#2E7D32", "#E8F5E9") for q in rapids]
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
        c.drawCentredString(x + card_w / 2, y + card_h - 11 * mm, f"MASZKABÁL - {category}")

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
defaults = {
    "players": ["Anna", "Bence", "Csilla", "Dávid"],
    "scores": {},
    "score_history": [],
    "round_num": 1,
    "max_rounds": 4,
    "phase": "setup",
    "assignments": {},
    "decoy_roles": [],
    "host": "",
    "reveal_index": 0,
    "show_secret": False,
    "task_step": 1,
    "current_topic": "",
    "current_twist": "",
    "current_rapid": "",
    "voter_index": 0,
    "votes": {},
    "host_bonus_earned": False
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

db_cards = load_card_database("kartyak.csv")
all_categories = sorted(list(set(c["kategoria"] for c in db_cards)))

with st.sidebar:
    st.header("📚 Kártya Adatbank")
    selected_categories = st.multiselect("Aktív paklik:", options=all_categories, default=all_categories)
    filtered_cards = [c for c in db_cards if c["kategoria"] in selected_categories]

    db_roles = [c["szoveg"] for c in filtered_cards if c["tipus"] == "szerep"]
    db_topics = [c["szoveg"] for c in filtered_cards if c["tipus"] == "tema"]
    db_twists = [c["szoveg"] for c in filtered_cards if c["tipus"] == "csavar"]

    with st.expander("✏️ Kártyák szerkesztése"):
        roles_text = st.text_area("Szerepkártyák:", "\n".join(db_roles), height=120)
        topics_text = st.text_area("Témakártyák:", "\n".join(db_topics), height=100)
        twists_text = st.text_area("Csavarkártyák:", "\n".join(db_twists), height=100)

    roles_list = [r.strip() for r in roles_text.split("\n") if r.strip()]
    topics_list = [t.strip() for t in topics_text.split("\n") if t.strip()]
    twists_list = [w.strip() for w in twists_text.split("\n") if w.strip()]

    st.divider()
    if st.button("📄 Teljes Kártyapakli PDF generálása", use_container_width=True):
        pdf_bytes = generate_cards_pdf(roles_list, topics_list, twists_list, DEFAULT_RAPID_QUESTIONS)
        st.download_button("⬇️ PDF letöltése (A4, 4 paklival)", data=pdf_bytes, file_name="maszkabal_kartyak.pdf", mime="application/pdf", use_container_width=True)

def render_scoreboard():
    if st.session_state.scores:
        with st.expander("📊 Pontozási táblázat és Szabályok", expanded=(st.session_state.phase in ["results", "gameover"])):
            st.caption("🎭 Színész (részben kitalálva): **+3 pont** | 🕵️ Nyomozó: **+1 pont / találat** | 🎙️ Műsorvezető (valaki teljesen lebukott): **+2 bónuszpont**")
            if st.session_state.score_history:
                df = pd.DataFrame(st.session_state.score_history)
                totals = {p: st.session_state.scores[p] for p in st.session_state.players}
                totals["Kör"] = "ÖSSZESEN"
                df = pd.concat([df, pd.DataFrame([totals])], ignore_index=True)
                st.dataframe(df.set_index("Kör"), use_container_width=True)
            else:
                df_init = pd.DataFrame([{"Játékos": p, "Összes pont": s} for p, s in st.session_state.scores.items()])
                st.dataframe(df_init.set_index("Játékos"), use_container_width=True)

def start_new_round():
    st.session_state.host = st.session_state.players[(st.session_state.round_num - 1) % len(st.session_state.players)]
    actors = [p for p in st.session_state.players if p != st.session_state.host]
    needed = min(len(actors) + 2, len(roles_list))
    sampled = random.sample(roles_list, needed)
    st.session_state.assignments = dict(zip(actors, sampled[:len(actors)]))
    st.session_state.decoy_roles = sampled
    random.shuffle(st.session_state.decoy_roles)
    st.session_state.reveal_index = 0
    st.session_state.show_secret = False
    st.session_state.task_step = 1
    st.session_state.current_topic = random.choice(topics_list) if topics_list else "Szabad beszélgetés!"
    st.session_state.current_twist = ""
    st.session_state.current_rapid = random.choice(DEFAULT_RAPID_QUESTIONS)
    st.session_state.voter_index = 0
    st.session_state.votes = {}
    st.session_state.host_bonus_earned = False
    st.session_state.phase = "reveal"

st.title("🎭 Maszkabál – Családi Talk & Game Show")
if st.session_state.phase != "setup":
    render_scoreboard()

if st.session_state.phase == "setup":
    st.subheader("1. Játékosszám és Nevek beállítása")
    
    player_count = st.radio(
        "Hányan játszotok?",
        options=[4, 5],
        horizontal=True,
        format_func=lambda x: f"👥 {x} fő ({x} körös játék)"
    )

    default_names = ["Anna", "Bence", "Csilla", "Dávid", "Eszter"]
    current_players = []
    cols = st.columns(player_count)
    for i in range(player_count):
        with cols[i]:
            name = st.text_input(
                f"{i + 1}. játékos:",
                value=st.session_state.players[i] if i < len(st.session_state.players) else default_names[i],
                key=f"player_name_{i}"
            )
            if name.strip():
                current_players.append(name.strip())

    st.session_state.max_rounds = st.slider(
        "Hány körös legyen a játék? (Ajánlott: mindenki 1x műsorvezető)",
        min_value=2, max_value=10, value=player_count
    )

    if len(set(current_players)) < player_count:
        st.warning("Minden játékosnak adj meg egyedi nevet!")
    elif len(roles_list) < player_count + 1:
        st.error("Túl kevés szerepkártya van az aktív pakliban! Pipálj be több paklit az oldalsávon.")
    elif st.button("🚀 Játék indítása", type="primary", use_container_width=True):
        st.session_state.players = current_players
        st.session_state.scores = {p: 0 for p in st.session_state.players}
        st.session_state.score_history = []
        st.session_state.round_num = 1
        start_new_round()
        st.rerun()

    st.write("**Játékosok:**", ", ".join(st.session_state.players))

    if len(st.session_state.players) >= 4:
        st.session_state.max_rounds = st.slider(
            "Hány körös legyen a játék? (Ajánlott: mindenki 1x műsorvezető)",
            min_value=2, max_value=10, value=len(st.session_state.players)
        )
        if len(roles_list) < len(st.session_state.players) + 1:
            st.error("Túl kevés szerepkártya van az aktív pakliban! Pipálj be több paklit az oldalsávon.")
        elif st.button("🚀 Játék indítása", type="primary", use_container_width=True):
            st.session_state.scores = {p: 0 for p in st.session_state.players}
            st.session_state.score_history = []
            st.session_state.round_num = 1
            start_new_round()
            st.rerun()
    else:
        st.warning("Legalább 4 játékos szükséges!")
elif st.session_state.phase == "reveal":
    actors = list(st.session_state.assignments.keys())
    st.info(f"🎙️ **{st.session_state.round_num} / {st.session_state.max_rounds}. kör** | Műsorvezető: **{st.session_state.host}**")

    if st.session_state.reveal_index < len(actors):
        current_actor = actors[st.session_state.reveal_index]
        st.subheader(f"Add át a telefont/gépet neki: **{current_actor}**")
        if not st.session_state.show_secret:
            if st.button("👀 Titkos szerepem megtekintése", type="primary", use_container_width=True):
                st.session_state.show_secret = True
                st.rerun()
        else:
            st.success(f"🎭 **A te titkos karaktered:**\n\n### {st.session_state.assignments[current_actor]}")
            if st.button("🙈 Megjegyeztem, elrejtés és továbbadás", use_container_width=True):
                st.session_state.show_secret = False
                st.session_state.reveal_index += 1
                st.rerun()
    else:
        st.success("✅ Minden színész megkapta a titkos szerepét!")
        if st.button("🎬 1. Feladat indítása", type="primary", use_container_width=True):
            st.session_state.phase = "play"
            st.rerun()

elif st.session_state.phase == "play":
    st.subheader(f"🎙️ Műsorvezető: {st.session_state.host} | {st.session_state.round_num}/{st.session_state.max_rounds}. kör")

    if st.session_state.task_step == 1:
        st.markdown("### 1/3. feladat: Sztorizás (Témakártya)")
        st.caption("Minden színész meséljen egy rövid történetet vagy véleményt a karakteréből kiindulva.")
        st.info(f"#### {st.session_state.current_topic}")
        if st.button("🔄 Másik téma") and topics_list:
            st.session_state.current_topic = random.choice(topics_list)
            st.rerun()
        if st.button("➡️ Tovább a 2. feladathoz (Kényszerhelyzet)", type="primary", use_container_width=True):
            st.session_state.task_step = 2
            st.session_state.current_twist = random.choice(twists_list) if twists_list else ""
            st.rerun()

    elif st.session_state.task_step == 2:
        st.markdown("### 2/3. feladat: Kényszerhelyzet (Csavarkártya)")
        st.caption("A műsorvezető új szabályt hoz! Folytassátok a beszélgetést ezzel a vicces nehezítéssel.")
        st.warning(f"#### ⚡ {st.session_state.current_twist}")
        if st.button("🎲 Új csavar húzása") and twists_list:
            st.session_state.current_twist = random.choice(twists_list)
            st.rerun()
        if st.button("➡️ Tovább a 3. feladathoz (Gyorsvillám)", type="primary", use_container_width=True):
            st.session_state.task_step = 3
            st.session_state.current_rapid = random.choice(DEFAULT_RAPID_QUESTIONS)
            st.rerun()

    elif st.session_state.task_step == 3:
        st.markdown("### 3/3. feladat: Gyorsvillám (Asszociáció)")
        st.caption("Nincs idő gondolkodni! Mindenki azonnal, 1 mondatban válaszoljon a karakteréből.")
        st.success(f"#### ⚡ {st.session_state.current_rapid}")
        if st.button("🔄 Új villámkérdés"):
            st.session_state.current_rapid = random.choice(DEFAULT_RAPID_QUESTIONS)
            st.rerun()
        if st.button("🗳️ Kör lezárása és Titkos Leleplezés indítása", type="primary", use_container_width=True):
            st.session_state.voter_index = 0
            st.session_state.votes = {}
            st.session_state.phase = "vote"
            st.rerun()

elif st.session_state.phase == "vote":
    st.subheader("🗳️ Titkos Leleplezés (Szavazás)")
    voters = st.session_state.players
    actors = list(st.session_state.assignments.keys())

    if st.session_state.voter_index < len(voters):
        current_voter = voters[st.session_state.voter_index]
        st.info(f"Most szavaz: **{current_voter}** (Add át neki az eszközt!)")

        with st.form(key=f"vote_form_{current_voter}"):
            player_guesses = {}
            for actor in actors:
                if actor == current_voter:
                    st.write(f"🎭 **{actor} (Te magad):** Saját karaktered")
                else:
                    player_guesses[actor] = st.selectbox(
                        f"Szerinted ki volt **{actor}**?",
                        options=st.session_state.decoy_roles,
                        key=f"guess_{current_voter}_{actor}"
                    )
            if st.form_submit_button("✅ Szavazat leadása és Továbbadás", type="primary", use_container_width=True):
                st.session_state.votes[current_voter] = player_guesses
                st.session_state.voter_index += 1
                st.rerun()
    else:
        st.success("✅ Mindenki leadta a titkos szavazatát!")
        if st.button("🎉 Eredmények felfedése és Pontozás!", type="primary", use_container_width=True):
            round_gain = {p: 0 for p in st.session_state.players}
            someone_completely_exposed = False

            for actor, true_role in st.session_state.assignments.items():
                correct_guessers = []
                for voter, guesses in st.session_state.votes.items():
                    if voter != actor and guesses.get(actor) == true_role:
                        correct_guessers.append(voter)
                        round_gain[voter] += 1

                total_other_voters = len(st.session_state.players) - 1
                if 0 < len(correct_guessers) < total_other_voters:
                    round_gain[actor] += 3
                elif len(correct_guessers) == total_other_voters:
                    someone_completely_exposed = True

            if someone_completely_exposed:
                round_gain[st.session_state.host] += 2
                st.session_state.host_bonus_earned = True

            st.session_state.last_round_gain = round_gain
            history_row = {"Kör": f"{st.session_state.round_num}. kör ({st.session_state.host})"}
            for p, pts in round_gain.items():
                st.session_state.scores[p] += pts
                history_row[p] = f"+{pts}"
            st.session_state.score_history.append(history_row)
            st.session_state.phase = "results"
            st.rerun()

elif st.session_state.phase == "results":
    st.subheader(f"🎭 {st.session_state.round_num}. kör leleplezése")
    for actor, true_role in st.session_state.assignments.items():
        st.write(f"- **{actor}** titkos szerepe: *{true_role}*")

    if st.session_state.host_bonus_earned:
        st.success(f"🎙️ **Műsorvezetői bónusz!** {st.session_state.host} lebuktatott legalább egy színészt, így **+2 bónuszpontot** kapott!")
    else:
        st.info(f"🎙️ {st.session_state.host} most nem kapott lebuktatási bónuszt (senkit sem talált el mindenki).")

    if st.session_state.round_num < st.session_state.max_rounds:
        if st.button("➡️ Következő kör indítása", type="primary", use_container_width=True):
            st.session_state.round_num += 1
            start_new_round()
            st.rerun()
    else:
        if st.button("🏆 Végeredmény megtekintése", type="primary", use_container_width=True):
            st.session_state.phase = "gameover"
            st.rerun()

elif st.session_state.phase == "gameover":
    st.balloons()
    st.header("🏆 Vége a játéknak! Íme a végeredmény:")
    sorted_final = sorted(st.session_state.scores.items(), key=lambda x: x[1], reverse=True)
    winner, top_score = sorted_final[0]
    st.success(f"🥇 **A Maszkabál Mesterálarcosa: {winner} ({top_score} pont)!**")

    if st.button("🔄 Új játék indítása", type="primary", use_container_width=True):
        st.session_state.phase = "setup"
        st.session_state.round_num = 1
        st.session_state.scores = {}
        st.session_state.score_history = []
        st.rerun()
