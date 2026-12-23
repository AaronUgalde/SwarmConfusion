"""Figura principal del paper 1: porcentaje de semillas que evolucionan enjambre según el giro del depredador.
uso: python3 scripts/figuras/fig_mapa.py [--datos]   (desde la raíz del repo)
  --datos rehace figuras/fig_mapa.csv desde los CSV de la vara única (runs/mecanismo/2026-12-22/, no están en git).
Sale figuras/fig_mapa.svg y, si está rsvg-convert, también .pdf y .png. Rótulos en inglés, para el paper."""
import csv, math, shutil, subprocess, sys, collections

CSV = "figuras/fig_mapa.csv"
if "--datos" in sys.argv:
    filas = {}
    for a in ("vara_mapa", "vara", "vara_recta_evo", "vara_una"):
        for r in csv.DictReader(open(f"runs/mecanismo/2026-12-22/{a}.csv")):
            c = r["cond"]
            usa = a == "vara_mapa" or (c.startswith("exacta") and c.endswith(("_sin_unif", "_recta")))
            if usa and r["prueba"] == "sola_central":
                filas[c, int(r["seed"][4:])] = r["dens_fin"]
    with open(CSV, "w", newline="") as h:
        w = csv.writer(h); w.writerow(["condicion", "semilla", "densidad_vara"])
        w.writerows([c, s, d] for (c, s), d in sorted(filas.items()))

D = collections.defaultdict(list)
for r in csv.DictReader(open(CSV)):
    D[r["condicion"]].append(float(r["densidad_vara"]))

def wilson(k, n, z=1.96):
    p = k / n; m = 1 + z * z / n
    c = (p + z * z / (2 * n)) / m; e = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / m
    return max(0, c - e), min(1, c + e)

AZUL, NARANJA, AQUA, VIOLETA = "#257de0", "#f47230", "#00b894", "#6a4ce2"
TX, TX2, REJ = "#191919", "#666666", "#e4e4e4"
G = ["03", "06", "08", "10", "12", "24", "57"]
# (sufijo, color, marca, guion, desplazamiento en x)
CON = ("_con", AZUL, "c", "", -2.6)
SIN = ("_sin", NARANJA, "s", "", 2.6)
PAN = [("A", "Exact information", "exacta", [CON, SIN]),
       ("B", "Binary retina (Olson et al.)", "retina", [CON, SIN]),
       ("C", "Exact information, no confusion", "exacta",
        [("_sin_recta", VIOLETA, "d", "", -5.2), ("_sin_unif", AQUA, "t", "4 2.5", 0), ("_sin", NARANJA, "s", "", 5.2)])]
W, H, X0, PW, GAP, Y0, PH = 504, 200, 36, 144, 14, 54, 112
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" font-family="Times New Roman, Times, STIX Two Text, serif" font-size="9" fill="{TX}">',
     f'<rect width="{W}" height="{H}" fill="#fff"/>']
T = lambda x, y, s, **k: o.append(f'<text x="{x:.1f}" y="{y:.1f}"' + "".join(f' {a.replace("_", "-")}="{b}"' for a, b in k.items()) + f'>{s}</text>')
Y = lambda p: Y0 + PH * (1 - p)

def marca(m, x, y, c):
    r = 3.2; b = f'fill="{c}" stroke="#fff" stroke-width="1"'
    if m == "c": o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" {b}/>')
    elif m == "s": o.append(f'<rect x="{x-2.9:.1f}" y="{y-2.9:.1f}" width="5.8" height="5.8" {b}/>')
    else:
        q = [(0, -4.1), (3.7, 0), (0, 4.1), (-3.7, 0)] if m == "d" else [(0, -3.9), (3.8, 2.9), (-3.8, 2.9)]
        o.append('<polygon points="' + " ".join(f"{x+a:.1f},{y+d:.1f}" for a, d in q) + f'" {b}/>')

def leyenda(x, y, color, m, guion, s):
    o.append(f'<line x1="{x}" x2="{x+16}" y1="{y-2.8}" y2="{y-2.8}" stroke="{color}" stroke-width="1.6" stroke-dasharray="{guion}"/>')
    marca(m, x + 8, y - 2.8, color); T(x + 20, y, s)

for i, (letra, tit, dep, ser) in enumerate(PAN):
    x0 = X0 + i * (PW + GAP)
    X = lambda g: x0 + 11 + (PW - 22) * G.index(g) / 6
    T(x0, 11, letra, font_weight="bold", font_size=11); T(x0 + 12, 11, tit, font_weight="bold")
    for p in (0, .25, .5, .75, 1):
        o.append(f'<line x1="{x0}" x2="{x0+PW}" y1="{Y(p):.1f}" y2="{Y(p):.1f}" stroke="{REJ if p else TX2}" stroke-width=".6"/>')
        if i == 0: T(x0 - 6, Y(p) + 2.8, f"{100*p:.0f}", text_anchor="end", fill=TX2)
    for g in G:
        o.append(f'<line x1="{X(g):.1f}" x2="{X(g):.1f}" y1="{Y(0):.1f}" y2="{Y(0)+3:.1f}" stroke="{TX2}" stroke-width=".6"/>')
        T(X(g), Y(0) + 12, int(g), text_anchor="middle", fill=TX2, font_size=8.5)
    for suf, col, m, gu, dx in ser:
        pts = []
        for g in G:
            v = D.get(f"{dep}_g{g}{suf}")
            pts.append((X(g) + dx, sum(z >= 5 for z in v) / len(v), *wilson(sum(z >= 5 for z in v), len(v))) if v else None)
        tramos = [[]]                             # la línea se corta donde falta un giro: no se dibuja lo que no se midió
        for q in pts:
            if q: tramos[-1].append(q)
            else: tramos.append([])
        pts = [q for q in pts if q]
        for x, p, a, b in pts:
            o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(a):.1f}" y2="{Y(b):.1f}" stroke="{col}" stroke-width="1" opacity=".55"/>')
        for q in tramos:
            if len(q) > 1: o.append('<polyline fill="none" points="' + " ".join(f"{x:.1f},{Y(p):.1f}" for x, p, *_ in q) + f'" stroke="{col}" stroke-width="1.6" stroke-dasharray="{gu}"/>')
        for x, p, *_ in pts: marca(m, x, Y(p), col)
T(0, 0, "Runs evolving swarms (%)", transform=f"translate(12 {Y0+PH/2}) rotate(-90)", text_anchor="middle")
T(X0 + 1.5 * PW + GAP, H - 6, "Predator maximum turn per step (degrees; tested values, evenly spaced)", text_anchor="middle")
for i in (0, 1):
    x = X0 + i * (PW + GAP)
    leyenda(x, 23, AZUL, "c", "", "With confusion"); leyenda(x, 33, NARANJA, "s", "", "Without confusion")
x = X0 + 2 * (PW + GAP)
leyenda(x, 23, VIOLETA, "d", "", "Straight search, central start")
leyenda(x, 33, AQUA, "t", "4 2.5", "Evolved search, uniform start")
leyenda(x, 43, NARANJA, "s", "", "Evolved search, central start")
o.append("</svg>")
open("figuras/fig_mapa.svg", "w").write("\n".join(o))
if shutil.which("rsvg-convert"):
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", "figuras/fig_mapa.pdf", "figuras/fig_mapa.svg"], check=True)
    subprocess.run(["rsvg-convert", "-z", "3", "-o", "figuras/fig_mapa.png", "figuras/fig_mapa.svg"], check=True)
for c in sorted(D): print(f"{c:28s}{sum(z >= 5 for z in D[c])}/{len(D[c])}")
