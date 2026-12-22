"""¿Por qué la retina a 6° con búsqueda recta no da enjambre? Ventaja de agruparse ante los depredadores que evolucionaron
en p1_busqueda_recta_otros (con y sin la regla) y ante presas de agrupamiento intermedio. uso: python3 retina_falla.py <vara>"""
import subprocess,sys,statistics as st,random
from concurrent.futures import ThreadPoolExecutor
V=sys.argv[1];b="runs/barrido_giro_info/";o="runs/p1_busqueda_recta_otros/";S=range(1,13)
C=[(o+"retina_g06_sin_recta","1"),(b+"retina_g06_sin","1"),(b+"retina_g06_sin","0"),(o+"retina_g24_sin_recta","1"),(o+"fija_g45_sin_recta","1")]
P={"dis":(b+"exacta_g24_sin",0),"propia":(None,0),"seed9":(o+"retina_g06_sin_recta",9),"agr57":("runs/p1_busqueda_recta/exacta_g57_sin_recta",0),
   "agr10":("runs/p1_busqueda_recta/exacta_g10_sin_recta",0),"fija6":(b+"fija_g06_sin",0),"retcon":(b+"retina_g06_con",0)}
import os
P={k:v for k,v in P.items() if v[0] is None or os.path.isdir(v[0])}
J=[(c,s,x) for c in C for s in S for x in P]
def f(j):
    (d,m),s,x=j;q,k=P[x]
    return [float(z) for z in subprocess.run([V,f"{q or d}/seed{k or s}/best_prey.txt",f"{d}/seed{s}/best_pred.txt","10","2000",f"{d}/seed{s}/params.cfg","pred_search",m],capture_output=True,text=True,check=True).stdout.split()[:6]]
with ThreadPoolExecutor(8) as ex:R=dict(zip(J,ex.map(f,J)))
random.seed(1)
for c in C:
    print(c[0].split("/")[-1],"pred_search",c[1])
    for x in P:
        g=lambda i,y=x:[R[c,s,y][i] for s in S]
        D=[u-v for u,v in zip(g(0),g(0,"dis"))];B=sorted(st.mean(random.choices(D,k=12)) for _ in range(4000))
        print(f"   {x:7s} vivas {st.mean(g(0)):5.1f}  densidad {st.mean(g(1)):5.1f}  sin blanco {st.mean(g(5)):.2f}  frente a dis {st.mean(D):+5.1f} [{B[100]:+.1f},{B[3900]:+.1f}] favorables {sum(z>0 for z in D)}/12")
