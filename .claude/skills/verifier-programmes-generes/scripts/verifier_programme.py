#!/usr/bin/env python3
"""Vérifie un PDF « Programme Activités » généré (premier à quatrième aspect).

  python3 -I verifier_programme.py --pdf Programme.pdf --aspect 2 --events events.json [--mail-dates mail.json]

Contrôles : (1) mise en forme, (2) contenu autorisé pour l'aspect, (3) PDF contre agendas (rien en trop, rien
d'oublié, date / jour / heure / titre / couleur), (4) option : dates du PDF du mail (--mail-dates).
--events : mêmes événements bruts que pour la génération (avec "_cal" pour Public / 2e / 3e / 4e Aspect).
--mail-dates : JSON {"Week end de Ville": ["2027-01-31", ...], "Conférence de Renouvellement": [...]} relevé dans le PDF du mail.
Sortie : liste OK / ÉCART, code retour 1 s'il y a au moins un écart."""
import argparse, datetime, json, re, sys
import pdfplumber

MOIS = ["Janvier","Février","Mars","Avril","Mai","Juin","Juillet","Août","Septembre","Octobre","Novembre","Décembre"]
JOURS = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]
COL = {"we_ville": (0.329,0.553,0.831), "conference": (0.792,0.647,0.361), "odyssee": (0.329,0.51,0.208),
       "public": (0.329,0.51,0.208), "aspect2": (0.45,0.30,0.62), "aspect3": (0.70,0.30,0.30), "aspect4": (0.20,0.50,0.55)}
LABEL = {"we_ville": "Week end de Ville", "conference": "Conférence de Renouvellement", "odyssee": "Odyssée de l'Âme",
         "public": "Service de Temple public"}
ALLOWED = {1: {"we_ville","odyssee","public"}, 2: {"we_ville","odyssee","public","conference","aspect2"},
           3: {"we_ville","odyssee","public","conference","aspect2","aspect3"},
           4: {"we_ville","odyssee","public","conference","aspect2","aspect3","aspect4"}}
BAD_WORDS = ["Desservant","Musique","Accueil","Filtre","Décenbre","2012"]
ok_n = bad_n = 0
def ok(m):
    global ok_n; ok_n += 1; print("OK    ", m)
def bad(m):
    global bad_n; bad_n += 1; print("ÉCART ", m)

def kind_of(e):
    s = e.get("summary","").lower().replace("-"," "); cal = e.get("_cal","").lower()
    if "week end de ville" in s or "weekend de ville" in s: return "we_ville", "Week end de Ville"
    if "conf" in s and "renouvel" in s: return "conference", "Conférence de Renouvellement"
    if "odyss" in s: return "odyssee", "Odyssée de l'Âme"
    if cal[:2] in ("2e","3e","4e"): return "aspect" + cal[0], e.get("summary","")
    if cal.startswith("pu") or "service int" in s or "temple public" in s: return "public", "Service de Temple public"
    return None, None

