# 🎭 Maszkabál – Családi Talk & Game Show

Interaktív, családbarát improvizációs és szerepjátékos partijáték **Streamlitben**, amelyben mindenki egy titkos karakter bőrébe bújik, a többiek pedig ravasz kérdésekkel és váratlan kényszerhelyzetekkel próbálják leleplezni.

Az alkalmazás egyszerre működik digitális társasjátékként (4–8 főre) és **nyomdakész PDF-generátorként**, amellyel a tesztelés után bármikor kinyomtathatók a fizikai kártyapaklik.

---

## 📦 Választható kártyapaklik (`kartyak.csv`)

A játék külső CSV-adatbankból dolgozik, amelyből az oldalsávon tetszőleges paklik kapcsolhatók be vagy ki:
* **`Csaladi_Humor`**: Gyerekek és felnőttek számára is könnyen eljátszható, vicces karakterek és helyzetek.
* **`Szinhazi_Teadelutan`**: Elegáns, ötórai tea hangulatú rejtélyes figurák.
* **`Kenyszerhelyzet`**: 12 klasszikus, improvizációs szabálycsavar (pl. *Váltóláz*, *Csak kérdéssel*, *Érzelmi hullámvasút*, *Ábécé-lánc*).
* **`Halado_Ikertestver`**: Egymásra megtévesztésig hasonlító, becsapós szereppárok rutinosabb játékosoknak.
* **`Rejto_Jeno`**: Tematikus kiegészítő csomag Piszkos Fred, Fülig Jimmy, Senki Alfonz és más Rejtő-figurák világával.

---

## 🕹️ Játékmenet és Szabályok

1. **Beállítások (4–8 fő):** Játékosok felvétele, aktív paklik kiválasztása és a körlimit beállítása (alapértelmezetten mindenki egyszer kerül sorra műsorvezetőként).
2. **Titkos szereposztás:** A kör **Műsorvezetője** moderálja a játékot, a **Színészek** pedig egyenként, titokban megtekintik a karakterüket.
3. **3 színházi feladat egy körön belül:**
   * **1/3. Sztorizás (Témakártya):** Ismerkedés és történetmesélés a karakter stílusában.
   * **2/3. Kényszerhelyzet (Csavarkártya):** A műsorvezető váratlan viselkedési szabályt vezet be.
   * **3/3. Gyorsvillám (Asszociáció):** Pörgős, egymondatos reakciók időnyomás alatt.
4. **Titkos Leleplezés (Szavazás):** A kör végén a valódi szerepek mellé **2 csali kártya** keveredik, és mindenki titokban megtippeli, ki kicsoda volt.

### 🏆 Kiegyenlített Pontozás
* **🎭 Színész (+3 pont):** Ha **legalább 1 játékos eltalálta** a karakterét, de **nem mindenki** (ha mindenki rájött vagy senki sem találta el, 0 pont jár).
* **🕵️ Nyomozó (+1 pont / találat):** Minden játékos (a műsorvezető is) kap +1 pontot minden helyesen eltalált színészért.
* **🎙️ Műsorvezetői bónusz (+2 pont):** Ha a műsorvezetőnek a kérdéseivel és csavarjaival sikerült teljesen lebuktatnia legalább egy színészt (akit mindenki eltalált).

---

## 🖨️ Nyomtatás és Fizikai Gyártás

A bal oldali sávban található **📄 Teljes Kártyapakli PDF generálása** gomb az aktuálisan kiválasztott paklikból egyetlen kattintással A4-es, **vágójelekkel ellátott** PDF-et készít (szabványos `63 × 88 mm` kártyaméretben):
* 🟣 **Lila:** Szerepkártyák
* 🔵 **Kék:** Témakártyák
* 🟠 **Narancs:** Csavarkártyák
* 🟢 **Zöld:** Villámkérdések

---

## 🚀 Telepítés és Futtatás

```bash
git clone https://github.com
cd maszkabal
pip install -r requirements.txt
streamlit run app.py
```

### Fájlstruktúra
```text
maszkabal/
├── app.py              # Fő Streamlit alkalmazás és PDF-generátor
├── kartyak.csv         # Bővíthető kártya-adatbank (pontosvesszővel tagolt UTF-8)
├── requirements.txt    # Szükséges Python csomagok (streamlit, reportlab, pandas)
└── README.md           # Dokumentáció
```
