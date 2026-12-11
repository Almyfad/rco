#!/usr/bin/env python3
"""Génère le PDF « Programme Desservants » (Lectorium Rosicrucianum Guadeloupe).

Page(s) 1 : toutes les activités de la Guadeloupe (agendas Conférence Renouvellement, Week-end de Ville, Public,
1er / 2e / 3e / 4e Aspect), même présentation que les programmes par aspect, avec trois colonnes collées au titre :
Desservant, Musique, Accueil. Seuls le Service de Temple public et le Week end de Ville ont des desservants
(règles ci-dessous) ; les autres activités (conférences, Ecclesia, Odyssée...) n'ont aucun nom (autre programme, autre skill).
Page(s) suivante(s) : « Par personne » : pour chacun, ses dates et son rôle.

Règles d'effectif : Service de Temple public = 1 desservant, 1 musique, 2 accueil ;
                   Week end de Ville = 2 desservants, 1 musique, 2 accueil.
Une même personne n'occupe qu'un seul poste par activité (contrôlé).

  python3 -I make_desservants_pdf.py --events events.json --liste liste.json --propose proposition.json --debut ... --fin ...
  python3 -I make_desservants_pdf.py --events events.json --affectations aff.json --debut ... --fin ... --out p.pdf

--events       événements bruts des agendas (avec "_cal": "Public" / "2e Aspect" / "3e Aspect" / "4e Aspect" si besoin)
--liste        JSON des personnes possibles (tiré de « Liste Desservants ») :
               {"Week end de Ville": {"desservant": [...]}, "Service de Temple public": {"desservant": [...]},
                "musique": [...], "accueil": [...]}
--propose      écrit une PROPOSITION d'affectations (personne la moins servie d'abord) à faire valider ; pas de PDF
--affectations JSON validé {"AAAA-MM-JJ|Titre": {"desservant": [...], "musique": [...], "accueil": [...]}} ;
               manque = « A définir »"""
import json, sys, os, datetime, argparse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import Color, black, white

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "..", "assets", "logo.png")
FILIGRANE = os.path.join(HERE, "..", "assets", "rose-filigrane.png")   # rose en fond de page (15 %), A4 ; supprimer le fichier pour la désactiver
FILIGRANE_DECALAGE = 45           # points : la rose est descendue d'environ 1,5 ligne
FONTS = "/usr/share/fonts/truetype/"
DJ = FONTS + "dejavu/DejaVuSans.ttf"
def reg(name, path, fallback=DJ):
    try: pdfmetrics.registerFont(TTFont(name, path))
    except Exception: pdfmetrics.registerFont(TTFont(name, fallback))
CR = FONTS + "google-fonts/ofl/crimsontext/CrimsonText-"
reg("Gar", CR + "Regular.ttf", FONTS + "dejavu/DejaVuSerif.ttf")
reg("GarB", CR + "Bold.ttf", FONTS + "dejavu/DejaVuSerif-Bold.ttf")
reg("Cal", FONTS + "crosextra/Carlito-Regular.ttf")
reg("CalB", FONTS + "crosextra/Carlito-Bold.ttf")
reg("CalI", FONTS + "crosextra/Carlito-Italic.ttf")
reg("Ver", DJ)
reg("Mon", os.path.join(HERE, "..", "assets", "Montserrat-Regular.ttf"))

GREY = Color(0.949, 0.949, 0.949)
BLUE, GOLD, GREEN = Color(0.329, 0.553, 0.831), Color(0.792, 0.647, 0.361), Color(0.329, 0.51, 0.208)
KINDS = {"we_ville": BLUE, "conference": GOLD, "odyssee": GREEN, "public": GREEN, "aspect2": Color(0.45, 0.30, 0.62),
         "aspect3": Color(0.70, 0.30, 0.30), "aspect4": Color(0.20, 0.50, 0.55)}
