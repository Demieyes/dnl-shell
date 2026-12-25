// Gear Jammer, second rules: hitching wilds in place of the gear ladder (Dylan, 25 Dec 2026: "the same type of wild mechanic that moto was").
//   gcc -O3 -march=native proto2.c -o /tmp/gj2 -lm && /tmp/gj2 million k wGold wRig pSpecialFree nSpins
// 6x5, 8 or more anywhere, wins fall away. LOADED wilds land with a number (x2 to x100). The BIG RIG wild lands with a small one,
// hooks every loaded wild on the board and adds their numbers to its own; they stay as plain wilds. It is not cleared by a win, so it
// keeps hooking what drops in. A drop's win is multiplied by the sum of the numbers on the board. NIGHT HAUL: the rig is there from
// the first spin, parks somewhere new each spin, never loses its number, and takes up 2x2 from x20.
// The 2x2 rig counts as BIGN wilds: as four it never stopped winning (bonus average 4,000x).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
static uint64_t s=88172645463325252ull; static inline uint32_t R(){s^=s<<13;s^=s>>7;s^=s<<17;return s>>32;} static inline double U(){return R()/4294967296.0;} static inline int N(int n){return (int)(((uint64_t)R()*n)>>32);}
enum{H1,H2,H3,H4,L1,L2,L3,L4,L5,S,G,RIG,P,K}; // G loaded wild, RIG, P plain wild (hooked)
static double wt[K]={5.2,6.2,7.4,8.6,11.6,12.4,13.2,14,14.8,2.65,.5,.05,0},cum[K];
static double pay[9][3]={{5,15,60},{2.5,7.5,30},{1.5,4,15},{1,2.5,10},{.5,1.2,5},{.4,1,4},{.3,.8,3},{.3,.6,2.5},{.2,.5,2}};
static const int gv[]={2,3,4,5,7,10,15,25,50,100}; static double gw[]={34,24,15,10,7,5,2.6,1.4,.7,.3}; static double gc[10];
static double CAP=10000,PB=.24;static int NS=8,BIGN=1,HK=2,HV=10;static double kind[5]={.34,.26,.27,.12,.01};
static int gold(){double u=U()*gc[9];int i=0;while(u>=gc[i])i++;return gv[i];}
static int rigv(){double u=U();return u<.6?2:u<.85?3:u<.95?4:5;}
static int sym(int bonus,int hasrig){for(;;){double u=U()*cum[K-1];int i=0;while(u>=cum[i])i++;if(i==S&&bonus)continue;if(i==RIG&&hasrig)continue;return i;}}
typedef struct{double win;int drops,sc,rig;}Res;
static Res spin(int sp,int rig,int bonus){ // sp bits: 1 horn 2 nitro 4 hook 8 load. rig: the number it carries in, 0 none
  int b[6][5],v[6][5];Res r={0,0,0,0};memset(v,0,sizeof v);int has=rig>0;
  for(int c=0;c<6;c++){int had=0;for(int y=0;y<5;y++){int x;do x=sym(bonus,has);while(x==S&&had);had|=x==S;if(x==RIG)has=1,rig=rigv();b[c][y]=x;if(x==G)v[c][y]=gold();}}
  int carried=bonus&&rig>0; if(carried){int seen=0;for(int c=0;c<6;c++)for(int y=0;y<5;y++)seen|=b[c][y]==RIG;
    if(!seen){if(rig>=20){int c=N(5);b[c][3]=b[c][4]=b[c+1][3]=b[c+1][4]=RIG;}else b[N(6)][N(5)]=RIG;}}
  if((sp&2)&&!has){int c,y;do c=N(6),y=N(5);while(b[c][y]==S);b[c][y]=RIG;has=1;rig=rigv();}
  if(sp&10){int t=U()<.35?N(4):4+N(5),n=(sp&8)?8+N(4):7;if(!(sp&8)&&U()<.8)t=4+N(5);int k=0;for(int c=0;c<6;c++)for(int y=0;y<5;y++)k+=b[c][y]==t;while(k<n){int c=N(6),y=N(5);if(b[c][y]!=t&&b[c][y]<S){b[c][y]=t;k++;}}}
  if(sp&4){int n=1+N(HK);while(n){int c=N(6),y=N(5);if(b[c][y]<S){b[c][y]=G;do v[c][y]=gold();while(v[c][y]>HV);n--;}}} // the hook drags in small loads only
  int horn=(sp&1)*3,nitro=(sp&2)>0;
  for(;;){
    int m=0;if(has){for(int c=0;c<6;c++)for(int y=0;y<5;y++)if(b[c][y]==G){rig+=v[c][y];b[c][y]=P;v[c][y]=0;} if(nitro){rig*=2;nitro=0;} m=rig;}
    int cnt[K]={0};for(int c=0;c<6;c++)for(int y=0;y<5;y++){cnt[b[c][y]]++;if(b[c][y]==G)m+=v[c][y];} if(m<1)m=1;
    int wild=cnt[G]+(cnt[RIG]>1?BIGN:cnt[RIG])+cnt[P];double w=0;int kill[K]={0};for(int t=0;t<9;t++){int n=cnt[t]?cnt[t]+wild:0;if(n>=8){w+=pay[t][n>=12?2:n>=10?1:0];kill[t]=1;}}
    if(w>0){kill[G]=kill[P]=1;r.win+=w*m;r.drops++;}
    else if(horn&&!(r.drops&&horn<3)){horn--;int a=4+N(5),q=4+N(5);kill[a]=kill[q]=1;if(N(2))kill[4+N(5)]=1;}
    else break;
    if(r.win>=CAP){r.win=CAP;break;}
    for(int c=0;c<6;c++){int k=4;for(int y=4;y>=0;y--)if(!kill[b[c][y]]){b[c][k]=b[c][y];v[c][k--]=v[c][y];}int had=0;for(int y=k+1;y<5;y++)had|=b[c][y]==S;
      for(;k>=0;k--){int x;do x=sym(bonus,has);while(x==S&&had);had|=x==S;if(x==RIG)has=1,rig=rigv();b[c][k]=x;v[c][k]=x==G?gold():0;}}
  }
  for(int c=0;c<6;c++)for(int y=0;y<5;y++)r.sc+=b[c][y]==S; r.rig=has?rig:0;return r;}
