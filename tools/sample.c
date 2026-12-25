/* How often is a uniformly random 64-byte program already a self-copier?
   sample <lang> <seed> <million programs>                  : random programs
   sample <lang> <seed> <million draws> <soup file> <log2n> : programs drawn from a saved soup instead
   Prints counts. Uses the engine's own interpreter and copy test.
   "copies"  = the engine's ignition test for one program (>= 45 of 64 bytes, forward or mirrored, in >= 5 of 10 trials).
   "breeds"  = also still matches the ancestor after 4 generations over fresh random food, in >= 5 of 10 trials.
   "mirror_only" = passes the ignition test, but never by a forward copy.
   Programs must pass one trial first, so both counts are slight undercounts. */
#define main spark_main
#include "../engine/spark.c"
#undef main
static void noise(u8*p,int n){for(int i=0;i<n;i+=8){u64 r=rnd();memcpy(p+i,&r,8);}}
static int alike(u8*a,u8*P,u8*r){return match(a,P)>=45||match(a,r)>=45;}
int main(int c,char**v){lang(v[1]);seed(atoll(v[2]));u64 N=atof(v[3])*1e6,cp=0,br=0,mi=0;u8*S=0;u64 n=0;if(c>5){n=1ULL<<atoi(v[5]);S=malloc(n*H);FILE*g=fopen(v[4],"rb");if(!g||fread(S,H,n,g)!=n)return 2;}
 for(u64 q=0;q<N;q++){u8 P[H],r[H],t[T];if(S)memcpy(P,S+(rnd()>>20)%n*H,H);else noise(P,H);for(int i=0;i<H;i++)r[i]=P[H-1-i];
  int copies=0,breeds=0,fwd=0;
  for(int pos=0;pos<2;pos++){noise(t,T);memcpy(t+pos*H,P,H);run(t);if(!alike(t+(1-pos)*H,P,r))continue;
   int ok=0,okb=0;for(int f=0;f<10;f++){u8 k[H];memcpy(k,P,H);
    for(int g=0;g<4;g++){noise(t,T);memcpy(t+pos*H,k,H);run(t);memcpy(k,t+(1-pos)*H,H);if(!g){ok+=alike(k,P,r);fwd|=match(k,P)>=45;}}okb+=alike(k,P,r);}
   copies|=ok>=5;breeds|=ok>=5&&okb>=5;}
  cp+=copies;br+=breeds;mi+=copies&&!fwd;
  if(!S&&breeds&&br<=2){fprintf(stderr,"%s ",v[1]);for(int i=0;i<H;i++)fprintf(stderr,"%02x",P[i]);fprintf(stderr,"\n");}}
 printf("{\"lang\":\"%s\",\"seed\":%s,\"programs\":%llu,\"copies\":%llu,\"breeds\":%llu,\"mirror_only\":%llu}\n",v[1],v[2],(unsigned long long)N,(unsigned long long)cp,(unsigned long long)br,(unsigned long long)mi);}
