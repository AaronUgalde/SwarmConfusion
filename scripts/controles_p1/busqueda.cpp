// Vara única: vara prey pred reps ticks [clave valor...] (lee los parámetros de argv[5]=params.cfg)
// Imprime: supervivientes, densidad media, densidad del último 10 %, fracción en el grupo mayor (final), nº de grupos (final),
// fracción de pasos sin blanco visible, y densidad y vivas en 10 tramos; luego la lista de supervivientes por partida.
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
 Params P;std::string e;int R=atoi(v[3]),T=atoi(v[4]);if(!load_params(P,v[5],&e)){fprintf(stderr,"%s\n",e.c_str());return 2;}
 for(int i=6;i+1<c;i+=2)if(!set_param(P,v[i],v[i+1])){fprintf(stderr,"mal %s\n",v[i]);return 2;}
 Genome q,d;if(!load(v[1],q)||!load(v[2],d))return 2;

 long tr=0,tr1=0,fin=0;double net=0,durs=0;double S1=0;long finviv=0;double vf=0;
 for(int r=0;r<R;r++){P.seed=5000+r;World w(P);w.set_genomes(q,d);double L=w.L;int k=0;double ux=0,uy=0,px=0,py=0;bool first=true;int A=0;
  for(int t=0;t<T;t++){w.step();const Agent*z=nullptr;A=0;for(auto&a:w.agents)if(a.kind==PRED)z=&a;if(!z)break;
   bool see=false;double ch=cos(z->g.b[G_VANGLE]),vr=z->g.b[G_VRANGE];
   for(auto&a:w.agents)if(a.kind==PREY){A++;double x=a.x-z->x,y=a.y-z->y;if(x>L/2)x-=L;if(x<-L/2)x+=L;if(y>L/2)y-=L;if(y<-L/2)y+=L;double s=sqrt(x*x+y*y);if(s<=vr&&(x*z->hx+y*z->hy)>=ch*s)see=true;}
   double dx=first?0:z->x-px,dy=first?0:z->y-py;if(dx>L/2)dx-=L;if(dx<-L/2)dx+=L;if(dy>L/2)dy-=L;if(dy<-L/2)dy+=L;px=z->x;py=z->y;first=false;
   if(!A)break;
   if(see){if(k){tr++;durs+=k;}k=0;ux=uy=0;}else{k++;ux+=dx;uy+=dy;if(k==100){tr1++;net+=sqrt(ux*ux+uy*uy);}}
  }
  S1+=A;if(A>0&&k>=300){fin++;vf+=A;}}
 printf("%.2f %.1f %ld %.1f %.3f %.1f\n",S1/R,tr?durs/tr:0,tr1,tr1?net/tr1:-1,fin/(double)R,fin?vf/fin:0);}
