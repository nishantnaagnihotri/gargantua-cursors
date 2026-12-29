#include <math.h>
#define G(a,b) exp(-pow((a)/(b),2))
double sat(double x){return fmin(1,fmax(0,x));}
void draw(unsigned char *out,int side,double scale,double phase,double tilt){
 double co=cos(tilt),si=sin(tilt);
 for(int j=0;j<side;j++)for(int i=0;i<side;i++,out+=4){
 double u=(i+.5-side*.5)/scale,v=(j+.5-side*.5)/scale;
 double x=u*co+v*si,y=-u*si+v*co,r=hypot(x,y),t=atan2(y,x);
 double spin=.82+.18*cos(3*t-2*phase+12*r)+.11*sin(t-3*phase);
 double arc=hypot(x,y*(y<0?.84:1.12));
 double back=1.05*G(arc-.51,.064);
 double z=y-.074+.09*x*x+.013*sin(8*x-phase);
 double lane=hypot(x,z*5.4),a=atan2(z*5.4,x);
 double flux=(.81+.24*cos(52*lane+4*a-3*phase)+.17*cos(103*lane+3*a-5*phase));
 double band=(1.38*G(z,.037)+.66*G(z,.099)*flux)*sat((1.08-fabs(x))*4);
 double hot=1+.19*cos(t-phase)+.11*cos(2*t+phase);
 double glow=.09*G(arc-.51,.115)+.12*G(z,.12)*G(x,.76);
 double val=(back*spin*hot+band*(.89+.28*cos(5*x-2*phase)) + 0.0+glow)*(1-.2*x);
 if(r<.387)val=band*.92;
 double opacity=fmax(sat((.47-r)*22),sat(val*3.6));
 out[0]=6+249*sat(val*1.85);out[1]=4+251*sat(.81*val);out[2]=13+242*sat(.35*val*val);out[3]=255*opacity;
 }}
