// kanatag: words of Japanese text written in kana. A lattice of dictionary words (dict.tsv), MeCab's own connection
// costs (matrix.bin) and weights learned from lines the games give both in kana and with kanji (structured perceptron).
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <random>
#include <cmath>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32; typedef u32string us;
static inline u64 mix(u64 h){h^=h>>33;h*=0xff51afd7ed558ccdULL;h^=h>>33;h*=0xc4ceb9fe1a85ec53ULL;h^=h>>33;return h;}
static inline u64 comb(u64 a,u64 b){return mix(a*0x9E3779B97F4A7C15ULL+b);}
static u64 hs(const char*s,size_t n){u64 h=1469598103934665603ULL;for(size_t i=0;i<n;i++){h^=(unsigned char)s[i];h*=1099511628211ULL;}return mix(h);}
static u64 hs(const string&s){return hs(s.data(),s.size());}
static us dec(const string&s){us o;size_t i=0;while(i<s.size()){unsigned char c=s[i];u32 v;int n;if(c<0x80){v=c;n=1;}else if(c<0xE0){v=c&31;n=2;}else if(c<0xF0){v=c&15;n=3;}else{v=c&7;n=4;}for(int k=1;k<n&&i+k<s.size();k++)v=(v<<6)|(s[i+k]&63);o.push_back(v);i+=n;}return o;}
static string enc(const us&u){string o;for(u32 v:u){if(v<0x80)o+=(char)v;else if(v<0x800){o+=(char)(0xC0|v>>6);o+=(char)(0x80|(v&63));}else if(v<0x10000){o+=(char)(0xE0|v>>12);o+=(char)(0x80|((v>>6)&63));o+=(char)(0x80|(v&63));}else{o+=(char)(0xF0|v>>18);o+=(char)(0x80|((v>>12)&63));o+=(char)(0x80|((v>>6)&63));o+=(char)(0x80|(v&63));}}return o;}
static vector<string> split(const string&s,char d){vector<string> v;size_t p=0;while(true){size_t q=s.find(d,p);if(q==string::npos){v.push_back(s.substr(p));break;}v.push_back(s.substr(p,q-p));p=q+1;}return v;}
struct Entry{int lc,rc;float cost;u64 lem,pa,pb;int lemma,p1,p2,cf,lf,go;};
static vector<string> STR;static unordered_map<string,int> SID;
static int sid(const string&s){auto it=SID.find(s);if(it!=SID.end())return it->second;int i=STR.size();STR.push_back(s);SID[s]=i;return i;}
static vector<Entry> E;static unordered_map<u64,pair<int,int>> IX;static int MAXL=0;
static vector<short> MAT;static int LS,RS;
static const int HB=25;static vector<float> W;static vector<double> ACC;
static u64 hu(const char32_t*p,int n){u64 h=1469598103934665603ULL;for(int i=0;i<n;i++){h^=p[i];h*=1099511628211ULL;h^=h>>29;}return mix(h);}
static Entry U_KATA,U_HIRA,U_KAN,U_OTH;
static Entry mk(int lc,int rc,float c,const char*p1,const char*p2){Entry e;e.lc=lc;e.rc=rc;e.cost=c;e.lemma=-1;e.p1=sid(p1);e.p2=sid(p2);e.cf=sid("*");e.lf=sid("*");e.go=sid("*");e.pa=hs(string(p1)+"|*");e.pb=hs(string(p1)+"|"+p2);e.lem=0;return e;}
static void loaddict(const char*dict,const char*mat){
  FILE*f=fopen(mat,"rb");unsigned short h[2];if(fread(h,2,2,f)!=2)exit(1);LS=h[0];RS=h[1];MAT.resize((size_t)LS*RS);if(fread(MAT.data(),2,MAT.size(),f)!=MAT.size())exit(1);fclose(f);
  f=fopen(dict,"rb");char*line=NULL;size_t cap=0;ssize_t n;vector<pair<u64,Entry>> T;int punct=0;
  while((n=getline(&line,&cap,f))>0){if(line[n-1]=='\n')n--;string s(line,n);auto v=split(s,'\t');if(v.size()<10)continue;us u=dec(v[0]);
    if(v[0]=="。")punct=atoi(v[1].c_str());
    Entry e;e.lc=atoi(v[1].c_str());e.rc=atoi(v[2].c_str());e.cost=atof(v[3].c_str());e.lemma=sid(v[4]);e.p1=sid(v[5]);e.p2=sid(v[6]);e.cf=sid(v[7]);e.lf=sid(v[8]);e.go=sid(v[9]);
    e.lem=hs(v[4]);e.pa=hs(v[5]+"|"+v[7]);e.pb=hs(v[5]+"|"+v[6]);MAXL=max(MAXL,(int)u.size());T.push_back({hu(u.data(),u.size()),e});}
  fclose(f);stable_sort(T.begin(),T.end(),[](const pair<u64,Entry>&a,const pair<u64,Entry>&b){return a.first<b.first;});
  E.reserve(T.size());for(size_t i=0;i<T.size();){size_t j=i;while(j<T.size()&&T[j].first==T[i].first){E.push_back(T[j].second);j++;}IX[T[i].first]={(int)i,(int)j};i=j;}
  U_KATA=mk(5146,5146,7000,"名詞","普通名詞");U_HIRA=mk(5146,5146,16000,"名詞","普通名詞");U_HIRA.pa=hs("?|*");U_HIRA.pb=hs("?|?");   // its own weights: not those of nouns
  U_KAN=mk(5146,5146,14000,"名詞","普通名詞");U_OTH=mk(punct,punct,0,"補助記号","一般");
  W.assign((size_t)1<<HB,0.f);
}
static inline int ty(u32 c){if((c>=0x30A1&&c<=0x30FA)||(c>=0x30FC&&c<=0x30FF))return 1;if(c>=0x3041&&c<=0x3096)return 2;if((c>=0x4E00&&c<=0x9FFF)||c==0x3005||c==0x3006)return 3;return 0;}
struct Node{int a,b;const Entry*e;u64 lem;float u;float s;int prev;u64 sh;};
static inline float w(u64 h){return W[h>>(64-HB)];}
static inline float uni(const Node&n,bool sp,u64 sh,u64*out=NULL){int len=min(n.b-n.a,7);u64 h1=comb(comb(1,sh),comb(n.lem,n.e->pb)),h2=comb(2,n.lem),h3=comb(comb(3,n.e->pb),len*2+sp),h4=comb(comb(4,n.lem),sp);
  if(out){out[0]=h1;out[1]=h2;out[2]=h3;out[3]=h4;return 0;}return w(h1)+w(h2)+w(h3)+w(h4);}
