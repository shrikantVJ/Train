/** All map shaders. Colours are written as display values: the map does its own grading and never goes through the ride's tone mapping. */
const COMMON = /* glsl */ `
precision highp float; precision highp int;
uniform mat4 uPV; uniform vec2 uCenter; uniform vec4 uWin; uniform vec2 uRes; uniform float uLift, uZ, uTime, uDim, uDpr; uniform vec3 uSun; uniform highp sampler2D uHeight;
vec2 uvOf(vec2 p){ return vec2((p.x-uWin.x)/(uWin.z-uWin.x),(uWin.w-p.y)/(uWin.w-uWin.y)); }
float hAt(vec2 p){ return textureLod(uHeight,uvOf(p),0.).r*uLift; }
vec4 clip(vec2 p,float h){ return uPV*vec4(p-uCenter,h,1.); }
/* sine of the sun's altitude at a map point */
float sunAt(vec2 p){ float lon=radians(80.)+p.x/6378.137, m=p.y/6378.137+0.39378; float ch=cosh(m), c=1./ch, s=tanh(m); return dot(uSun,vec3(c*cos(lon),c*sin(lon),s)); }
float nightOf(float s){ return 1.-smoothstep(-.21,.06,s); }
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h22(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
`;
export const HEAD = '#version 300 es\n' + COMMON;