STAFF = {"public": (1, 1, 2), "we_ville": (2, 1, 2)}      # (desservants, musique, accueil)
ROLES = ["Desservant", "Musique", "Accueil"]
MOIS = ["Janvier","Février","Mars","Avril","Mai","Juin","Juillet","Août","Septembre","Octobre","Novembre","Décembre"]
JOURS = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]

def span(st, en):
    d0 = datetime.date.fromisoformat((st.get("date") or st["dateTime"])[:10])
    d1 = datetime.date.fromisoformat((en.get("date") or en["dateTime"])[:10])
    if "date" in st: d1 -= datetime.timedelta(days=1)
    return [d0 + datetime.timedelta(days=k) for k in range((max(d1, d0) - d0).days + 1)]

def to_rows(events, debut, fin):
    """Seulement ce que contiennent les agendas (date, heure, titre) ; heure vide si l'événement dure toute la journée."""
    rows = []
    for e in events:
        s = e.get("summary", "").lower().replace("-", " "); cal = e.get("_cal", "").lower()[:2]
        if "week end de ville" in s or "weekend de ville" in s: label, kind = "Week end de Ville", "we_ville"
        elif "conf" in s and "renouvel" in s: label, kind = "Conférence de Renouvellement", "conference"
        elif "odyss" in s: label, kind = "Odyssée de l'Âme", "odyssee"
        elif cal in ("2e", "3e", "4e"): label, kind = e.get("summary", ""), "aspect" + cal[0]
        elif cal == "pu" or "service int" in s or "temple public" in s: label, kind = "Service de Temple public", "public"
        else: continue
        st, en = e["start"], e["end"]
        if "dateTime" in st:
            dt = datetime.datetime.fromisoformat(st["dateTime"])
            rows.append({"date": dt.date().isoformat(), "time": dt.strftime("%Hh%M"), "label": label, "kind": kind})
        else:
            for d in span(st, en): rows.append({"date": d.isoformat(), "time": "", "label": label, "kind": kind})
    return sorted([r for r in rows if debut <= r["date"] <= fin], key=lambda r: (r["date"], r["time"]))

POOL_KEY = {"we_ville": "Week end de Ville", "public": "Service de Temple public"}
def propose(rows, liste):
    """Personne la moins servie d'abord (égalité : ordre de la liste). Une personne = un seul poste par activité."""
    cnt, out = {}, {}
    def pick(pool, n, used, role):
        got = []
        for _ in range(n):
            ok = [p_ for p_ in pool if p_ not in used and p_ not in got]
            if not ok: break
            p_ = min(ok, key=lambda x: (cnt.get((role, x), 0), pool.index(x))); got.append(p_); cnt[(role, p_)] = cnt.get((role, p_), 0) + 1
        return got
    for r in rows:
        if r["kind"] not in STAFF: continue
        nd, nm, na = STAFF[r["kind"]]
        d = pick(liste.get(POOL_KEY[r["kind"]], {}).get("desservant", []), nd, [], "d" + r["kind"])
        m = pick(liste.get("musique", []), nm, d, "m")
        acc = pick(liste.get("accueil", []), na, d + m, "a")
        out[f"{r['date']}|{r['label']}"] = {"desservant": d, "musique": m, "accueil": acc}
    return out