static Entry BOS;
static inline void trf(const Node&p,const Node&c,bool sp,u64*o){o[0]=comb(comb(5,p.lem),c.lem);o[1]=comb(comb(6,p.e->pa),c.lem);o[2]=comb(comb(7,p.lem),c.e->pb);o[3]=comb(comb(comb(8,p.e->pa),c.e->pb),sp);}
static inline float tr(const Node&p,const Node&c,bool sp){u64 o[4];trf(p,c,sp,o);return w(o[0])+w(o[1])+w(o[2])+w(o[3])-MAT[(size_t)p.e->rc+(size_t)LS*c.e->lc]/700.f;}
// a word said long (すごーい, しまーす, だよぉ): looked up without the long mark (PS taken off its score), or with the vowel the mark
// stands for (おはよー: おはよう; せんせー: せんせい; PV taken off)
static float PS=5.f,PV=3.f;
static const char32_t*ROWS[5]={U"あかさたなはまやらわがざだばぱぁゃ",U"いきしちにひみりぎじぢびぴぃ",U"うくすつぬふむゆるぐずづぶぷぅゅ",U"えけせてねへめれげぜでべぺぇ",U"おこそとのほもよろをごぞどぼぽぉょ"};
static inline int vow(u32 c){for(int r=0;r<5;r++)for(const char32_t*p=ROWS[r];*p;p++)if(*p==c)return r;return -1;}
static inline bool irow(u32 c){if(c>=0x30A1&&c<=0x30F6)c-=0x60;for(const char32_t*p=U"きしちにひみりぎじぢびぴ";*p;p++)if(*p==c)return true;return false;}
static inline bool smally(u32 c){return c==0x3083||c==0x3085||c==0x3087||c==0x30E3||c==0x30E5||c==0x30E7;}
struct Gold{int a,b;u64 lem;};
struct Force{int a,b,lc,rc;string lem;};
static int K=24;
// best path; with gold given, only nodes of the gold words. returns node list (indices into N)
static vector<Entry> FE;
static bool decode(const us&t,const vector<char>&sp,vector<Node>&N,vector<int>&path,const vector<Gold>*g=NULL,const vector<Force>*fo=NULL){
  size_t fi=0;if(fo){FE.clear();FE.reserve(fo->size());}
  int n=t.size();N.clear();path.clear();vector<vector<int>> ends(n+1);
  static bool init=false;if(!init){BOS=mk(0,0,0,"BOS","BOS");init=true;}
  Node b;b.a=b.b=0;b.e=&BOS;b.lem=12345;b.u=0;b.s=0;b.prev=-1;b.sh=0;N.push_back(b);ends[0].push_back(0);
  vector<char> nb(n+1,0);for(int k=1;k<n;k++)if(!sp[k]&&((ty(t[k-1])==1&&ty(t[k])==1)||(smally(t[k])&&irow(t[k-1]))))nb[k]=1;   // no word ends inside ひょ
  size_t gi=0;vector<Node> cand;
  for(int i=0;i<n;i++){
    if(ends[i].empty())continue;
    auto&pr=ends[i];if((int)pr.size()>K){nth_element(pr.begin(),pr.begin()+K,pr.end(),[&](int x,int y){return N[x].s>N[y].s;});pr.resize(K);}
    cand.clear();const Gold*G=NULL;int lim=n;const Force*FF=NULL;
    if(fo){while(fi<fo->size()&&(*fo)[fi].a<i)fi++;if(fi<fo->size()){if((*fo)[fi].a==i)FF=&(*fo)[fi];else lim=(*fo)[fi].a;}}
    if(g){while(gi<g->size()&&(*g)[gi].a<i)gi++;if(gi<g->size()){if((*g)[gi].a==i)G=&(*g)[gi];else lim=(*g)[gi].a;}}
    bool inbar=t[i]==0x30FC&&i>0&&!sp[i]&&ty(t[i-1])==2&&i+1<n&&!sp[i+1]&&ty(t[i+1])==2;   // a long mark inside a run is part of a word
    auto push=[&](int e,const Entry*en,u64 lem,u64 sh,float pen=0){if(nb[e]||e>lim||(inbar&&e==i+1))return;if(G&&(G->b!=e||G->lem!=lem))return;Node c;c.a=i;c.b=e;c.e=en;c.lem=lem;c.prev=-1;c.sh=sh;c.u=-en->cost/700.f-pen+uni(c,sp[i],sh);c.s=-1e30f;cand.push_back(c);};
    int k0=ty(t[i]);
    if(FF){u64 sh=hu(t.data()+i,FF->b-i),lm=hs(FF->lem);auto it=IX.find(sh);bool any=false;if(it!=IX.end())for(int x=it->second.first;x<it->second.second;x++)if(E[x].lem==lm&&E[x].lc==FF->lc){Node c;c.sh=sh;c.a=i;c.b=FF->b;c.e=&E[x];c.lem=lm;c.prev=-1;c.u=uni(c,sp[i],sh);c.s=-1e30f;cand.push_back(c);any=true;break;}
      if(!any){Entry e=U_KAN;e.lc=FF->lc;e.rc=FF->rc;e.cost=0;e.lemma=sid(FF->lem);FE.push_back(e);Node c;c.sh=13;c.a=i;c.b=FF->b;c.e=&FE.back();c.lem=lm;c.prev=-1;c.u=0;c.s=-1e30f;cand.push_back(c);}}
    else if(k0==0){push(i+1,&U_OTH,hs(enc(us(1,t[i]))),7);}
    else{
      u64 h=1469598103934665603ULL,hs_=h,hv=h;bool longw=false;u32 lastk=0;
      auto add=[](u64&x,u32 c){x^=c;x*=1099511628211ULL;x^=x>>29;};
      for(int j=i+1;j<=n&&j-i<=MAXL;j++){if(j-1>i&&sp[j-1])break;u32 ch=t[j-1];int c=ty(ch);if(c==0)break;add(h,ch);
        if(k0==2){int v=vow(lastk);if(j-1>i&&ch==0x30FC&&v>=0){longw=true;add(hv,U"あいうえお"[v==4?2:v==3?1:v]);}
          else if(j-1>i&&(ch==0x3041||ch==0x3043||ch==0x3045||ch==0x3047||ch==0x3049)&&vow(ch)==v){longw=true;add(hv,ch+1);}
          else{add(hs_,ch);add(hv,ch);lastk=ch;}}
        if(nb[j]&&j<n)continue;u64 sh=mix(h);auto it=IX.find(sh);size_t c0=cand.size();if(it!=IX.end())for(int x=it->second.first;x<it->second.second;x++)push(j,&E[x],E[x].lem,sh);
        if(longw){size_t c1=cand.size();for(int q=0;q<2;q++){u64 s2=mix(q?hv:hs_);if(s2==sh)continue;auto i2=IX.find(s2);if(i2!=IX.end())for(int x=i2->second.first;x<i2->second.second;x++){bool dup=false;for(size_t y=c0;y<c1;y++)if(cand[y].lem==E[x].lem)dup=true;if(!dup)push(j,&E[x],E[x].lem,s2,q?PV:PS);}}}}
      if(k0==1){int j=i+1;while(j<n&&nb[j])j++;bool lex=false;if(j-i>=3&&!G)for(auto&c:cand)if(c.b==j)lex=true;   // a katakana word the dictionary has is that word
        if(!lex)push(j,&U_KATA,hs(enc(t.substr(i,j-i))),11);}
      else if(k0==2){bool first=i==0||sp[i]||ty(t[i-1])==0;if(first){int e=i+1;while(e<n&&!sp[e]&&(ty(t[e])==2||t[e]==0x30FC))e++;if(e-i>4&&e-i<=12&&(e==n||sp[e]||ty(t[e])==0))push(e,&U_HIRA,hs(enc(t.substr(i,e-i))),17);}   // a cry
        for(int j=i+(cand.empty()?1:2);j<=min(n,i+4);j++){if(j-1>i&&sp[j-1])break;if(j>i+1&&ty(t[j-1])!=2&&t[j-1]!=0x30FC)break;if(j<n&&nb[j])continue;push(j,&U_HIRA,hs(enc(t.substr(i,j-i))),12+j-i);}}
      else push(i+1,&U_KAN,hs(enc(us(1,t[i]))),13);
    }
    for(auto&c:cand){float best=-1e30f;int bp=-1;for(int p:pr){float s=N[p].s+tr(N[p],c,sp[i]);if(s>best){best=s;bp=p;}}c.s=best+c.u;c.prev=bp;N.push_back(c);ends[c.b].push_back(N.size()-1);}
  }
  if(ends[n].empty())return false;Node eos;eos.a=n;eos.b=n;eos.e=&BOS;eos.lem=54321;eos.u=0;eos.sh=0;float best=-1e30f;int bp=-1;for(int p:ends[n]){float s=N[p].s+tr(N[p],eos,true);if(s>best){best=s;bp=p;}}
  eos.s=best;eos.prev=bp;N.push_back(eos);for(int x=N.size()-1;x>=0;x=N[x].prev)path.push_back(x);reverse(path.begin(),path.end());return true;
}
struct Line{us t;vector<char> sp;vector<Gold> g;vector<Force> f;};
static Line parse(const string&s){auto v=split(s,'\t');Line L;L.t=dec(v[0]);L.sp.assign(L.t.size()+1,0);L.sp[0]=1;if(v.size()>1&&!v[1].empty())for(auto&x:split(v[1],' ')){int k=atoi(x.c_str());if(k<=(int)L.t.size())L.sp[k]=1;}
  if(v.size()>2)for(auto&x:split(v[2],' ')){if(x.empty())continue;size_t p=x.find(','),q=x.find(',',p+1),r=x.find(',',q+1);Gold g;g.a=atoi(x.c_str());g.b=atoi(x.c_str()+p+1);string w=x.substr(r+1);if(ty(L.t[g.a])==0)w=enc(us(1,L.t[g.a]));g.lem=hs(w);L.g.push_back(g);}
  if(v.size()>3)for(auto&x:split(v[3],' ')){if(x.empty())continue;auto y=split(x,',');if(y.size()<5)continue;Force f;f.a=atoi(y[0].c_str());f.b=atoi(y[1].c_str());f.lc=atoi(y[2].c_str());f.rc=atoi(y[3].c_str());f.lem=y[4];L.f.push_back(f);}
  return L;}