export const BASE_VS = HEAD + /* glsl */ `
in vec3 position; out vec2 vP; out float vSun; out float vFog;
void main(){ vP=position.xy; vSun=sunAt(vP); gl_Position=clip(vP,hAt(vP)); vFog=gl_Position.w/ (uPV*vec4(0.,0.,0.,1.)).w; }`;
export const BASE_FS = HEAD + /* glsl */ `
in vec2 vP; in float vSun; in float vFog; out vec4 o;
uniform sampler2D uLand,uIndia,uShelf,uRelief,uCover,uLights; uniform float uKmpp;
/* city lights as single points that keep their size on screen while you zoom */
float sparkle(vec2 p,float dens,float cell){ vec2 q=p/cell,i=floor(q),d=q-i-.28-.44*h22(i); float r=h21(i+9.1); return step(h21(i+71.3),dens)*(.3+r*r)*exp(-dot(d,d)*mix(75.,42.,r)); }
void main(){
  vec2 uv=uvOf(vP); float edge=smoothstep(0.,.10,uv.x)*smoothstep(1.,.90,uv.x)*smoothstep(0.,.12,uv.y)*smoothstep(1.,.88,uv.y);
  float ld=texture(uLand,uv).r, lw=max(fwidth(ld)*.8,.02), land=smoothstep(.5-lw,.5+lw,ld);
  float idv=texture(uIndia,uv).r, iw=max(fwidth(idv)*.8,.02), india=smoothstep(.5-iw,.5+iw,idv);
  float rel=(texture(uRelief,uv).r-.5)*2.; vec3 cov=texture(uCover,uv).rgb; float shelf=texture(uShelf,uv).r; float night=nightOf(vSun), dusk=exp(-pow((vSun+.035)/.085,2.));
  /* near detail so the ground never turns into a blur: field patches and soil grain (decorative) */
  float near=smoothstep(0.8,3.5,uZ), g=0.; if(near>.01){ vec2 r=mat2(.83,.56,-.56,.83)*vP; g=(vn(vP*.9)-.5)*.5+(vn(vP*2.7+7.)-.5)*.3; float f=smoothstep(3.2,5.2,uZ); if(f>.01){ vec2 c=floor(vec2(r.x*3.1+vn(r*.8)*1.2,r.y*4.3)); g+=(h21(c)-.5)*.42*f; vec2 e=abs(fract(vec2(r.x*3.1+vn(r*.8)*1.2,r.y*4.3))-.5); g-=smoothstep(.46,.5,max(e.x,e.y))*.16*f; } g*=near*.55; }
  float lumc=dot(cov,vec3(.3,.59,.11)); vec3 soil=mix(vec3(lumc),cov,1.25);
  /* night: moonlit slate, relief catches a cool light from the north-west */
  vec3 nl=mix(vec3(.060,.079,.115),vec3(.098,.118,.152),smoothstep(.10,.50,lumc)); nl*=mix(vec3(1.),vec3(.80,1.05,.95),smoothstep(0.,.12,cov.g-cov.r)); nl*=1.+rel*.80+g*.7; nl+=vec3(.035,.048,.068)*max(rel,0.);
  /* day: muted earth */
  vec3 dl=soil*vec3(.60,.575,.54)+vec3(.012,.016,.022); dl=dl*(1.+rel*.62+g*.5);
  vec3 lc=mix(dl,nl,night); lc+=vec3(.10,.045,.018)*dusk*(.45+.5*rel)*land;
  vec3 out_=mix(vec3(dot(lc,vec3(.3,.59,.11))),lc,.6)*.52; lc=mix(out_,lc,india);
  /* sea: soft shelf glow with chart contours */
  vec3 sn=mix(vec3(.028,.044,.070),vec3(.062,.112,.155),pow(shelf,1.2)), sd=mix(vec3(.034,.078,.125),vec3(.070,.165,.21),pow(shelf,1.1)); vec3 sc=mix(sd,sn,night); float ci=shelf*9.; float cl=1.-smoothstep(0.,1.3,abs(fract(ci)-.5)/max(fwidth(ci),1e-4)); sc+=vec3(.012,.021,.030)*cl*smoothstep(.02,.2,shelf)*(1.-smoothstep(.55,.9,shelf));
  vec3 c=mix(sc,lc,land); c+=vec3(.06,.115,.155)*exp(-abs(ld-.5)*8.)*(1.-land)*.5;
  /* a quiet halo just outside India lifts it off its neighbours */
  c*=mix(1.,.93+.07*idv,1.-india);
  /* lights */
  float li=texture(uLights,uv).r, on=night*(1.-uDim*.45); float lum=pow(li,1.25)*1.15; vec3 warm=mix(vec3(1.,.60,.26),vec3(1.,.86,.64),smoothstep(.30,.95,li));
  float lv=log2(max(uKmpp*7.,.02)), l0=floor(lv), lf=lv-l0; float dens=clamp(pow(li,1.15)*1.25,0.,.92); float sp=dens>.004?mix(sparkle(vP,dens,exp2(l0)),sparkle(vP,dens,exp2(l0+1.)),lf):0.;
  float close=smoothstep(1.,4.5,uZ); c+=warm*on*(lum*mix(.86,.22,close)+sp*mix(.30,.75,close)*mix(.35+li,.8,close))*mix(.45,1.,india)*land;
  /* horizon haze and edge of the world */
  float fog=1.-exp(-max(vFog-1.05,0.)*1.1); vec3 far=mix(vec3(.10,.13,.16),vec3(.030,.041,.063),night); c=mix(c,far,fog*.75);
  c=mix(vec3(.028,.044,.070),c,edge); vec2 s=gl_FragCoord.xy/uRes-.5; c*=1.-dot(s,s)*.42; c*=1.-uDim*.30;
  c+=(h21(gl_FragCoord.xy+fract(uTime)*61.)-.5)/200.; o=vec4(c,1.); }`;

