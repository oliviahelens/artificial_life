/* Do programs in a saved soup copy themselves when the copy may land a few bytes off?
   shift_copies <lang> <seed> <programs> <soup file> <log2n>
   Same trial as the engine's ignition test (random food, both tape halves, >= 5 of 10 trials, >= 45 of 64 bytes, forward or mirrored).
   "aligned" compares byte i with byte i, as the engine does. "any_shift" takes the best shift from -32 to +32.
   "_4gen" also requires a match with the ancestor after 4 generations over fresh random food. */
#define main spark_main
#include "../engine/spark.c"
#undef main
static void noise(u8*p,int n){for(int i=0;i<n;i+=8){u64 r=rnd();memcpy(p+i,&r,8);}}
static int alike(u8*a,u8*P,int shift){int m=0;for(int o=0;o<2;o++)for(int s=-shift;s<=shift;s++){int k=0;for(int i=0;i<H;i++){int j=i+s;if(j>=0&&j<H)k+=a[i]==P[o?H-1-j:j];}if(k>m)m=k;}return m>=45;}
int main(int c,char**v){if(c<6)return 1;lang(v[1]);seed(atoll(v[2]));int N=atoi(v[3]);u64 n=1ULL<<atoi(v[5]);u8*S=malloc(n*H);FILE*g=fopen(v[4],"rb");if(!g||fread(S,H,n,g)!=n)return 2;
 int res[2][2]={{0}};
 for(int q=0;q<N;q++){u8 P[H];memcpy(P,S+(rnd()>>20)%n*H,H);int hit[2][2]={{0}};
  for(int pos=0;pos<2;pos++){int ok[2][2]={{0}};
   for(int f=0;f<10;f++){u8 k[H],t[T];memcpy(k,P,H);
    for(int G=0;G<4;G++){noise(t,T);memcpy(t+pos*H,k,H);run(t);memcpy(k,t+(1-pos)*H,H);if(G==0||G==3)for(int w=0;w<2;w++)ok[w][G/3]+=alike(k,P,w?32:0);}}
   for(int w=0;w<2;w++){hit[w][0]|=ok[w][0]>=5;hit[w][1]|=ok[w][0]>=5&&ok[w][1]>=5;}}
  for(int w=0;w<2;w++)for(int G=0;G<2;G++)res[w][G]+=hit[w][G];}
 printf("{\"programs\":%d,\"aligned\":%.3f,\"aligned_4gen\":%.3f,\"any_shift\":%.3f,\"any_shift_4gen\":%.3f}\n",N,res[0][0]/(double)N,res[0][1]/(double)N,res[1][0]/(double)N,res[1][1]/(double)N);}