def expected(events, d0, d1, aspect):
    exp = []
    for e in events:
        k, label = kind_of(e)
        if k is None: continue
        st, en = e["start"], e["end"]
        if "dateTime" in st:
            dt = datetime.datetime.fromisoformat(st["dateTime"]); days = [(dt.date(), dt.strftime("%Hh%M"))]
        else:
            a = datetime.date.fromisoformat(st["date"]); b = datetime.date.fromisoformat(en["date"]) - datetime.timedelta(days=1)
            days = [(a + datetime.timedelta(n), "") for n in range((max(a, b) - a).days + 1)]
        for d, t in days:
            if d0 <= d <= d1: exp.append((d.isoformat(), t, label, k))
    return exp

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True); ap.add_argument("--aspect", type=int, required=True, choices=[1,2,3,4])
    ap.add_argument("--events"); ap.add_argument("--mail-dates")
    a = ap.parse_args()
    pdf = pdfplumber.open(a.pdf)
    # 1) mise en forme
    p0 = pdf.pages[0]
    (ok if 590 < p0.width < 600 and 838 < p0.height < 846 else bad)(f"format A4 portrait ({p0.width:.0f} x {p0.height:.0f})")
    text = "\n".join(p.extract_text() or "" for p in pdf.pages)
    for w in BAD_WORDS:
        (bad if w in text else ok)(f"{'présent' if w in text else 'absent'} : « {w} »")
    for w in ["Ecole internationale de la Rose-Croix d'Or", "Programme Activités"]:
        (ok if w in text else bad)(f"en-tête : « {w} »")
    (ok if re.search(r"L\s*E\s*C\s*T\s*O\s*R\s*I\s*U\s*M", text) else bad)("en-tête : LECTORIUM ROSICRUCIANUM GUADELOUPE")
    m = re.search(r"Programme Activités (\w+)(?: (\d{4}))? à (\w+) (\d{4})", text)
    if not m: bad("titre « Programme Activités <mois> à <mois> <année> » introuvable"); year = None
    else:
        year = int(m.group(4)); ok(f"titre : {m.group(0)}")
    # 2) lignes du PDF : blocs de mois (rectangles gris) + lignes
    rows = []
    for pg in pdf.pages:
        blocks = [r for r in pg.rects if r.get("non_stroking_color") and abs(r["non_stroking_color"][0] - 0.949) < 0.01
                  and r["width"] > 50 and r["width"] < 400] if pg.rects else []
        words = pg.extract_words(keep_blank_chars=False)
        lines, cur, last = {}, 0, None
        for w in sorted(words, key=lambda w: (w["top"] + w["bottom"]) / 2):
            yc_ = (w["top"] + w["bottom"]) / 2
            if last is not None and yc_ - last > 6: cur += 1
            lines.setdefault(cur, []).append(w); last = yc_
        curves = [c for c in pg.curves if c.get("non_stroking_color")]
        for key in sorted(lines):
            ws = sorted(lines[key], key=lambda w: w["x0"]); txt = [w["text"] for w in ws]
            dayw = [w for w in ws if w["text"] in JOURS]
            if not dayw: continue
            i = ws.index(dayw[0]); rest = ws[i+1:]
            if not rest or not re.fullmatch(r"\d{2}", rest[0]["text"]): continue
            num = int(rest[0]["text"]); rest = rest[1:]
            t = ""
            if rest and re.fullmatch(r"\d{2}h\d{2}", rest[0]["text"]): t = rest[0]["text"]; rest = rest[1:]
            label = " ".join(w["text"] for w in rest)
            yc = (ws[i]["top"] + ws[i]["bottom"]) / 2
            month = None
            for b in blocks:
                if b["top"] - 2 <= yc <= b["bottom"] + 2:
                    for w in words:
                        if w["text"] in MOIS and b["x0"] <= w["x0"] <= b["x1"] and b["top"] <= w["top"] <= b["bottom"]: month = MOIS.index(w["text"]) + 1
            col = None
            for c in curves:
                if abs((c["top"] + c["bottom"]) / 2 - yc) < 8 and c["x0"] < dayw[0]["x1"] + 30: col = tuple(c["non_stroking_color"])[:3]
            rows.append({"jour": dayw[0]["text"], "num": num, "time": t, "label": label, "month": month, "color": col})
    (ok if rows else bad)(f"{len(rows)} ligne(s) lue(s) dans le PDF")
    got = []
    for r in rows:
        if not (r["month"] and year): bad(f"mois introuvable pour la ligne {r['jour']} {r['num']:02d} {r['label']}"); continue
        d = datetime.date(year, r["month"], r["num"])
        (ok if JOURS[d.weekday()] == r["jour"] else bad)(f"jour de semaine : {r['jour']} {r['num']:02d} {MOIS[r['month']-1]} {year} (réel : {JOURS[d.weekday()]})")
        got.append((d.isoformat(), r["time"], r["label"], r["color"]))
    # contenu par aspect
    allowed = ALLOWED[a.aspect]
    for _, _, label, col in got:
        k = next((k for k, c in COL.items() if col and all(abs(x - y) < 0.03 for x, y in zip(col, c))), None)
        if label in LABEL.values() and next(k2 for k2, v in LABEL.items() if v == label) not in allowed:
            bad(f"« {label} » n'a pas sa place dans le programme du aspect {a.aspect}")
    # 3) PDF contre agendas
    if a.events:
        ev = json.load(open(a.events, encoding="utf-8")); ev = ev.get("events", ev) if isinstance(ev, dict) else ev
        ds = [g[0] for g in got]
        d0 = datetime.date.fromisoformat(min(ds)) if ds else datetime.date.min; d1 = datetime.date.fromisoformat(max(ds)) if ds else datetime.date.max
        exp = [e for e in expected(ev, d0, d1, a.aspect) if e[3] in allowed]
        exp_set = {(d, t, l) for d, t, l, _ in exp}; got_set = {(d, t, l) for d, t, l, _ in got}
        for x in sorted(exp_set - got_set): bad(f"dans l'agenda mais absent du PDF : {x[0]} {x[1] or '(sans heure)'} {x[2]}")
        for x in sorted(got_set - exp_set): bad(f"dans le PDF mais absent de l'agenda : {x[0]} {x[1] or '(sans heure)'} {x[2]}")
        if exp_set == got_set: ok(f"PDF = agendas ({len(exp_set)} lignes : date, heure, titre)")
        for d, t, l, k in exp:
            c = [g[3] for g in got if g[:3] == (d, t, l)]
            if c and c[0] and not all(abs(x - y) < 0.03 for x, y in zip(c[0], COL[k])): bad(f"couleur inattendue pour {d} {l} : {c[0]}")
        if not any("couleur inattendue" in "" for _ in []): pass
    # 4) PDF du mail
    if a.mail_dates:
        md = json.load(open(a.mail_dates, encoding="utf-8"))
        for label, dates in md.items():
            pdf_dates = sorted({g[0] for g in got if g[2] == label})
            pdf_dates_in = [d for d in pdf_dates if d in dates or True]
            for d in dates:
                if d0 <= datetime.date.fromisoformat(d) <= d1 and d not in pdf_dates: bad(f"PDF du mail : {label} le {d} absent du PDF généré")
            for d in pdf_dates:
                if d not in dates: bad(f"PDF généré : {label} le {d} absent du PDF du mail")
        ok("comparaison avec le PDF du mail faite") if bad_n == 0 else None
    print(f"\n{ok_n} OK, {bad_n} écart(s)")
    sys.exit(1 if bad_n else 0)
main()
