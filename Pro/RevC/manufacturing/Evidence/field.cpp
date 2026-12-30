#include <cmath>
#include <iostream>
using namespace std;
constexpr int W=300,H=401;
double u[H+1][W+1];bool fixp[H+1][W+1];
double cap(bool odd,int gap,double er){
 int x1=odd?10:0,x2=odd?27:9;
 for(int y=0;y<=H;y++)for(int x=0;x<=W;x++){
 bool copper=y>=151&&y<=154;
 bool signal=copper&&x>=x1&&x<=x2;
 fixp[y][x]=signal||(copper&&x>=x2+gap)||x==W||y==0||y==H||(x==0&&odd);
 u[y][x]=signal;}
 for(int it=0;it<4000;it++){
 double change=0;
 for(int y=1;y<H;y++){double a=y<=151?er:1,b=y<151?er:1;
 for(int x=odd?1:0;x<W;x++)if(!fixp[y][x]){
 double v=((u[y][abs(x-1)]+u[y][x+1])*.25+(u[y-1][x]*a+u[y+1][x]*b)*.5/(a+b)-u[y][x])*1.965;
 u[y][x]+=v;change=max(change,abs(v));}}
 if(change<1e-8)break;}
 double c=0;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 double a=y<151?er:1;
 c+=(x==0?.5:1)*a*pow(u[y][x]-u[y+1][x],2)+(y==151?(er+1)/2:a)*pow(u[y][x]-u[y][x+1],2);}
 return c*(odd?1:2);}
int main(){for(bool odd:{true,false})for(int gap:{15,30,70})cout<<(odd?"USB":"RF")<<" "<<gap<<" "<<(odd?2:1)*376.73/sqrt(cap(odd,gap,1)*cap(odd,gap,4.5))<<endl;}