/** Screen-space fat lines. aK: weight 0..1, chainage at both ends (km). */
export const LINE_VS = HEAD + /* glsl */ `
in vec3 position; in vec4 aL; in vec3 aK; out vec2 vQ; out float vLen,vW,vK,vS,vSun; out vec2 vP; uniform float uWidth,uPad,uGrow; uniform float uMinZ;
void main(){ vec2 a=aL.xy,b=aL.zw; vec4 A=clip(a,hAt(a)),B=clip(b,hAt(b)); float n=.02*max(1e-3,(uPV*vec4(0.,0.,0.,1.)).w); float ka=0.,kb=1.; if(A.w<n&&B.w<n){ gl_Position=vec4(2.,2.,2.,1.); return; } if(A.w<n){ ka=(n-A.w)/(B.w-A.w); A=mix(A,B,ka);} else if(B.w<n){ kb=(n-A.w)/(B.w-A.w); B=mix(A,B,kb);} 
  vec2 hr=uRes*.5, sa=A.xy/A.w*hr, sb=B.xy/B.w*hr, d=sb-sa; float L=length(d); d=L>1e-4?d/L:vec2(1.,0.); vec2 nn=vec2(-d.y,d.x); float w=uWidth*mix(1.-uGrow,1.,aK.x)*uDpr, r=w*.5+uPad*uDpr; float x=position.x; vec4 C=mix(A,B,x); vec2 off=(d*(x*2.-1.)+nn*position.y)*r; gl_Position=vec4(C.xy+off/hr*C.w,C.z,C.w); 
  vQ=vec2(mix(-r,L+r,x),position.y*r); vLen=L; vW=w*.5; vK=aK.x; vS=mix(aK.y,aK.z,mix(ka,kb,x)); vP=mix(a,b,x); vSun=sunAt(vP); }`;
export const LINE_FS = HEAD + /* glsl */ `
in vec2 vQ; in float vLen,vW,vK,vS,vSun; in vec2 vP; out vec4 o; uniform vec3 uColor,uColor2; uniform float uAlpha,uGlow,uDash,uProg,uMode,uPad,uKmpp; uniform sampler2D uRelief;
void main(){ float dx=max(max(-vQ.x,vQ.x-vLen),0.), d=length(vec2(dx,vQ.y))-vW; float aa=smoothstep(.75,-.75,d*1.); float e=max(d,0.)/(uPad*uDpr); float gl=uGlow*pow(max(1.-e,0.),2.6); vec3 c=uColor; float a=aa;
  if(uMode>1.5){ /* selected route: travelled part is lit, the rest waits in fine dashes */ float done=smoothstep(uProg+uKmpp*1.5,uProg-uKmpp*1.5,vS); float per=uKmpp*9.; float q=abs(fract(vS/per)-.5)*2.; float ds=smoothstep(.62,.50,q); c=mix(uColor2,uColor,done); a=aa*mix(.30+.62*ds,1.,done); gl*=mix(.28,1.,done); o=vec4(c*max(a,gl)*uAlpha,1.); return; }
  if(uMode>.5){ /* railways: moonlit steel, brighter where more trains run; warm by day */ float n=nightOf(vSun); vec3 lo=mix(vec3(.30,.36,.42),vec3(.17,.255,.36),n), hi=mix(vec3(.95,.90,.80),vec3(.60,.76,.94),n); float k=vK; c=mix(lo,hi,k); float s=a*(.40+.60*k)+gl*(.12+.62*k*k); o=vec4(c*s*uAlpha*(1.-uDim*.66),1.); return; }
  if(uDash>0.){ float q=abs(fract(vQ.x/(uDash*uDpr))-.5)*2.; a*=smoothstep(.62,.48,q); } o=vec4(c*max(a,gl)*uAlpha*(1.-uDim*.45),1.); }`;

export const DOT_VS = HEAD + /* glsl */ `
in vec3 position; in vec4 aD; out float vR; out vec4 vD; uniform float uPx;
void main(){ /* aD: min zoom, size, kind, chainage */ gl_Position=clip(position.xy,hAt(position.xy)); float k=smoothstep(aD.x-.35,aD.x+.25,uZ); float s=aD.y*(1.+.11*clamp(uZ-aD.x,0.,5.))*k; vR=s*.5*uDpr; vD=vec4(k,aD.yzw); gl_PointSize=(s+4.)*uDpr; if(k<.01) gl_Position=vec4(2.,2.,2.,1.); }`;
export const DOT_FS = HEAD + /* glsl */ `
in float vR; in vec4 vD; out vec4 o; uniform vec3 uColor,uColor2; uniform float uAlpha,uProg,uRoute;
void main(){ float d=length(gl_PointCoord-.5)*(vR*2.+4.*uDpr)-vR; float fill=smoothstep(.7,-.7,d), core=smoothstep(.7,-.7,d+max(1.1*uDpr,vR*.42)); vec3 rim=uColor; if(uRoute>.5) rim=mix(uColor2,uColor,step(vD.w,uProg)); vec3 c=mix(rim,vec3(.035,.045,.062),core); float a=fill*vD.x*uAlpha*(uRoute>.5?1.:1.-uDim*.72); if(a<.004) discard; o=vec4(c*a,a); }`;

