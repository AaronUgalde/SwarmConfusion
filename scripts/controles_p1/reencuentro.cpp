// Reencuentro: reencuentro prey pred reps ticks params.cfg [clave valor...]
// Imprime: supervivientes, pérdidas de contacto (con >= 10 presas vivas), recuperadas en <= 25, 50, 100 y 200 pasos.
// Una pérdida cuenta desde el primer paso sin ver presas; las cortadas por el fin de la partida antes de la ventana se excluyen de ella.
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

 const int W4[4]={25,50,100,200};long rec[4]={0},tot[4]={0},n=0;double S1=0;
 auto cierra=[&](int k,bool vio){n++;for(int j=0;j<4;j++){if(vio&&k<=W4[j]){rec[j]++;tot[j]++;}else if(k>=W4[j])tot[j]++;}};
 for(int r=0;r<R;r++){P.seed=5000+r;World w(P);w.set_genomes(q,d);double L=w.L;int k=0,A=0;bool cuenta=false;
  for(int t=0;t<T;t++){w.step();const Agent*z=nullptr;A=0;for(auto&a:w.agents)if(a.kind==PRED)z=&a;if(!z)break;
   bool see=false;double ch=cos(z->g.b[G_VANGLE]),vr=z->g.b[G_VRANGE];
   for(auto&a:w.agents)if(a.kind==PREY){A++;double x=a.x-z->x,y=a.y-z->y;if(x>L/2)x-=L;if(x<-L/2)x+=L;if(y>L/2)y-=L;if(y<-L/2)y+=L;double s=sqrt(x*x+y*y);if(s<=vr&&(x*z->hx+y*z->hy)>=ch*s)see=true;}
   if(!A)break;
   if(see){if(k&&cuenta)cierra(k,true);k=0;}else{if(!k)cuenta=t>0&&A>=10;k++;}
  }
  if(k&&cuenta)cierra(k,false);S1+=A;}
 printf("%.2f %ld",S1/R,n);for(int j=0;j<4;j++)printf(" %ld %ld",rec[j],tot[j]);puts("");}
