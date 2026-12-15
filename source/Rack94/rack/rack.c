#include <math.h>
#include <string.h>
// Eight delay lines, fractional modulation, orthogonal Hadamard mixing.
void tank(float *x,float *out,int n,int hall){
 float mem[8][4096]={0},lp[8]={0},w[8],v[8],gain[8],lfo[8],c[8];
 float d[8]={443,547,613,701,827,929,1031,1129};
 for(int j=0;j<8;j++){
 d[j]*=hall?1.19f:.57f;
 gain[j]=powf(.001f,d[j]/14700/(hall?4.6f:1.75f));
 lfo[j]=sinf(j*3.1f+.45f);c[j]=cosf(j*3.1f+.45f);
 }
 for(int i=0;i<n;i++){
 for(int j=0;j<8;j++){
 float step=.00042743f*(.29f+j*.094f);
 lfo[j]+=c[j]*step;c[j]-=lfo[j]*step;
 float f=d[j]+lfo[j]*(hall?4.9f:1.8f);int a=(int)f;
 float m=mem[j][(i-a)&4095],b=mem[j][(i-a-1)&4095];
 w[j]=m+(b-m)*(f-a);
 lp[j]+=(w[j]-lp[j])*(hall?.51f:.61f);
 v[j]=gain[j]*(.79f*lp[j]+.21f*w[j]);
 }
 out[2*i]=(w[0]-w[1]+w[2]-w[3]+w[4]-w[5]+w[6]-w[7])*.354f;
 out[2*i+1]=(w[0]+w[1]-w[2]-w[3]-w[4]-w[5]+w[6]+w[7])*.354f;
 for(int h=1;h<8;h*=2)for(int k=0;k<8;k+=2*h)for(int j=k;j<k+h;j++){
 float u=v[j];v[j]+=v[j+h];v[j+h]=u-v[j+h];}
 for(int j=0;j<8;j++){
 float y=v[j]*.35355339f+x[2*i+(j&1)]*(j==2||j==3||j==5||j==6?-.43f:.43f);
 mem[j][i&4095]=y/(1+.08f*fabsf(y));
 }
 }
}