/** One quad per train: soft trail, capsule, and coach by coach roof detail when it is long enough on screen. */
export const TRAIN_VS = HEAD + /* glsl */ `
in vec3 position; in vec4 aP; in vec2 aH; in vec4 aT; out vec2 vQ; out vec3 vCol; flat out vec4 vS; flat out vec4 vF; uniform float uMix,uPx,uSel,uKmh; uniform vec3 uPal[12]; uniform float uMask[12];
void main(){ /* aP: from xy, to xy. aH: heading, speed km/h. aT: class, coaches, seed, id */ int t=int(aT.x+.5); if(aT.x<0.||uMask[t]<.5&&aT.w!=uSel){ gl_Position=vec4(2.,2.,2.,1.); return; }
  vec2 p=mix(aP.xy,aP.zw,uMix); float h=hAt(p); vec4 c=clip(p,h); if(c.w<=0.){ gl_Position=vec4(2.,2.,2.,1.); return; } float s=uPx/c.w; /* device px per km */ bool sel=aT.w==uSel; float mer=cosh(p.y/6378.137+.39378); float ref=uPx/(uPV*vec4(0.,0.,0.,1.)).w, per=clamp(s/ref,.55,1.6);
  float zz=smoothstep(-2.6,3.6,uZ); float big=(t==0||t==1||t==2||t==3)?1.12:t>=8?.86:1.; float W=mix(1.9,6.6,zz)*big*(sel?1.55:1.)*per*uDpr, L=W*mix(2.5,3.3,zz); float real=aT.y*.0232*mer*s, rw=.0034*mer*s; float isR=smoothstep(L*1.0,L*1.5,real); L=max(L,real); W=max(W*mix(1.,.86,isR),rw);
  float mv=clamp(aH.y/70.,0.,1.); float tr=mix(6.,30.,zz)*mv*(1.-smoothstep(4.6,6.2,uZ))*per*uDpr*(sel?1.7:1.); float bm=mix(0.,34.,smoothstep(3.,6.,uZ))*per*uDpr*max(mv,.25); float pad=3.5*uDpr+(sel?5.*uDpr:0.);
  float u=mix(-L-tr-pad,bm+pad,position.x*.5+.5), v=position.y*(W*.5+pad+bm*.22); vec2 f=vec2(sin(aH.x),cos(aH.x)), r=vec2(f.y,-f.x); vec2 q=p+(f*u+r*v)/s; gl_Position=clip(q,h); vQ=vec2(u,v); vCol=uPal[t]; vS=vec4(L,W*.5,tr,bm); vF=vec4(aT.y,sel?1.:0.,aT.z,isR); }`;