static vector<Line> readl(const char*f){vector<Line> o;FILE*h=fopen(f,"rb");char*line=NULL;size_t cap=0;ssize_t n;while((n=getline(&line,&cap,h))>0){if(line[n-1]=='\n')n--;o.push_back(parse(string(line,n)));}fclose(h);return o;}
static void feats(const vector<Node>&N,const vector<int>&path,const Line&L,vector<u64>&o){for(size_t k=1;k<path.size();k++){const Node&c=N[path[k]],&p=N[path[k-1]];u64 h[4];bool sp=c.a<(int)L.t.size()?L.sp[c.a]:true;
  if(k+1<path.size()){uni(c,sp,c.sh,h);for(int j=0;j<4;j++)o.push_back(h[j]);}
  trf(p,c,sp,h);for(int j=0;j<4;j++)o.push_back(h[j]);}}
static void eval(vector<Line>&T,size_t lim){size_t tp=0,ng=0,ok=0,m=0;vector<Node> N;vector<int> P;for(size_t i=0;i<T.size()&&i<lim;i++){auto&L=T[i];m++;size_t gg=0,h=0;for(auto&g:L.g)if(ty(L.t[g.a])!=0)gg++;ng+=gg;if(!decode(L.t,L.sp,N,P))continue;size_t q=1;
  for(auto&x:L.g){if(ty(L.t[x.a])==0)continue;while(q+1<P.size()&&N[P[q]].a<x.a)q++;if(q+1<P.size()&&N[P[q]].a==x.a&&N[P[q]].b==x.b&&N[P[q]].lem==x.lem)h++;}tp+=h;if(h==gg)ok++;}printf("  words %.4f lines %.4f (%zu)\n",(double)tp/ng,(double)ok/m,m);fflush(stdout);}
