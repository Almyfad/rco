#!/usr/bin/env python3
"""Génère le PDF « Programme Activités » du QUATRIÈME ASPECT (Lectorium Rosicrucianum Guadeloupe).
Contenu : Conférence de Renouvellement + Week end de Ville + Odyssée de l'Âme (1er) + agendas 2e, 3e et 4e Aspect.
Le service de Temple public (agenda Public) en fait partie.


Le PDF est fait directement (pas d'export de tableur) : A4 portrait, logo, bloc gris par mois, pastilles
de couleur, titres colorés. Pas de colonnes Desservant / Musique / Accueil / Filtre / Mois : elles ne
servaient qu'au tableur pour choisir les colonnes à imprimer. Style repris de « prgramme-T4.pdf ».

Entrées possibles
  1) événements bruts des agendas « Conférence Renouvellement », « Week-end de Ville », « 1er Aspect » et
     « 2e Aspect » (JSON du connecteur
     Google Calendar : liste d'événements, ou objet {"events": [...]}):
       python3 -I make_programme_pdf.py --events events.json --debut 2027-01-01 --fin 2027-03-31 --out programme.pdf
  2) lignes prêtes (permet de saisir les noms ou d'autres activités) :
       python3 -I make_programme_pdf.py --rows rows.json --out programme.pdf
     rows.json = {"title": "...", "rows": [{"date": "2027-01-31", "time": "09h00", "label": "Week end de Ville",
                  "kind": "we_ville|odyssee|conference|public"}]}
Options : --odyssee-dimanche  place l'Odyssée de l'Âme le dimanche à 11h00, le jour de chaque Week end de Ville
          (comme dans le programme T4 2026), au lieu de suivre l'agenda 1er Aspect.
          --numero-odyssee N  ajoute le numéro à « Odyssée de l'Âme ».
Règle : le PDF ne contient que ce qui est dans les agendas (dates et heures). Événement toute la journée = une ligne par
         jour couvert, sans heure. Rien n'est ajouté ni déduit.
"""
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
CR = FONTS + "google-fonts/ofl/crimsontext/CrimsonText-"          # Crimson Text remplace Garamond
reg("Gar", CR + "Regular.ttf", FONTS + "dejavu/DejaVuSerif.ttf")
reg("GarB", CR + "Bold.ttf", FONTS + "dejavu/DejaVuSerif-Bold.ttf")
reg("GarI", CR + "Italic.ttf", FONTS + "dejavu/DejaVuSerif-Italic.ttf")
reg("Cal", FONTS + "crosextra/Carlito-Regular.ttf")               # Carlito = Calibri
reg("CalB", FONTS + "crosextra/Carlito-Bold.ttf")
reg("CalI", FONTS + "crosextra/Carlito-Italic.ttf")
reg("Ver", DJ)                                                    # DejaVu Sans ~ Verdana
reg("Mon", os.path.join(HERE, "..", "assets", "Montserrat-Regular.ttf"))   # Montserrat Regular (instance statique)

GREY = Color(0.949, 0.949, 0.949)       # bloc du mois
BLUE, GOLD, GREEN = Color(0.329, 0.553, 0.831), Color(0.792, 0.647, 0.361), Color(0.329, 0.51, 0.208)
PURPLE = Color(0.45, 0.30, 0.62)
KINDS = {"we_ville": BLUE, "conference": GOLD, "odyssee": GREEN, "public": GREEN, "aspect2": PURPLE, "aspect3": Color(0.70, 0.30, 0.30), "aspect4": Color(0.20, 0.50, 0.55)}
MOIS = ["Janvier","Février","Mars","Avril","Mai","Juin","Juillet","Août","Septembre","Octobre","Novembre","Décembre"]
JOURS = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]

PW, PH = A4                       # portrait 595.28 x 841.89
S = 1.3                           # agrandissement par rapport aux mesures du PDF de référence
ROW = 19.56                       # hauteur d'une ligne (unités de référence)
TOP0 = 110.0                      # haut de la première ligne
X0, X1 = 50.9, 428.8              # étendue du tableau en unités de référence (bloc du mois -> fin du soulignement)
X_MONTH1 = 198.5                  # fin du bloc gris
X_NUM = 177.3                     # pastille du jour
XC = (X0 + X1) / 2                # centre de l'en-tête
TX = (PW - (X1 - X0) * S) / 2 - X0 * S   # décalage horizontal pour centrer sur la page

def span(st, en):
    """Jours couverts par un événement (fin exclusive pour les événements toute la journée)."""
    d0 = datetime.date.fromisoformat((st.get("date") or st["dateTime"])[:10])
    d1 = datetime.date.fromisoformat((en.get("date") or en["dateTime"])[:10])
    if "date" in st: d1 -= datetime.timedelta(days=1)
    return [d0 + datetime.timedelta(days=k) for k in range((max(d1, d0) - d0).days + 1)]

