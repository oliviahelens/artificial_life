
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <brotli/encode.h>
#define T 128
#define H 64
#define MAXS 8192
typedef uint8_t u8; typedef uint64_t u64;
static u64 s[4];
static inline u64 rl(u64 x,int k){return (x<<k)|(x>>(64-k));}
static inline u64 rnd(){u64 r=rl(s[1]*5,7)*9,t=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rl(s[3],45);return r;}
static void seed(u64 x){for(int i=0;i<4;i++){x+=0x9e3779b97f4a7c15ULL;u64 z=x;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;s[i]=z^(z>>31);}}
enum{NOP,H0D,H0I,H1D,H1I,DEC,INC,CP01,CP10,LB,RB,CPADV,HALFJ,NOPS};
static u8 tab[256]; static int mode=0,h1init=0,uncond=0,maxs=MAXS;
/* returns steps executed */
/* SUBLEQ and RSUBLEQ4 follow cubff: data addresses wrap mod 128, and the jump operand is read AFTER the write,
   so an instruction can change its own target. Only the program counter can leave the tape, which halts. */
/* Shortcut, exact: at each jump, if the machine state equals a saved earlier one and no byte changed in between, the run
   is a loop that can never change the tape, so it returns as if it had used up its steps. The saved state is
   refreshed after 1, 2, 4, ... jumps (Brent), so any such loop is caught. */
#define CYCLE(state) {int z=(state);if(!dirty&&z==saved)return lim;if(++jumps>=refresh){refresh*=2;saved=z;dirty=0;}}
static int run(u8*t){const int lim=maxs;int saved=-1000,jumps=0,refresh=1;unsigned dirty=0;
 if(mode==1){int pc=0,n=0;while(n<lim){ if(pc+2>=T)break;int a=t[pc]&127;u8 d=t[t[pc+1]&127];t[a]-=d;dirty|=d;n++;if((int8_t)t[a]<=0){pc=t[pc+2];CYCLE(pc)}else pc+=3;}return n;}
 if(mode==2){int pc=0,n=0;while(n<lim){ if(pc<0||pc+3>=T)break;int a=(pc+t[pc])&127;u8 v=t[(pc+t[pc+1])&127]-t[(pc+t[pc+2])&127];dirty|=v^t[a];t[a]=v;n++;if((int8_t)v<=0){pc+=(int8_t)t[pc+3];CYCLE(pc)}else pc+=4;}return n;}
 int ip=0,h0=0,h1=h1init,n=0;
 for(;n<lim&&ip>=0&&ip<T;n++,ip++){
  switch(tab[t[ip]]){
   case H0D:h0=(h0-1)&127;break; case H0I:h0=(h0+1)&127;break;
   case H1D:h1=(h1-1)&127;break; case H1I:h1=(h1+1)&127;break;
   case DEC:t[h0]--;dirty=1;break; case INC:t[h0]++;dirty=1;break;
   case CP01:dirty|=t[h1]^t[h0];t[h1]=t[h0];break; case CP10:dirty|=t[h1]^t[h0];t[h0]=t[h1];break;
   case CPADV:dirty|=t[h1]^t[h0];t[h1]=t[h0];h0=(h0+1)&127;h1=(h1+1)&127;break;
   case HALFJ:h1=(h1+64)&127;break;
   case LB: if(!uncond&&t[h0]==0){int d=1,j=ip+1;for(;j<T;j++){u8 o=tab[t[j]];if(o==LB)d++;else if(o==RB&&--d==0)break;}if(j>=T)return n+1;ip=j;}break;
   case RB: if(uncond||t[h0]!=0){int d=1,j=ip-1;for(;j>=0;j--){u8 o=tab[t[j]];if(o==RB)d++;else if(o==LB&&--d==0)break;}if(j<0)return n+1;ip=j;CYCLE(ip<<14|h0<<7|h1)}break;
  }}
 return n;}
