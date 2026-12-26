/* How improbable is a self-copier? No soup is run.
     odds cores <lang> <seed> <corefile> [million sequences, default 12]     find short copiers and write them to corefile
     odds shorten <lang> <seed> <corefile> [max seconds, default 60]         look for still shorter copiers near the known ones (H1)
     odds plain <lang> <seed> <max seconds>                                  chance of a copier (H2) by plain drawing alone, to check score
     odds score <lang> <seed> <corefile> [seconds, default 60]               the same chance, but able to reach far rarer copiers
     odds steps <lang> <seed> <corefile> [seconds, default 60]               score, plus the H3 candidates listed above steps()
   A core is a sequence of ops, in order, that copies itself among inert bytes and breaks if any op is removed. Cores depend on which ops exist
   and on the header, not on how many byte codes each op has, so languages that differ only in density share a core file.

   cores: (1) every sequence of ops up to the longest length that fits the budget, placed tight at the start, tight elsewhere, and spread out;
     (2) random programs from op-rich mixes; whatever copies itself is stripped to a core; (3) random edits of known cores.
     Each sequence gets three placements, so a copier that needs a lucky placement can be missed: fewest_ops is an upper bound.
   score: two ways of reaching rare copiers, both corrected exactly for how they favour some programs, and combined.
     Planted: put a core in a random program, anywhere or bunched, among uniform or mostly inert filler. Good for rare, clean copiers.
     Walkers: see above Walker. Good for messy copiers with many ops, which are most of them in all but the sparsest languages.
   Output: bits = -log2(chance) (H2); rel_se = its relative standard error as seen inside one run, which is too small when few walkers carry the
     result, so trust the spread between seeds more; planted_share = how much of the chance the planted copiers account for.
   fewest_ops = shortest core known (H1, upper bound), cores_at_fewest = how many. clear1, clear2 = chance that a random program clears hurdle 1, 2.
   part8/16/32 = chance that one meeting of a random program leaves >= 8/16/32 matching bytes of itself in both halves. */
#define main spark_main
#include "../engine/spark.c"
#undef main
#include <time.h>
#define MC 3000
#define ML 40
#define NS 4                                  /* placement x filler: anywhere/uniform, anywhere/tilted, bunched/uniform, bunched/tilted */
static const double TILT[NS]={0,.8,0,.8};
static u8 by[NOPS][256];static int nb[NOPS];static double pr[NOPS],fill[NS][2]; /* fill[s][byte is an op] = filler chance / (1/256) */
typedef struct{int k;u8 o[ML];double w,a[NS],r[NS];}Core; /* w = expected number of times the core occurs in a random program */
static Core co[MC];static int nc=0;
static double U(){return (rnd()>>11)*0x1p-53;}
static int ri(int n){return (rnd()>>32)*(u64)n>>32;}
static u8 byteof(int o){return by[o][ri(nb[o])];}
static double secs(){struct timespec t;clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t);return t.tv_sec+t.tv_nsec*1e-9;}
/* The copy test, passed and then passed again in at least 2 of 3 repeats. Once is not enough here: some very common scraps pass 1 time in 50. */
static int again(u8*P){int a=lines(P,TH,TRIES,NEED)>=NEED,b=lines(P,TH,TRIES,NEED)>=NEED;return a+b==2||(a+b==1&&lines(P,TH,TRIES,NEED)>=NEED);}
static int passes(u8*P){u8 k[H];int hit=0;for(int r=0;r<10&&!hit;r++)hit=meet(P,P,r&1,k)>=TH;return hit&&lines(P,TH,TRIES,NEED)>=NEED&&again(P);}
/* the same test, cheaper for the many programs that fail: if 2 meetings show nothing, go on only 1 time in 6 and count a success 6 times */
static int passes6(u8*P){u8 k[H];int w=1;if(meet(P,P,0,k)<TH&&meet(P,P,1,k)<TH){if(ri(6))return 0;w=6;int hit=0;for(int r=0;r<8&&!hit;r++)hit=meet(P,P,r&1,k)>=TH;if(!hit)return 0;}return lines(P,TH,TRIES,NEED)>=NEED&&again(P)?w:0;}
static int add(u8*o,int k){for(int i=0;i<nc;i++)if(co[i].k==k&&!memcmp(co[i].o,o,k))return 0;Core x={0};x.k=k;memcpy(x.o,o,k);x.w=1;for(int i=0;i<k;i++)x.w*=(H-i)/(double)(i+1)*pr[o[i]];
 if(nc<MC)co[nc++]=x;else{int lo=0;for(int i=1;i<nc;i++)if(co[i].w<co[lo].w)lo=i;if(co[lo].w>=x.w)return 0;co[lo]=x;}return 1;}
