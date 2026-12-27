/* Who founded the takeover, and what happens to the copiers that are there? The same soups the engine runs: measuring never alters them.
   ancestry line <lang> <seed> <log2n> <epochs> [least] [soup file]  family line of the program with the most living descendants after that many epochs
   ancestry census <lang> <seed> <log2n> <epochs> [every]   how many programs in the whole soup pass the copy test, over time
   In `line`, a program is a child of its partner if one meeting leaves it holding at least `least` (default 8) different bytes of the partner. */
#define main spark_main
#include "../engine/spark.c"
#undef main
typedef struct{int up,ep;u8 got,b[H];}node; static node*Z;static int nz=0,cz=0;
static int add(int up,int ep,int got,u8*b){if(nz==cz){cz=cz?cz*2:1<<20;Z=realloc(Z,sizeof(node)*(size_t)cz);if(!Z)exit(5);}Z[nz]=(node){up,ep,got,{0}};memcpy(Z[nz].b,b,H);return nz++;}
static const char*NM[]={".","h0-","h0+","h1-","h1+","dec","inc","CP01","CP10","[","]","CPADV","half","h0F","h0B","h1F","h1B","CPRET","CPMIR","CP10A","SWAP","BLOCK","h0=ip","h1=ip","back","add","xor","not","h0=0","h1=0","xch"};
static void code(u8*b){int last=-1;putchar('"');for(int i=0;i<H;i++)if(tab[b[i]]){if(i>last+1)printf("%d:",i);printf("%s ",NM[tab[b[i]]]);last=i;}putchar('"');}
/* one epoch with the engine's own draws, noting births. who: program -> node */
static void step(u8*S,int*p,int N,int*who,int ep,int least){size_t tot=(size_t)N*H;double lq=log1p(-0.00024);int kid[2];
 for(int i=N-1;i>0;i--){int j=((rnd()>>32)*(u64)(i+1))>>32;int q=p[i];p[i]=p[j];p[j]=q;}
 for(int i=0;i<N;i+=2){int x[2]={p[i],p[i+1]};u8 t[T],h[T]={0};uint32_t o[T];memcpy(t,S+(size_t)x[0]*H,H);memcpy(t+H,S+(size_t)x[1]*H,H);for(int k=0;k<T;k++)o[k]=k+1;
  trun(t,o,h);
  for(int s=0;s<2;s++){u64 m=0;for(int k=0;k<H;k++){int f=(int)o[s*H+k]-1;if(f>=0&&f/H==1-s)m|=1ULL<<(f%H);}int g=__builtin_popcountll(m);kid[s]=g>=least?add(who[x[1-s]],ep,g,t+s*H):-1;}
  for(int s=0;s<2;s++){if(kid[s]>=0)who[x[s]]=kid[s];memcpy(S+(size_t)x[s]*H,t+s*H,H);}}
 for(double x=0;;){x+=1+floor(log((rnd()>>11)*0x1p-53+1e-300)/lq);if(x>tot)break;S[(size_t)x-1]=rnd()>>56;}}
static double own(u8*P){int m=0;for(int r=0;r<200;r++){u8 t[T],h[T]={0};uint32_t o[T];int s=r&1;for(int i=0;i<T;i+=8){u64 q=rnd();memcpy(t+i,&q,8);}memcpy(t+s*H,P,H);for(int k=0;k<T;k++)o[k]=k+1;trun(t,o,h);
  u64 b=0;for(int k=0;k<H;k++){int f=(int)o[(1-s)*H+k]-1;if(f>=0&&f/H==s)b|=1ULL<<(f%H);}m+=__builtin_popcountll(b);}return m/200.;}
int main(int c,char**v){setvbuf(stdout,0,_IOFBF,1<<20);int L=!strcmp(v[1],"line");lang(v[2]);seed(atoll(v[3]));int N=1<<atoi(v[4]),E=atoi(v[5]),X=c>6?atoi(v[6]):L?8:256;size_t tot=(size_t)N*H;u8*S=malloc(tot);for(size_t i=0;i<tot;i++)S[i]=rnd()>>56;
 copyshare(S,N,1,0);int*p=malloc(4*N);for(int i=0;i<N;i++)p[i]=i;char*b=strrchr(v[2],'/');b=b?b+1:v[2];printf("{\"lang\":\"%.*s\",\"seed\":%s,\"epochs\":%d,",(int)strcspn(b,"."),b,v[3],E);
 if(!L){printf("\"copiers\":[");for(int e=0;e<=E;e++){if(e)epoch(S,p,N,0,0);if(e&&(e<X?(e&(e-1)):e%X))continue;u64 sv[4];memcpy(sv,s,32);seed(4242+e);int n=0;for(int i=0;i<N;i++)n+=lines(S+(size_t)i*H,TH,TRIES,NEED)>=NEED;memcpy(s,sv,32);printf("%s[%d,%d]",e?",":"",e,n);}puts("]}");return 0;}
 int*who=malloc(4*N);for(int i=0;i<N;i++)who[i]=add(-1,0,0,S+(size_t)i*H);for(int e=1;e<=E;e++)step(S,p,N,who,e,X);
 if(c>7){FILE*g=fopen(v[7],"wb");fwrite(S,1,tot,g);fclose(g);} /* the final soup, so a test can compare it with the engine's */
 int*n=calloc(nz,4);for(int i=0;i<N;i++)n[who[i]]++;for(int i=nz-1;i>=0;i--)if(Z[i].up>=0)n[Z[i].up]+=n[i]; /* children always come later */
 int r=0;for(int i=0;i<N;i++)if(n[i]>n[r])r=i; /* the founder: the first program with the most living descendants */
 int*big=malloc(4*nz);for(int i=0;i<nz;i++)big[i]=-1;for(int i=nz-1;i>=0;i--){int u=Z[i].up;if(u>=0&&(big[u]<0||n[i]>n[big[u]]))big[u]=i;}
 int fam=0;for(int i=0;i<N;i++)fam+=n[i]>0&&Z[i].up<0;
 seed(31337);printf("\"births\":%d,\"founders_left\":%d,\"line\":[",nz-N,fam);
 for(int i=r,g=0;i>=0&&n[i]>0;i=big[i],g++){printf("%s\n {\"epoch\":%d,\"living\":%d,\"got\":%d,\"copies\":%.1f,\"passes\":%d,\"code\":",g?",":"",Z[i].ep,n[i],Z[i].got,own(Z[i].b),lines(Z[i].b,TH,TRIES,0));code(Z[i].b);printf("}");}
 puts("]}");}
