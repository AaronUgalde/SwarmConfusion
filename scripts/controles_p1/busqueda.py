import glob,subprocess,sys,statistics as st
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1]
C=["p1_arranque_uniforme/"+c for c in("exacta_g03_sin_unif","exacta_g06_sin_unif","exacta_g24_sin_unif","exacta_g57_sin_unif","fija_g24_sin_unif")]+["p1_duracion_g06/exacta_g06_sin_T4000","barrido_giro_info/exacta_g24_sin","barrido_giro_info/exacta_g06_sin"]
print("T, superv, long. media sin blanco, tramos>=100, despl. neto en 100 pasos (máx 300), frac. partidas que acaban con >=300 pasos sin blanco y presas vivas, vivas en esas")
J=[(c,T,s) for c in C for T in(2000,6000) for s in sorted(glob.glob(f"runs/{c}/seed*"))[:20]]
def f(j):
    c,T,s=j;return [float(x) for x in subprocess.run([B,s+"/best_prey.txt",s+"/best_pred.txt","10",str(T),s+"/params.cfg"],capture_output=True,text=True,check=True).stdout.split()]
with ThreadPoolExecutor(8) as ex:R=list(ex.map(f,J))
for c in C:
  for T in(2000,6000):
    X=[r for j,r in zip(J,R) if j[:2]==(c,T)];n=sum(x[2] for x in X)
    print(f"{c.split('/')[1]:22s} {T} sup {st.mean(x[0] for x in X):5.1f} dur {st.mean(x[1] for x in X):6.1f} tramos {n:5.0f} neto {sum(x[3]*x[2] for x in X)/max(1,n):6.1f} finsinblanco {st.mean(x[4] for x in X):.2f} vivas {st.mean([x[5] for x in X if x[4]>0] or [0]):.1f}")
