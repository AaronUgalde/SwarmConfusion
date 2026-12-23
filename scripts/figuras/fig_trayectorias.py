"""Figura de trayectorias del paper 1: la misma partida, bifurcada cuando el depredador pierde de vista al grupo.
uso: python3 scripts/figuras/fig_trayectorias.py [--datos <binario trayectoria>]   (desde la raíz del repo)
  --datos rehace figuras/fig_trayectorias.csv (necesita runs/). Caso elegido por la regla de scripts/controles_p1/trayectoria.py. Rótulos en inglés."""
import csv, math, shutil, subprocess, sys, tempfile, os
CSV, SEM, PAR, T0, D, ANTES, L = "figuras/fig_trayectorias.csv", 7, 8, 138, 150, 30, 512
if "--datos" in sys.argv:
    b = sys.argv[sys.argv.index("--datos") + 1]; d = f"runs/barrido_giro_info/exacta_g24_sin/seed{SEM}/"
    with open(CSV, "w", newline="") as h, tempfile.TemporaryDirectory() as tmp:
        w = csv.writer(h); w.writerow("busqueda t depredador id x y rumbo".split())
        for k, n in ((0, "propia"), (1, "recta")):
            a = os.path.join(tmp, n); print(n, subprocess.run([b, f"runs/p1_busqueda_recta/exacta_g57_sin_recta/seed{(SEM-1)%20+1}/best_prey.txt", d + "best_pred.txt", str(PAR), d + "params.cfg", str(D), str(k), a], capture_output=True, text=True, check=True).stdout.strip())
            X = list(csv.DictReader(open(a))); ult = {}
            for r in X:
                if r["tipo"] == "0": ult[r["id"]] = int(r["t"])   # último paso viva: ahí se marca la captura
            for r in X:
                t = int(r["t"])
                if (r["tipo"] == "1" and t >= T0 - ANTES) or t in (T0, T0 + D) or (r["tipo"] == "0" and T0 < t == ult[r["id"]]): w.writerow([n, t, r["tipo"], r["id"], r["x"], r["y"], r["rumbo"]])
F = list(csv.DictReader(open(CSV)))
dl = lambda v: (v + L / 2) % L - L / 2
NARANJA, VIOLETA, TX, TX2 = "#f47230", "#6a4ce2", "#191919", "#666666"
PW, GAP, X0, Y0, W = 158, 14, 1, 28, 504
H = Y0 + PW + 16
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" font-family="Times New Roman, Times, STIX Two Text, serif" font-size="9" fill="{TX}">', f'<rect width="{W}" height="{H}" fill="#fff"/>']
T = lambda x, y, s, **k: o.append(f'<text x="{x:.1f}" y="{y:.1f}"' + "".join(f' {a.replace("_", "-")}="{b}"' for a, b in k.items()) + f'>{s}</text>')
flecha = lambda x, y, h, c, r=5: o.append('<polygon points="' + " ".join(f"{x+r*q*math.cos(h+a):.1f},{y+r*q*math.sin(h+a):.1f}" for q, a in ((1.1, 0), (.8, 2.5), (.8, -2.5))) + f'" fill="{c}" stroke="#fff" stroke-width=".7"/>')
z0 = next((float(r["x"]), float(r["y"])) for r in F if r["busqueda"] == "propia" and r["depredador"] == "1" and int(r["t"]) == T0)
TODO, ZOOM = (z0[0] + 50, z0[1] + 60, L), (z0[0] + 60, z0[1] + 22, 170)   # centro x, centro y, lado