static double hoe(u8*p,size_t n){static u8*o=0;static size_t cap=0;size_t m=BrotliEncoderMaxCompressedSize(n);if(cap<m){o=realloc(o,m);cap=m;}size_t sz=m;BrotliEncoderCompress(2,24,BROTLI_MODE_GENERIC,n,p,&sz,o);double c[256]={0},h=0;for(size_t i=0;i<n;i++)c[p[i]]++;for(int i=0;i<256;i++)if(c[i])h-=c[i]/n*log2(c[i]/n);return h-8.0*sz/n;}
static void lang(char*f){FILE*g=fopen(f,"r");fscanf(g,"%d %d %d",&mode,&h1init,&uncond);for(int i=0;i<256;i++){int x;fscanf(g,"%d",&x);tab[i]=x;}fclose(g);}
static int match(u8*a,u8*b){int m=0;for(int i=0;i<H;i++)m+=a[i]==b[i];return m;}
/* Bytes of a that match P at the best shift (up to 32 either way), forward or mirrored. */
static int like(u8*a,u8*P){int m=0;u8 r[H];for(int i=0;i<H;i++)r[i]=P[H-1-i];
 for(int o=0;o<2;o++){u8*q=o?r:P;for(int d=-32;d<=32;d++){int lo=d<0?-d:0,hi=d>0?H-d:H,k=0;for(int i=lo;i<hi;i++)k+=a[i]==q[i+d];if(k>m)m=k;}}return m;}
/* One meeting: P in one tape half, fresh random food in the other. Returns how well both halves now match A (the worse of the two),
   so a program that copies itself but is destroyed scores low. The food half is left in kid. */
static int meet(u8*P,u8*A,int pos,u8*kid){u8 t[T],food[H];for(int i=0;i<T;i+=8){u64 r=rnd();memcpy(t+i,&r,8);}memcpy(food,t+(1-pos)*H,H);memcpy(t+pos*H,P,H);run(t);memcpy(kid,t+(1-pos)*H,H);
 if(match(kid,food)>H-12)return 0; /* fewer than 12 food bytes written: not a copy */
 int a=like(kid,A);if(a<12)return a;int b=like(t+pos*H,A);return a<b?a:b;}
/* THE COPY TEST. Of 10 family lines started by P, how many last 4 generations? Each parent gets up to `tries` meetings, halves alternating.
   A child counts if it matches the ancestor P in >= th bytes; a near-complete child (45+) is taken at once, otherwise the best one.
   Food is uniform random bytes, so chance matches of 16 bytes do not happen. Stops early once `need` lines have lasted, or cannot. */
static int lines(u8*P,int th,int tries,int need){u8 kid[H];int ok=0,hit=0;
 for(int r=0;r<10&&!hit;r++)hit=meet(P,P,r&1,kid)>=th;           /* cheap screen: most programs never copy */
 if(!hit)return 0;
 for(int f=0;f<10;f++){u8 k[H],b[H];memcpy(k,P,H);int g=0;
  for(;g<4;g++){int best=0;for(int r=0;r<tries&&best<45;r++){int m=meet(k,P,(r+f)&1,kid);if(m>best){best=m;memcpy(b,kid,H);}}if(best<th)break;memcpy(k,b,H);}
  ok+=g==4;if(need&&(ok>=need||ok+9-f<need))break;}
 return ok;}
#define TH 16
#define TRIES 16
#define NEED 5
/* Share of Q sampled programs that pass the copy test. Saves and restores the RNG, so testing never alters a run. */
static double copyshare(u8*S,int N,int Q,u64 sd){u64 sv[4];memcpy(sv,s,32);seed(99+sd);int good=0;
 for(int q=0;q<Q;q++){u8 P[H];memcpy(P,S+(size_t)((rnd()>>20)%N)*H,H);good+=lines(P,TH,TRIES,NEED)>=NEED;}
 memcpy(s,sv,32);return good/(double)Q;}