static void learn(u8*P){u8 Q[H];memcpy(Q,P,H);int ix[H],m=0;for(int j=0;j<H;j++)if(tab[Q[j]])ix[m++]=j;for(int i=m-1;i>0;i--){int j=ri(i+1),t=ix[i];ix[i]=ix[j];ix[j]=t;}
 for(int rep=0;rep<2;rep++)for(int i=0;i<m;i++){int j=ix[i];if(!tab[Q[j]])continue;u8 o=Q[j];Q[j]=byteof(0);if(!passes(Q))Q[j]=o;}
 if(!passes(Q))return;u8 o[ML];int k=0;for(int j=0;j<H;j++)if(tab[Q[j]]){if(k==ML)return;o[k++]=tab[Q[j]];}if(k)add(o,k);}
/* chance that position j takes the next core op, when i of k are placed: way 0 = any k positions, way 1 = uniform start, then a gap ends with chance .6 */
static inline double haz(int way,int j,int i,int k){if(i==k)return 0;if(H-j<=k-i)return 1;if(!way)return (k-i)/(double)(H-j);return i?.6:1./(H-k+1-j);}
static void plant(u8*x,Core*t,int s){for(int i=0;i<H;i+=8){u64 r=rnd();memcpy(x+i,&r,8);}if(!t)return;
 for(int j=0,i=0;j<H;j++)if(U()<haz(s>>1,j,i,t->k))x[j]=byteof(t->o[i++]);else if(TILT[s]&&U()<TILT[s])x[j]=byteof(0);}
/* chance of x under planting (t,s), relative to uniform drawing */
static double dens(u8*x,Core*t,int s){double d[ML+1]={1};int k=t->k;for(int j=0;j<H;j++){int o=tab[x[j]];double f=fill[s][o!=0];for(int i=k<j?k:j;i>=0;i--){double h=haz(s>>1,j,i,k),v=d[i];d[i]=v*(1-h)*f;if(i<k&&h&&t->o[i]==o)d[i+1]+=v*h*256/nb[o];}}return d[k];}
static int within(u8*x,Core*t){int i=0;for(int j=0;j<H&&i<t->k;j++)i+=tab[x[j]]==t->o[i];return i==t->k;}
/* whole random programs with more or fewer ops than usual: density DS[c], ops in the language's own proportions or all equally common; 0 = uniform bytes */
#define NT 15
static const double DS[NT]={0,.06,.1,.16,.25,.4,.6,.8,.06,.1,.16,.25,.4,.6,.8};
static u8 draw[NT][65536];static double lr[NT][256],ta[NT],tc[NT]; /* lr = chance of a byte, relative to uniform; ta = share of draws; tc = credit */
static void tilts(int nop){for(int c=0;c<NT;c++){int at=0,cnt[256]={0};double eq=fabs(1-pr[0]-DS[c])<.02;int same=1;for(int o=1;o<NOPS;o++)if(nb[o]&&fabs(pr[o]/(1-pr[0])-1./nop)>.01)same=0;ta[c]=c&&((c<8&&eq)||(c>=8&&same))?-1:0;
  for(int b=0;b<256&&c;b++)if(tab[b])cnt[b]=65536*DS[c]*(c<8?1/(256*(1-pr[0])):1./nop/nb[tab[b]]);int left=65536;for(int b=0;b<256;b++)left-=cnt[b];int k=0;
  for(int b=0;b<256;b++)if(!c||!tab[b]){int m=c?nb[0]:256;cnt[b]=left/m+(k<left%m);k++;}
  for(int b=0;b<256;b++){lr[c][b]=cnt[b]/256.;for(int i=0;i<cnt[b];i++)draw[c][at++]=b;}}}
