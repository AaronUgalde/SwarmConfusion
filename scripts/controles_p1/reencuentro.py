"""¿Predice el reencuentro con el grupo en qué celdas evoluciona el enjambre sin confusión? (solo evaluación)
uso: python3 scripts/controles_p1/reencuentro.py <binario reencuentro> [salida.csv]
(PRESA=<carpeta de corridas> cambia las presas de prueba; CELDAS="p1_blanco_fijo/exacta* ..." cambia las celdas.)
Cada depredador evolucionado caza a las mismas presas agrupadas (exacta 57° con búsqueda recta), con el arranque y la búsqueda de su celda."""
import csv, glob, os, subprocess, sys, collections
from concurrent.futures import ThreadPoolExecutor
B = "runs/barrido_giro_info/"; U = "runs/p1_arranque_uniforme/"; Q = "runs/p1_busqueda_recta/"
PRESA = os.environ.get("PRESA", Q + "exacta_g57_sin_recta")
C = [B + f"{i}_g{g}_sin" for i in ("exacta", "fija", "retina") for g in ("03", "06", "08", "10", "12", "24", "36", "45", "57")]
C += [U + f"{i}_g{g}_sin_unif" for i in ("exacta", "fija") for g in ("03", "06", "24", "57")]
C += [Q + f"exacta_g{g}_sin{s}" for s in ("_recta", "_unif_recta") for g in ("06", "10", "12", "24", "57")]
if os.environ.get("CELDAS"): C = [c for p in os.environ["CELDAS"].split() for c in sorted(glob.glob("runs/" + p))]
C = [c for c in C if os.path.isdir(c)]
def f(j):
    c, s = j; d = f"{c}/seed{s}/"
    o = subprocess.run([sys.argv[1], f"{PRESA}/seed{s}/best_prey.txt", d + "best_pred.txt", "10", "2000", d + "params.cfg",
                        "init_pred", "1"], capture_output=True, text=True, check=True).stdout.split()
    return [float(x) for x in o]
J = [(c, s) for c in C for s in range(1, 13)]
with ThreadPoolExecutor(4) as ex: R = dict(zip(J, ex.map(f, J)))
E = collections.defaultdict(list)
for r in csv.DictReader(open("figuras/fig_mapa.csv")): E[r["condicion"]].append(float(r["densidad_vara"]) >= 5)
F = []
for c in C:
    r = [R[c, s] for s in range(1, 13)]; n = c.split("/")[-1]
    p = [sum(x[2 + 2 * j] for x in r) / max(1, sum(x[3 + 2 * j] for x in r)) for j in range(4)]
    F.append([n, round(sum(x[0] for x in r) / 12, 2), int(sum(x[1] for x in r))] + [round(x, 3) for x in p] + [round(sum(E[n]) / len(E[n]), 3) if n in E else ""])
H = ["celda", "vivas", "perdidas", "p25", "p50", "p100", "p200", "frac_enjambre"]
if len(sys.argv) > 2:
    with open(sys.argv[2], "w", newline="") as h: w = csv.writer(h); w.writerow(H); w.writerows(F)
print(*H)
for x in sorted(F, key=lambda x: x[5]): print(*x)
