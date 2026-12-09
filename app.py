import streamlit as st
import random
import os
import io
import csv
import matplotlib
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

st.set_page_config(page_title="Maszkabál – Talk & Game Show", page_icon="🎭", layout="centered")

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
                    cards.append({
                        "tipus": row["tipus"].strip().lower(),
                        "kategoria": row.get("kategoria", "Csaladi_Humor").strip(),
                        "cim": row["cim"].strip(),
                        "szoveg": row.get("szoveg", "").strip(),
                        "extra": row.get("extra", "").strip()
                    })
    return cards
def build_extras_list(all_csv_cards):
    extras = [
        (c["tipus"], c["kategoria"], c["cim"], c["szoveg"], c["extra"])
        for c in all_csv_cards if c["tipus"] == "jellemvonas"
    ]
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

def render_pdf_buffer(cards_tuple_list):
    ensure_unicode_font()
    buffer = io.BytesIO()
    page_size = A4
    cols, rows = 3, 3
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
    for page_idx in range(0, len(cards_tuple_list), per_page):
        chunk = cards_tuple_list[page_idx:page_idx + per_page]

        # ELŐLAP ÍV (A4)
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

            c.setFillColor(HexColor(bg_hex))
            c.rect(x - bleed, y - bleed, card_w + 2 * bleed, card_h + 2 * bleed, fill=1, stroke=0)

            c.setStrokeColor(HexColor(border_hex))
            c.setLineWidth(2)
            c.roundRect(x + 3 * mm, y + 3 * mm, card_w - 6 * mm, card_h - 6 * mm, 4 * mm, fill=0, stroke=1)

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
                c.setFillColor(HexColor(border_hex))
                title_lines = simpleSplit(cim, "DejaVuSans-Bold", 11.5, card_w - 12 * mm)
                c.setFont("DejaVuSans-Bold", 11.5)
                ty = y + card_h - 21 * mm
                for tl in title_lines:
                    c.drawCentredString(x + card_w / 2, ty, tl)
                    ty -= 14

                c.setLineWidth(0.8)
                c.line(x + 10 * mm, ty + 4, x + card_w - 10 * mm, ty + 4)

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

                if kat not in ("Alap", "Szabaly", ""):
                    c.setFillColor(HexColor("#666666"))
                    c.setFont("DejaVuSans", 6.5)
                    c.drawCentredString(x + card_w / 2, y + 5.5 * mm, f"[{kat.replace('_', ' ')}]")

            c.setStrokeColor(HexColor("#000000"))
            c.setLineWidth(0.4)
            mk = 2.5 * mm
            for cx, cy in [(x, y), (x + card_w, y), (x, y + card_h), (x + card_w, y + card_h)]:
                c.line(cx - mk, cy, cx + mk, cy)
                c.line(cx, cy - mk, cx, cy + mk)

        c.showPage()

        # TÜKRÖZÖTT HÁTLAP ÍV (A4)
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
    "current_topic": None,
    "current_twist": None,
    "voter_index": 0,
    "votes": {},
    "host_bonus_earned": False
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

db_cards = load_cards_from_csv("kartyak.csv")
all_categories = sorted(list(set(c["kategoria"] for c in db_cards if c["tipus"] in ("szerep", "tema"))))