static void whole(u8*x,int c){if(!c){plant(x,0,0);return;}for(int i=0;i<H;i+=4){u64 r=rnd();for(int j=0;j<4;j++)x[i+j]=draw[c][(r>>(16*j))&65535];}}
static double wdens(u8*x,int c){double d=1;if(c)for(int i=0;i<H;i++)d*=lr[c][x[i]];return d;}
static double wmix(u8*x){double d=0;for(int c=0;c<NT;c++)if(ta[c]>0)d+=ta[c]*wdens(x,c);return d;}
/* Planted draws use the TOPC likeliest cores. pmix = chance of x by planting, relative to uniform drawing; q keeps each planting's part. */
#define TOPC 150
static int npc=0;static Core pc[TOPC];
static double pmix(u8*x,double q[TOPC][NS]){double d=0;for(int i=0;i<npc;i++){int in=within(x,pc+i);for(int s=0;s<NS;s++){double v=in?pc[i].a[s]*dens(x,pc+i,s):0;d+=v;if(q)q[i][s]=v;}}return d;}
static int byw(const void*a,const void*b){double x=((Core*)a)->w,y=((Core*)b)->w;return x<y?1:x>y?-1:0;}
/* Walkers find copiers far rarer than drawing from scratch can, in stages. Hurdle 1: one meeting with random food leaves >= TH matching bytes of the
   program in both halves. Hurdle 2: and one meeting of that child does so again. Roughly 1 random program in 300 clears hurdle 1, 1 in 200 of those
   clears hurdle 2, and 1 in 60 of those is a copier. Walkers start as programs that cleared a hurdle and take small random steps, each refused if the
   new program does not clear the same hurdle in fresh meetings. That keeps them spread as draws from wmix that clear it would be, so
     chance of a copier = share of draws that clear 1  x  share of stage-1 walkers that clear 2  x  share of stage-2 walkers that are copiers.
   A copier clears hurdle 2 in only some attempts, so it counts 1/(chance it does) times: the number of attempts until it does once has that average. */
typedef struct{u8 P[H],kid[H];double q,f,sum;}Walker;
#define MW 4000
static Walker wk[MW],w2[MW];static int pb=0; /* pb: the tilt that proposes new bytes */
static int clears(u8*P,int stage,u8*k){u8 g[H];return meet(P,P,rnd()>>63,k)>=TH&&(stage<2||meet(k,P,rnd()>>63,g)>=TH);}
/* does one family line last 4 generations with up to 4 tries each? a quick look before the full copy test */
static int quick(u8*P){u8 k[H],b[H];memcpy(k,P,H);for(int g=0;g<4;g++){int r=0;for(;r<4&&meet(k,P,r&1,b)<TH;r++);if(r==4)return 0;memcpy(k,b,H);}return 1;}
static int walk(Walker*w,int stage){u8 N[H],k[H];memcpy(N,w->P,H);double b=1;int m=ri(10);
 if(m<6)for(int j=1+ri(3);j--;){int i=ri(H);u8 y=draw[pb][rnd()>>48];b*=lr[pb][N[i]]/lr[pb][y];N[i]=y;}
 else if(m<8){int i=ri(H),j=ri(H);u8 u=N[i];if(i<j)memmove(N+i,N+i+1,j-i);else memmove(N+j+1,N+j,i-j);N[j]=u;}
 else if(m==8){int i=ri(H),j=ri(H);u8 u=N[i];N[i]=N[j];N[j]=u;}
 double q=wmix(N);if(U()*w->q>=q*b||!clears(N,stage,k))return 0;memcpy(w->P,N,H);memcpy(w->kid,k,H);w->q=q;return 1;}
