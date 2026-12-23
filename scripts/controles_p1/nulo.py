"""Controles de dos objeciones: (1) avance a ciegas de evolucionados, redes al azar, deriva sin selección y evolucionados con búsqueda recta; (2) presas dispersas vivas en el tiempo.
uso: python3 scripts/controles_p1/nulo.py <binario nulo> <binario vara> <salida.csv>"""
import csv, glob, re, statistics as st, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
N, V, OUT = sys.argv[1:4]
B, Q, H = "runs/barrido_giro_info/", "runs/p1_busqueda_recta/", "runs/p1_huecos_mapa/"
corre = lambda *a: [float(x) for x in subprocess.run(a, capture_output=True, text=True, check=True).stdout.split()]
J = []
for g in "03 06 08 10 12 24 57".split():
    c = f"{B}exacta_g{g}_sin"; r = (H if g in ("03", "08") else Q) + f"exacta_g{g}_sin_recta"
    for t, d in (("libre", c), ("recta", r)):
        J += [(t, g, "archivo", s + "/best_pred.txt", s + "/params.cfg") for s in sorted(glob.glob(d + "/seed*"))]
    J += [(m, g, m, str(i), c + "/seed1/params.cfg") for m in ("azar", "deriva") for i in range(200)]
with ThreadPoolExecutor(8) as ex: R = list(ex.map(lambda j: corre(N, *j[2:]), J))
with open(OUT, "w", newline="") as h:
    w = csv.writer(h); w.writerow("tipo giro quien avance giro_medio".split()); w.writerows([j[0], j[1], j[3], *r] for j, r in zip(J, R))
for g in "03 06 08 10 12 24 57".split():
    for t in ("libre", "recta", "azar", "deriva"):
        x = [r for j, r in zip(J, R) if j[:2] == (t, g)]
        print(g, f"{t:7}", "n", len(x), "avance mediana %.0f" % st.median(a for a, _ in x), "<100: %.0f%%" % (100 * sum(a < 100 for a, _ in x) / len(x)), "giro/límite mediana %.2f" % st.median(b / float(g) for _, b in x))
print("dispersas vivas por décimo de partida (12 depredadores x 10 partidas x 2 juegos)")
for g in "10 12 24 57".split():
    for ps in "01":
        K = [(q, s) for q in (B + "exacta_g24_sin", B + "exacta_g57_sin") for s in range(1, 13)]
        f = lambda k: corre(V, f"{k[0]}/seed{k[1]}/best_prey.txt", f"{B}exacta_g{g}_sin/seed{k[1]}/best_pred.txt", "10", "2000", f"{B}exacta_g{g}_sin/seed{k[1]}/params.cfg", "pred_search", ps)[16:26]
        with ThreadPoolExecutor(8) as ex: X = list(ex.map(f, K))
        print(g, "recta" if ps == "1" else "propia", *["%.1f" % st.mean(c) for c in zip(*X)])