#ifndef LIB
int main(int argc,char**argv){ // dict matrix train test epochs lr out [limit]
  loaddict(argv[1],argv[2]);auto TR=readl(argv[3]);auto TE=readl(argv[4]);int ep=atoi(argv[5]);float lr=atof(argv[6]);size_t lim=argc>8?atol(argv[8]):TR.size();printf("train %zu test %zu\n",TR.size(),TE.size());eval(TE,1000);
  ACC.assign(W.size(),0.0);double t=1;vector<Node> N,M;vector<int> P,Q;mt19937 rng(1);vector<int> ord(min(lim,TR.size()));for(size_t i=0;i<ord.size();i++)ord[i]=i;vector<u64> fp,fg;
  for(int e=0;e<ep;e++){shuffle(ord.begin(),ord.end(),rng);size_t upd=0,skip=0,k=0;for(int i:ord){auto&L=TR[i];k++;if(!decode(L.t,L.sp,N,P)){skip++;continue;}
      bool same=true;{size_t q=1;for(auto&x:L.g){while(q+1<P.size()&&N[P[q]].a<x.a)q++;if(q+1>=P.size()||N[P[q]].a!=x.a||N[P[q]].b!=x.b||N[P[q]].lem!=x.lem){same=false;break;}}}
      t+=1;if(same)continue;if(!decode(L.t,L.sp,M,Q,&L.g)){skip++;continue;}upd++;fp.clear();fg.clear();feats(N,P,L,fp);feats(M,Q,L,fg);
      for(u64 h:fg){W[h>>(64-HB)]+=lr;ACC[h>>(64-HB)]+=t*lr;}for(u64 h:fp){W[h>>(64-HB)]-=lr;ACC[h>>(64-HB)]-=t*lr;}
      if(k%20000==0){printf("   %zu upd %zu skip %zu\n",k,upd,skip);fflush(stdout);}}
    printf("epoch %d updates %zu skipped %zu\n",e,upd,skip);vector<float> keep=W;for(size_t j=0;j<W.size();j++)if(ACC[j]!=0)W[j]=keep[j]-ACC[j]/t;eval(TE,TE.size());
    FILE*f=fopen(argv[7],"wb");for(u32 j=0;j<W.size();j++)if(fabs(W[j])>1e-4){fwrite(&j,4,1,f);fwrite(&W[j],4,1,f);}fclose(f);W=keep;}
}
#else
extern "C" void kt_tune(float skip,float vowel,float scale){PS=skip;PV=vowel;for(auto&x:W)x*=scale;}   // for tests
extern "C" void kt_init(const char*dict,const char*mat,const char*wt){loaddict(dict,mat);FILE*f=fopen(wt,"rb");u32 j;float v;while(f&&fread(&j,4,1,f)==1&&fread(&v,4,1,f)==1)W[j]=v;if(f)fclose(f);}
// text: characters without spaces \t positions after a space; out: start end lemma pos1 pos2 lForm goshu known, one word a line
extern "C" int kt_tag(const char*in,char*out,int cap){Line L=parse(string(in));vector<Node> N;vector<int> P;if(!decode(L.t,L.sp,N,P,NULL,L.f.empty()?NULL:&L.f))return -1;string o;for(size_t k=1;k+1<P.size();k++){auto&c=N[P[k]];const Entry*e=c.e;o+=to_string(c.a)+"\t"+to_string(c.b)+"\t"+(e->lemma<0?enc(L.t.substr(c.a,c.b-c.a)):STR[e->lemma])+"\t"+STR[e->p1]+"\t"+STR[e->p2]+"\t"+STR[e->lf]+"\t"+STR[e->go]+"\t"+(e->lemma<0?"0":"1")+"\n";}
  if((int)o.size()+1>cap)return -2;memcpy(out,o.c_str(),o.size()+1);return o.size();}
#endif