static u64 tried[1<<21];
static int stale(u8*o,int k,int once){u64 h=k;for(int i=0;i<k;i++)h=(h^o[i])*0x9e3779b97f4a7c15ULL,h^=h>>29;if(once){u64*q=tried+(h>>43);if(*q==h)return 1;*q=h;}
 for(int c=0;c<nc;c++){if(co[c].k>k)continue;int j=0;for(int i=0;i<k&&j<co[c].k;i++)j+=o[i]==co[c].o[j];if(j==co[c].k)return 1;}return 0;}
/* way 0: tight at the start, 1: tight anywhere, 2: spread */
static void try(u8*o,int k,int way){u8 x[H],y[H];for(int i=0;i<H;i++)x[i]=byteof(0);if(way<2){int at=way?ri(H-k+1):0;for(int i=0;i<k;i++)x[at+i]=byteof(o[i]);}else for(int j=0,i=0;j<H;j++)if(U()<haz(0,j,i,k))x[j]=byteof(o[i++]);
 if(meet(x,x,0,y)<TH&&meet(x,x,1,y)<TH)return;if(passes(x))learn(x);}
static void explore(int n,int*ops,int nop){for(int z=0;z<n&&nc;z++){int a=ri(nc),b=ri(nc);Core*t=(co[a].k<co[b].k||(co[a].k==co[b].k&&z&1))?co+a:co+b;u8 o[ML+2];int k=t->k;memcpy(o,t->o,k);
  for(int e=1+ri(2);e--;){int m=ri(5),i=ri(k);if(m==0)o[i]=ops[ri(nop)];else if(m==1&&k>2){memmove(o+i,o+i+1,k-i-1);k--;}else if(m==2&&k<ML){memmove(o+i+1,o+i,k-i);o[i]=ops[ri(nop)];k++;}else if(m==3&&i+1<k){u8 u=o[i];o[i]=o[i+1];o[i+1]=u;}else if(m==4)for(int j=0;j<k/2;j++){u8 u=o[j];o[j]=o[k-1-j];o[k-1-j]=u;}}
  if(!stale(o,k,1))for(int w=0;w<3;w++)try(o,k,w);}}
/* Weighted copiers from the last round, so that a draw from the pool is a draw from all random programs that copy themselves. */
#define PO 20000
static u8 pool[PO][H];static double pw[PO];static int npo=0,np1=0,np2=0;static long np2t=0; /* first half planted, second half walkers */
static u8*pick(double tot){double u=U()*tot;int i=0;while(i<npo-1&&u>=pw[i])u-=pw[i++];return pool[i];}
/* one meeting of P with random food in seat pos; how many halves (0-2) then match ancestor A, and which */
static int litter(u8*P,u8*A,int pos,u8 out[2][H]){u8 t[T];for(int i=0;i<T;i+=8){u64 r=rnd();memcpy(t+i,&r,8);}u8 food[H];memcpy(food,t+(1-pos)*H,H);memcpy(t+pos*H,P,H);run(t);int n=0;
 for(int h=0;h<2;h++){if(h!=pos&&match(t+h*H,food)>H-12)continue;if(like(t+h*H,A)>=TH)memcpy(out[n++],t+h*H,H);}return n;}
/* H3 candidates.
   change1, moved8  share of programs that one random meeting changes at all / that receive >= 8 bytes from their partner
   litter           halves that match a copier after it meets random food: 2 = perfect, 1 = breaks even
   settle           chance that one copier among random programs founds a growing family (reaches 32 before it dies out)
   robust           share of a copier's one-byte mutants that still copy themselves
   half             share of its other one-byte mutants that still copy >= 8 bytes: broken copiers that keep going */
