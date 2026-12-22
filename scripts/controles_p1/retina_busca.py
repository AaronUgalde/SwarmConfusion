"""¿Cómo busca el depredador con retina, y paga agruparse si busca recto? uso: python3 retina_busca.py <vara> <busqueda>"""
import subprocess,sys,statistics as st,random
from concurrent.futures import ThreadPoolExecutor
V,Q=sys.argv[1:3];b="runs/barrido_giro_info/"
C=[(b+f"retina_g{g}_sin",m) for g in("03","06","12","24","57") for m in("0","1")]
P={"agr":"runs/p1_busqueda_recta/exacta_g57_sin_recta","dis":b+"exacta_g24_sin"}
J=[(c,s,x) for c in C for s in range(1,13) for x in("agr","dis","qagr","qdis")]
def f(j):
    (d,m),s,x=j
    return [float(z) for z in subprocess.run([Q if x[0]=="q" else V,P[x[-3:]]+f"/seed{s}/best_prey.txt",f"{d}/seed{s}/best_pred.txt","10","2000",f"{d}/seed{s}/params.cfg","pred_search",m],capture_output=True,text=True,check=True).stdout.split()[:6]]
with ThreadPoolExecutor(8) as ex:R=dict(zip(J,ex.map(f,J)))
random.seed(1)
for c in C:
    g=lambda x,i:[R[c,s,x][i] for s in range(1,13)]
    D=[x-y for x,y in zip(g("agr",0),g("dis",0))];B=sorted(st.mean(random.choices(D,k=12)) for _ in range(4000))
    o=[]
    for x in("qagr","qdis"):
        k=sum(g(x,2));o.append(f"{x}: dur {st.mean(g(x,1)):.0f} neto {sum(u*v for u,v in zip(g(x,3),g(x,2)))/max(1,k):.0f} (n={k:.0f})")
    print(f"{c[0][-13:]} s={c[1]} agr {st.mean(g('agr',0)):.1f} dis {st.mean(g('dis',0)):.1f} ventaja {st.mean(D):+.1f} [{B[100]:+.1f},{B[3900]:+.1f}] sinblanco {st.mean(g('agr',5)):.2f}/{st.mean(g('dis',5)):.2f} |",*o)
