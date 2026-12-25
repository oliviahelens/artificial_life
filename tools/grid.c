/* One soup, scored under many versions of the copy test at once. Testing never alters a run, so every version sees the same soup.
   grid <lang> <seed> <log2n> <epochs>
   Stops at the last epoch, or once the standard share reaches 50%, or 1,000 epochs after it reaches 25%.
   Prints, per version, the first epoch at which the share of copiers reached 2, 5, 10, 25 and 50% (-1 = not by the last epoch).
   Versions change one setting at a time from th16_tries16_need5; "old" is the Phase 0 test (aligned bytes, one generation). */
#define main spark_main
#include "../engine/spark.c"
#undef main
#define Q 300
#define NV 9
static const char*nm[NV]={"standard","bytes12","bytes24","bytes32","bytes45","tries4","need3","need8","old"};
static const double lv[5]={.02,.05,.10,.25,.50};
static int old(u8*P){u8 r[H];for(int i=0;i<H;i++)r[i]=P[H-1-i];for(int pos=0;pos<2;pos++){int ok=0;for(int f=0;f<10;f++){u8 t[T];for(int i=0;i<T;i+=8){u64 x=rnd();memcpy(t+i,&x,8);}memcpy(t+pos*H,P,H);run(t);u8*o=t+(1-pos)*H;ok+=match(o,P)>=45||match(o,r)>=45;if(ok+9-f<5)break;}if(ok>=5)return 1;}return 0;}
int main(int c,char**v){lang(v[1]);seed(atoll(v[2]));int N=1<<atoi(v[3]),E=atoi(v[4]);size_t tot=(size_t)N*H;u8*S=malloc(tot);for(size_t i=0;i<tot;i++)S[i]=rnd()>>56;
 int*p=malloc(4*N),first[NV][5],eh=-1,e,t25=0;for(int i=0;i<N;i++)p[i]=i;memset(first,-1,sizeof first);double lq=log1p(-0.00024),sh[NV]={0};
 for(e=0;e<=E;e++){
  if(e){for(int i=N-1;i>0;i--){int j=((rnd()>>32)*(u64)(i+1))>>32;int q=p[i];p[i]=p[j];p[j]=q;}
   for(int i=0;i<N;i+=2){u8 t[T];memcpy(t,S+(size_t)p[i]*H,H);memcpy(t+H,S+(size_t)p[i+1]*H,H);run(t);memcpy(S+(size_t)p[i]*H,t,H);memcpy(S+(size_t)p[i+1]*H,t+H,H);}
   for(double x=0;;){x+=1+floor(log((rnd()>>11)*0x1p-53+1e-300)/lq);if(x>tot)break;S[(size_t)x-1]=rnd()>>56;}}
  if(e&&e%16==0&&eh<0&&hoe(S,tot)>=1)eh=e;
  if(e%(e<=256?8:32)&&e!=E)continue;
  u64 sv[4];memcpy(sv,s,32);seed(5000+e);int k[NV]={0};
  for(int q=0;q<Q;q++){u8 P[H];memcpy(P,S+(size_t)((rnd()>>20)%N)*H,H);k[8]+=old(P);
   u8 kid[H];int hit=0;for(int r=0;r<10&&!hit;r++)hit=meet(P,P,r&1,kid)>=12;if(!hit)continue;
   int a=lines(P,16,16,0);k[0]+=a>=5;k[6]+=a>=3;k[7]+=a>=8;k[1]+=lines(P,12,16,5)>=5;k[2]+=lines(P,24,16,5)>=5;k[3]+=lines(P,32,16,5)>=5;k[4]+=lines(P,45,16,5)>=5;k[5]+=lines(P,16,4,5)>=5;}
  memcpy(s,sv,32);
  for(int i=0;i<NV;i++){sh[i]=k[i]/(double)Q;for(int l=0;l<5;l++)if(first[i][l]<0&&sh[i]>=lv[l])first[i][l]=e;}
  if(sh[0]>=.25&&!t25)t25=e+1;if(sh[0]>=.5||(t25&&e>=t25+999))break;}
 if(e>E)e=E;char*b=strrchr(v[1],'/');b=b?b+1:v[1];
 printf("{\"lang\":\"%.*s\",\"seed\":%s,\"log2n\":%s,\"epochs\":%d,\"last_epoch\":%d,\"entropy_epoch\":%d,\"levels\":[2,5,10,25,50]",(int)strcspn(b,"."),b,v[2],v[3],E,e,eh);
 for(int i=0;i<NV;i++){printf(",\"%s\":[",nm[i]);for(int l=0;l<5;l++)printf("%s%d",l?",":"",first[i][l]);printf("],\"%s_end\":%.3f",nm[i],sh[i]);}puts("}");}