static void steps(double most){double t0=secs(),tot=0;for(int i=0;i<npo;i++)tot+=pw[i];long n=0,c1=0,m8=0;
 for(;n<400000&&((n&255)||secs()-t0<most*.1);n++){u8 t[T],b[T];uint32_t o[T];u8 h[T]={0};for(int i=0;i<T;i+=8){u64 r=rnd();memcpy(t+i,&r,8);}memcpy(b,t,T);for(int i=0;i<T;i++)o[i]=i;trun(t,o,h);
  for(int s=0;s<2;s++){int ch=0,mv=0;for(int i=0;i<H;i++){ch|=t[s*H+i]!=b[s*H+i];mv+=(int)(o[s*H+i]/H)!=s;}c1+=ch;m8+=mv>=8;}}
 double li=0,se=0;long nr=0,nh=0,nq=0,q=0,ns=0;t0=secs();
 if(npo)for(;q<4000&&((q&7)||secs()-t0<most*.3);q++){u8*P=pick(tot),k[2][H],z[H];for(int r=0;r<8;r++)li+=litter(P,P,r&1,k)/8.;
  static u8 A[80][H],B[80][H];int m=1;memcpy(A[0],P,H);for(int g=0;g<200&&m&&m<32;g++){int w=0;for(int i=0;i<m;i++){int l=litter(A[i],P,ri(2),k);for(int j=0;j<l;j++)memcpy(B[w++],k[j],H);}memcpy(A,B,w*H);m=w;}se+=m>=32;
  for(int r=0;r<4;r++){u8 M[H];memcpy(M,P,H);M[ri(H)]=rnd()>>56;nr++;if(passes(M))nq++;else{int b=0;for(int e=0;e<4&&b<8;e++){int x=meet(M,M,e&1,z);b=x>b?x:b;}nh+=b>=8;ns++;}}}
 printf(",\"change1\":%.4g,\"moved8\":%.4g,\"litter\":%.3f,\"settle\":%.3f,\"robust\":%.3f,\"half\":%.3f,\"copiers_tested\":%ld",c1/2./n,m8/2./n,q?li/q:-1,q?se/q:-1,nr?nq/(double)nr:-1,ns?nh/(double)ns:-1,q);}