export const TRAIN_FS = HEAD + /* glsl */ `
in vec2 vQ; in vec3 vCol; flat in vec4 vS; flat in vec4 vF; out vec4 o; uniform float uAlpha,uHasSel,uNightC;
void main(){ float L=vS.x,W=vS.y,u=vQ.x,v=vQ.y; bool sel=vF.y>.5; float R=mix(W,W*.55,vF.w); vec2 q=abs(vec2(u+L*.5,v))-vec2(L*.5,W)+R; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-R; float px=uDpr; float in_=smoothstep(.6*px,-.6*px,d); float k=clamp(-u/L,0.,1.);
  vec3 col=mix(vCol,vec3(1.),smoothstep(.34,0.,k)*.62*(1.-vF.w)); col*=mix(1.,.74,k*(1.-vF.w)); col*=1.-.22*smoothstep(.2,1.,abs(v)/W);
  if(vF.w>.02){ float n=vF.x+1., s=k*n, i=floor(s), f=fract(s), pl=L/n; float gap=smoothstep(.55*px,1.3*px,min(f,1.-f)*pl); vec3 body=i<.5?mix(vCol,vec3(.96,.95,.92),.25):vCol*(.80+.10*mod(i,2.)); float y=v/W; float roof=smoothstep(.98,.55,abs(y)); body=mix(body*.42,mix(body,vec3(.78,.80,.83),.30),roof); float det=smoothstep(9.*px,26.*px,pl); float rib=.92+.08*sin(f*pl/px*1.2); body*=mix(1.,rib,det*roof); float ac=smoothstep(.50,.42,abs(y))*(step(abs(f-.13),.055)+step(abs(f-.87),.055)); body=mix(body,vec3(.26,.28,.31),ac*det*step(.5,i)*.8); if(i<.5){ float pan=smoothstep(.62,.55,abs(y))*step(abs(abs(f-.5)-.27),.045); body=mix(body,vec3(.12,.13,.15),pan*det); float win=smoothstep(.10,.06,abs(f-.045))*smoothstep(.8,.7,abs(y)); body=mix(body,vec3(.10,.14,.18),win*det);} body*=mix(.18,1.,gap); col=mix(col,body,vF.w); }
  float rim=smoothstep(1.7*px,.5*px,d)*(1.-in_); float dim=uHasSel>.5&&!sel?.30:1.; float gl=exp(-max(d,0.)/(sel?3.4*px:1.5*px))*(sel?.55:.26)*(1.-in_);
  /* trail fades and narrows behind the last coach */
  float tb=clamp((-u-L)/max(vS.z,1.),0.,1.); float tw=W*mix(.62,.12,tb); float ta=u<-L+W?smoothstep(tw+.7*px,tw-.7*px,abs(v))*pow(1.-tb,1.8)*step(tb,.999)*.62:0.; ta*=step(1.5*px,vS.z)*(1.-in_);
  /* headlight */
  float bx=u/max(vS.w,1.), ba=0.; if(u>0.&&bx<1.){ float sp=W*.35+u*.22; ba=exp(-v*v/(sp*sp))*(1.-bx)*(1.-bx)*.42*uNightC*step(2.*px,vS.w); }
  float a=in_+rim*.55*(1.-in_); vec3 c=col*in_+vec3(.012,.016,.024)*rim*.55*(1.-in_); vec3 add=vCol*(gl+ta)+vec3(1.,.93,.78)*ba; o=vec4((c+add*(1.-in_))*dim*uAlpha,a*dim*uAlpha); if(o.a+o.r+o.g+o.b<.004) discard; }`;

/** The pulse on the chosen train: two slow rings and a steady halo, flat on the ground. */
export const PULSE_VS = HEAD + /* glsl */ `
in vec3 position; out vec2 vQ; uniform vec2 uPos; uniform float uPx,uR; void main(){ float h=hAt(uPos); vec4 c=clip(uPos,h); if(c.w<=0.){ gl_Position=vec4(2.,2.,2.,1.); return; } vQ=position.xy; gl_Position=clip(uPos+position.xy*uR*uDpr/(uPx/c.w),h); }`;
export const PULSE_FS = HEAD + /* glsl */ `
in vec2 vQ; out vec4 o; uniform vec3 uColor; uniform float uAlpha,uR; void main(){ float d=length(vQ); if(d>1.) discard; float a=0.; for(int i=0;i<2;i++){ float t=fract(uTime*.42+float(i)*.5), e=1.-pow(1.-t,2.5), r=.16+.80*e; float w=1.6/uR; a+=smoothstep(w*1.6,0.,abs(d-r))*pow(1.-t,1.6)*.85; a+=smoothstep(r,r*.55,d)*step(d,r)*(1.-t)*(1.-t)*.05; } a+=exp(-d*d*22.)*.32; o=vec4(uColor*a*uAlpha,0.); }`;
