/* layouts <lang> <corefile> <layouts per candidate>     which is the shortest candidate that really copies itself in this language? (H1; run by scripts/h1.py)
   A candidate is a sequence of ops. Some copy themselves only in rare layouts (1 in 1,400 for one that then never fails), and some useless ones pass the
   copy test now and then by luck. So each candidate gets many random layouts, and counts if one of them passes the test in at least 50 of 100 repeats.
   layouts <lang> every <longest> <layouts>     tries every sequence of up to <longest> ops the same way, sharing <layouts> among those of one length
   (at most 100,000 each), and lists the shortest that copy.
   Shorter candidates go first; each length gets a quick round before the full one. Prints fewest_ops (-1 if none), the ops, repeats passed, layouts needed.
   odds_lib.c is odds.c with main renamed; h1.py writes it, so that odds.c stays exactly the code that made the scores. */
#include "odds_lib.c"
static int solid(u8*o,int k,long most,long*n){for(long z=0;z<most;z++,++*n){u8 x[H],y[H];int way=z%3;for(int i=0;i<H;i++)x[i]=byteof(0);
  if(way<2){int at=way?ri(H-k+1):0;for(int i=0;i<k;i++)x[at+i]=byteof(o[i]);}else for(int j=0,i=0;j<H;j++)if(U()<haz(0,j,i,k))x[j]=byteof(o[i++]);
  if((meet(x,x,0,y)<TH&&meet(x,x,1,y)<TH)||!passes(x))continue;int p=0;for(int r=0;r<100;r++)p+=lines(x,TH,TRIES,NEED)>=NEED;if(p>=50)return p;}return 0;}
int main(int c,char**v){lang(v[1]);seed(1);for(int i=0;i<256;i++)by[tab[i]][nb[tab[i]]++]=i;for(int o=0;o<NOPS;o++)pr[o]=nb[o]/256.;
 if(!strcmp(v[2],"every")){int ops[NOPS],nop=0,at=0;long n=0,tot=1;for(int q=1;q<NOPS;q++)if(nb[q])ops[nop++]=q;printf("{\"found\":[");for(int k=1;k<=atoi(v[3])&&!at;k++){tot*=nop;long lay=atol(v[4])/tot;if(lay>100000)lay=100000;for(long z=0;z<tot;z++){
   u8 s[ML];long y=z;int cp=0;for(int i=0;i<k;i++){int q=s[i]=ops[y%nop];y/=nop;cp|=q==CP01||q==CP10||q==CPADV||(q>=CPRET&&q<=BLOCK)||q==ADD||q==XOR;} /* no op that moves bytes: cannot copy */
   if(cp&&solid(s,k,lay,&n)){printf("%s\"",at++?",":"");for(int i=0;i<k;i++)printf("%s%d",i?" ":"",s[i]);printf("\"");}}}printf("],\"layouts\":%ld}\n",n);return 0;}
 static u8 o[60000][ML];static int k[60000];int m=0,x;FILE*g=fopen(v[2],"r");if(!g)return 2;while(m<60000&&fscanf(g,"%d",k+m)==1){if(k[m]>ML)return 2;for(int i=0;i<k[m];i++){if(fscanf(g,"%d",&x)!=1)return 2;o[m][i]=x;}m++;}
 long full=atol(v[3]),n=0;for(int L=1;L<=ML;L++)for(int round=0;round<2;round++)for(int i=0;i<m;i++)if(k[i]==L){int p=solid(o[i],L,round?full:full<3000?full:3000,&n);
   if(p){printf("{\"fewest_ops\":%d,\"example\":\"",L);for(int j=0;j<L;j++)printf("%s%d",j?" ":"",o[i][j]);printf("\",\"passes\":%d,\"layouts\":%ld}\n",p,n);return 0;}}
 printf("{\"fewest_ops\":-1,\"example\":\"\",\"passes\":0,\"layouts\":%ld}\n",n);return 0;}
