"""Dessine les images animées du profil GitHub de Doha Saif.

Tout part du carré des contributions : le nom et les portes. Le texte est converti en tracés, donc il s'affiche
pareil partout. Lancer : python3 outils/profil.py
"""
import io, random
from pathlib import Path
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ICI = Path(__file__).parent
SORTIE = ICI.parent / "images"

# Une seule palette : prune, lilas, cuivre. Les gris sont tous teintés de prune.
FOND, TEXTE, DOUX, ETEINT, TRAIT = "#ffffff", "#2b1030", "#6a4f70", "#eadcea", "#e5d3e3"
ACCENT, LUMIERE, SECOND, BATTANT, CADRE = "#9a431b", "#f0a273", "#8a5a94", "#6a4470", "#47204f"
PAS = 840 / 53               # 53 semaines, comme l'année de contributions
B = 33 * PAS                 # la verticale de droite dans l'en-tête
MARGE, MARGE_T = 24, 16      # marge blanche autour, écran et téléphone

# ---------------------------------------------------------------- texte
_polices = {}
def police(nom, graisse):
    if (nom, graisse) not in _polices:
        f = instantiateVariableFont(TTFont(ICI / "polices" / f"{nom}.woff2"), {"wght": graisse})
        f.flavor = None
        t = io.BytesIO(); f.save(t)
        _polices[nom, graisse] = (f.getGlyphSet(), f.getGlyphOrder(), hb.Font(hb.Face(t.getvalue())), f["head"].unitsPerEm)
    return _polices[nom, graisse]

