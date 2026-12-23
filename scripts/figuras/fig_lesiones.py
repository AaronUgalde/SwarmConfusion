"""Figura de las lesiones: ventaja de agruparse contra cada depredador intacto, con lesión de control, con la lesión que lo endereza y con la regla recta.
uso: python3 scripts/figuras/fig_lesiones.py [--datos]   (desde la raíz del repo)
  --datos rehace figuras/fig_lesiones.csv desde runs/mecanismo/2026-12-22/lesion_pred.csv (no está en git; lo escribe scripts/controles_p1/lesion.py).
Solo depredadores que daban vueltas (avance a ciegas < 100). Punto = un depredador; raya = media. Imprime las cifras del texto. Rótulos en inglés."""
import collections, csv, random, shutil, subprocess, sys
CSV = "figuras/fig_lesiones.csv"; m = lambda v: sum(v) / len(v)
if "--datos" in sys.argv:
    K = collections.defaultdict(list)
    for r in csv.DictReader(open("runs/mecanismo/2026-12-22/lesion_pred.csv")): K[r["giro"], int(r["semilla"]), r["variante"]].append(r)
    with open(CSV, "w", newline="") as h:
        w = csv.writer(h); w.writerow("giro semilla variante conexiones avance_a_ciegas dispersas_vivas ventaja".split())
        for (g, s, va), L in sorted(K.items()):     # las lesiones de control de un mismo depredador se promedian
            d = [(float(r["D1"]) + float(r["D2"])) / 2 for r in L]; a = [(float(r["G1"]) + float(r["G2"]) + float(r["G3"])) / 3 for r in L]
            w.writerow([g, s, va, " ".join(r["conexiones"] for r in L), round(m([float(r["ciego_100"]) for r in L]), 1), round(m(d), 3), round(m(a) - m(d), 3)])
D = {(r["giro"], int(r["semilla"]), r["variante"]): r for r in csv.DictReader(open(CSV))}
G = ["10", "12", "24", "57"]; vueltas = {k[:2] for k, r in D.items() if k[2] == "intacto" and float(r["avance_a_ciegas"]) < 100}
V = lambda g, va, c="ventaja": {k[1]: float(r[c]) for k, r in D.items() if k[0] == g and k[2] == va and k[:2] in vueltas}
random.seed(1)
def ic(v): b = sorted(m(random.choices(v, k=len(v))) for _ in range(4000)); return "[%.1f, %.1f]" % (b[100], b[3899])
for g in G:
    I = V(g, "intacto"); n = [len(D[g, s, "endereza"]["conexiones"].split("+")) for s in V(g, "endereza")]
    print(f"{g}°: dan vueltas {len(I)}; enderezados {len(n)} (1 conexión {n.count(1)}, 2 {n.count(2)}, 3 {n.count(3)})")
    for va in ("control", "endereza", "recta", "sin_memoria"):
        x = V(g, va); d = [x[s] - I[s] for s in x]
        print(f"   {va:12s} n {len(x):2d} intacto {m([I[s] for s in x]):5.2f} ventaja {m(list(x.values())):5.2f} cambio {m(d):5.2f} {ic(d)} dispersas {m(list(V(g, va, 'dispersas_vivas').values())):.2f} avance {m(list(V(g, va, 'avance_a_ciegas').values())):.0f} suben {sum(z > 0 for z in d)}")
NARANJA, VIOLETA, TX, TX2, REJ, GRIS = "#f47230", "#6a4ce2", "#191919", "#666666", "#e4e4e4", "#9a9a9a"
W, H, X0, PW, Y0, PH, LO, HI = 246, 184, 30, 214, 32, 118, -4, 32
Y = lambda v: Y0 + PH * (HI - v) / (HI - LO)
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" font-family="Times New Roman, Times, STIX Two Text, serif" font-size="9" fill="{TX}">', f'<rect width="{W}" height="{H}" fill="#fff"/>']
T = lambda x, y, s, **k: o.append(f'<text x="{x:.1f}" y="{y:.1f}"' + "".join(f' {a.replace("_", "-")}="{b}"' for a, b in k.items()) + f'>{s}</text>')
def marca(va, x, y, r=1.0, op=1):
    if va in ("intacto", "control"): o.append(f'<rect x="{x-2.2*r:.1f}" y="{y-2.2*r:.1f}" width="{4.4*r:.1f}" height="{4.4*r:.1f}" fill="{NARANJA if va == "intacto" else GRIS}" opacity="{op}"/>')
    else: o.append(f'<polygon points="{x:.1f},{y-3*r:.1f} {x+2.8*r:.1f},{y:.1f} {x:.1f},{y+3*r:.1f} {x-2.8*r:.1f},{y:.1f}" fill="{VIOLETA if va == "recta" else "#fff"}" stroke="{VIOLETA}" stroke-width=".9" opacity="{op}"/>')
Q = [("intacto", "Intact"), ("control", "Control lesion"), ("endereza", "Straightening lesion"), ("recta", "Straight-search rule")]
for (va, s), (x, y) in zip(Q, ((X0 + 2, 9), (X0 + 2, 21), (X0 + 100, 9), (X0 + 100, 21))): marca(va, x + 3, y - 3, 1.2); T(x + 11, y, s)
for v in (0, 10, 20, 30):
    o.append(f'<line x1="{X0}" x2="{X0+PW}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{REJ if v else TX2}" stroke-width=".6"/>'); T(X0 - 5, Y(v) + 2.8, v, text_anchor="end", fill=TX2)
for i, g in enumerate(G):
    xc = X0 + PW * (i + .5) / 4; T(xc, Y0 + PH + 13, f"{g}°", text_anchor="middle", fill=TX2)
    for j, (va, _) in enumerate(Q):
        x = xc + (j - 1.5) * 12; v = V(g, va)
        for k, s in enumerate(sorted(v)): marca(va, x + (k * 7 % 5 - 2) * 1.0, Y(v[s]), .62, .75)
        y = Y(m(list(v.values()))); o.append(f'<line x1="{x-5.2:.1f}" x2="{x+5.2:.1f}" y1="{y:.1f}" y2="{y:.1f}" stroke="{TX}" stroke-width="1.6"/>')
T(0, 0, "Extra survivors from grouping", transform=f"translate(10 {Y0+PH/2}) rotate(-90)", text_anchor="middle", font_size=8.5)
T(X0 + PW / 2, H - 5, "Predator maximum turn per step", text_anchor="middle"); o.append("</svg>")
open("figuras/fig_lesiones.svg", "w").write("\n".join(o))
if shutil.which("rsvg-convert"):
    for a in (["-f", "pdf", "-o", "figuras/fig_lesiones.pdf"], ["-z", "3", "-o", "figuras/fig_lesiones.png"]): subprocess.run(["rsvg-convert", *a, "figuras/fig_lesiones.svg"], check=True)