with st.sidebar:
    st.header("🖨️ Nyomdai PDF Export (A4)")
    base_tuples = [
        (c["tipus"], c["kategoria"], c["cim"], c["szoveg"], c["extra"])
        for c in db_cards if c["tipus"] in ("szerep", "tema", "csavar")
    ]
    extra_tuples = build_extras_list(db_cards)

    if st.button("📄 1. Alappakli PDF (100 lap)", use_container_width=True):
        pdf1 = render_pdf_buffer(base_tuples)
        st.download_button(
            "⬇️ 1. Alappakli letöltése",
            data=pdf1,
            file_name="Maszkabal_1_Alappakli_A4.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    if st.button("📄 2. Kiegészítők PDF (62 lap)", use_container_width=True):
        pdf2 = render_pdf_buffer(extra_tuples)
        st.download_button(
            "⬇️ 2. Kiegészítők letöltése",
            data=pdf2,
            file_name="Maszkabal_2_Kiegeszitok_A4.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    st.divider()
    st.header("📚 Játék Beállítások")
    selected_categories = st.multiselect("Aktív paklik:", options=all_categories, default=all_categories)

roles_pool = [c for c in db_cards if c["tipus"] == "szerep" and c["kategoria"] in selected_categories]
topics_pool = [c for c in db_cards if c["tipus"] == "tema" and c["kategoria"] in selected_categories]
twists_pool = [c for c in db_cards if c["tipus"] == "csavar"]

def start_new_round():
    players = st.session_state.players
    host_idx = (st.session_state.round_num - 1) % len(players)
    host = players[host_idx]
    actors = [p for p in players if p != host]

    chosen_roles = random.sample(roles_pool, len(actors))
    st.session_state.assignments = {actors[i]: chosen_roles[i] for i in range(len(actors))}

    remaining = [r for r in roles_pool if r not in chosen_roles]
    extra_decoys = random.sample(remaining, min(4, len(remaining)))
    decoy_list = [f"{r['cim']} – {r['szoveg']}" for r in (chosen_roles + extra_decoys)]
    random.shuffle(decoy_list)
    st.session_state.decoy_roles = decoy_list

    st.session_state.host = host
    st.session_state.reveal_index = 0
    st.session_state.show_secret = False
    st.session_state.task_step = 1
    st.session_state.current_topic = random.choice(topics_pool) if topics_pool else None
    st.session_state.current_twist = random.choice(twists_pool) if twists_pool else None
    st.session_state.host_bonus_earned = False
    st.session_state.phase = "reveal"

st.title("🎭 Maszkabál – Talk & Game Show")

if st.session_state.phase == "setup":
    player_count = st.slider("Játékosok száma:", 3, 5, 4)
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
        "Hány körös legyen a játék?", min_value=2, max_value=10, value=player_count
    )

    if len(set(current_players)) < player_count:
        st.warning("Minden játékosnak adj meg egyedi nevet!")
    elif len(roles_pool) < player_count + 3 or not topics_pool or not twists_pool:
        st.error("Túl kevés kártya van az aktív paklikban! Pipálj be több paklit az oldalsávon.")
    elif st.button("🚀 Játék indítása", type="primary", use_container_width=True):
        st.session_state.players = current_players
        st.session_state.scores = {p: 0 for p in st.session_state.players}
        st.session_state.score_history = []
        st.session_state.round_num = 1
        start_new_round()
        st.rerun()

elif st.session_state.phase == "reveal":
    actors = list(st.session_state.assignments.keys())
    st.info(f"🎙️ **{st.session_state.round_num} / {st.session_state.max_rounds}. kör** | Műsorvezető: **{st.session_state.host}**")

    if st.session_state.reveal_index < len(actors):
        current_actor = actors[st.session_state.reveal_index]
        st.subheader(f"Add át a képernyőt neki: **{current_actor}**")
        if not st.session_state.show_secret:
            if st.button("👀 Titkos szerepem megtekintése", type="primary", use_container_width=True):
                st.session_state.show_secret = True
                st.rerun()
        else:
            role = st.session_state.assignments[current_actor]
            st.success(f"🎭 **{role['cim']}**\n\n{role['szoveg']}")
            if st.button("🙈 Megjegyeztem, elrejtés és továbbadás", use_container_width=True):
                st.session_state.show_secret = False
                st.session_state.reveal_index += 1
                st.rerun()
    else:
        st.success("✅ Minden színész megkapta a titkos szerepét!")
        if st.button("🎬 1. Felvonás indítása", type="primary", use_container_width=True):
            st.session_state.phase = "play"
            st.rerun()

elif st.session_state.phase == "play":
    st.subheader(f"🎙️ Műsorvezető: {st.session_state.host} | {st.session_state.round_num}/{st.session_state.max_rounds}. kör")
    topic = st.session_state.current_topic
    twist = st.session_state.current_twist

    if st.session_state.task_step == 1:
        st.markdown("### 1/3. Felvonás: Sztorizás (Témakártya)")
        st.info(f"**{topic['cim']}**\n\n{topic['szoveg']}")
        if st.button("🔄 Másik téma"):
            st.session_state.current_topic = random.choice(topics_pool)
            st.rerun()
        if st.button("➡️ Tovább a 2. felvonáshoz (Csavar)", type="primary", use_container_width=True):
            st.session_state.task_step = 2
            st.rerun()

    elif st.session_state.task_step == 2:
        st.markdown("### 2/3. Felvonás: Kényszerhelyzet (Csavar)")
        st.warning(f"⚡ **{twist['cim']}**\n\n{twist['szoveg']}")
        if st.button("🎲 Új csavar húzása"):
            st.session_state.current_twist = random.choice(twists_pool)
            st.rerun()
        if st.button("➡️ Tovább a 3. felvonáshoz (Gyorsvillám)", type="primary", use_container_width=True):
            st.session_state.task_step = 3
            st.rerun()

    elif st.session_state.task_step == 3:
        st.markdown("### 3/3. Felvonás: Gyorsvillám (1 mondatos válasz)")
        st.success(f"⚡ **{topic['extra']}**")
        if st.button("🗳️ Kör lezárása és Szavazás indítása", type="primary", use_container_width=True):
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
        st.info(f"Most szavaz: **{current_voter}** (Add át neki a gépet!)")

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
        st.success("✅ Mindenki leadta a szavazatát!")
        if st.button("🎉 Eredmények felfedése és Pontozás!", type="primary", use_container_width=True):
            round_gain = {p: 0 for p in st.session_state.players}
            someone_completely_exposed = False

            for actor, role_obj in st.session_state.assignments.items():
                true_label = f"{role_obj['cim']} – {role_obj['szoveg']}"
                correct_guessers = []
                for voter, guesses in st.session_state.votes.items():
                    if voter != actor and guesses.get(actor) == true_label:
                        correct_guessers.append(voter)
                        round_gain[voter] += 1

                total_other_voters = len(st.session_state.players) - 1
                if 0 < len(correct_guessers) < total_other_voters:
                    round_gain[actor] += 3
                elif len(correct_guessers) == total_other_voters:
                    round_gain[actor] += 1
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
    for actor, role_obj in st.session_state.assignments.items():
        st.write(f"- **{actor}**: **{role_obj['cim']}** – *{role_obj['szoveg']}*")

    if st.session_state.host_bonus_earned:
        st.success(f"🎙️ **Műsorvezetői bónusz!** {st.session_state.host} lebuktatott legalább egy színészt (+2 pont)!")

    st.write("### Pontszámok:")
    for p, pts in sorted(st.session_state.scores.items(), key=lambda x: x[1], reverse=True):
        st.write(f"**{p}:** {pts} pont (ebben a körben: +{st.session_state.last_round_gain.get(p, 0)})")

    if st.session_state.round_num < st.session_state.max_rounds:
        if st.button("➡️ Következő kör indítása", type="primary", use_container_width=True):
            st.session_state.round_num += 1
            start_new_round()
            st.rerun()
    else:
        st.balloons()
        st.success("🏆 Vége a játéknak! Gratulálunk a győztesnek!")
        if st.button("🔄 Új játék indítása", use_container_width=True):
            st.session_state.phase = "setup"
            st.rerun()
