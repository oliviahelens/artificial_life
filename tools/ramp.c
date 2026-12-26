/* How much richer in working instructions does a soup get before copiers take over?
   ramp <lang> <seed> <log2n> <epochs> <every>
   One JSON line: at each check [epoch, share passing the copy test (500 programs), share passed on over 32 epochs, share of bytes that are ops, then the share of
   each op in "ops"]. Measuring never alters the soup. Stops early once a takeover condition is met (copiers >= 25% or passed on >= 50%). */
#define main spark_main
#include "../engine/spark.c"
#undef main
int main(int c,char**v){if(c<6)return 1;setvbuf(stdout,0,_IOFBF,1<<20);
 lang(v[1]);seed(atoll(v[2]));int N=1<<atoi(v[3]),E=atoi(v[4]),K=atoi(v[5]);size_t tot=(size_t)N*H;u8*S=malloc(tot);for(size_t i=0;i<tot;i++)S[i]=rnd()>>56;
 int*p=malloc(4*N),use[NOPS]={0};for(int i=0;i<N;i++)p[i]=i;for(int i=0;i<256;i++)use[tab[i]]=1;char*b=strrchr(v[1],'/');b=b?b+1:v[1];
 printf("{\"lang\":\"%.*s\",\"seed\":%s,\"log2n\":%s,\"ops\":[",(int)strcspn(b,"."),b,v[2],v[3]);for(int o=1,k=0;o<NOPS;o++)if(use[o])printf("%s%d",k++?",":"",o);printf("],\"trace\":[");
 for(int e=0;e<=E;e++){if(e)epoch(S,p,N,0,0);if(e%K)continue;
  double cs=copyshare(S,N,500,e),po=passed_on(S,N,32,e);long n[NOPS]={0};for(size_t i=0;i<tot;i++)n[tab[S[i]]]++;
  printf("%s[%d,%.3f,%.3f,%.5f",e?",":"",e,cs,po,1-(double)n[0]/tot);for(int o=1;o<NOPS;o++)if(use[o])printf(",%.5f",(double)n[o]/tot);printf("]");if(cs>=.25||po>=.5)break;}
 puts("]}");}
