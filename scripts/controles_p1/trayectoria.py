"""Bifurca la misma partida cuando el depredador pierde de vista al grupo: su búsqueda contra línea recta. Elige el caso mediano. Solo evaluación.
uso: python3 scripts/controles_p1/trayectoria.py <binario trayectoria> <pasos después> <salida.csv>
Regla: 30 depredadores (exacta 24° sin confusión, arranque central) × 10 partidas contra las presas agrupadas de exacta 57° recta (semilla 1 a 20, cíclica).
Caso = el que tiene la diferencia de capturas (propia - recta) igual a la mediana; si hay varios, la densidad del grupo más cercana a la mediana."""
import csv, statistics as st, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
B, D, OUT = sys.argv[1:4]
def f(j):
    s, r, k = j; d = f"runs/barrido_giro_info/exacta_g24_sin/seed{s}/"; q = f"runs/p1_busqueda_recta/exacta_g57_sin_recta/seed{(s-1)%20+1}/best_prey.txt"
    return [float(x) for x in subprocess.run([B, q, d + "best_pred.txt", str(r), d + "params.cfg", D, str(k), "-"], capture_output=True, text=True, check=True).stdout.split()]
import glob
S = sorted(int(x.rsplit("seed", 1)[1]) for x in glob.glob("runs/barrido_giro_info/exacta_g24_sin/seed*"))
J = [(s, r, k) for s in S for r in range(10) for k in (0, 1)]
with ThreadPoolExecutor(8) as ex: R = dict(zip(J, ex.map(f, J)))
E = [(s, r) for s in S for r in range(10) if R[s, r, 0][0] >= 0]
for s, r in E: assert R[s, r, 0][:3] == R[s, r, 1][:3]
with open(OUT, "w", newline="") as h:
    w = csv.writer(h); w.writerow("semilla partida paso vivas densidad capturas_propia capturas_recta vuelve_propia vuelve_recta neto_propia neto_recta".split())
    for e in E: a, b = R[(*e, 0)], R[(*e, 1)]; w.writerow([*e, *a[:3], a[3], b[3], a[4], b[4], a[5], b[5]])
q = lambda v: [round(x, 1) for x in st.quantiles(v, n=4)]
print(len(E), "pérdidas de contacto de", len(S) * 10, "partidas")
for n, i in (("paso", 0), ("vivas", 1), ("densidad", 2)): print(n, q([R[(*e, 0)][i] for e in E]))
for k, n in ((0, "propia"), (1, "recta")):
    print(n, "capturas", q([R[(*e, k)][3] for e in E]), "neto", q([R[(*e, k)][5] for e in E]), "vuelve", q([R[(*e, k)][4] if R[(*e, k)][4] >= 0 else 999 for e in E]))
dif = {e: R[(*e, 0)][3] - R[(*e, 1)][3] for e in E}; md = st.median_low(dif.values()); mr = st.median(R[(*e, 0)][2] for e in E)
print("diferencia de capturas", q(list(dif.values())), "propia > recta en", sum(x > 0 for x in dif.values()), "igual", sum(x == 0 for x in dif.values()))
c = min((e for e in E if dif[e] == md), key=lambda e: (abs(R[(*e, 0)][2] - mr), e)); print("caso", c, R[(*c, 0)], R[(*c, 1)])
