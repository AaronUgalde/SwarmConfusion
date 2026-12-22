"""Mide todas las presas evolucionadas con la misma vara. uso: python3 vara.py <binario> <carpeta azar> <salida.csv>"""
import csv,glob,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
B,AZ,OUT=sys.argv[1:4]
base=[f"runs/barrido_giro_info/{c}" for c in "exacta_g03_sin exacta_g06_sin exacta_g08_sin exacta_g10_sin exacta_g12_sin exacta_g24_sin exacta_g57_sin fija_g24_sin fija_g36_sin fija_g57_sin retina_g06_con".split()]
C=base+sorted(glob.glob("runs/p1_*/*_*"))+[AZ+"/x"]
C=[c for c in C if os.path.isdir(c)]
J=[]
for c in C:
    m=re.search(r"_T(\d+)$",c);T=m.group(1) if m else "2000"
    for s in sorted(glob.glob(c+"/seed*")):
        pf=dict(l.split(" = ",1) for l in open(s+"/params.cfg").read().splitlines() if " = " in l)
        otro="1" if float(pf["spawn_frac"])<1 else "0.6"
        for pr,t,kv in (("propia",T,[]),("otro_arranque",T,["spawn_frac",otro]),("sola_central","2000",["init_pred","0","spawn_frac","0.6"]),("sola_uniforme","2000",["init_pred","0","spawn_frac","1"])):
            J.append((c,s,pr,t,kv))
def f(j):
    c,s,pr,t,kv=j
    r=subprocess.run([B,s+"/best_prey.txt",s+"/best_pred.txt","20",t,s+"/params.cfg"]+kv,capture_output=True,text=True)
    if r.returncode: raise SystemExit(str(j)+r.stderr)
    return [os.path.basename(c),os.path.basename(s),pr]+r.stdout.split()[:26]+[" ".join(r.stdout.split()[26:])]
with ThreadPoolExecutor(8) as ex: R=list(ex.map(f,J))
with open(OUT,"w",newline="") as h:
    w=csv.writer(h);w.writerow("cond seed prueba superv dens dens_fin mayor grupos sinblanco".split()+[f"d{i}" for i in range(10)]+[f"v{i}" for i in range(10)]+["lista"]);w.writerows(R)
print(len(R))
