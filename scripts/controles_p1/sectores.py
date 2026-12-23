"""Pone el sensor de sectores (pred_sect) a depredadores exactos ya evolucionados: ¿siguen cazando?, ¿cuánto paga agruparse? Solo evaluación.
uso: python3 scripts/controles_p1/sectores.py <binario reencuentro> <salida.csv>"""
import csv, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
B, Q = "runs/barrido_giro_info/", "runs/p1_busqueda_recta/"
AG, DI, S = Q + "exacta_g57_sin_recta", B + "exacta_g24_sin", range(1, 13)
def f(j):
    c, k, q, s = j; d = f"{c}/seed{s}/"
    return float(subprocess.run([sys.argv[1], f"{q}/seed{s}/best_prey.txt", d + "best_pred.txt", "10", "2000", d + "params.cfg", "init_pred", "1", "pred_sect", k],
                                capture_output=True, text=True, check=True).stdout.split()[0])
K = [(o, g, (B + f"exacta_g{g}_sin") if o == "libre" else (Q + f"exacta_g{g}_sin_recta")) for o in ("libre", "recta") for g in ("06", "12", "24", "57")]
J = [(c, k, q, s) for _, _, c in K for k in ("0", "12", "6", "4") for q in (AG, DI) for s in S]
with ThreadPoolExecutor(8) as ex: R = dict(zip(J, ex.map(f, J)))
random.seed(1); m = lambda v: sum(v) / len(v)
with open(sys.argv[2], "w", newline="") as h:
    w = csv.writer(h); w.writerow("busqueda giro sectores agrupadas dispersas ventaja ic_bajo ic_alto".split())
    for o, g, c in K:
        for k in ("0", "12", "6", "4"):
            a, d = ([R[c, k, q, s] for s in S] for q in (AG, DI)); x = [p - q for p, q in zip(a, d)]
            b = sorted(m(random.choices(x, k=12)) for _ in range(4000))
            r = [o, g, k] + [round(z, 2) for z in (m(a), m(d), m(x), b[100], b[3900])]; w.writerow(r); print(*r)
