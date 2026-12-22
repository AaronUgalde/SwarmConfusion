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
 double S=0,D=0,DL=0,big=0,ng=0,nov=0;int nb=0;std::vector<double>db(10),ab(10);std::vector<int>nbk(10);std::string lst;
 for(int r=0;r<R;r++){P.seed=5000+r;World w(P);w.set_genomes(q,d);double m=0;int n=0,A=0;long sin=0,np=0;double L=w.L;
  auto dd=[&](double a,double b){double x=fabs(a-b);return P.walls?x:std::min(x,L-x);};
  for(int t=0;t<T;t++){w.step();
   if(t%20==0||t==T-1){std::vector<const Agent*>p;const Agent*z=nullptr;for(auto&a:w.agents){if(a.kind==PREY)p.push_back(&a);else z=&a;}A=p.size();int k=std::min(9,t*10/T);ab[k]+=A;nbk[k]++;
    if(z){bool see=false;double ch=cos(z->g.b[G_VANGLE]),vr=z->g.b[G_VRANGE];for(auto*a:p){double x=a->x-z->x,y=a->y-z->y;if(!P.walls){if(x>L/2)x-=L;if(x<-L/2)x+=L;if(y>L/2)y-=L;if(y<-L/2)y+=L;}double s=sqrt(x*x+y*y);if(s<=vr&&(x*z->hx+y*z->hy)>=ch*s)see=true;}np++;sin+=!see;}
    if(A>1){double u=0;for(auto*a:p)for(auto*b:p)if(a!=b){double x=dd(a->x,b->x),y=dd(a->y,b->y);u+=x*x+y*y<900;}u/=A;m+=u;n++;db[k]+=u;}
    if(t==T-1&&A>0){std::vector<int>f(A);std::iota(f.begin(),f.end(),0);std::function<int(int)>g=[&](int i){return f[i]==i?i:f[i]=g(f[i]);};
     for(int i=0;i<A;i++)for(int j=0;j<i;j++){double x=dd(p[i]->x,p[j]->x),y=dd(p[i]->y,p[j]->y);if(x*x+y*y<900)f[g(i)]=g(j);}
     std::vector<int>s(A);for(int i=0;i<A;i++)s[g(i)]++;int G=0;for(int x:s)G+=x>=3;ng+=G;big+=*std::max_element(s.begin(),s.end())/(double)A;nb++;}}}
  S+=A;D+=n?m/n:0;if(np)nov+=(double)sin/np;lst+=" "+std::to_string(A);}
 for(int k=0;k<10;k++){db[k]/=std::max(1,nbk[k]);ab[k]/=std::max(1,nbk[k]);}
 printf("%.2f %.3f %.3f %.3f %.2f %.3f",S/R,D/R,db[9],nb?big/nb:0,nb?ng/nb:0,nov/R);for(double x:db)printf(" %.2f",x);for(double x:ab)printf(" %.1f",x);printf("%s\n",lst.c_str());}
