"""¿Dan vueltas por sí solos al perder al grupo? En la primera pérdida se le quita la vista al depredador y se mide cuánto avanza su red en 100 pasos (máx. 300).
uso: python3 scripts/controles_p1/vueltas_ciego.py <binario trayectoria> <salida.csv>   (10 partidas por depredador; recta=2 en trayectoria.cpp)"""
import glob,subprocess,statistics as st,csv,sys
from concurrent.futures import ThreadPoolExecutor
T=sys.argv[1]; Q="runs/p1_busqueda_recta/exacta_g57_sin_recta/seed%d/best_prey.txt"
C=[("exacta","barrido_giro_info/exacta_g%s_sin",g) for g in "03 06 08 10 12 24 57".split()]+[("unif","p1_arranque_uniforme/exacta_g%s_sin_unif",g) for g in "03 06 24 57".split()]+[("sect","p1_sensor_sectores/*g%s*",g) for g in("06","12","24")]
J=[(k,p,g,s) for k,p,g in C for s in sorted(glob.glob("runs/"+p%g+"/seed*")) if "con" not in s.split("/")[2].split("_") and "recta" not in s]
def f(j):
    s=j[3];n=int(s.rsplit("seed",1)[1]);o=[]
    for r in range(10):
        x=[float(v) for v in subprocess.run([T,Q%((n-1)%20+1),s+"/best_pred.txt",str(r),s+"/params.cfg","100","2","-"],capture_output=True,text=True,check=True).stdout.split()]
        if x[0]>=0:o.append((x[5],x[3],x[4]))
    return o
with ThreadPoolExecutor(8) as ex:R=list(ex.map(f,J))
w=csv.writer(open(sys.argv[2],"w"));w.writerow("tipo giro semilla neto_medio_100 capturas_ciego partidas".split())
for j,o in zip(J,R):
    if o:w.writerow([j[0],j[2],j[3],round(st.mean(x[0] for x in o),1),sum(x[1] for x in o),len(o)])
for k,p,g in C:
    m=[st.mean(x[0] for x in o) for j,o in zip(J,R) if j[:3]==(k,p,g) and o]
    print(k,g,"n",len(m),"neto media %.0f mediana %.0f cuartiles"%(st.mean(m),st.median(m)),[round(x) for x in st.quantiles(m,n=4)],"<100:",sum(x<100 for x in m),">=200:",sum(x>=200 for x in m),"capt/visto ciego",sum(x[1]+(x[2]>=0) for j,o in zip(J,R) if j[:3]==(k,p,g) for x in o))
