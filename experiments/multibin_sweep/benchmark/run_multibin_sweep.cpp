#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <random>
#include <tuple>
#include <vector>
using namespace std;
struct E{int64_t g,a;}; struct M{int64_t g,t; double x;};
struct Cell{int64_t n=0; long double s1=0,s2=0;}; using Key=pair<int64_t,int>; using Out=map<Key,Cell>;
static Out pair_enum(const vector<E>& es,const vector<M>& ms,const vector<int64_t>& edges){
  map<int64_t,vector<int64_t>> eg;
  for(auto &e:es) eg[e.g].push_back(e.a);
  Out o;
  for(auto &m:ms){auto it=eg.find(m.g); if(it==eg.end()) continue; for(auto a:it->second){
    int64_t d=m.t-a; if(d<edges.front()||d>=edges.back()) continue;
    auto ub=upper_bound(edges.begin(),edges.end(),d); int b=int(ub-edges.begin())-1;
    auto &c=o[{m.g,b}]; c.n++; c.s1+=m.x; c.s2+=(long double)m.x*m.x;
  }} return o;
}
static Out fused(const vector<E>& es,const vector<M>& ms,const vector<int64_t>& edges){
  map<int64_t,vector<int64_t>> a; for(auto&e:es)a[e.g].push_back(e.a); for(auto&kv:a) sort(kv.second.begin(),kv.second.end());
  Out o; for(auto&m:ms){auto it=a.find(m.g); if(it==a.end())continue; auto&v=it->second;
    for(size_t b=0;b+1<edges.size();++b){int64_t lo=m.t-edges[b+1],hi=m.t-edges[b]; auto L=upper_bound(v.begin(),v.end(),lo),R=upper_bound(v.begin(),v.end(),hi); int64_t k=R-L; if(!k)continue; auto&c=o[{m.g,(int)b}]; c.n+=k;c.s1+=(long double)k*m.x;c.s2+=(long double)k*m.x*m.x;}
  } return o;
}
static bool same(const Out&a,const Out&b){if(a.size()!=b.size())return false;auto ia=a.begin(),ib=b.begin();for(;ia!=a.end();++ia,++ib){if(ia->first!=ib->first||ia->second.n!=ib->second.n)return false;auto cl=[](long double x,long double y){return fabsl(x-y)<=1e-12L*(1+fabsl(x)+fabsl(y));};if(!cl(ia->second.s1,ib->second.s1)||!cl(ia->second.s2,ib->second.s2))return false;}return true;}
static double med(vector<double> v){sort(v.begin(),v.end());return v[v.size()/2];}
int main(int argc,char**argv){string out=argc>1?argv[1]:"A_multibin.csv"; ofstream f(out); f<<"groups,bins,rows_per_side,repeats,pair_exposure,probes,baseline_ms,fused_ms,speedup,equality_pass\n"; const int N=4096,reps=7; vector<int> Gs={4,16,64,256,1024}; vector<int> Bs={2,4,8,16};
  mt19937_64 rng(20260928); uniform_int_distribution<int> td(-500,500); normal_distribution<double> xd(0,1);
  for(int G:Gs){vector<E> es;vector<M> ms;es.reserve(N);ms.reserve(N);for(int i=0;i<N;i++){int g=i%G;es.push_back({g,td(rng)});ms.push_back({g,td(rng),xd(rng)});} 
    for(int B:Bs){vector<int64_t> edges; edges.reserve(B+1); for(int b=0;b<=B;b++) edges.push_back(-1000 + (2000LL*b)/B); auto x=pair_enum(es,ms,edges),y=fused(es,ms,edges); bool ok=same(x,y); if(!ok){cerr<<"equality fail G="<<G<<" B="<<B<<"\n";return 3;}
      vector<double> tb,tf; for(int r=0;r<reps;r++){ if(r%2==0){auto t0=chrono::steady_clock::now(); volatile auto z1=pair_enum(es,ms,edges).size(); auto t1=chrono::steady_clock::now(); volatile auto z2=fused(es,ms,edges).size(); auto t2=chrono::steady_clock::now(); tb.push_back(chrono::duration<double,milli>(t1-t0).count());tf.push_back(chrono::duration<double,milli>(t2-t1).count());} else {auto t0=chrono::steady_clock::now(); volatile auto z2=fused(es,ms,edges).size(); auto t1=chrono::steady_clock::now(); volatile auto z1=pair_enum(es,ms,edges).size(); auto t2=chrono::steady_clock::now();tf.push_back(chrono::duration<double,milli>(t1-t0).count());tb.push_back(chrono::duration<double,milli>(t2-t1).count());}}
      long long pairs=1LL*N*N/G; long long probes=2LL*N*B; double mb=med(tb),mf=med(tf); f<<G<<','<<B<<','<<N<<','<<reps<<','<<pairs<<','<<probes<<','<<mb<<','<<mf<<','<<mb/mf<<','<<1<<"\n"; cerr<<"G="<<G<<" B="<<B<<" speed="<<mb/mf<<"\n";
    }
  }
}
