/* Who founded the takeover, and what happens to the copiers that are there? The same soups the engine runs: measuring never alters them.
   ancestry line <lang> <seed> <log2n> <epochs> [least] [soup file]  family line of the program with the most living descendants after that many epochs
   ancestry census <lang> <seed> <log2n> <epochs> [every]   how many programs in the whole soup are copiers, over time
   ancestry meet <lang> <seed> <log2n> <epochs>             at that epoch: how many of the 2 programs are copiers after a copier has met a random program, a copier, or a non-copier of this soup
   ancestry draws <lang> <seed> <thousands>                 copiers among random programs, and among the same programs after one meeting in random pairs
   ancestry rungs <lang> <seed> <log2n> <epochs>            stepping stones: share of programs that copy at least 2, 4, 6, 8, 10, 12 different bytes of themselves into a random partner, over time
   ancestry mutants <lang> <seed> <log2n> <epochs> <thousands>   copiers among programs of that epoch after one random byte change, copiers themselves left out (epoch 0: the random soup)
   In `line`, a program is a child of its partner if one meeting leaves it holding at least `least` (default 8) different bytes of the partner. */
#define main spark_main
#include "../engine/spark.c"
#undef main
/* A copier, by the same rule as the H2 scores (passes() in tools/odds.c): it passes the copy test, and again in 2 of 3 repeats. One pass is not enough, since some common scraps pass 1 time in 50. */
static int once(u8*P){return lines(P,TH,TRIES,NEED)>=NEED;}
static int pass(u8*P){u8 k[H];int hit=0;for(int r=0;r<10&&!hit;r++)hit=meet(P,P,r&1,k)>=TH;if(!hit||!once(P))return 0;int a=once(P),b=once(P);return a+b==2||(a+b==1&&once(P));}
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
static void fresh(u8*b,int n){for(int i=0;i<n;i+=8){u64 r=rnd();memcpy(b+i,&r,8);}}
static double ops(u8*b){int n=0;for(int i=0;i<H;i++)n+=tab[b[i]]>0;return n;}
static int draws(char**v){lang(v[2]);seed(atoll(v[3]));u64 n=atoll(v[4])*1000ULL,a=0,b=0,ab=0;for(u64 i=0;i<n;i+=2){u8 t[T];fresh(t,T);int x=pass(t)+pass(t+H);run(t);int y=pass(t)+pass(t+H);a+=x;b+=y;ab+=!x&&y;}
 printf("{\"lang\":\"%s\",\"seed\":%s,\"programs\":%llu,\"copiers\":%llu,\"after_one_meeting\":%llu,\"pairs_newly_with\":%llu}\n",v[2],v[3],(unsigned long long)n,(unsigned long long)a,(unsigned long long)b,(unsigned long long)ab);return 0;}
/* After the soup has run E epochs, 4,000 meetings of each kind, the copier in either seat. Copiers out of each meeting: 2 = it copied itself, 1 = no gain, 0 = lost. */
static int meetings(char**v){lang(v[2]);seed(atoll(v[3]));int N=1<<atoi(v[4]),E=atoi(v[5]);size_t tot=(size_t)N*H;u8*S=malloc(tot);for(size_t i=0;i<tot;i++)S[i]=rnd()>>56;int*p=malloc(4*N),*q=malloc(4*N);for(int i=0;i<N;i++)p[i]=i;for(int e=0;e<E;e++)epoch(S,p,N,0,0);
 seed(555);int nc=0,nn=0;double oc=0,on=0;for(int i=0;i<N;i++){u8*P=S+(size_t)i*H;if(pass(P)){q[nc++]=i;oc+=ops(P);}else{q[N-1-nn++]=i;on+=ops(P);}}
 char*b=strrchr(v[2],'/');b=b?b+1:v[2];printf("{\"lang\":\"%.*s\",\"seed\":%s,\"epoch\":%d,\"copiers\":%d,\"ops_copier\":%.1f,\"ops_other\":%.1f,\"out\":{",(int)strcspn(b,"."),b,v[3],E,nc,nc?oc/nc:0,nn?on/nn:0);
 const char*K[]={"random","copier","other"};if(nc)for(int k=0,g=0;k<3;k++){if(k==2&&!nn)continue;double m[2]={0,0};for(int r=0;r<4000;r++){u8 t[T];int s=r&1;memcpy(t+s*H,S+(size_t)q[rnd()%nc]*H,H);u8*o=t+(1-s)*H;if(k==0)fresh(o,H);else memcpy(o,S+(size_t)(k==1?q[rnd()%nc]:q[N-1-rnd()%nn])*H,H);run(t);m[s]+=pass(t)+pass(t+H);}
  printf("%s\"%s\":[%.2f,%.2f]",g++?",":"",K[k],m[0]/2000,m[1]/2000);}
 puts("}}");return 0;}
