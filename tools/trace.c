/* One soup, with both outcome measures logged over time.
   trace <lang> <seed> <log2n> <epochs> [extra]
   Each check gives [epoch, share passing the copy test (500 programs), share passed on over 16 epochs, and over 32, entropy].
   Passed-on is measured when the share is >= 0.004 and otherwise every 1,024 epochs. Stops `extra` (default 400) epochs after
   the 32-epoch figure first reaches 50% or the copy share first reaches 25%. Measuring never alters the soup, so this is the same soup the engine runs. */
#define main spark_main
#include "../engine/spark.c"
#undef main
int main(int c,char**v){setvbuf(stdout,0,_IOFBF,1<<20); /* one write per run, so parallel runs can share a log */
 lang(v[1]);seed(atoll(v[2]));int N=1<<atoi(v[3]),E=atoi(v[4]),X=c>5?atoi(v[5]):400,t50=-1;size_t tot=(size_t)N*H;u8*S=malloc(tot);for(size_t i=0;i<tot;i++)S[i]=rnd()>>56;
 int*p=malloc(4*N);for(int i=0;i<N;i++)p[i]=i;char*b=strrchr(v[1],'/');b=b?b+1:v[1];
 printf("{\"lang\":\"%.*s\",\"seed\":%s,\"log2n\":%s,\"epochs\":%d,\"trace\":[",(int)strcspn(b,"."),b,v[2],v[3],E);
 for(int e=0;e<=E;e++){if(e)epoch(S,p,N,0,0);if(e%(e<=256?8:32)&&e!=E)continue;
  double cs=copyshare(S,N,500,e);if(cs<0.004&&e%1024&&e!=E)continue;double a=passed_on(S,N,16,e),m=passed_on(S,N,32,e);
  printf("%s[%d,%.3f,%.3f,%.3f,%.2f]",e?",":"",e,cs,a,m,hoe(S,tot));if((m>=.5||cs>=.25)&&t50<0)t50=e;if(t50>=0&&e>=t50+X)break;}
 puts("]}");}
