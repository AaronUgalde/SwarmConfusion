"""¿La ventaja de agruparse (vivas agrupadas - vivas dispersas) ordena las celdas donde evoluciona el enjambre sin confusión? Solo evaluación.
uso: python3 scripts/controles_p1/ventaja.py <binario reencuentro> <salida.csv>"""
import csv, glob, os, random, re, subprocess, sys, collections
from concurrent.futures import ThreadPoolExecutor
AG, DI = "runs/p1_busqueda_recta/exacta_g57_sin_recta", "runs/barrido_giro_info/exacta_g24_sin"
C = [c for p in ("barrido_giro_info/*_sin", "p1_arranque_uniforme/*_sin_unif", "p1_busqueda_recta/exacta*", "p1_busqueda_recta_otros/*", "p1_blanco_fijo/*_sin_lock",
     "p1_duracion*/exacta*", "p1_giro_presa/exacta*") for c in sorted(glob.glob("runs/" + p)) if os.path.isdir(c)]
def f(j):
    c, s, q = j; d = f"{c}/seed{s}/"
    T = re.search(r"\bticks=(\d+)", open(d + "params.cfg").read()).group(1)
    return float(subprocess.run([sys.argv[1], f"{q}/seed{s}/best_prey.txt", d + "best_pred.txt", "10", T, d + "params.cfg", "init_pred", "1"],
                                capture_output=True, text=True, check=True).stdout.split()[0])
J = [(c, s, q) for c in C for s in range(1, 13) for q in (AG, DI)]
with ThreadPoolExecutor(8) as ex: R = dict(zip(J, ex.map(f, J)))
random.seed(1)
with open(sys.argv[2], "w", newline="") as h:
    w = csv.writer(h); w.writerow(["celda", "agrupadas", "dispersas", "ventaja", "ic_bajo", "ic_alto"])
    for c in C:
        a, d = ([R[c, s, q] for s in range(1, 13)] for q in (AG, DI)); D = [x - y for x, y in zip(a, d)]
        b = sorted(sum(random.choices(D, k=12)) / 12 for _ in range(4000))
        w.writerow([c.split("/")[-1]] + [round(x, 2) for x in (sum(a) / 12, sum(d) / 12, sum(D) / 12, b[100], b[3900])])
