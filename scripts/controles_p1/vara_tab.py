import csv,statistics as st,collections
R=list(csv.DictReader(open('vara.csv')));D=collections.defaultdict(list)
for r in R:D[r['cond'],r['prueba']].append(r)
conds=list(dict.fromkeys(r['cond'] for r in R))
m=lambda X,k:st.mean(float(x[k]) for x in X)
print("%-22s n | propia: sup dens fin mayor grup sinbl | otro arr: sup dens | sola central dens fin mayor | sola unif dens fin mayor  k(sola_c dens_fin>=5) k(sola_u>=5)"%"cond")
for c in conds:
    a,b,s,u=[D[c,p] for p in('propia','otro_arranque','sola_central','sola_uniforme')]
    print("%-22s %2d | %5.1f %5.1f %5.1f %.2f %.1f %.2f | %5.1f %5.1f | %5.1f %5.1f %.2f | %5.1f %5.1f %.2f | %d %d"%(c,len(a),*[m(a,k) for k in('superv','dens','dens_fin','mayor','grupos','sinblanco')],m(b,'superv'),m(b,'dens'),*[m(s,k) for k in('dens','dens_fin','mayor')],*[m(u,k) for k in('dens','dens_fin','mayor')],sum(float(x['dens_fin'])>=5 for x in s),sum(float(x['dens_fin'])>=5 for x in u)))
print()
for c in conds:
  if any(k in c for k in('unif','g24','g57','T4','T1','g10_sin','g06_sin')):
    a=D[c,'propia'];print("%-22s dens"%c,*["%.1f"%m(a,f'd{i}') for i in range(10)],' vivas',*["%.0f"%m(a,f'v{i}') for i in range(10)])
    v=sorted(int(z) for x in a for z in x['lista'].split());n=len(v);print(" "*22,"superv p10/50/90",v[n//10],v[n//2],v[9*n//10],"exterminio %.2f"%(sum(x==0 for x in v)/n))
