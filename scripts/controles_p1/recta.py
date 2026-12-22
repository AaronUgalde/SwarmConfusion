"""¿Paga agruparse si el depredador busca en línea recta al no ver a nadie? Presa agrupada vs dispersa ante los mismos depredadores.
uso: python3 recta.py <vara> <vara_recta> <salida.csv>"""
import csv,subprocess,sys,statistics as st,random
from concurrent.futures import ThreadPoolExecutor
A,B,OUT=sys.argv[1:4]
b="runs/barrido_giro_info/";u="runs/p1_arranque_uniforme/"
C=[(b+"exacta_g%s_sin"%g,b+"exacta_g06_sin") for g in("03","06","08","10","24","57")]+[(u+"exacta_g%s_sin_unif"%g,u+"exacta_g24_sin_unif") for g in("03","06","24","57")]+[(u+"fija_g24_sin_unif",u+"exacta_g24_sin_unif")]
J=[(d,g,s,x,m) for d,g in C for s in range(1,13) for x in("agr","dis") for m in(0,1)]
def f(j):
    d,g,s,x,m=j;P=(g if x=="agr" else b+"exacta_g24_sin")+f"/seed{s}/best_prey.txt"
    return float(subprocess.run([B if m else A,P,f"{d}/seed{s}/best_pred.txt","20","2000",f"{d}/seed{s}/params.cfg"],capture_output=True,text=True,check=True).stdout.split()[0])
with ThreadPoolExecutor(8) as ex:R=dict(zip(J,ex.map(f,J)))
with open(OUT,"w",newline="") as h:
    w=csv.writer(h);w.writerow(["dep","presa_agr","seed","presa","recta","superv"]);w.writerows([*j,v] for j,v in R.items())
random.seed(1)
for d,g in C:
    o=[]
    for m in(0,1):
        D=[R[d,g,s,"agr",m]-R[d,g,s,"dis",m] for s in range(1,13)]
        bs=sorted(st.mean(random.choices(D,k=12)) for _ in range(4000))
        o.append("agr %5.1f dis %5.1f ventaja %+5.1f [%+.1f, %+.1f]"%(st.mean(R[d,g,s,"agr",m] for s in range(1,13)),st.mean(R[d,g,s,"dis",m] for s in range(1,13)),st.mean(D),bs[100],bs[3900]))
    print("%-22s normal: %s | recta: %s"%(d.split('/')[-1],*o))