ap = argparse.ArgumentParser()
ap.add_argument("--events", required=True); ap.add_argument("--affectations"); ap.add_argument("--liste")
ap.add_argument("--propose"); ap.add_argument("--out"); ap.add_argument("--titre")
ap.add_argument("--debut", default="0000-01-01"); ap.add_argument("--fin", default="9999-12-31")
a = ap.parse_args()
ev = json.load(open(a.events, encoding="utf-8")); ev = ev.get("events", ev) if isinstance(ev, dict) else ev
rows = to_rows(ev, a.debut, a.fin)
if not rows: sys.exit("Aucune activité dans la période.")
if a.propose:
    if not a.liste: sys.exit("--propose demande --liste")
    json.dump(propose(rows, json.load(open(a.liste, encoding="utf-8"))), open(a.propose, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Proposition écrite :", a.propose, "- à relire avant de l'utiliser avec --affectations"); sys.exit(0)
if not a.out: sys.exit("--out est obligatoire")
aff = json.load(open(a.affectations, encoding="utf-8")) if a.affectations else {}
warn = []
for r in rows:
    if r["kind"] not in STAFF: r["cols"] = [[], [], []]; continue
    x = aff.get(f"{r['date']}|{r['label']}", {})
    r["cols"] = [x.get(k) or ["A définir"] for k in ("desservant", "musique", "accueil")]
    names = [n for col in r["cols"] for n in col if n != "A définir"]
    for n in set(names):
        if names.count(n) > 1: warn.append(f"{n} occupe 2 postes le {r['date']} ({r['label']})")
    for k, need in zip(range(3), STAFF[r["kind"]]):
        got = [n for n in r["cols"][k] if n != "A définir"]
        if got and len(got) != need: warn.append(f"{ROLES[k]} : {len(got)} personne(s) au lieu de {need} le {r['date']} ({r['label']})")
for w in warn: print("ATTENTION :", w, file=sys.stderr)
ds = [r["date"] for r in rows]
d0, d1 = datetime.date.fromisoformat(ds[0]), datetime.date.fromisoformat(ds[-1])
titre = a.titre or (f"Programme Desservants {MOIS[d0.month-1]} à {MOIS[d1.month-1]} {d1.year}" if d0.year == d1.year
                    else f"Programme Desservants {MOIS[d0.month-1]} {d0.year} à {MOIS[d1.month-1]} {d1.year}")

# --- mise en page (unités de référence du PDF T4, puis mise à l'échelle pour tenir en largeur) ---
PW, PH = A4
ROW, TOP0 = 19.56, 118.0
X0, X_MONTH1, X_NUM = 50.9, 198.5, 177.3
X_LAB, X_TIME, X_DAY = 242.2, 219.3, 172.9
GAP, PAD, NS = 8.0, 4.0, 8.9        # écart entre colonnes (collées), marge interne, corps des noms
lab_w = max(pdfmetrics.stringWidth(r["label"], "GarB", 13.0) for r in rows)
heads = ["Desservant", "Musique", "Accueil"]
widths = [max([pdfmetrics.stringWidth(h, "CalB", 9.5) for h in [heads[i]]] +
              [pdfmetrics.stringWidth(n, "Gar", NS) for r in rows for n in r["cols"][i]]) for i in range(3)]
x_cols, x = [], X_LAB + lab_w + 14.0
for w in widths: x_cols.append(x); x += w + GAP
X1 = x - GAP + PAD
S = min(1.3, (PW - 2 * 28.0) / (X1 - X0))
TX = (PW - (X1 - X0) * S) / 2 - X0 * S
XC = (X0 + X1) / 2

c = canvas.Canvas(a.out, pagesize=A4)
c.setTitle(titre); c.setAuthor("Lectorium Rosicrucianum Guadeloupe")
Y = lambda top: PH / S - top
def start_page():
    if os.path.exists(FILIGRANE): c.drawImage(FILIGRANE, 0, -FILIGRANE_DECALAGE, PW, PH, mask="auto")
    c.saveState(); c.translate(TX, 0); c.scale(S, S)
def end_page(): c.restoreState()
def text(font, size, x, base, s_, color=black, align="l"):
    c.setFillColor(color); c.setFont(font, size)
    {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[align](x, Y(base), s_)
def header(cols=True):
    c.drawImage(LOGO, XC - 12.57, Y(60.3), 25.13, 21.82, mask="auto")
    text("Cal", 8.2, XC, 68.6, "Ecole internationale de la Rose-Croix d'Or", align="c")
    text("Mon", 9.7, XC, 82.5, " " * 10 + "L E C T O R I U M    R O S I C R U C I A N U M    G U A D E L O U P E" + " " * 10, align="c")
    c.setFillColor(black); c.rect(X0 + 15.1, Y(83.7), X1 - X0 - 15.1, 0.5, fill=1, stroke=0)
    text("CalI", 8.2, XC, 95.0, titre, align="c")
    if cols:
        for i, h in enumerate(heads): text("CalB", 9.5, x_cols[i], 112.0, h, GOLD)
def rh(r): return max(ROW, max(len(col) for col in r["cols"]) * 10.2 + 9.0)

by_month = {}
for r in rows: by_month.setdefault(r["date"][:7], []).append(r)
start_page(); header(); top = TOP0
for ym, rs in by_month.items():
    H = sum(rh(r) for r in rs)
    if top + H + ROW > PH / S - 40:
        end_page(); c.showPage(); start_page(); header(); top = TOP0
    c.setFillColor(GREY); c.rect(X0, Y(top + H - 0.3), X_MONTH1 - X0, H - 0.3, fill=1, stroke=0)
    text("Ver", 9.7, 82.6, top + H / 2 + 3.3, MOIS[int(ym[5:7]) - 1], align="c")
    t = top
    for r in rs:
        h = rh(r); d = datetime.date.fromisoformat(r["date"]); col = KINDS[r["kind"]]; mid = t + h / 2
        text("Gar", 8.9, X_DAY, mid + 3.0, JOURS[d.weekday()], align="r")
        c.setFillColor(col); c.ellipse(X_NUM, Y(mid - 8.25), X_NUM + 18.1, Y(mid + 8.25), fill=1, stroke=0)
        text("CalB", 11.4, X_NUM + 9.05, mid + 4.2, f"{d.day:02d}", white, "c")
        text("Gar", 9.7, X_TIME, mid + 3.2, r["time"], align="c")
        text("GarB", 13.0, X_LAB, mid + 4.2, r["label"], col)
        for i, names in enumerate(r["cols"]):
            y0 = mid - len(names) * 10.2 / 2 + 8.0
            for k, n in enumerate(names): text("Gar", NS, x_cols[i], y0 + k * 10.2, n)
        t += h
    top += H + ROW
end_page()

# --- pages « Par personne » ---
people = {}
for r in rows:
    if r["kind"] not in STAFF: continue
    for k, col in enumerate(r["cols"]):
        for n in col:
            if n != "A définir": people.setdefault(n, []).append((r["date"], r["time"], r["label"], r["kind"], ROLES[k]))
if people:
    c.showPage(); start_page(); header(False)
    text("GarB", 14, XC, 112.0, "Par personne", GOLD, "c")
    top = TOP0 + 12
    for name in sorted(people):
        lst = sorted(people[name]); H = len(lst) * ROW
        if top + H + ROW > PH / S - 40:
            end_page(); c.showPage(); start_page(); header(False); top = TOP0
        c.setFillColor(GREY); c.rect(X0, Y(top + H - 0.3), X_MONTH1 - X0, H - 0.3, fill=1, stroke=0)
        fs = min(9.7, 9.7 * 118.0 / pdfmetrics.stringWidth(name, "Ver", 9.7))
        text("Ver", fs, 82.6, top + H / 2 + 3.3, name, align="c")
        for i_, (dd, tt, lab, kd, role) in enumerate(lst):
            d = datetime.date.fromisoformat(dd); t = top + i_ * ROW; col = KINDS[kd]
            text("Gar", 8.9, X_DAY, t + 12.5, f"{JOURS[d.weekday()]} {MOIS[d.month-1][:4].lower()}.", align="r")
            c.setFillColor(col); c.ellipse(X_NUM, Y(t + 1.5), X_NUM + 18.1, Y(t + 18.0), fill=1, stroke=0)
            text("CalB", 11.4, X_NUM + 9.05, t + 13.7, f"{d.day:02d}", white, "c")
            text("Gar", 9.7, X_TIME, t + 12.7, tt, align="c")
            text("GarB", 13.0, X_LAB, t + 13.7, f"{lab}", col)
            text("Gar", NS + 1, x_cols[0], t + 13.2, role)
        top += H + ROW
    end_page()
c.save()
