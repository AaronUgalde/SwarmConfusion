"""Figura del mecanismo del paper 1: ventaja de agruparse en los mismos depredadores, con búsqueda evolucionada o recta.
uso: python3 scripts/figuras/fig_busqueda.py [--datos]   (desde la raíz del repo)
  --datos rehace figuras/fig_busqueda.csv desde runs/mecanismo/2026-12-22/cambia_por_depredador.csv (no está en git; lo escribe cambia_busqueda.py).
Punto = media de 12 depredadores (cada uno, promedio de 3 juegos de presas agrupadas); barra = IC 95 % por remuestreo de los depredadores. Rótulos en inglés, para el paper."""
import csv, random, shutil, subprocess, sys, collections
CSV = "figuras/fig_busqueda.csv"
if "--datos" in sys.argv:
    shutil.copy("runs/mecanismo/2026-12-22/cambia_por_depredador.csv", CSV)
D = collections.defaultdict(list)
for r in csv.DictReader(open(CSV)):
    for b in ("libre", "recta"): D[r["evoluciono"], r["giro"], b].append(float(r["ventaja_" + b]))
random.seed(1)
def ic(v): b = sorted(sum(random.choices(v, k=len(v))) / len(v) for _ in range(4000)); return b[100], b[3899]
NARANJA, VIOLETA, TX, TX2, REJ = "#f47230", "#6a4ce2", "#191919", "#666666", "#e4e4e4"
G = ["06", "10", "12", "24", "57"]
W, H, X0, PW, GAP, Y0, PH, MX = 246, 178, 34, 98, 12, 44, 100, 30
Y = lambda v: Y0 + PH * (1 - v / MX)
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" font-family="Times New Roman, Times, STIX Two Text, serif" font-size="9" fill="{TX}">',
     f'<rect width="{W}" height="{H}" fill="#fff"/>']
T = lambda x, y, s, **k: o.append(f'<text x="{x:.1f}" y="{y:.1f}"' + "".join(f' {a.replace("_", "-")}="{b}"' for a, b in k.items()) + f'>{s}</text>')
def marca(b, x, y):
    if b == "libre": o.append(f'<rect x="{x-2.9:.1f}" y="{y-2.9:.1f}" width="5.8" height="5.8" fill="{NARANJA}" stroke="#fff"/>')
    else: o.append(f'<polygon points="{x:.1f},{y-4.1:.1f} {x+3.7:.1f},{y:.1f} {x:.1f},{y+4.1:.1f} {x-3.7:.1f},{y:.1f}" fill="{VIOLETA}" stroke="#fff"/>')
for x, b, s in ((X0, "recta", "Tested with straight search"), (X0 + 112, "libre", "Tested with own search")):
    marca(b, x + 4, 8.2); T(x + 11, 11, s)
for i, (ev, l, t) in enumerate((("libre", "A", "Evolved: free search"), ("recta", "B", "Evolved: straight search"))):
    x0 = X0 + i * (PW + GAP); X = lambda g: x0 + 10 + (PW - 20) * G.index(g) / 4
    T(x0, 28, l, font_weight="bold", font_size=11); T(x0 + 10, 28, t, font_weight="bold", font_size=8)
    for v in (0, 10, 20, 30):
        o.append(f'<line x1="{x0}" x2="{x0+PW}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{REJ if v else TX2}" stroke-width=".6"/>')
        if i == 0: T(x0 - 5, Y(v) + 2.8, v, text_anchor="end", fill=TX2)
    for b, c, dx in (("recta", VIOLETA, 0), ("libre", NARANJA, 0)):
        p = [(X(g) + dx, sum(D[ev, g, b]) / len(D[ev, g, b]), *ic(D[ev, g, b])) for g in G]
        for x, m, a, z in p: o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(a):.1f}" y2="{Y(z):.1f}" stroke="{c}" stroke-width="1.2" opacity=".6"/>')
        o.append('<polyline fill="none" points="' + " ".join(f"{x:.1f},{Y(m):.1f}" for x, m, *_ in p) + f'" stroke="{c}" stroke-width="1.6"/>')
        for x, m, *_ in p: marca(b, x, Y(m))
    for g in G: T(X(g), Y(0) + 12, int(g), text_anchor="middle", fill=TX2, font_size=8.5)
T(0, 0, "Extra survivors from grouping", transform=f"translate(11 {Y0+PH/2}) rotate(-90)", text_anchor="middle", font_size=8.5)
T(X0 + PW + GAP / 2, H - 6, "Predator maximum turn per step (degrees)", text_anchor="middle")
o.append("</svg>")
open("figuras/fig_busqueda.svg", "w").write("\n".join(o))
if shutil.which("rsvg-convert"):
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", "figuras/fig_busqueda.pdf", "figuras/fig_busqueda.svg"], check=True)
    subprocess.run(["rsvg-convert", "-z", "3", "-o", "figuras/fig_busqueda.png", "figuras/fig_busqueda.svg"], check=True)