def texte(s, x, y, taille, nom="radio-canada", graisse=500, ancre="debut"):
    """Renvoie (tracé, largeur). y est la ligne de base."""
    glyphes, ordre, fonte, upm = police(nom, graisse)
    b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(fonte, b, {"kern": True, "liga": True})
    e = taille / upm
    largeur = sum(p.x_advance for p in b.glyph_positions) * e
    if ancre == "fin": x -= largeur
    if ancre == "milieu": x -= largeur / 2
    stylo = SVGPathPen(glyphes, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for i, p in zip(b.glyph_infos, b.glyph_positions):
        glyphes[ordre[i.codepoint]].draw(TransformPen(stylo, (e, 0, 0, -e, x + p.x_offset * e, y - p.y_offset * e)))
        x += p.x_advance * e
    return stylo.getCommands(), largeur

def ligne(s, x, y, taille, classe, **k):
    return f'<path class="{classe}" d="{texte(s, x, y, taille, **k)[0]}"/>'

def coupe(s, largeur, taille, **k):
    lignes, cours = [], ""
    for mot in s.split(" "):
        essai = f"{cours} {mot}".strip()
        if texte(essai, 0, 0, taille, **k)[1] > largeur and cours: lignes.append(cours); cours = mot
        else: cours = essai
    return lignes + [cours]

# ---------------------------------------------------------------- nom
LETTRES = {
    "D": ["1111.", "1...1", "1...1", "1...1", "1...1", "1...1", "1111."],
    "O": [".111.", "1...1", "1...1", "1...1", "1...1", "1...1", ".111."],
    "H": ["1...1", "1...1", "1...1", "11111", "1...1", "1...1", "1...1"],
    "A": [".111.", "1...1", "1...1", "11111", "1...1", "1...1", "1...1"],
    "S": [".1111", "1....", "1....", ".111.", "....1", "....1", "1111."],
    "I": ["11111", "..1..", "..1..", "..1..", "..1..", "..1..", "11111"],
    "F": ["11111", "1....", "1....", "1111.", "1....", "1....", "1...."],
}
def nom(mots, colonnes, pas, y0, depart=0.0):
    """Le nom écrit dans une grille de contributions (7 jours de haut)."""
    large = lambda m: len(m) * 6 - 1
    if len(mots) == 2: places = [0, colonnes - large(mots[1])]
    else: places = [0]
    allume = {(places[k] + n * 6 + i, j) for k, m in enumerate(mots) for n, c in enumerate(m) for j, l in enumerate(LETTRES[c]) for i, p in enumerate(l) if p == "1"}
    r, h = pas * .82, random.Random(7)
    s = []
    for i in range(colonnes):
        for j in range(7):
            a = f'x="{i * pas:.2f}" y="{y0 + j * pas:.2f}" width="{r:.2f}" height="{r:.2f}" rx="{pas * .14:.1f}"'
            if (i, j) in allume: s.append(f'<rect class="ac n" style="animation-delay:{depart + i * .022 + h.random() * .25:.2f}s" {a}/>')
            else: s.append(f'<rect class="et" {a}/>')
    return "".join(s)

# ---------------------------------------------------------------- portes
PORTE = ["...cccc...", "..c....c..", ".c......c.", "c........c", "c........c", "c........c", ".c......c.", ".c......c.",
         ".c......c.", ".c......c.", ".c......c.", ".c......c.", ".c......c.", ".c......c.", ".c......c.", ".c......c."]
def porte(x, y, pas, rang, fermee=False):
    """Un arc outrepassé de 10 carrés sur 16. Il s'ouvre du centre vers les bords."""
    r, s = pas * .84, []
    for j, l in enumerate(PORTE):
        dedans = [i for i, p in enumerate(l) if p == "." and "c" in l[:i] and "c" in l[i:]]
        for i, p in enumerate(l):
            a = f'x="{x + i * pas:.1f}" y="{y + j * pas:.1f}" width="{r:.1f}" height="{r:.1f}" rx="{pas * .14:.1f}"'
            if p == "c": s.append(f'<rect class="ca" {a}/>')
            elif i in dedans:
                loin = abs(i - 4.5)
                bord = i in (min(dedans), max(dedans)) and j > 1
                if fermee or bord: s.append(f'<rect class="ba" {a}/>')
                else: s.append(f'<rect class="lu o" style="animation-delay:{.5 + rang * .16 + loin * .11:.2f}s" {a}/>')
    if fermee:
        s.append(f'<rect class="lu" x="{x + 5 * pas - pas * .08 - .9:.1f}" y="{y + 1 * pas:.1f}" width="1.8" height="{15 * pas - pas * .16:.1f}"/><rect class="lu" x="{x + 6 * pas:.1f}" y="{y + 10 * pas:.1f}" width="{r:.1f}" height="{r:.1f}" rx="{pas * .14:.1f}"/>')
    else:
        # la lumière sur le sol
        for j, (g, d) in enumerate([(2, 8), (1, 9), (0, 10)]):
            for i in range(g, d): s.append(f'<rect class="so o2" style="animation-delay:{.9 + rang * .16 + j * .1:.2f}s" x="{x + i * pas:.1f}" y="{y + (16.4 + j) * pas:.1f}" width="{r:.1f}" height="{r:.1f}" rx="{pas * .14:.1f}"/>')
    return "".join(s)

# ---------------------------------------------------------------- fichiers
def svg(fichier, l, h, contenu, titre, x0=0.0, marge=0):
    """Sans marge, le texte s'aligne sur celui de GitHub. Avec le mode sombre, une feuille blanche garde sa marge."""
    if marge: svg(fichier + "-sombre", l + 2 * marge, h, contenu, titre, x0=x0 - marge)
    style = (f".tx{{fill:{TEXTE}}}.do{{fill:{DOUX}}}.ac{{fill:{ACCENT}}}.et{{fill:{ETEINT}}}.se{{fill:{SECOND}}}.ca{{fill:{CADRE}}}.ba{{fill:{BATTANT}}}.lu{{fill:{LUMIERE}}}.so{{fill:#fbe3d5}}"
             f".tr{{stroke:{TRAIT};stroke-width:1.5}}.n{{animation:n .4s ease-out backwards}}@keyframes n{{from{{fill:{ETEINT}}}}}"
             f".o{{animation:o .35s ease-out backwards}}@keyframes o{{from{{fill:{BATTANT}}}}}.o2{{animation:s .5s ease-out backwards}}@keyframes s{{from{{fill:{FOND}}}}}"
             "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    SORTIE.mkdir(exist_ok=True)
    x = x0
    (SORTIE / f"{fichier}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.2f} 0 {l:.2f} {h:.0f}" role="img" aria-label="{titre}"><title>{titre}</title><style>{style}</style><rect x="{x - 1:.2f}" y="-1" width="{l + 2:.2f}" height="{h + 2:.0f}" fill="{FOND}"/>{contenu}</svg>', encoding="utf-8")

def entete():
    titre = "Doha Saif, Software Engineer. Développeuse full stack, élève ingénieure ILISI."
    c = nom(["DOHA", "SAIF"], 53, PAS, 24)
    c += ligne("Software Engineer", 0, 208, 50, "tx", nom="kufam", graisse=700) + ligne("Développeuse full stack", 0, 260, 30, "ac", nom="kufam", graisse=700)
    for k, l in enumerate(("Élève ingénieure ILISI", "FST Mohammedia, Maroc")): c += ligne(l, B, 196 + k * 30, 22, "do")
    svg("accueil", 840, 288, c, titre, marge=MARGE)
    p = 420 / 23
    c = nom(["DOHA"], 23, p, 16) + nom(["SAIF"], 23, p, 16 + 8 * p, .5); y = 16 + 15 * p + 58
    c += ligne("Software Engineer", 0, y, 43, "tx", nom="kufam", graisse=700) + ligne("Développeuse full stack", 0, y + 42, 28, "ac", nom="kufam", graisse=700); y += 84
    for l in ("Élève ingénieure ILISI", "FST Mohammedia, Maroc"): c += ligne(l, 0, y, 22, "do"); y += 30
    svg("accueil-mobile", 420, y + 4, c, titre, marge=MARGE_T)

# Les portes mènent aux pages de Doha. « Projets » ouvre la liste de ses dépôts :
# un nouveau projet y apparaît tout seul, il n'y a rien à redessiner.
PORTES = [("projets", "Projets", "Tous mes projets sur GitHub"), ("site", "Site", "Mon site"), ("cv", "CV", "Mon CV"), ("linkedin", "LinkedIn", "Mon profil LinkedIn"), ("mail", "E-mail", "M’écrire à saifdoha71@gmail.com")]
def portes():
    """Une seule galerie, découpée en 5 images pour que chaque porte soit un lien."""
    q, qt = 840 / 74, 420 / 66                       # 5 portes de 10 carrés, 4 vides de 6 (4 sur téléphone)
    for suffixe, m, mt in (("", 0, 0), ("-sombre", MARGE, MARGE_T)):
        tr, trt = (840 + 2 * m) / 5, (420 + 2 * mt) / 5
        for k, (cle, mot, dit) in enumerate(PORTES):
            x = k * 16 * q
            svg(f"porte-{cle}{suffixe}", tr, 20 * q + 52, porte(x, 8, q, k) + ligne(mot, x + 5 * q, 20 * q + 28, 23, "tx", graisse=700, ancre="milieu"), dit, x0=k * tr - m)
            x = k * 14 * qt
            svg(f"porte-{cle}-mobile{suffixe}", trt, 20 * qt + 44, porte(x, 6, qt, k) + ligne(mot, x + 5 * qt, 20 * qt + 24, 17, "tx", graisse=700, ancre="milieu"), dit, x0=k * trt - mt)

def titre(fichier, texte1):
    svg(fichier, 840, 82, ligne(texte1, 0, 58, 32, "tx", nom="kufam", graisse=700), texte1, marge=MARGE)
    svg(fichier + "-mobile", 420, 76, ligne(texte1, 0, 54, 30, "tx", nom="kufam", graisse=700), texte1, marge=MARGE_T)

PRESENTATION = [
    ("Formation", "Cycle ingénieur ILISI, FST Mohammedia. Logiciel et intégration des systèmes informatiques."),
    ("Terrain", "Stage en développement logiciel, août 2026, à la Direction provinciale de l’agriculture de Benslimane."),
    ("Je code en", "C, C++, Java, C#, PHP, JavaScript, TypeScript et SQL."),
    ("J’utilise", "React, Angular, Node.js, NestJS, ASP.NET Core, Linux et Git."),
    ("Je parle", "Arabe, français et anglais."),
]
def presentation():
    dit = " ".join(f"{a} : {b}" for a, b in PRESENTATION)
    for f, l, g, t, i, m in (("presentation", 840, 13 * PAS, 21, 30, MARGE), ("presentation-mobile", 420, 0, 22, 30, MARGE_T)):
        c, y = "", 0
        for a, b in PRESENTATION:
            c += f'<path class="tr" d="M0 {y + .75}H{l}"/>' + ligne(a, 0, y + 40, 24, "ac", nom="kufam", graisse=700)
            v = y + 40 if g else y + 74
            for x in coupe(b, l - g, t): c += ligne(x, g, v, t, "tx"); v += i
            y = v - i + 24
        svg(f, l, y + 4, c, dit, marge=m)

ICONES = {
    "agriflow": """
............
......ccc...
.....cccc...
.ll..ccc....
.lll.c......
..llcc......
...lc.......
....c.......
....c.......
pppppppppp..
.pppppppp...
............""",
    "qtruck": """
............
.cc.cc......
.c...c......
.cc.cc......
..ccc.......
...c........
...c..llll..
.lllllpplll.
.lllllpplll.
.llllllllll.
..ll....ll..
..ll....ll..""",
    "studybox": """
............
.lllllllll..
.l.......l..
.l.c.ppp.l..
.l.......l..
.l.c.ppp.l..
.l.......l..
.l.c.ppp.l..
.l.......l..
.lllllllll..
............
............""",
    "mapai": """
............
...lllll....
..l.....l...
.l..ccc..l..
.l..ccc..l..
.l..ccc..l..
..l.....l...
...lllll....
.......lll..
........lll.
.........l..
............""",
    "poissons": """
............
......cc....
c....cccc...
cc..cccccc..
cccccccc.cc.
cc.cccccccc.
c....ccccc..
......cc....
.ll.........
lll..ll..ll.
.ll.lll.lll.
.....ll..ll.""",
    "rfid": """
............
..........c.
........ccc.
......ccc...
....ccc.....
..ccc.......
.llc...pppp.
.ll....p..p.
.ll....pppp.
.ll.........
llll........
............""",
}
def icone(nom, x, y, pas):
    c, r = {"l": "tx", "c": "ac", "p": "se"}, pas * .82
    return "".join(f'<rect class="{c[p]}" x="{x + i * pas:.1f}" y="{y + j * pas:.1f}" width="{r:.1f}" height="{r:.1f}" rx="{pas * .14:.1f}"/>'
                   for j, l in enumerate(ICONES[nom].strip().split("\n")) for i, p in enumerate(l) if p != ".")

# Du plus parlant au moins parlant. Le lien de chaque projet est dans le README.
PROJETS = [
    ("agriflow", "AgriFlow", "Le suivi des dossiers de subvention, créé en stage. Code privé."),
    ("qtruck", "Q-Truck", "Un robot ESP32 avec une pince, piloté depuis un téléphone."),
    ("studybox", "StudyBox", "Cours, notes, planning et quiz. React, NestJS et MySQL."),
    ("mapai", "MapAI", "Trouver l’outil d’IA adapté à son besoin. React, PHP et MySQL."),
    ("poissons", "Banc de poissons", "Une simulation en temps réel, écrite en C avec GTK."),
    ("rfid", "Barrière RFID", "Une barrière de parking qui s’ouvre avec un badge. ESP32 et C++."),
]
def projets():
    """Une image par projet, pour que chaque ligne soit un lien."""
    for cle, a, b in PROJETS:
        for suffixe, l, g, t, e, m in (("", 840, 8 * PAS, 21, 1, MARGE), ("-mobile", 420, 5 * 420 / 23, 21, .76, MARGE_T)):
            c = f'<path class="tr" d="M0 .75H{l}"/>' + icone(cle, 0, 14, PAS / 2 * e)
            c += ligne(a, g, 46, 25, "tx", nom="kufam", graisse=700); v = 78
            for x in coupe(b, l - g - (50 if not suffixe else 0), t): c += ligne(x, g, v, t, "do"); v += 28
            f = 3.8                                                  # la flèche : cette ligne est un lien
            c += "".join(f'<rect class="ac" x="{l - 21 + i * f:.1f}" y="{30 + j * f:.1f}" width="3.2" height="3.2"/>' for i, j in [(0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (2, 0), (3, 1), (3, 3), (2, 4)])
            svg(f"projet-{cle}{suffixe}", l, max(v - 28 + 24, 14 + 12 * PAS / 2 * e + 12), c, f"{a} : {b}", marge=m)

def bouton():
    """Un bouton juste à sa taille : la zone cliquable ne dépasse pas."""
    mot, t, h = "Essayer les démos", 24, 64
    trace, w, *_ = texte(mot, 26, h / 2 + t * .34, t, graisse=700)
    L = round(w + 86)
    c = f'<rect fill="#9a431b" width="{L}" height="{h}" rx="6"/><path fill="#fff" d="{trace}"/>'
    c += "".join(f'<rect fill="#fff" x="{26 + w + 14 + i * 3.8:.1f}" y="{h / 2 - 9 + j * 3.8:.1f}" width="3.2" height="3.2"/>' for i, j in [(0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (2, 0), (3, 1), (3, 3), (2, 4)])
    (SORTIE / "voir-projets.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{h}" viewBox="0 0 {L} {h}" role="img" aria-label="{mot}"><title>{mot}</title>{c}</svg>')

if __name__ == "__main__":
    for f in SORTIE.glob("*.svg"): f.unlink()
    entete(); titre("titre-presentation", "En bref"); presentation(); titre("titre-projets", "Mes projets"); projets(); bouton(); titre("titre-portes", "Me trouver"); portes()
    print(sum(f.stat().st_size for f in SORTIE.glob("*.svg")) // 1024, "Ko en", len(list(SORTIE.glob("*.svg"))), "images")
