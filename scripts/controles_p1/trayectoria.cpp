// Trayectoria: trayectoria prey pred partida params.cfg despues recta archivo|- [clave valor...]
// Busca el primer paso, después de alguna captura, en que el depredador deja de ver presas. Desde ahí sigue `despues` pasos con
// su búsqueda (recta=0) o en línea recta (recta=1), o con su búsqueda pero sin poder ver presas (recta=2: conducta de búsqueda pura); hasta ese paso las dos partidas son idénticas.
// Imprime: paso de la pérdida, vivas entonces, densidad entonces, capturas después, pasos hasta volver a ver una presa (-1 = no),
// desplazamiento neto del depredador después. Con archivo, guarda x,y del depredador y de las presas en cada paso.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>
#include "params.hpp"
#include "world.hpp"
static bool load(const char* f, Genome& g){std::ifstream in(f);if(!in)return false;std::string a,b,c;std::getline(in,a);std::getline(in,b);std::getline(in,c);
 std::istringstream s1(a),s2(b),s3(c);for(int i=0;i<NG;i++)s1>>g.b[i];float w;int o;while(s2>>w)g.w.push_back(w);while(s3>>o)g.on.push_back((uint8_t)o);return g.w.size()==g.on.size();}
int main(int c,char**v){
 Params P;std::string e;if(!load_params(P,v[4],&e)){fprintf(stderr,"%s\n",e.c_str());return 2;}
 const int D=atoi(v[5]),recta=atoi(v[6]);
 for(int i=8;i+1<c;i+=2)if(!set_param(P,v[i],v[i+1])){fprintf(stderr,"mal %s\n",v[i]);return 2;}
 Genome q,d;if(!load(v[1],q)||!load(v[2],d))return 2;
 FILE*f=v[7][0]=='-'?nullptr:fopen(v[7],"w");if(f)fprintf(f,"t,tipo,id,x,y,rumbo\n");
 P.seed=5000+atoi(v[3]);P.pred_search=0;World w(P);w.set_genomes(q,d);const double L=w.L;
 auto dl=[&](double x){return x>L/2?x-L:x<-L/2?x+L:x;};
 int t0=-1,A0=0,vuelve=-1;long k0=0;double de0=0,ux=0,uy=0,px=0,py=0;bool vio=false;
 for(int t=0;t<2000;t++){
  w.step();const Agent*z=nullptr;int A=0;bool see=false;for(auto&a:w.agents)if(a.kind==PRED)z=&a;
  const double ch=cos(z->g.b[G_VANGLE]),vr=z->g.b[G_VRANGE];
  for(auto&a:w.agents)if(a.kind==PREY){A++;double x=dl(a.x-z->x),y=dl(a.y-z->y),s=sqrt(x*x+y*y);if(s<=vr&&(x*z->hx+y*z->hy)>=ch*s)see=true;}
  if(f){for(auto&a:w.agents)fprintf(f,"%d,%d,%d,%.2f,%.2f,%.4f\n",t,a.kind==PRED,a.id,a.x,a.y,a.h);}
  if(t0>=0){ux+=dl(z->x-px);uy+=dl(z->y-py);if(see&&vuelve<0)vuelve=t-t0;}
  px=z->x;py=z->y;
  if(!A)break;
  if(t0<0&&vio&&!see&&w.cnt.kills>0){t0=t;A0=A;k0=w.cnt.kills;w.P.pred_search=recta==1;if(recta==2)for(auto&b:w.agents)if(b.kind==PRED)b.g.b[G_VRANGE]=0;
   for(auto&a:w.agents)if(a.kind==PREY)for(auto&b:w.agents)if(b.kind==PREY&&&a!=&b){double x=dl(a.x-b.x),y=dl(a.y-b.y);de0+=x*x+y*y<900;}de0/=A;}
  vio=see;
  if(t0>=0&&t-t0>=D)break;}
 if(f)fclose(f);
 printf("%d %d %.2f %ld %d %.1f\n",t0,A0,de0,t0<0?0:w.cnt.kills-k0,vuelve,sqrt(ux*ux+uy*uy));}
