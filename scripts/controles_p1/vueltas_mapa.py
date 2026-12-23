"""¿Dan vueltas los depredadores en todo el mapa o solo a 24°? Exacto sin confusión, arranque central, evolucionados con búsqueda libre. Solo evaluación.
uso: python3 scripts/controles_p1/vueltas_mapa.py <binario busqueda> <binario trayectoria> <salida.csv>
Contra las mismas presas agrupadas (exacta 57° recta). neto = desplazamiento en 100 pasos sin presas a la vista (máx. 300);
propia/recta = capturas en 150 pasos tras perder de vista al grupo, con su búsqueda o en línea recta (misma partida bifurcada)."""
import csv, glob, statistics as st, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
BU, TR, OUT = sys.argv[1:4]; G = "03 06 08 10 12 24 57".split()
run = lambda a: [float(x) for x in subprocess.run(a, capture_output=True, text=True, check=True).stdout.split()]
def f(j):
    g, s = j; n = int(s.rsplit("seed", 1)[1]); q = f"runs/p1_busqueda_recta/exacta_g57_sin_recta/seed{(n-1)%20+1}/best_prey.txt"
    b = run([BU, q, s + "/best_pred.txt", "10", "2000", s + "/params.cfg"])
    t = [[run([TR, q, s + "/best_pred.txt", str(r), s + "/params.cfg", "150", str(k), "-"]) for k in (0, 1)] for r in range(10)]
    t = [x for x in t if x[0][0] >= 0]; m = lambda k, i: st.mean(x[k][i] for x in t) if t else float("nan")
    return [g, n, b[2], b[3], len(t), m(0, 3), m(1, 3)]
J = [(g, s) for g in G for s in sorted(glob.glob(f"runs/barrido_giro_info/exacta_g{g}_sin/seed*"))]
with ThreadPoolExecutor(8) as ex: R = list(ex.map(f, J))
with open(OUT, "w", newline="") as h: w = csv.writer(h); w.writerow("giro semilla tramos100 neto partidas capturas_propia capturas_recta".split()); w.writerows(R)
for g in G:
    X = [r for r in R if r[0] == g]; T = sum(r[2] for r in X); Y = [r for r in X if r[4]]
    print(g, "n", len(X), "tramos", int(T), "neto %.0f" % (sum(r[2] * r[3] for r in X if r[2]) / max(T, 1)), "| partidas", sum(r[4] for r in X), "propia %.1f recta %.1f" % (st.mean(r[5] for r in Y), st.mean(r[6] for r in Y)), "propia>recta en", sum(r[5] > r[6] for r in Y), "de", len(Y))
