/* How often does a uniformly random 64-byte program copy itself, if the copy may land up to 19 bytes off?
   draw_shift <lang> <seed> <million programs>
   Same test as tools/sample.c, counted twice: byte-aligned as in the engine, and at the best shift.
   "breeds" = still matches the ancestor after 4 generations over fresh random food. */
#define main spark_main
#include "../engine/spark.c"
#undef main
static void noise(u8*p,int n){for(int i=0;i<n;i+=8){u64 r=rnd();memcpy(p+i,&r,8);}}
static int alike(u8*a,u8*P,int shift){int m=0;for(int o=0;o<2;o++)for(int s=-shift;s<=shift;s++){int k=0;for(int i=0;i<H;i++){int j=i+s;if(j>=0&&j<H)k+=a[i]==P[o?H-1-j:j];}if(k>m)m=k;}return m>=45;}
int main(int c,char**v){lang(v[1]);seed(atoll(v[2]));u64 N=atof(v[3])*1e6,R[2][2]={{0}};
 for(u64 q=0;q<N;q++){u8 P[H],t[T];noise(P,H);int hit[2][2]={{0}};
  for(int pos=0;pos<2;pos++){noise(t,T);memcpy(t+pos*H,P,H);u8 F[H];memcpy(F,t+(1-pos)*H,H);run(t);int d=0;for(int i=0;i<H;i++)d+=F[i]!=t[(1-pos)*H+i];if(d<40||!alike(t+(1-pos)*H,P,19))continue;
   int ok[2][2]={{0}};for(int f=0;f<10;f++){u8 k[H];memcpy(k,P,H);for(int G=0;G<4;G++){noise(t,T);memcpy(t+pos*H,k,H);run(t);memcpy(k,t+(1-pos)*H,H);if(G==0||G==3)for(int w=0;w<2;w++)ok[w][G/3]+=alike(k,P,w?19:0);}}
   for(int w=0;w<2;w++){hit[w][0]|=ok[w][0]>=5;hit[w][1]|=ok[w][0]>=5&&ok[w][1]>=5;}}
  for(int w=0;w<2;w++)for(int G=0;G<2;G++)R[w][G]+=hit[w][G];}
 printf("%s drawn %.0fM | aligned: copies %llu, breeds %llu | any shift: copies %llu, breeds %llu\n",strrchr(v[1],'/')+1,N/1e6,(unsigned long long)R[0][0],(unsigned long long)R[0][1],(unsigned long long)R[1][0],(unsigned long long)R[1][1]);}
