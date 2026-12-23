// ¿Dar vueltas a ciegas es adaptación o lo que hace cualquier red? nulo archivo|azar|deriva best_pred|semilla params.cfg [clave valor...]
// Depredador sin vista desde el inicio; imprime el avance neto en los pasos 101-200 (máx. 300) y el giro medio por paso en grados, media de 5 partidas.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>
#include "controller.hpp"
#include "params.hpp"
#include "world.hpp"
static bool load(const char* f, Genome& g){std::ifstream in(f);if(!in)return false;std::string a,b,c;std::getline(in,a);std::getline(in,b);std::getline(in,c);
 std::istringstream s1(a),s2(b),s3(c);for(int i=0;i<NG;i++)s1>>g.b[i];float w;int o;while(s2>>w)g.w.push_back(w);while(s3>>o)g.on.push_back((uint8_t)o);return g.w.size()==g.on.size();}
int main(int c,char**v){
 Params P;std::string e;if(!load_params(P,v[3],&e)){fprintf(stderr,"%s\n",e.c_str());return 2;}
 for(int i=4;i+1<c;i+=2)if(!set_param(P,v[i],v[i+1])){fprintf(stderr,"mal %s\n",v[i]);return 2;}
 P.pred_search=0;std::string m=v[1];Genome d=template_genome(PRED);
 if(m=="archivo"){d=Genome();if(!load(v[2],d))return 2;}
 else{Rng r(90000+atoi(v[2]));auto k=make_controller(P.pred_controller,P);k->init_brain(d,PRED,r,false);const auto b=d.b;if(m=="deriva")for(int i=0;i<1200;i++)mutate(d,P,r);d.b=b;}
 d.b[G_VRANGE]=0;Rng rq(1);Genome q=template_genome(PREY);make_controller(P.controller,P)->init_brain(q,PREY,rq,false);
 double N=0,G=0;
 for(int s=0;s<5;s++){P.seed=5000+s;World w(P);w.set_genomes(q,d);const double L=w.L;double px=0,py=0,ph=0,x=0,y=0,g=0;
  auto dl=[&](double a){return a>L/2?a-L:a<-L/2?a+L:a;};
  for(int t=0;t<=200;t++){w.step();for(auto&a:w.agents)if(a.kind==PRED){if(t>100){x+=dl(a.x-px);y+=dl(a.y-py);g+=std::remainder(a.h-ph,2*M_PI);}px=a.x;py=a.y;ph=a.h;}}
  N+=std::sqrt(x*x+y*y);G+=std::fabs(g)*180/M_PI/100;}
 printf("%.1f %.2f\n",N/5,G/5);}
