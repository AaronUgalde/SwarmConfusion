"""Depredadores que evolucionaron con el sensor de sectores: ¿dan vueltas sin presas a la vista? ¿cambiar solo la búsqueda cambia lo que paga agruparse?
Solo evaluación. uso: python3 scripts/controles_p1/sectores_evo.py <binario busqueda> <binario reencuentro> <salida.csv>"""
import csv, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
P, B, Q = "runs/p1_sensor_sectores/", "runs/barrido_giro_info/", "runs/p1_busqueda_recta/"
AG = [Q + "exacta_g57_sin_recta", B + "exacta_g03_sin", "runs/p1_arranque_uniforme/exacta_g24_sin_unif"]
DI, S = [B + "exacta_g24_sin", B + "exacta_g57_sin"], range(1, 13)
run = lambda *a: [float(x) for x in subprocess.run(a, capture_output=True, text=True, check=True).stdout.split()]
m = lambda v: sum(v) / len(v)
def neto(j):
    d = f"{j[0]}/seed{j[1]}/"; return run(sys.argv[1], d + "best_prey.txt", d + "best_pred.txt", "10", "2000", d + "params.cfg")
def f(j):
    c, ps, q, s = j; d = f"{c}/seed{s}/"
    return run(sys.argv[2], f"{q}/seed{s}/best_prey.txt", d + "best_pred.txt", "10", "2000", d + "params.cfg", "init_pred", "1", "pred_search", ps)[0]
CN = [P + f"sector_g{g}_sin" for g in ("06", "12", "24")] + [B + f"exacta_g{g}_sin" for g in ("06", "12", "24")]
C = [P + f"sector_g{g}_sin{r}" for r in ("", "_recta") for g in ("06", "12", "24")]
JN = [(c, s) for c in CN for s in S]; J = [(c, ps, q, s) for c in C for ps in "01" for q in AG + DI for s in S]
with ThreadPoolExecutor(8) as ex: N, R = dict(zip(JN, ex.map(neto, JN))), dict(zip(J, ex.map(f, J)))
print("desplazamiento neto en 100 pasos sin presas a la vista (máx. 300)")
for c in CN:
    v = [N[c, s] for s in S]; n = sum(x[2] for x in v); print(c.split("/")[-1], int(n), "tramos", round(sum(x[3] * x[2] for x in v) / max(1, n), 1))
random.seed(1)
with open(sys.argv[3], "w", newline="") as h:
    w = csv.writer(h); w.writerow("celda presas dispersas_libre dispersas_recta ventaja_libre ventaja_recta cambio ic_bajo ic_alto".split())
    for c in C:
        for i, a in enumerate(AG):
            v = {ps: [R[c, ps, a, s] - m([R[c, ps, q, s] for q in DI]) for s in S] for ps in "01"}
            x = [q - p for p, q in zip(v["0"], v["1"])]; b = sorted(m(random.choices(x, k=12)) for _ in range(4000))
            r = [c.split("/")[-1], i + 1] + [round(z, 2) for z in [m([R[c, ps, q, s] for q in DI for s in S]) for ps in "01"] + [m(v["0"]), m(v["1"]), m(x), b[100], b[3900]]]
            w.writerow(r); print(*r)