int main(int c,char**v){lang(v[2]);seed(1000+atoll(v[3]));int ops[NOPS],nop=0,full=0;
 for(int i=0;i<256;i++)by[tab[i]][nb[tab[i]]++]=i;for(int o=0;o<NOPS;o++){pr[o]=nb[o]/256.;if(o&&nb[o])ops[nop++]=o;}
 for(int s=0;s<NS;s++){fill[s][1]=1-TILT[s];fill[s][0]=1-TILT[s]+TILT[s]*256/nb[0];}
 if(!strcmp(v[1],"cores")){double lim=(c>5?atof(v[5]):12)*1e6,tot=nop;
  for(int k=1;k<=24&&tot<=lim;k++,tot*=nop){full=k;for(long z=0;z<(long)tot;z++){u8 o[ML];long y=z;int cp=0;for(int i=0;i<k;i++){int q=o[i]=ops[y%nop];y/=nop;cp|=q==CP01||q==CP10||q==CPADV||(q>=CPRET&&q<=BLOCK)||q==ADD||q==XOR;}if(!cp||stale(o,k,0))continue;for(int w=0;w<3;w++)try(o,k,w);}}
  int n1=nc;double qs[6]={.08,.13,.2,.3,.45,.6};for(int w=0;w<6;w++){int h=0;for(int z=0;z<400000&&h<60;z++){u8 P[H],k[H];for(int i=0;i<H;i++)P[i]=byteof(U()<qs[w]?ops[ri(nop)]:0);
    if(meet(P,P,0,k)<TH&&meet(P,P,1,k)<TH)continue;if(passes(P)){h++;for(int r=0;r<2;r++)learn(P);}}}
  int n2=nc;explore(400000,ops,nop);FILE*g=fopen(v[4],"w");fprintf(g,"%d %d\n",full,nc);for(int i=0;i<nc;i++){fprintf(g,"%d",co[i].k);for(int j=0;j<co[i].k;j++)fprintf(g," %d",co[i].o[j]);fputc('\n',g);}fclose(g);
  printf("searched all to %d ops: %d cores; op-rich mixes: +%d; edits: +%d; %.0f s\n",full,n1,n2-n1,nc-n2,secs());return 0;}
 if(!strcmp(v[1],"plain")){double n=0,h=0,h2=0;for(;((long)n&1023)||secs()<atof(v[4]);n++){u8 P[H];plant(P,0,0);int w=passes6(P);h+=w;h2+=w*w;}
  printf("{\"lang\":\"%s\",\"seed\":%s,\"plain_bits\":%.2f,\"rel_se\":%.3f,\"hits\":%.0f,\"draws\":%.0f}\n",v[2],v[3],h?-log2(h/n):-1,h?sqrt(h2)/h:0,h,n);return 0;}
 FILE*g=fopen(v[4],"r");int m,dropped=0; /* cores that do not copy reliably in 300 placements are dropped */
 if(!g||fscanf(g,"%d %d",&full,&m)!=2)return 2;while(m--){int k,x;u8 o[ML];if(fscanf(g,"%d",&k)!=1)return 2;for(int i=0;i<k;i++){if(fscanf(g,"%d",&x)!=1)return 2;o[i]=x;}int good=0;for(int z=0;z<300&&!good;z++){u8 x[H],y[H];int way=z%3;for(int i=0;i<H;i++)x[i]=byteof(0);if(way<2){int at=way?ri(H-k+1):0;for(int i=0;i<k;i++)x[at+i]=byteof(o[i]);}else for(int j=0,i=0;j<H;j++)if(U()<haz(0,j,i,k))x[j]=byteof(o[i++]);
   good=(meet(x,x,0,y)>=TH||meet(x,x,1,y)>=TH)&&passes(x);}
  if(good)add(o,k);else dropped++;}fclose(g);
 double most=c>5?atof(v[5]):60;
 if(!strcmp(v[1],"shorten")){int f=99,f0;for(int i=0;i<nc;i++)f=co[i].k<f?co[i].k:f;f0=f;static int near[MC];long z=0;double t0=secs();
  for(;nc&&((z&63)||secs()-t0<most);z++){static int nn=0,seen=-1;if(seen!=nc){nn=0;for(int i=0;i<nc;i++)if(co[i].k<=f+2)near[nn++]=i;seen=nc;}Core*t=co+near[ri(nn)];u8 o[ML+4];int k=t->k;memcpy(o,t->o,k);
   int want=f-(z&1);while(k>want&&k>1){int i=ri(k);memmove(o+i,o+i+1,k-i-1);k--;}for(int e=ri(3);e--;)if(U()<.7)o[ri(k)]=ops[ri(nop)];else{int i=ri(k),j=ri(k);u8 u=o[i];o[i]=o[j];o[j]=u;}
   if(stale(o,k,1))continue;for(int r=0;r<12;r++)try(o,k,r%3);for(int i=0;i<nc;i++)f=co[i].k<f?co[i].k:f;}
  int at=0,bi=0;for(int i=0;i<nc;i++)if(co[i].k==f){at++;bi=i;}printf("{\"lang\":\"%s\",\"before\":%d,\"fewest_ops\":%d,\"cores_at_fewest\":%d,\"tried\":%ld,\"example\":\"",v[2],nc?f0:-1,nc?f:-1,at,z);if(nc)for(int i=0;i<f;i++)printf("%s%d",i?" ":"",co[bi].o[i]);puts("\"}");return 0;}
 char*b=strrchr(v[2],'/');b=b?b+1:v[2];int part[3]={0};long np=0;double t0=secs();
 for(;np<2000000&&((np&1023)||secs()-t0<most/8);np++){u8 P[H],k[H];plant(P,0,0);int m=meet(P,P,np&1,k);for(int i=0;i<3;i++)part[i]+=m>=(8<<i);}
 printf("{\"lang\":\"%.*s\",\"seed\":%s,\"part8\":%.3g,\"part16\":%.3g,\"part32\":%.3g,\"part_draws\":%ld",(int)strcspn(b,"."),b,v[3],part[0]/(double)np,part[1]/(double)np,part[2]/(double)np,np);
 tilts(nop);int nt=0;for(int c=1;c<NT;c++)nt+=ta[c]>=0;double dn=1-pr[0];pb=dn>.6?14:dn>.3?12:11;
 double z=0,c1=0,c2=0,p1=0,v1=0,p2=0,v2=0,ne=0;long hits1=0,hits2=0,steps_=0,meets=0;int M=0;static double q1[TOPC][NS];double k2=0; /* 1: planted, 2: walkers */
 for(int pass=0;pass<3;pass++){int last=pass==2;
  /* walkers; two short passes find which tilts matter and learn cores */
  double tz=0;for(int c=1;c<NT;c++)tz+=tc[c];for(int c=0;c<NT;c++)if(ta[c]>=0)ta[c]=!c?.15:.85*(tz>0?.7*tc[c]/tz+.3/nt:1./nt);
  if(last){ /* planted draws: a few rounds shift effort to the plantings that matter; only the last round counts */
   qsort(co,nc,sizeof(Core),byw);npc=nc<TOPC?nc:TOPC;memcpy(pc,co,npc*sizeof(Core));double wz=0;for(int i=0;i<npc;i++)wz+=pc[i].w;static double cr[TOPC][NS];double N1;
   for(int round=0;round<5&&npc;round++){double rz=0;for(int i=0;i<npc;i++)for(int s=0;s<NS;s++)rz+=cr[i][s];
    for(int i=0;i<npc;i++)for(int s=0;s<NS;s++){double prior=pc[i].w/wz/NS*.8+.2/npc/NS;pc[i].a[s]=rz>0?.8*cr[i][s]/rz+.2*prior:prior;}
    double t1=secs(),S=0,S2=0;long n=0,ok=0;for(;(n&255)||(round<4?secs()-t1<most/40&&ok<600:secs()-t1<most/8);n++){double u=U();int i=0,s=0;while(u>=pc[i].a[s]){u-=pc[i].a[s];if(++s==NS){s=0;if(++i==npc){i=npc-1;s=NS-1;break;}}}
     u8 x[H];plant(x,pc+i,s);int w=passes6(x);if(!w)continue;double d=pmix(x,q1);ok++;
     if(round<4){for(int i=0;i<npc;i++)for(int s=0;s<NS;s++)cr[i][s]+=w/d*q1[i][s]/d;continue;}
     /* a copier can be reached both ways: split its credit by how often each way draws it (any split is unbiased) */
     double h=d/(d+k2*wmix(x)),r=w*h/d;S+=r;S2+=r*r;hits1++;int j=ok<=PO/2?ok-1:ri(ok);if(j<PO/2){memcpy(pool[j],x,H);pw[j]=r;if(np1<PO/2&&j>=np1)np1=j+1;}}
    if(round==3){N1=n/(secs()-t1)*most/8;k2=z>0?5*steps_/50./z/N1:0;} /* the walkers' last pass is 5 times longer; about 50 steps make one independent draw */
    if(round==4){p1=S/n;v1=(S2/n-p1*p1)/n;for(int j=0;j<np1;j++)pw[j]*=(double)ok/np1/n;}}}
  double t1=secs();z=c1=c2=0;long n=0,ok=0;for(;(n&255)||secs()-t1<most*(last?.1:.03);n++){u8 x[H];double u=U();int c=0;for(int e=0;e<NT;e++)if(ta[e]>0){c=e;if(u<ta[e])break;u-=ta[e];}whole(x,c);u8 k[H];if(!clears(x,1,k))continue;ok++;double q=wmix(x);c1+=1/q;int j=ok<=MW?ok-1:ri(ok);if(j<MW){memcpy(wk[j].P,x,H);memcpy(wk[j].kid,k,H);wk[j].q=q;wk[j].f=-1;wk[j].sum=0;}}
  z=ok/(double)n;c1/=n;M=ok<MW?ok:MW;long sw=0,ok2=0;t1=secs();
  for(;M&&secs()-t1<most*(last?.25:.06);sw++)for(int i=0;i<M;i++){walk(wk+i,1);u8 k[H];if(meet(wk[i].kid,wk[i].P,rnd()>>63,k)<TH)continue; /* the child's own meeting: hurdle 2 */
    wk[i].sum++;c2+=1/wk[i].q;ok2++;long j=ok2<=MW?ok2-1:ri(ok2);if(j<MW){w2[j]=wk[i];w2[j].f=-1;w2[j].sum=0;}}
  double r2=0;if(M){c2*=z/M/sw;double s=0,s2=0;for(int i=0;i<M;i++){double m=wk[i].sum/sw;s+=m;s2+=m*m;}z*=s/M;r2=s>0?(s2/M-s/M*s/M)/M/(s/M*s/M):0;}
  M=ok2<MW?ok2:MW;sw=steps_=0;int learned=0;t1=secs();
  for(;M&&secs()-t1<most*(last?.4:.08);sw++)for(int i=0;i<M;i++){Walker*w=w2+i;steps_++;if(walk(w,2)||w->f<0){w->f=0;
     int r=1;if(!quick(w->P)){if(ri(8))goto end;r=8;} /* no lasting line at once: go on 1 time in 8, and count 8 times */
     if(!passes(w->P))goto end;int g=1;u8 k[H];while(!clears(w->P,2,k)&&g<100000)g++;double d=npc?pmix(w->P,0):0;w->f=r*g/w->q*(d>0?k2*w->q/(k2*w->q+d):1);hits2++;
     if(!last){for(int c=0;c<NT;c++)if(ta[c]>0)tc[c]+=w->f*ta[c]*wdens(w->P,c)/w->q;if(nc<MC&&learned<3000&&secs()-t1<most*.08)learn(w->P),learned++;}
     else{long j=np2t++;if(j>=PO/2)j=ri(np2t);if(j<PO/2){memcpy(pool[PO/2+j],w->P,H);pw[PO/2+j]=w->f;if(j>=np2)np2=j+1;}}}
    end:w->sum+=w->f;}
  if(last&&M){double s=0,s2=0;for(int i=0;i<M;i++){double m=w2[i].sum/sw;s+=m;s2+=m*m;}ne=s2>0?s*s/s2:0;p2=z*s/M;v2=z*z*(s2/M-s/M*s/M)/M+p2*p2*(1./ok+r2);for(int j=0;j<np2;j++)pw[PO/2+j]*=z/steps_*np2t/np2;}
  if(!last)hits2=0;}
 npo=np1||np2?PO:0;
 double p=p1+p2,se=p>0?sqrt(v1+v2)/p:0;int f=99,at=0,bi=0;for(int i=0;i<nc;i++){if(co[i].k<f){f=co[i].k;at=0;bi=i;}at+=co[i].k==f;}
 printf(",\"bits\":%.2f,\"rel_se\":%.3f,\"planted_share\":%.3f,\"planted_hits\":%ld,\"clear1\":%.3g,\"clear2\":%.3g,\"hurdle\":%.3g,\"walkers\":%d,\"steps\":%ld,\"walker_hits\":%ld,\"walkers_eff\":%.1f,\"cores\":%d,\"cores_dropped\":%d,\"searched_to\":%d,\"fewest_ops\":%d,\"cores_at_fewest\":%d,\"example\":\"",p>0?-log2(p):-1,se,p>0?p1/p:0,hits1,c1,c2,z,M,steps_,hits2,ne,nc,dropped,full,nc?f:-1,at);
 if(nc)for(int i=0;i<f;i++)printf("%s%d",i?" ":"",co[bi].o[i]);printf("\",\"short_cores\":[");for(int i=0,m=0;i<nc&&m<30;i++)if(co[i].k<=f+1){printf(m++?",\"":"\"");for(int j=0;j<co[i].k;j++)printf("%s%d",j?" ":"",co[i].o[j]);putchar('"');}putchar(']');if(!strcmp(v[1],"steps"))steps(most);puts("}");}
