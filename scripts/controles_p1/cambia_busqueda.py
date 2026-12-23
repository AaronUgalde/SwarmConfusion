"""Cambia solo la búsqueda (pred_search) en depredadores ya evolucionados y mide la ventaja de agruparse. Solo evaluación.
uso: python3 scripts/controles_p1/cambia_busqueda.py <binario reencuentro> <salida.csv> [<por_depredador.csv>]"""
import csv, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
B, Q = "runs/barrido_giro_info/", "runs/p1_busqueda_recta/"
AG = [Q + "exacta_g57_sin_recta", B + "exacta_g03_sin", "runs/p1_arranque_uniforme/exacta_g24_sin_unif"]
DI = [B + "exacta_g24_sin", B + "exacta_g57_sin"]
S = range(1, 13)
def f(j):
    c, ps, q, s = j; d = f"{c}/seed{s}/"
    return float(subprocess.run([sys.argv[1], f"{q}/seed{s}/best_prey.txt", d + "best_pred.txt", "10", "2000", d + "params.cfg", "init_pred", "1", "pred_search", ps],
                                capture_output=True, text=True, check=True).stdout.split()[0])
K = [(g, o, (B + f"exacta_g{g}_sin") if o == "libre" else (Q + f"exacta_g{g}_sin_recta")) for o in ("libre", "recta") for g in ("06", "10", "12", "24", "57")]
J = [(c, ps, q, s) for _, _, c in K for ps in "01" for q in AG + DI for s in S]
with ThreadPoolExecutor(8) as ex: R = dict(zip(J, ex.map(f, J)))
if len(sys.argv) > 3:                      # ventaja media sobre los tres juegos de presas, un renglón por depredador
    with open(sys.argv[3], "w", newline="") as h:
        w = csv.writer(h); w.writerow("evoluciono giro depredador ventaja_libre ventaja_recta".split())
        for g, o, c in K:
            for s in S: w.writerow([o, g, s] + [round(sum(R[c, ps, a, s] for a in AG) / 3 - sum(R[c, ps, q, s] for q in DI) / 2, 3) for ps in "01"])
random.seed(1); m = lambda v: sum(v) / len(v)
with open(sys.argv[2], "w", newline="") as h:
    w = csv.writer(h); w.writerow("evoluciono giro presas dispersas_libre dispersas_recta ventaja_libre ventaja_recta cambio ic_bajo ic_alto".split())
    for g, o, c in K:
        for i, a in enumerate(AG):
            v = {ps: [R[c, ps, a, s] - m([R[c, ps, q, s] for q in DI]) for s in S] for ps in "01"}
            x = [q - p for p, q in zip(v["0"], v["1"])]; b = sorted(m(random.choices(x, k=12)) for _ in range(4000))
            r = [o, g, i + 1] + [round(z, 2) for z in ([m([R[c, ps, q, s] for q in DI for s in S]) for ps in "01"] + [m(v["0"]), m(v["1"]), m(x), b[100], b[3900]])]
            w.writerow(r); print(*r)
