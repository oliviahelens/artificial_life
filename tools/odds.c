/* How improbable is a self-copier? No soup is run.
     odds cores <lang> <seed> <corefile> [million sequences, default 12]     find short copiers and write them to corefile
     odds plain <lang> <seed> <max seconds>                                  the same chance by plain drawing alone, to check score
     odds score <lang> <seed> <corefile> [max seconds, default 60]           estimate the chance that a random program copies itself
   A core is a sequence of ops, in order, that copies itself among inert bytes and breaks if any op is removed. Cores depend on which ops exist
   and on the header, not on how many byte codes each op has, so languages that differ only in density share a core file.

   cores: (1) every sequence of ops up to the longest length that fits the budget, placed tight at the start, tight elsewhere, and spread out;
     (2) random programs from op-rich mixes; whatever copies itself is stripped to a core; (3) random edits of known cores.
   score: plain drawing cannot reach rare copiers, so plant cores in random programs and correct for it exactly. A planting picks a core, a way
     to place it (anywhere, or bunched) and a filler (uniform bytes, or tilted towards inert ones). For any program x the ratio
     (chance of x by planting) / (chance of x by uniform drawing) is a sum over all cores, placements and fillers that could have made it;
     the average of 1/ratio over copiers estimates the chance for a uniform program. Some programs are drawn plainly, which covers copiers with no
     known core; plain drawing gets four fifths of the computing time. In op-heavy languages most copiers are messy and only plain drawing finds them. Early rounds learn new cores and shift effort to the plantings that matter; only the last round counts.
     odds steps <lang> <seed> <corefile> [max seconds, default 60]           score, then describe the copiers it found and how much random programs
                                                                             change each other; adds the H3 candidates listed above steps()
   Output: bits = -log2(chance) (H2) and rel_se, its relative standard error; plain_copiers = how many copiers came from the plain draws.
   fewest_ops = shortest core (H1; exact up to searched_to, otherwise an upper bound), cores_at_fewest = how many.
   part8/16/32 = chance that one meeting of a random program leaves >= 8/16/32 matching bytes of itself in both halves (H3 candidates). */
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
static Core co[MC];static int nc=0;static double apl=1,tpl=0,tco=0;static long npl=0,nco=0; /* share, time and number of plain and planted draws */
static double U(){return (rnd()>>11)*0x1p-53;}
static int ri(int n){return (rnd()>>32)*(u64)n>>32;}
static u8 byteof(int o){return by[o][ri(nb[o])];}
static double secs(){struct timespec t;clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static int passes(u8*P){u8 k[H];int hit=0;for(int r=0;r<10&&!hit;r++)hit=meet(P,P,r&1,k)>=TH;return hit&&lines(P,TH,TRIES,NEED)>=NEED;}
/* the same test, cheaper for the many programs that fail: if 2 meetings show nothing, go on only 1 time in 6 and count a success 6 times */
static int passes6(u8*P){u8 k[H];int w=1;if(meet(P,P,0,k)<TH&&meet(P,P,1,k)<TH){if(ri(6))return 0;w=6;int hit=0;for(int r=0;r<8&&!hit;r++)hit=meet(P,P,r&1,k)>=TH;if(!hit)return 0;}return lines(P,TH,TRIES,NEED)>=NEED?w:0;}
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
static u8 pool[PO][H];static double pw[PO];static int npo=0;
static u8*pick(double tot){double u=U()*tot;int i=0;while(i<npo-1&&u>=pw[i])u-=pw[i++];return pool[i];}
/* one meeting of P with random food in seat pos; how many halves (0-2) then match ancestor A, and which */
static int litter(u8*P,u8*A,int pos,u8 out[2][H]){u8 t[T];for(int i=0;i<T;i+=8){u64 r=rnd();memcpy(t+i,&r,8);}u8 food[H];memcpy(food,t+(1-pos)*H,H);memcpy(t+pos*H,P,H);run(t);int n=0;
 for(int h=0;h<2;h++){if(h!=pos&&match(t+h*H,food)>H-12)continue;if(like(t+h*H,A)>=TH)memcpy(out[n++],t+h*H,H);}return n;}
/* H3 candidates.
   change1, moved8  share of programs that one random meeting changes at all / that receive >= 8 bytes from their partner
   line8, line6     share of random programs that found a lasting family (as in the copy test) if a match needs only 8 or 6 bytes
   litter           halves that match a copier after it meets random food: 2 = perfect, 1 = breaks even
   settle           chance that one copier among random programs founds a growing family (reaches 32 before it dies out)
   robust           share of a copier's one-byte mutants that still copy themselves
   half             share of its other one-byte mutants that still copy >= 8 bytes: broken copiers that keep going */
static void steps(double most){double t0=secs(),tot=0;for(int i=0;i<npo;i++)tot+=pw[i];long n=0,c1=0,m8=0;
 for(;n<400000&&((n&255)||secs()-t0<most*.1);n++){u8 t[T],b[T];uint32_t o[T];u8 h[T]={0};for(int i=0;i<T;i+=8){u64 r=rnd();memcpy(t+i,&r,8);}memcpy(b,t,T);for(int i=0;i<T;i++)o[i]=i;trun(t,o,h);
  for(int s=0;s<2;s++){int ch=0,mv=0;for(int i=0;i<H;i++){ch|=t[s*H+i]!=b[s*H+i];mv+=(int)(o[s*H+i]/H)!=s;}c1+=ch;m8+=mv>=8;}}
 long nl=0,l8=0,l6=0;t0=secs();for(;nl<2000000&&((nl&255)||secs()-t0<most*.3);nl++){u8 P[H],k[H];plant(P,0,0);int b=0;for(int r=0;r<2;r++){int m=meet(P,P,r,k);b=m>b?m:b;}l8+=b>=8&&lines(P,8,TRIES,NEED)>=NEED;l6+=b>=6&&lines(P,6,TRIES,NEED)>=NEED;}
 double li=0,se=0;long nr=0,nh=0,nq=0,q=0,ns=0;t0=secs();
 if(npo)for(;q<4000&&((q&7)||secs()-t0<most*.4);q++){u8*P=pick(tot),k[2][H],z[H];for(int r=0;r<8;r++)li+=litter(P,P,r&1,k)/8.;
  static u8 A[80][H],B[80][H];int m=1;memcpy(A[0],P,H);for(int g=0;g<200&&m&&m<32;g++){int w=0;for(int i=0;i<m;i++){int l=litter(A[i],P,ri(2),k);for(int j=0;j<l;j++)memcpy(B[w++],k[j],H);}memcpy(A,B,w*H);m=w;}se+=m>=32;
  for(int r=0;r<4;r++){u8 M[H];memcpy(M,P,H);M[ri(H)]=rnd()>>56;nr++;if(passes(M))nq++;else{int b=0;for(int e=0;e<4&&b<8;e++){int x=meet(M,M,e&1,z);b=x>b?x:b;}nh+=b>=8;ns++;}}}
 printf(",\"change1\":%.4g,\"moved8\":%.4g,\"line8\":%.3g,\"line6\":%.3g,\"line_draws\":%ld,\"litter\":%.3f,\"settle\":%.3f,\"robust\":%.3f,\"half\":%.3f,\"copiers_tested\":%ld",c1/2./n,m8/2./n,l8/(double)nl,l6/(double)nl,nl,q?li/q:-1,q?se/q:-1,nr?nq/(double)nr:-1,ns?nh/(double)ns:-1,q);}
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
 FILE*g=fopen(v[4],"r");int m;if(!g||fscanf(g,"%d %d",&full,&m)!=2)return 2;while(m--){int k,x;u8 o[ML];if(fscanf(g,"%d",&k)!=1)return 2;for(int i=0;i<k;i++){if(fscanf(g,"%d",&x)!=1)return 2;o[i]=x;}add(o,k);}fclose(g);
 double most=c>5?atof(v[5]):60;char*b=strrchr(v[2],'/');b=b?b+1:v[2];int part[3]={0};long np=0;double t0=secs();
 for(;np<2000000&&((np&1023)||secs()-t0<most/4);np++){u8 P[H],k[H];plant(P,0,0);int m=meet(P,P,np&1,k);for(int i=0;i<3;i++)part[i]+=m>=(8<<i);}
 printf("{\"lang\":\"%.*s\",\"seed\":%s,\"part8\":%.3g,\"part16\":%.3g,\"part32\":%.3g,\"part_draws\":%ld",(int)strcspn(b,"."),b,v[3],part[0]/(double)np,part[1]/(double)np,part[2]/(double)np,np);
 double S=0,S2=0;long n=0,ok=0,pl=0;int nc0=nc;
 for(int round=0;round<7;round++){int last=round==6;nc0=nc;double wz=0,rz=0;for(int i=0;i<nc;i++){wz+=co[i].w;for(int s=0;s<NS;s++)rz+=co[i].r[s];}
  if(nc)apl=!last?.2:4*(tco/nco)/(4*tco/nco+tpl/npl);tpl=tco=npl=nco=0;for(int i=0;i<nc;i++)for(int s=0;s<NS;s++){double prior=co[i].w/wz/NS*.8+.2/nc/NS;co[i].a[s]=(1-apl)*(rz>0?(last?.9:.7)*co[i].r[s]/rz+(last?.1:.3)*prior:prior);co[i].r[s]=0;}
  S=S2=n=ok=pl=0;double t1=secs();
  for(;;n++){if(!(n&255)){double e=secs()-t1,p=n?S/n:0;if(!last?(e>most/16||ok>=600):(e>most||(ok>=400&&e>most/4&&sqrt((S2/n-p*p)/n)<.04*p)))break;}
   u8 x[H];double u=U();Core*t=0;int s=0;if(u>=apl){u-=apl;int i=0;for(;;){if(u<co[i].a[s])break;u-=co[i].a[s];if(++s==NS){s=0;if(++i==nc0){i=nc0-1;break;}}}t=co+i;}static double tm;if(!n)tm=secs();plant(x,t,s);if(t)nco++;else npl++;int w=passes6(x);if(!w&&!last){double e=secs();*(t?&tco:&tpl)+=e-tm;tm=e;}if(!w)continue;
   static double q[MC][NS];double den=apl;for(int i=0;i<nc0;i++){int in=within(x,co+i);for(int s=0;s<NS;s++)den+=q[i][s]=in?co[i].a[s]*dens(x,co+i,s):0;}
   double r=w/den;S+=r;S2+=r*r;ok++;pl+=!t;if(last){int i=ok<=PO?ok-1:ri(ok);if(i<PO){memcpy(pool[i],x,H);pw[i]=r;if(npo<PO)npo=i>=npo?i+1:npo;}}if(!last){double e=secs();*(t?&tco:&tpl)+=e-tm;for(int i=0;i<nc0;i++)for(int s=0;s<NS;s++)co[i].r[s]+=r*q[i][s]/den;if(ok%3==0&&nc<MC)learn(x);tm=secs();}}}
 double p=S/n,se=p>0?sqrt((S2/n-p*p)/n)/p:0;int f=99,at=0,bi=0;for(int i=0;i<nc;i++){if(co[i].k<f){f=co[i].k;at=0;bi=i;}at+=co[i].k==f;}
 printf(",\"bits\":%.2f,\"rel_se\":%.3f,\"draws\":%ld,\"copiers\":%ld,\"plain_copiers\":%ld,\"plain_share\":%.3f,\"cores\":%d,\"searched_to\":%d,\"fewest_ops\":%d,\"cores_at_fewest\":%d,\"example\":\"",p>0?-log2(p):-1,se,n,ok,pl,apl,nc,full,nc?f:-1,at);
 if(nc)for(int i=0;i<f;i++)printf("%s%d",i?" ":"",co[bi].o[i]);putchar('"');if(!strcmp(v[1],"steps"))steps(most);puts("}");}