def panel(i, n, c, l, tit, vista, zoom=False):
    x0 = X0 + i * (PW + GAP); E = PW / vista[2]
    C = lambda x, y: (x0 + PW / 2 + E * dl(x - vista[0]), Y0 + PW / 2 + E * dl(y - vista[1]))
    pres = lambda t: [C(float(r["x"]), float(r["y"])) for r in F if r["busqueda"] == n and r["depredador"] == "0" and int(r["t"]) == t]
    a, b = pres(T0), pres(T0 + D); m = 1.5 if zoom else 1
    T(x0, 9, l, font_weight="bold", font_size=11); T(x0 + 12, 9, tit, font_weight="bold")
    T(x0 + 12, 20, "crosses mark captures" if zoom else f"{len(a)} prey alive, {len(b)} after 150 steps", fill=TX2)
    o.append(f'<clipPath id="p{i}"><rect x="{x0}" y="{Y0}" width="{PW}" height="{PW}"/></clipPath><rect x="{x0}" y="{Y0}" width="{PW}" height="{PW}" fill="#fafafa" stroke="#bbb" stroke-width=".6"/><g clip-path="url(#p{i})">')
    for x, y in a: o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.7*m}" fill="none" stroke="#a0a0a0" stroke-width=".7"/>')
    for x, y in b: o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.8*m}" fill="{TX}"/>')
    P = [(int(r["t"]), *C(float(r["x"]), float(r["y"])), float(r["rumbo"])) for r in F if r["busqueda"] == n and r["depredador"] == "1"]
    linea = lambda s, col, gu: o.append('<polyline fill="none" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in s) + f'" stroke="{col}" stroke-width="1.5" stroke-linejoin="round" stroke-dasharray="{gu}"/>')
    def traza(q, col, gu):
        seg = []
        for _, x, y, _ in q:
            if seg and math.hypot(x - seg[-1][0], y - seg[-1][1]) > PW / 2: linea(seg, col, gu); seg = []
            seg.append((x, y))
        linea(seg, col, gu)
    traza([p for p in P if p[0] <= T0], TX2, "3 2"); traza([p for p in P if p[0] >= T0], c, "")
    if zoom:
        for r in F:
            if r["busqueda"] == n and r["depredador"] == "0" and T0 < int(r["t"]) < T0 + D:
                x, y = C(float(r["x"]), float(r["y"])); o.append(f'<path d="M{x-2.6:.1f} {y-2.6:.1f}l5.2 5.2m0 -5.2l-5.2 5.2" stroke="{TX}" stroke-width="1.2"/>')
    p = next(p for p in P if p[0] == T0); o.append(f'<circle cx="{p[1]:.1f}" cy="{p[2]:.1f}" r="3" fill="#fff" stroke="{TX}" stroke-width="1.2"/>')
    flecha(*P[-1][1:], c); o.append("</g>")
    return C, E

C, E = panel(0, "propia", NARANJA, "A", "Own search", TODO)
x, y = C(ZOOM[0], ZOOM[1]); l = ZOOM[2] * E
o.append(f'<rect x="{x-l/2:.1f}" y="{y-l/2:.1f}" width="{l:.1f}" height="{l:.1f}" fill="none" stroke="{TX2}" stroke-width=".8"/>')
panel(1, "propia", NARANJA, "B", "Own search, enlarged from A", ZOOM, True)
panel(2, "recta", VIOLETA, "C", "Straight search", TODO)
y = H - 3
o.append(f'<circle cx="5" cy="{y-2.8}" r="1.7" fill="none" stroke="#a0a0a0" stroke-width=".7"/>'); T(11, y, "prey when lost from view")
o.append(f'<circle cx="125" cy="{y-2.8}" r="1.8"/>'); T(131, y, "prey 150 steps later")
o.append(f'<line x1="228" x2="242" y1="{y-2.8}" y2="{y-2.8}" stroke="{TX2}" stroke-width="1.5" stroke-dasharray="3 2"/>'); T(247, y, "predator before losing contact")
o.append(f'<circle cx="381" cy="{y-2.8}" r="3" fill="#fff" stroke="{TX}" stroke-width="1.2"/>'); T(388, y, "predator loses sight of all prey")
o.append("</svg>")
open("figuras/fig_trayectorias.svg", "w").write("\n".join(o))
if shutil.which("rsvg-convert"):
    for a in (["-f", "pdf", "-o", "figuras/fig_trayectorias.pdf"], ["-z", "3", "-o", "figuras/fig_trayectorias.png"]): subprocess.run(["rsvg-convert", *a, "figuras/fig_trayectorias.svg"], check=True)