static char*base(char*f){char*b=strrchr(f,'/');b=strdup(b?b+1:f);b[strcspn(b,".")]=0;return b;}
/* Best seat, 8 tries each: how many different bytes of itself a program leaves in a random partner. */
static int most(u8*P){int best=0;for(int z=0;z<2;z++){int m=0;for(int r=0;r<8;r++){u8 t[T],h[T]={0};uint32_t o[T];fresh(t,T);memcpy(t+z*H,P,H);for(int k=0;k<T;k++)o[k]=k+1;trun(t,o,h);u64 b=0;for(int k=0;k<H;k++){int f=(int)o[(1-z)*H+k]-1;if(f>=0&&f/H==z)b|=1ULL<<(f%H);}m+=__builtin_popcountll(b);}if(m>best)best=m;}return best/8;}
static int rungs(char**v){lang(v[2]);seed(atoll(v[3]));int N=1<<atoi(v[4]),E=atoi(v[5]);size_t tot=(size_t)N*H;u8*S=malloc(tot);for(size_t i=0;i<tot;i++)S[i]=rnd()>>56;int*p=malloc(4*N);for(int i=0;i<N;i++)p[i]=i;
 printf("{\"lang\":\"%s\",\"seed\":%s,\"rungs\":[",base(v[2]),v[3]);for(int e=0;e<=E;e++){if(e)epoch(S,p,N,0,0);if(e%8)continue;u64 sv[4];memcpy(sv,s,32);seed(77+e);int n[6]={0};for(int i=0;i<N;i++){int m=most(S+(size_t)i*H);for(int k=0;k<6;k++)n[k]+=m>=2*k+2;}memcpy(s,sv,32);
  printf("%s[%d",e?",":"",e);for(int k=0;k<6;k++)printf(",%.4f",n[k]/(double)N);printf("]");}puts("]}");return 0;}
static int mutants(char**v){lang(v[2]);seed(atoll(v[3]));int N=1<<atoi(v[4]),E=atoi(v[5]);u64 Q=atoll(v[6])*1000ULL;size_t tot=(size_t)N*H;u8*S=malloc(tot);for(size_t i=0;i<tot;i++)S[i]=rnd()>>56;int*p=malloc(4*N);for(int i=0;i<N;i++)p[i]=i;for(int e=0;e<E;e++)epoch(S,p,N,0,0);
 seed(9091);u8*is=malloc(N);int nc=0;for(int i=0;i<N;i++)nc+=is[i]=pass(S+(size_t)i*H);u64 n=0;for(u64 q=0;q<Q;q++){int i=rnd()%N;if(is[i])continue;u8 P[H];memcpy(P,S+(size_t)i*H,H);u64 r=rnd();P[r>>58]=r&255;n+=pass(P);}
 printf("{\"lang\":\"%s\",\"seed\":%s,\"epoch\":%d,\"copiers\":%d,\"tried\":%llu,\"found\":%llu}\n",base(v[2]),v[3],E,nc,(unsigned long long)Q,(unsigned long long)n);return 0;}
int main(int c,char**v){if(!strcmp(v[1],"rungs"))return rungs(v);if(!strcmp(v[1],"mutants"))return mutants(v);setvbuf(stdout,0,_IOFBF,1<<20);if(!strcmp(v[1],"draws"))return draws(v);if(!strcmp(v[1],"meet"))return meetings(v);int L=!strcmp(v[1],"line");lang(v[2]);seed(atoll(v[3]));int N=1<<atoi(v[4]),E=atoi(v[5]),X=c>6?atoi(v[6]):L?8:256;size_t tot=(size_t)N*H;u8*S=malloc(tot);for(size_t i=0;i<tot;i++)S[i]=rnd()>>56;
 copyshare(S,N,1,0);int*p=malloc(4*N);for(int i=0;i<N;i++)p[i]=i;char*b=strrchr(v[2],'/');b=b?b+1:v[2];printf("{\"lang\":\"%.*s\",\"seed\":%s,\"epochs\":%d,",(int)strcspn(b,"."),b,v[3],E);
 if(!L){printf("\"copiers\":[");for(int e=0;e<=E;e++){if(e)epoch(S,p,N,0,0);if(e&&(e<X?(e&(e-1)):e%X))continue;u64 sv[4];memcpy(sv,s,32);seed(4242+e);int n=0;for(int i=0;i<N;i++)n+=pass(S+(size_t)i*H);memcpy(s,sv,32);printf("%s[%d,%d]",e?",":"",e,n);}puts("]}");return 0;}
 int*who=malloc(4*N);for(int i=0;i<N;i++)who[i]=add(-1,0,0,S+(size_t)i*H);for(int e=1;e<=E;e++)step(S,p,N,who,e,X);
 if(c>7){FILE*g=fopen(v[7],"wb");fwrite(S,1,tot,g);fclose(g);} /* the final soup, so a test can compare it with the engine's */
 int*n=calloc(nz,4);for(int i=0;i<N;i++)n[who[i]]++;for(int i=nz-1;i>=0;i--)if(Z[i].up>=0)n[Z[i].up]+=n[i]; /* children always come later */
 int r=0;for(int i=0;i<N;i++)if(n[i]>n[r])r=i; /* the founder: the first program with the most living descendants */
 int*big=malloc(4*nz);for(int i=0;i<nz;i++)big[i]=-1;for(int i=nz-1;i>=0;i--){int u=Z[i].up;if(u>=0&&(big[u]<0||n[i]>n[big[u]]))big[u]=i;}
 int fam=0;for(int i=0;i<N;i++)fam+=n[i]>0&&Z[i].up<0;
 seed(31337);printf("\"births\":%d,\"founders_left\":%d,\"line\":[",nz-N,fam);
 for(int i=r,g=0;i>=0&&n[i]>0;i=big[i],g++){printf("%s\n {\"epoch\":%d,\"living\":%d,\"got\":%d,\"copies\":%.1f,\"passes\":%d,\"code\":",g?",":"",Z[i].ep,n[i],Z[i].got,own(Z[i].b),lines(Z[i].b,TH,TRIES,0));code(Z[i].b);printf("}");}
 puts("]}");}
