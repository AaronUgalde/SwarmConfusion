"""¿Paga agruparse a medias? Presas ya evolucionadas, repartidas por densidad (vara única), contra 12 depredadores de cada celda.
uso: python3 valle.py <vara> <salida.csv> <vara1.csv> [vara2.csv ...]"""
import csv,glob,subprocess,sys,statistics as st,random
from concurrent.futures import ThreadPoolExecutor
V,OUT=sys.argv[1:3];random.seed(1);pr={}
for a in sys.argv[3:]:
    for r in csv.DictReader(open(a)):
        if r["prueba"]!="sola_central":continue
        g=glob.glob(f"runs/*/{r['cond']}/{r['seed']}/best_prey.txt")
        g=[x for x in g if x.split("/")[1]=="barrido_giro_info" or x.split("/")[1].startswith("p1_")]
        if len(g)==1:pr[g[0]]=float(r["dens"])
B=[(0,1),(1,2),(2,4),(4,8),(8,12),(12,16),(16,20),(20,25),(25,50)]
E=[(b,p) for b in B for p in (lambda L:random.sample(L,min(10,len(L))))(sorted(p for p,d in pr.items() if b[0]<=d<b[1]))]
o="runs/p1_busqueda_recta_otros/"
C=[(o+"retina_g06_sin_recta",[]),(o+"retina_g24_sin_recta",[]),(o+"fija_g45_sin_recta",[]),(o+"fija_g57_sin_recta",[]),("runs/p1_busqueda_recta/exacta_g24_sin_recta",[])]
J=[(c,b,p,s) for c,_ in C for b,p in E for s in range(1,13)]
def f(j):
    c,b,p,s=j;d=f"{c}/seed{s}/"
    return float(subprocess.run([V,p,d+"best_pred.txt","2","2000",d+"params.cfg"],capture_output=True,text=True,check=True).stdout.split()[0])
with ThreadPoolExecutor(8) as ex:R=list(ex.map(f,J))
with open(OUT,"w",newline="") as h:
    w=csv.writer(h);w.writerow(["celda","presa","densidad","pred","vivas"]);w.writerows([j[0].split("/")[-1],j[2],pr[j[2]],j[3],r] for j,r in zip(J,R))
m={}
for j,r in zip(J,R):m.setdefault((j[0],j[1],j[2]),[]).append(r)
print("densidad (n presas)     "+"  ".join(f"{b[0]}-{b[1]}({sum(e[0]==b for e in E)})" for b in B))
for c,_ in C:
    v=[[st.mean(x) for k,x in m.items() if k[0]==c and k[1]==b] for b in B]
    print(f"{c.split('/')[-1]:22s}"+"  ".join(f"{st.mean(x):5.1f}±{(st.stdev(x)/len(x)**.5 if len(x)>1 else 0):.1f}" if x else "  -  " for x in v))