def to_rows(events, debut, fin, odyssee_dimanche=False):
    """Uniquement ce que contiennent les agendas : date et heure de l'événement, rien d'inventé.
    Événement avec heure -> une ligne à cette heure. Événement toute la journée -> une ligne par jour couvert,
    sans heure (l'heure n'est pas dans l'agenda)."""
    rows = []
    for e in events:
        s = e.get("summary", "").lower().replace("-", " ")
        cal = e.get("_cal", "").lower()[:2]
        if True:
            if "week end de ville" in s or "weekend de ville" in s: label, kind = "Week end de Ville", "we_ville"
            elif "conf" in s and "renouvel" in s: label, kind = "Conférence de Renouvellement", "conference"
            elif "odyss" in s: label, kind = "Odyssée de l'Âme", "odyssee"
            elif cal == "pu" or "service int" in s or "temple public" in s: label, kind = "Service de Temple public", "public"
            elif cal in ("2e", "3e", "4e"): label, kind = e.get("summary", ""), "aspect" + cal[0]
            else: continue
        st, en = e["start"], e["end"]
        if "dateTime" in st:
            dt = datetime.datetime.fromisoformat(st["dateTime"])
            rows.append({"date": dt.date().isoformat(), "time": dt.strftime("%Hh%M"), "label": label, "kind": kind})
        else:
            for d in span(st, en):
                rows.append({"date": d.isoformat(), "time": "", "label": label, "kind": kind})
    return [r for r in rows if debut <= r["date"] <= fin]

ap = argparse.ArgumentParser()
ap.add_argument("--events"); ap.add_argument("--rows"); ap.add_argument("--out", required=True)
ap.add_argument("--debut", default="0000-01-01"); ap.add_argument("--fin", default="9999-12-31")
ap.add_argument("--titre"); ap.add_argument("--odyssee-dimanche", action="store_true", help="obsolète, ignoré")
ap.add_argument("--numero-odyssee")
a = ap.parse_args()
if a.rows:
    data = json.load(open(a.rows, encoding="utf-8"))
else:
    ev = json.load(open(a.events, encoding="utf-8"))
    ev = ev.get("events", ev) if isinstance(ev, dict) else ev
    rows_ = to_rows(ev, a.debut, a.fin)
    if not rows_: sys.exit("Aucun événement dans la période.")
    ds = sorted(r["date"] for r in rows_)
    d0, d1 = datetime.date.fromisoformat(ds[0]), datetime.date.fromisoformat(ds[-1])
    titre = a.titre or (f"Programme Activités {MOIS[d0.month-1]} à {MOIS[d1.month-1]} {d1.year}" if d0.year == d1.year
                        else f"Programme Activités {MOIS[d0.month-1]} {d0.year} à {MOIS[d1.month-1]} {d1.year}")
    data = {"title": titre, "rows": rows_}
if a.numero_odyssee:
    for r in data["rows"]:
        if r.get("kind") == "odyssee": r["label"] = f"Odyssée de l'Âme {a.numero_odyssee}"
rows = sorted(data["rows"], key=lambda r: (r["date"], r["time"]))

c = canvas.Canvas(a.out, pagesize=A4)
c.setTitle(data["title"]); c.setAuthor("Lectorium Rosicrucianum Guadeloupe")
Y = lambda top: PH / S - top      # coordonnée « depuis le haut » (unités de référence) -> reportlab

def start_page():
    if os.path.exists(FILIGRANE): c.drawImage(FILIGRANE, 0, -FILIGRANE_DECALAGE, PW, PH, mask="auto")
    c.saveState(); c.translate(TX, 0); c.scale(S, S)
def end_page():
    c.restoreState()

def text(font, size, x, base, s_, color=black, align="l"):
    c.setFillColor(color); c.setFont(font, size)
    {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[align](x, Y(base), s_)

def header():
    c.drawImage(LOGO, XC - 12.57, Y(60.3), 25.13, 21.82, mask="auto")
    text("Cal", 8.2, XC, 68.6, "Ecole internationale de la Rose-Croix d'Or", align="c")
    text("Mon", 9.7, XC, 82.5, " " * 10 + "L E C T O R I U M    R O S I C R U C I A N U M    G U A D E L O U P E" + " " * 10, align="c")
    c.setFillColor(black); c.rect(X0 + 15.1, Y(83.7), X1 - X0 - 15.1, 0.5, fill=1, stroke=0)
    text("CalI", 8.2, XC, 95.0, data["title"], align="c")

def month_block(top, n, label):
    c.setFillColor(GREY); c.rect(X0, Y(top + n * ROW - 0.3), X_MONTH1 - X0, n * ROW - 0.3, fill=1, stroke=0)
    text("Ver", 9.7, 82.6, top + n * ROW / 2 + 3.3, label, align="c")

by_month = {}
for r in rows: by_month.setdefault(r["date"][:7], []).append(r)
start_page(); header(); top = TOP0
for ym, rs in by_month.items():
    if top + (len(rs) + 1) * ROW > PH / S - 40:           # nouvelle page si besoin
        end_page(); c.showPage(); start_page(); header(); top = TOP0
    month_block(top, len(rs), MOIS[int(ym[5:7]) - 1])
    for i, r in enumerate(rs):
        d = datetime.date.fromisoformat(r["date"]); kind = r.get("kind", "we_ville"); t = top + i * ROW
        text("Gar", 8.9, 172.9, t + 12.5, JOURS[d.weekday()], align="r")
        c.setFillColor(KINDS.get(kind, black)); c.ellipse(X_NUM, Y(t + 1.5), X_NUM + 18.1, Y(t + 18.0), fill=1, stroke=0)
        text("CalB", 11.4, X_NUM + 9.05, t + 13.7, f"{d.day:02d}", white, "c")
        text("Gar", 9.7, 219.3, t + 12.7, r["time"], align="c")
        text("GarB", 13.0, 242.2, t + 13.7, r["label"], KINDS.get(kind, black))
    top += (len(rs) + 1) * ROW                            # une ligne vide entre les mois
end_page(); c.save()
