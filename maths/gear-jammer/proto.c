// Gear Jammer: a fast model of the rules, to find the feel before the Math SDK build (DNL, Dec 2026).
//   gcc -O3 -march=native proto.c -o /tmp/gj -lm && /tmp/gj [million spins]
// 6x5, 8 or more anywhere, wins fall away and new symbols drop. Every drop that wins shifts up a gear; the gear multiplies the
// drop's win. Any spin can turn into a special: AIR HORN, NITRO, TOW HOOK, FULL LOAD, or CONVOY (all four).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
static uint64_t s=88172645463325252ull; static inline uint32_t R(){s^=s<<13;s^=s>>7;s^=s<<17;return s>>32;} static inline double U(){return R()/4294967296.0;} static inline int N(int n){return (int)(((uint64_t)R()*n)>>32);}
enum{H1,H2,H3,H4,L1,L2,L3,L4,L5,W,S,K};
// how often each symbol falls (wild 0: wilds come only from the tow hook), and pays for 8-9, 10-11, 12+
static double wt[K]={5.2,6.2,7.4,8.6,11.6,12.4,13.2,14,14.8,0,2.65};
static double pay[9][3]={{5,15,60},{2.5,7.5,30},{1.5,4,15},{1,2.5,10},{.5,1.2,5},{.4,1,4},{.3,.8,3},{.3,.6,2.5},{.2,.5,2}};
static const double gear[]={1,2,3,5,8,15,30,60,100}; enum{G=9};
static const double pSpecial=1/8.0, kind[5]={.33,.27,.25,.13,.02}; // horn, nitro, hook, load, convoy
static double cum[K]; static double CAP=10000,PB=.24;static int GM=8,NS=8;
static int sym(){double u=U()*cum[K-1];int i=0;while(u>=cum[i])i++;return i;}
typedef struct{double win;int drops,sc,top;}Res;
static Res spin(int sp,int g0,int bonus){ // sp: bits 1 horn, 2 nitro, 4 hook, 8 load
  int b[6][5],sc=0;Res r={0,0,0,0};
  for(int c=0;c<6;c++){int had=0;for(int y=0;y<5;y++){int x;do x=sym();while(x==S&&(had||bonus));had|=x==S;b[c][y]=x;}}
  int g=g0; if(sp&2){int n=1+N(3);if(n>g)g=n;}
  if(sp&10){int t=U()<.35?N(4):4+N(5),n=(sp&8)?8+N(4):8;if(!(sp&8)&&U()<.8)t=4+N(5);for(int k=0;k<n;){int c=N(6),y=N(5);if(b[c][y]!=t&&b[c][y]!=S){b[c][y]=t;k++;}else if(b[c][y]==t)k++;}}
  if(sp&4){int n=2+N(3);while(n){int c=N(6),y=N(5);if(b[c][y]<W){b[c][y]=W;n--;}}}
  int horn=(sp&1)*3;
  for(int guard=0;guard<60;guard++){
    int cnt[K]={0};for(int c=0;c<6;c++)for(int y=0;y<5;y++)cnt[b[c][y]]++;
    double w=0;int kill[K]={0};for(int t=0;t<9;t++){int n=cnt[t]?cnt[t]+cnt[W]:0;if(n>=8){w+=pay[t][n>=12?2:n>=10?1:0];kill[t]=1;}}
    if(w>0){kill[W]=1;r.win+=w*gear[g];if(g>r.top)r.top=g;r.drops++;if(g<G-1)g++;}
    else if(horn&&!(r.drops&&horn<3)){horn--;for(int t=4;t<9;t++)if(t<4+2+N(2)*1)kill[t]=1;/* the horn blows two or three low kinds off the road */}
    else break;
    if(r.win>=CAP){r.win=CAP;break;}
    for(int c=0;c<6;c++){int k=4;for(int y=4;y>=0;y--)if(!kill[b[c][y]])b[c][k--]=b[c][y];int had=0;for(int y=0;y<=k;y++);for(int y=k+1;y<5;y++)had|=b[c][y]==S;for(;k>=0;k--){int x;do x=sym();while(x==S&&(had||bonus));had|=x==S;b[c][k]=x;}}
  }
  for(int c=0;c<6;c++)for(int y=0;y<5;y++)sc+=b[c][y]==S; r.sc=sc;r.top=g;return r;}
static int special(double p){if(U()>=p)return 0;double u=U();for(int i=0;i<5;i++){if((u-=kind[i])<0)return i==4?15:1<<i;}return 1;}
// the one bonus, NIGHT HAUL: 8 spins, the gear never drops back, about one spin in PB is a special
static double bonus(int sc){double w=0;int g=sc-4;for(int i=0;i<NS;i++){Res r=spin(special(PB),g,1);w+=r.win;g=r.top;if(g>GM)g=GM;if(w>=CAP)return CAP;}return w;}
int main(int a,char**v){double M=a>1?atof(v[1]):20;long n=M*1e6;double k=a>2?atof(v[2]):1;for(int i=0;i<9;i++)for(int j=0;j<3;j++)pay[i][j]=fmax(.1,round(pay[i][j]*k*10)/10);
  if(a>3)PB=atof(v[3]);if(a>4)NS=atoi(v[4]);if(a>5)GM=atoi(v[5]);if(a>6)wt[S]=atof(v[6]);
  double c=0;for(int i=0;i<K;i++)cum[i]=c+=wt[i];
  double T=0,T2=0,plain=0,spec=0,bon=0,byk[16]={0};long nk[16]={0},hitk[16]={0},hit=0,prof=0,nb=0,ge[6]={0},dry=0,maxdry=0,big=0,dr[8]={0};double th[6]={10,50,100,500,1000,10000};
  for(long i=0;i<n;i++){int sp=special(pSpecial);Res r=spin(sp,0,0);double w=r.win;if(sp){spec+=w;byk[sp]+=w;nk[sp]++;hitk[sp]+=w>0;}else plain+=w;dr[r.drops>7?7:r.drops]++;
    if(r.sc>=4){double q=bonus(r.sc);bon+=q;nb++;w+=q;} if(w>CAP)w=CAP;T+=w;T2+=w*w;hit+=w>0;prof+=w>1;for(int j=0;j<6;j++)ge[j]+=w>=th[j];
    if(w>0||sp){dry=0;}else if(++dry>maxdry)maxdry=dry;big+=dry>=10;}
  printf("rtp %.4f  plain %.3f special %.3f bonus %.3f  sd %.1f\nhit 1 in %.2f  profit %.1f%%  bonus 1 in %.0f avg %.1fx  spins with 10+ nothing before %.1f%%\n",T/n,plain/n,spec/n,bon/n,sqrt(T2/n-T/n*T/n),(double)n/hit,100.*prof/n,(double)n/nb,bon/nb,100.*big/n);
  for(int j=0;j<6;j++)printf(">=%gx 1 in %.0f  ",th[j],ge[j]?(double)n/ge[j]:0);puts("");const char*nm[16]={0};nm[1]="horn";nm[2]="nitro";nm[4]="hook";nm[8]="load";nm[15]="convoy";
  for(int j=1;j<16;j++)if(nm[j])printf("%s: 1 in %.0f, wins %.0f%%, avg %.2fx\n",nm[j],(double)n/nk[j],100.*hitk[j]/nk[j],byk[j]/nk[j]);
  printf("drops: ");for(int j=0;j<8;j++)printf("%d:%.2f%% ",j,100.*dr[j]/n);puts("");}