int main(int c,char**v){
 if(c<3)return 1;
 lang(v[2]);
 if(!strcmp(v[1],"soup")){ /* soup lang seed log2n epochs */
  seed(atoll(v[3]));int N=1<<atoi(v[4]),E=atoi(v[5]);u8*S=malloc((size_t)N*H);for(size_t i=0;i<(size_t)N*H;i++)S[i]=rnd()>>56;
  double c0=copyshare(S,N,500,0);int*p=malloc(4*N);for(int i=0;i<N;i++)p[i]=i;u64 st=0;double h=0,cs=0;int eh=-1,ea=-1,ei=-1;double thr=0.00024;size_t tot=(size_t)N*H;double lq=log1p(-thr);int e;
  for(e=1;e<=E;e++){for(int i=N-1;i>0;i--){int j=((rnd()>>32)*(u64)(i+1))>>32;int q=p[i];p[i]=p[j];p[j]=q;}
   for(int i=0;i<N;i+=2){u8 t[T];memcpy(t,S+(size_t)p[i]*H,H);memcpy(t+H,S+(size_t)p[i+1]*H,H);st+=run(t);memcpy(S+(size_t)p[i]*H,t,H);memcpy(S+(size_t)p[i+1]*H,t+H,H);}
   for(double x=0;;){x+=1+floor(log((rnd()>>11)*0x1p-53+1e-300)/lq);if(x>tot)break;S[(size_t)x-1]=rnd()>>56;}
   if(e%16==0||e==E){h=hoe(S,tot);if(h>=1&&eh<0)eh=e;}
   if(e%(e<=256?8:32)==0||e==E){cs=copyshare(S,N,500,e);if(cs>=0.05&&ea<0)ea=e;if(cs>=0.25){ei=e;h=hoe(S,tot);break;}}}
  if(e>E)e=E;
  printf("{\"ignited_epoch\":%d,\"appeared_epoch\":%d,\"entropy_epoch\":%d,\"last_epoch\":%d,\"entropy\":%.4f,\"copy_share\":%.4f,\"copy_share0\":%.4f,\"steps\":%llu}\n",ei,ea,eh,e,h,cs,c0,(unsigned long long)st);
  if(c>6){FILE*g=fopen(v[6],"wb");fwrite(S,1,tot,g);fclose(g);}
 } else if(!strcmp(v[1],"test")){ /* test lang soup log2n */
  int N=1<<atoi(v[4]);size_t tot=(size_t)N*H;u8*S=malloc(tot);FILE*g=fopen(v[3],"rb");if(!g||fread(S,1,tot,g)!=tot)return 2;
  printf("%.4f\n",copyshare(S,N,500,0));
 } else if(!strcmp(v[1],"exec")){ /* exec lang [steps] : run 128-byte tapes from stdin, write final tapes to stdout */
  if(c>3)maxs=atoi(v[3]);u8 t[T];while(fread(t,1,T,stdin)==T){run(t);fwrite(t,1,T,stdout);}
 } else if(!strcmp(v[1],"enum")){ /* enum lang K foods seed : cores over ops present */
  int K=atoi(v[3]),F=atoi(v[4]);seed(atoll(v[5]));int ops[16],byt[16],no=0;int nb[256],nn=0;
  for(int o=1;o<NOPS;o++)for(int i=0;i<256;i++)if(tab[i]==o){ops[no]=o;byt[no++]=i;break;}
  for(int i=1;i<256;i++)if(!tab[i])nb[nn++]=i;
  u8 fill[H];for(int i=0;i<H;i++)fill[i]=nb[(rnd()>>33)%nn];
  u8 food[32][H];for(int f=0;f<F;f++)for(int i=0;i<H;i++)food[f][i]=rnd()>>56;
  for(int k=1;k<=K;k++){u64 tot=1;for(int i=0;i<k;i++)tot*=no;u64 cnt[2]={0,0};char ex[2][64]={"",""};
   for(u64 x=0;x<tot;x++){int id[16];u64 y=x;int br=0,hasc=0,bad=0;for(int i=0;i<k;i++){id[i]=y%no;y/=no;int o=ops[id[i]];if(o==CP01||o==CP10||o==CPADV)hasc=1;}
    if(!hasc)continue;
    for(int L=0;L<2;L++){u8 P[H];memcpy(P,fill,H);for(int i=0;i<k;i++)P[i]=byt[id[i]];if(L)for(int i=0;i<H/2;i++)P[H-1-i]=P[i];
     int best=0;for(int pos=0;pos<2;pos++){int ok=0;for(int f=0;f<F;f++){u8 t[T];memcpy(t+pos*H,P,H);memcpy(t+(1-pos)*H,food[f],H);run(t);if(match(t,P)>=52&&match(t+H,P)>=52)ok++;if(f==1&&!ok)break;}if(ok*2>=F)best=1;}
     if(best){if(!cnt[L]){for(int i=0;i<k;i++)sprintf(ex[L]+strlen(ex[L]),"%d,",ops[id[i]]);}cnt[L]++;}}}
   printf("%d %llu %llu %s %s\n",k,(unsigned long long)cnt[0],(unsigned long long)cnt[1],cnt[0]?ex[0]:"-",cnt[1]?ex[1]:"-");fflush(stdout);}
 }}