static int special(double p){if(U()>=p)return 0;double u=U();for(int i=0;i<5;i++)if((u-=kind[i])<0)return i==4?15:1<<i;return 1;}
static double endrig=0,big2=0;static long nend=0;
static double bonus(){double w=0;int g=rigv();for(int i=0;i<NS;i++){Res r=spin(special(PB),g,1);w+=r.win;g=r.rig;if(w>=CAP)return CAP;}endrig+=g;big2+=g>=20;nend++;return w;}
int main(int a,char**v){double M=a>1?atof(v[1]):20;long n=M*1e6;double k=a>2?atof(v[2]):1;for(int i=0;i<9;i++)for(int j=0;j<3;j++)pay[i][j]=fmax(.1,round(pay[i][j]*k*10)/10);
  if(a>3)wt[G]=atof(v[3]);if(a>4)wt[RIG]=atof(v[4]);if(a>5)PB=atof(v[5]);if(a>6)NS=atoi(v[6]);if(a>7)wt[S]=atof(v[7]);if(a>8)HK=atoi(v[8]);if(a>9)HV=atoi(v[9]);if(a>10)kind[4]=atof(v[10]);if(a>11)BIGN=atoi(v[11]);
  double c=0;for(int i=0;i<K;i++)cum[i]=c+=wt[i];c=0;for(int i=0;i<10;i++)gc[i]=c+=gw[i];
  double T=0,T2=0,plain=0,spec=0,bon=0,byk[16]={0};long nk[16]={0},hk[16]={0},hit=0,prof=0,nb=0,ge[7]={0},rigs=0;double th[7]={10,50,100,500,1000,5000,10000};
  for(long i=0;i<n;i++){int sp=special(1/8.);Res r=spin(sp,0,0);double w=r.win;rigs+=r.rig>0;if(sp){spec+=w;byk[sp]+=w;nk[sp]++;hk[sp]+=w>0;}else plain+=w;
    if(r.sc>=4){double q=bonus();bon+=q;nb++;w+=q;}if(w>CAP)w=CAP;T+=w;T2+=w*w;hit+=w>0;prof+=w>1;for(int j=0;j<7;j++)ge[j]+=w>=th[j];}
  printf("rtp %.4f  plain %.3f special %.3f bonus %.3f  sd %.1f\nhit 1 in %.2f  profit %.1f%%  rig in play 1 in %.1f  bonus 1 in %.0f avg %.1fx, rig ends at x%.0f, 2x2 by the end %.0f%%\n",T/n,plain/n,spec/n,bon/n,sqrt(T2/n-T/n*T/n),(double)n/hit,100.*prof/n,(double)n/rigs,(double)n/nb,bon/nb,endrig/nend,100*big2/nend);
  for(int j=0;j<7;j++)printf(">=%gx 1 in %.0f  ",th[j],ge[j]?(double)n/ge[j]:0);puts("");const char*nm[16]={0};nm[1]="horn";nm[2]="nitro";nm[4]="hook";nm[8]="load";nm[15]="convoy";
  for(int j=1;j<16;j++)if(nm[j])printf("%s wins %.0f%% avg %.2fx; ",nm[j],100.*hk[j]/nk[j],byk[j]/nk[j]);puts("");
  long q=n/20;double B=0;long bg[7]={0};for(long i=0;i<q;i++){double w=bonus();B+=w;for(int j=0;j<7;j++)bg[j]+=w>=th[j];}printf("bonus alone: avg %.1f ",B/q);for(int j=0;j<7;j++)printf(">=%g 1 in %.0f  ",th[j],bg[j]?(double)q/bg[j]:0);puts("");}
