"""Lesiones en cerebros evolucionados (exacto sin confusión, central, búsqueda libre; 10, 12, 24 y 57°) y en presas agrupadas. Solo evaluación.
uso: python3 scripts/controles_p1/lesion.py <binario lesion> <carpeta de salida>     (unos 2 min con 8 núcleos)"""
import csv, glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
BIN, OUT = sys.argv[1:3]
B, Q = "runs/barrido_giro_info/", "runs/p1_busqueda_recta/"
AG = [Q + "exacta_g57_sin_recta", B + "exacta_g03_sin", "runs/p1_arranque_uniforme/exacta_g24_sin_unif"]
DI = [B + "exacta_g24_sin", B + "exacta_g57_sin"]
def f(j):
    if j[0] == "pred":
        d = f"{B}exacta_g{j[1]}_sin/seed{j[2]}/"
        a = ["pred", d + "best_pred.txt", d + "params.cfg", str(j[2])] + [f"{q}/seed{(j[2]-1)%12+1}/best_prey.txt" for q in AG + DI]
    else:
        d = f"{Q}exacta_g24_sin_recta/seed{j[2]}/"; a = ["presa", f"{AG[j[1]]}/seed{j[2]}/best_prey.txt", d + "best_pred.txt", d + "params.cfg"]
    return [j[1:] + tuple(l.split(";")) for l in subprocess.run([BIN, *a], capture_output=True, text=True, check=True).stdout.split("\n") if l]
P = sorted((("pred", g, int(d.rsplit("seed", 1)[1])) for g in ("10", "12", "24", "57") for d in glob.glob(f"{B}exacta_g{g}_sin/seed*")), key=lambda j: j[1:])
R = [("presa", i, s) for i in range(3) for s in range(1, 13)]
with ThreadPoolExecutor(8) as ex: X, Y = [[x for r in ex.map(f, J) for x in r] for J in (P, R)]
for n, cab, F in (("lesion_pred.csv", "giro semilla variante conexiones ciego_100 G1 G2 G3 D1 D2", [x for x in X if x[2] != "lado"]),
                  ("lesion_lado.csv", "giro semilla _ perdidas mayoritario hacia_ultima", [x for x in X if x[2] == "lado"]), ("lesion_presa.csv", "juego semilla variante densidad vivas", Y)):
    with open(os.path.join(OUT, n), "w", newline="") as h: w = csv.writer(h); w.writerow(cab.split()); w.writerows(F)
