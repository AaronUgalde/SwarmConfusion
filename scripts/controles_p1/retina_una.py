"""Retina que señala a una sola presa (pred_retina=2) frente a la retina normal: ¿dan vueltas a ciegas?, ¿cambiar solo la búsqueda cambia la ventaja de agruparse?
Solo evaluación, después de ver el resultado evolutivo. Mismas medidas que vueltas_ciego.py y cambia_busqueda.py.
uso: python3 scripts/controles_p1/retina_una.py <binario trayectoria> <binario reencuentro> <salida.csv>"""
import csv, random, statistics as st, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
T, E, OUT = sys.argv[1:4]
B, Q, U = "runs/barrido_giro_info/", "runs/p1_busqueda_recta/", "runs/p1_retina_una/"
C = [("una libre", "06", U + "retina1_g06_sin"), ("una libre", "24", U + "retina1_g24_sin"), ("una recta", "06", U + "retina1_g06_sin_recta"), ("una recta", "24", U + "retina1_g24_sin_recta"),
     ("normal libre", "06", B + "retina_g06_sin"), ("normal libre", "24", B + "retina_g24_sin")]
AG = [Q + "exacta_g57_sin_recta", B + "exacta_g03_sin", "runs/p1_arranque_uniforme/exacta_g24_sin_unif"]
DI = [B + "exacta_g24_sin", B + "exacta_g57_sin"]
S = range(1, 13)
corre = lambda *a: [float(v) for v in subprocess.run(a, capture_output=True, text=True, check=True).stdout.split()]
def ciego(j):
    c, s = j; o = []
    for r in range(10):
        x = corre(T, f"{AG[0]}/seed{s}/best_prey.txt", f"{c}/seed{s}/best_pred.txt", str(r), f"{c}/seed{s}/params.cfg", "100", "2", "-")
        if x[0] >= 0: o.append(x[5])
    return st.mean(o) if o else None
def vivas(j):
    c, ps, q, s = j; d = f"{c}/seed{s}/"
    return corre(E, f"{q}/seed{s}/best_prey.txt", d + "best_pred.txt", "10", "2000", d + "params.cfg", "init_pred", "1", "pred_search", ps)[0]
JC = [(c, s) for t, _, c in C if "libre" in t for s in S]
JV = [(c, ps, q, s) for _, _, c in C for ps in "01" for q in AG + DI for s in S]
with ThreadPoolExecutor(8) as ex:
    RC = dict(zip(JC, ex.map(ciego, JC))); R = dict(zip(JV, ex.map(vivas, JV)))
random.seed(1); m = lambda v: sum(v) / len(v)
with open(OUT, "w", newline="") as h:
    w = csv.writer(h); w.writerow("retina giro ciego_mediana ciego_menos_100 ciego_n presas dispersas_libre dispersas_recta ventaja_libre ventaja_recta cambio ic_bajo ic_alto".split())
    for t, g, c in C:
        k = [RC[c, s] for s in S if RC.get((c, s)) is not None]
        for i, a in enumerate(AG):
            v = {ps: [R[c, ps, a, s] - m([R[c, ps, q, s] for q in DI]) for s in S] for ps in "01"}
            x = [q - p for p, q in zip(v["0"], v["1"])]; b = sorted(m(random.choices(x, k=12)) for _ in range(4000))
            r = [t, g, round(st.median(k)) if k else "", sum(z < 100 for z in k) if k else "", len(k) or "", i + 1] + [round(z, 2) for z in [m([R[c, ps, q, s] for q in DI for s in S]) for ps in "01"] + [m(v["0"]), m(v["1"]), m(x), b[100], b[3900]]]
            w.writerow(r); print(*r)
