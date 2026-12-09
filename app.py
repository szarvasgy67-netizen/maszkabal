# 🎭 Inkognitó – Talk & Game Show (Társasjáték Prototípus)

Interaktív, improvizációs és blöffölős partijáték prototípus **Streamlitben**, amelyet a színházi *Inkognitó – Talk and Game Show* alapkoncepciója ihletett.

## 🎯 A projekt célja
Ez az alkalmazás digitális tesztkörnyezetként szolgál a játékmenet, a szerepkártyák és a műsorvezetői csavarok kipróbálásához, mielőtt a végleges kártyapaklik és a doboz fizikai nyomtatásba kerülnek.

## 🕹️ Játékszabályok röviden
1. **Szereposztás (4–8 fő):** Minden körben van egy **Műsorvezető**, a többiek pedig **Színészek**, akik egy-egy titkos karaktert húznak.
2. **Talk Show fázis:** A műsorvezető feltesz egy megosztó vagy kínos kérdést a Témakártyáról, a játékosok pedig a saját karakterük stílusában válaszolnak és vitatkoznak.
3. **Game Show csavarok:** A műsorvezető beszélgetés közben váratlan **Csavarkártyákat** dob be, amelyek azonnali viselkedésbeli szabályokat kényszerítenek a játékosokra.
4. **Leleplezés és pontozás:** A kör végén mindenki tippel, ki kit játszott.
   - **Nyomozók:** +1 pont minden helyesen eltalált karakterért.
   - **Színészek:** +2 pont, ha legalább 1 ember rájött a szerepükre, de nem mindenki (ha túl óvatosak voltak és senki sem találta el, 0 pont jár).

## 🚀 Telepítés és futtatás helyben

1. Klónozd a repót:
   ```bash
   git clone https://github.com
   cd inkognito-tarsasjatek
   ```
2. Telepítsd a függőségeket:
   ```bash
   pip install -r requirements.txt
   ```
3. Indítsd el a Streamlit alkalmazást:
   ```bash
   streamlit run app.py
   ```

## 🛠️ Testreszabás és nyomtatás előkészítése
- Az alkalmazás bal oldali sávjában (**Kártyapaklik szerkesztése**) játék közben is írhattok új szerepeket, belső poénokat és csavarokat.
- A tesztjátékok után a legjobban bevált szövegekből készíthető el a nyomtatható PDF kártyapakli.
