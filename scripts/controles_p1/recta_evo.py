"""Depredadores evolucionados con búsqueda recta y fijo a 45/57°: ¿cazan bien a presas dispersas?, ¿paga agruparse?, ¿cómo buscan?
uso: python3 recta_evo.py <vara> <busqueda>"""
import subprocess,sys,statistics as st,random
from concurrent.futures import ThreadPoolExecutor
V,Q=sys.argv[1:3];b="runs/barrido_giro_info/";n="runs/p1_busqueda_recta/"
C=[(n+"exacta_g%s_sin_recta"%g,None) for g in("10","24","57")]+[(b+"exacta_g57_sin",None)]+[(b+"fija_g%s_sin"%g,m) for g in("24","36","45","57") for m in("0","1")]
P={"agr":n+"exacta_g57_sin_recta","dis":b+"exacta_g24_sin"}
J=[(c,s,x) for c in C for s in range(1,13) for x in("agr","dis","busca")]
def f(j):
    (d,m),s,x=j;kv=[] if m is None else ["pred_search",m]
    e=[f"{d}/seed{s}/best_pred.txt","20" if x!="busca" else "10","2000",f"{d}/seed{s}/params.cfg"]+kv
    o=subprocess.run([Q if x=="busca" else V,P.get(x,P["agr"])+f"/seed{s}/best_prey.txt"]+e,capture_output=True,text=True,check=True).stdout.split()
    return [float(z) for z in o[:6]]
with ThreadPoolExecutor(8) as ex:R=dict(zip(J,ex.map(f,J)))
random.seed(1)
for c in C:
    a=[R[c,s,"agr"][0] for s in range(1,13)];d=[R[c,s,"dis"][0] for s in range(1,13)];D=[x-y for x,y in zip(a,d)]
    B=sorted(st.mean(random.choices(D,k=12)) for _ in range(4000));q=[R[c,s,"busca"] for s in range(1,13)];k=sum(x[2] for x in q)
    print(f"{c[0].split('/')[-1]:22s} search={c[1]} agr {st.mean(a):5.1f} dis {st.mean(d):5.1f} ventaja {st.mean(D):+5.1f} [{B[100]:+.1f},{B[3900]:+.1f}] | sin blanco (agr) {st.mean(R[c,s,'agr'][5] for s in range(1,13)):.2f} neto/100 {sum(x[3]*x[2] for x in q)/max(1,k):.0f} (n={k:.0f})")
