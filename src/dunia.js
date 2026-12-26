// Semua yang hidup di dalam kanvas: langit, bulan, kabut, rumput, huruf, kelopak, kunang-kunang.
import * as THREE from "three";
let benih = 4747;
export const acak = () => ((benih = (benih * 16807) % 2147483647) - 1) / 2147483646;
export const B = (x, y, z) => new THREE.Vector3(x, z, -y); // koordinat Blender -> three
export const HP = innerWidth < 800;
export const U = { t: { value: 0 }, angin: { value: 1 }, px: { value: 1 } };
export const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(new THREE.Color("#0b1c27"), 0.0085);
const add = (m) => (scene.add(m), m);
const NOISE = `float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+17.1;a*=.5;}return s;}`;
const VUV = `varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`;
const POS_BULAN = B(21, 100, 37);

// langit
add(new THREE.Mesh(new THREE.SphereGeometry(300, 48, 32), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, uniforms: { t: U.t, bl: { value: POS_BULAN.clone().normalize() } },
  vertexShader: `varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader: `varying vec3 d;uniform float t;uniform vec3 bl;${NOISE}
  void main(){vec3 n=normalize(d);float h=n.y;vec3 c=mix(vec3(.024,.062,.082),vec3(.004,.012,.021),smoothstep(-.02,.5,h));
  float m=max(0.,dot(n,bl));c+=vec3(.20,.105,.04)*pow(m,34.)*.75+vec3(.022,.028,.026)*pow(m,6.);
  vec2 q=vec2(atan(n.x,-n.z)*3.2,h*9.);float aw=fbm(q+vec2(t*.012,0.)+fbm(q*1.7)*.7);aw=smoothstep(.46,.86,aw)*smoothstep(0.,.16,h);
  c=mix(c,vec3(.034,.062,.076)+vec3(.42,.23,.10)*pow(m,24.),aw*.62);
  vec2 s=vec2(atan(n.x,-n.z),h)*150.;vec2 id=floor(s);float r=h1(id);
  float st=smoothstep(.986,1.,r)*smoothstep(.10+.24*fract(r*57.),0.,length(fract(s)-.5));c+=st*(1.-aw)*(.35+.3*sin(t*1.6+r*400.))*smoothstep(.05,.3,h);
  gl_FragColor=vec4(pow(c,vec3(.4545)),1.);}`,
})));

// bulan
export const bulan = add(new THREE.Mesh(new THREE.PlaneGeometry(46, 46), new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, vertexShader: VUV,
  fragmentShader: `varying vec2 v;${NOISE}
  float kawah(vec2 p,float s){vec2 g=p*s,i=floor(g);float o=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){vec2 c=i+vec2(x,y);vec2 k=c+vec2(h1(c),h1(c+9.7));float r=.12+.34*h1(c+3.3),d=length(g-k)/r;o+=smoothstep(1.,.75,d)*-.35+smoothstep(.25,0.,abs(d-1.))*.45;}return o;}
  void main(){float R=.40,r=length(v);vec2 p=v/R;float z=sqrt(max(0.,1.-dot(p,p)));vec2 q=p*(1.+.32*(1.-z));
  float mare=smoothstep(.40,.66,fbm(q*1.35+vec2(3.1,8.4)+.35*fbm(q*3.))),hal=fbm(q*7.)*.5+fbm(q*19.)*.32,k=(kawah(q+4.,3.1)*.07+kawah(q+9.,7.)*.06+kawah(q,15.)*.045)*(1.-.5*mare);
  vec3 c=mix(vec3(1.,.80,.50),vec3(.70,.40,.19),mare*.72);c*=.66+hal*.62+k;c*=.55+.5*pow(z,.45);
  float a=smoothstep(R,R-.006,r),g=exp(-max(0.,r-R)*7.5)*.42*smoothstep(1.,.55,r);
  gl_FragColor=vec4(mix(vec3(1.,.62,.28),c,a),max(a,g));}`,
})));
bulan.position.copy(POS_BULAN);

// gunung
for (const [y, z, h, w, c, f] of [[88, -2, 21, 330, "#0e2430", 2.1], [68, -2, 11, 260, "#0a1b25", 4.3]]) {
  const s = new THREE.Shape();
  s.moveTo(-w / 2, -8);
  for (let i = 0; i <= 260; i++) {
    const x = i / 260, k = Math.abs(x - 0.32) * 3.2;
    s.lineTo(-w / 2 + w * x, h * (0.3 + 0.5 * Math.exp(-k * k * 2.2) + 0.16 * Math.sin(x * 9 * f) * Math.sin(x * 5) + 0.035 * Math.sin(x * 61 * f) + 0.016 * Math.sin(x * 173)));
  }
  s.lineTo(w / 2, -8);
  add(new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).convertLinearToSRGB(), fog: false }))).position.copy(B(0, y, z));
}

// kabut
for (const [x, y, z, w, h, o, sp] of [[0, 60, 5, 190, 26, 0.55, 0.3], [0, 33, 5, 80, 11, 0.42, 0.5], [-8, 13, 4.2, 46, 7, 0.28, 0.8], [7, 5.2, 1.5, 58, 5.6, 0.42, 1], [-4, 0, 0.9, 52, 4.2, 0.42, 1.3], [5, -6.2, 0.9, 40, 3.4, 0.34, 1.7]]) {
  const m = add(new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { t: U.t, o: { value: o }, s: { value: sp }, k: { value: new THREE.Vector2(w / 9, h / 4) } },
    vertexShader: `varying vec2 v;varying float dz;void main(){v=uv;vec4 p=modelViewMatrix*vec4(position,1.);dz=-p.z;gl_Position=projectionMatrix*p;}`,
    fragmentShader: `varying vec2 v;varying float dz;uniform float t,o,s;uniform vec2 k;${NOISE}
    void main(){float n=fbm(v*k+vec2(t*.035*s,0.)+fbm(v*k*1.6-t*.02));
    float a=smoothstep(.30,.80,n)*smoothstep(0.,.35,v.y)*smoothstep(1.,.35,v.y)*smoothstep(0.,.18,v.x)*smoothstep(1.,.82,v.x);
    gl_FragColor=vec4(.34,.47,.52,a*o*smoothstep(1.5,7.,dz));}`,
  })));
  m.position.copy(B(x, y, z)); m.renderOrder = 3;
}

// pijar lampu
const pijarTex = (() => {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  [[0, "rgba(255,214,150,1)"], [0.12, "rgba(255,170,80,.55)"], [0.4, "rgba(255,120,40,.14)"], [1, "rgba(255,100,30,0)"]].forEach((s) => r.addColorStop(...s));
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
})();
export const pijar = [];
export function tambahPijar(p, s, o) {
  const m = add(new THREE.Sprite(new THREE.SpriteMaterial({ map: pijarTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: o, fog: false })));
  m.position.copy(p); m.scale.setScalar(s); m.renderOrder = 4; pijar.push([m, o, acak() * 9]);
}

// bukit rumput
const bukit = (x, y) => {
  const g = (a, cx, cy, sx, sy) => a * Math.exp(-(((x - cx) / sx) ** 2) - ((y - cy) / sy) ** 2);
  return 0.06 + g(1.15, -4.6, -14.6, 4.4, 3.2) + g(0.62, 2.6, -14.8, 3.2, 3.2) + g(1.25, 9.8, -13.6, 3.6, 3.4) + g(1, -13, -13, 4, 4) + 0.1 * Math.sin(x * 1.1 + y) + 0.06 * Math.sin(x * 2.7 - y * 1.9);
};
{
  const g = new THREE.PlaneGeometry(56, 17, 140, 50); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, bukit(p.getX(i), -p.getZ(i) - 14.4) - 0.05);
  add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: "#16231e" }))).position.z = 14.4;
}
{
  const N = HP ? 32000 : 105000, g = new THREE.InstancedBufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, -0.8, 0.4, 0, 0.8, 0.4, 0, -0.45, 0.75, 0, 0.45, 0.75, 0, 0, 1, 0]), 3));
  g.setIndex([0, 1, 2, 2, 1, 3, 2, 3, 4, 4, 3, 5, 4, 5, 6]);
  const a = new Float32Array(N * 4), b = new Float32Array(N * 2);
  for (let i = 0; i < N; i++) {
    const y = -22.4 + 16.4 * Math.pow(acak(), 0.85), x = (acak() * 2 - 1) * (7 + (y + 24.5) * 0.78);
    a.set([x, bukit(x, y), -y, 0.2 + acak() * 0.3 + 0.18 * Math.max(0, Math.sin(x * 1.7 + y * 1.3))], i * 4); b.set([acak() * 6.28, acak()], i * 2);
  }
  g.setAttribute("a", new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute("b", new THREE.InstancedBufferAttribute(b, 2)); g.instanceCount = N;
  const m = add(new THREE.Mesh(g, new THREE.ShaderMaterial({
    side: THREE.DoubleSide, uniforms: { t: U.t, w: U.angin },
    vertexShader: `attribute vec4 a;attribute vec2 b;uniform float t,w;varying float h,r,dz,lr;varying vec3 wp;${NOISE}
    void main(){h=position.y;r=b.y;float c=cos(b.x),s=sin(b.x),H=a.w,x=position.x*.0135*(.7+H);vec3 p=vec3(x*c,h*H,x*s);
    float g=vn(a.xz*.32+vec2(t*.85*w,t*.22)),l=(g-.42)*.62+.10*sin(t*2.6+a.x*3.+r*6.);vec2 q=vec2(.9,.25)*l+vec2(c,s)*(.10+.24*r);
    p.xz+=q*h*h*H*1.25;p.y-=dot(q,q)*h*h*H*.45;lr=g;p+=a.xyz;wp=p;vec4 k=modelViewMatrix*vec4(p,1.);dz=-k.z;gl_Position=projectionMatrix*k;}`,
    fragmentShader: `varying float h,r,dz,lr;varying vec3 wp;float L(vec2 p,float k){vec2 d=wp.xz-p;return 1./(1.+dot(d,d)*k);}
    void main(){vec3 c=mix(vec3(.006,.016,.012),mix(vec3(.10,.19,.085),vec3(.24,.30,.13),r*.7+lr*.3),pow(clamp(h,0.,1.),1.35));
    c*=mix(vec3(1.25,.86,.55),vec3(.80,1.05,1.05),smoothstep(7.,-9.,wp.x));
    float l=L(vec2(2.5,1.6),.06)+L(vec2(-2.5,1.6),.06)+L(vec2(9.6,-1.2),.07)+L(vec2(-9.6,-1.2),.07);c+=vec3(.42,.17,.045)*l*h*h*.34;
    c*=smoothstep(-.2,1.7,wp.y+h*.35)*.85+.30;c=mix(c,vec3(.02,.045,.06),1.-exp(-dz*.018));c*=mix(.35,1.,smoothstep(1.2,8.,dz));
    gl_FragColor=vec4(pow(max(c,0.)*.80,vec3(.4545)),1.);}`,
  })));
  m.frustumCulled = false;
}

// huruf raksasa, berdiri di antara rumput dan gerbang
export const huruf = [], LEBAR = { total: 1 };
export function buatHuruf() {
  const kata = "NUCHO", S = 512, T = 3.95, F = `700 ${S}px Bricolage`, c = document.createElement("canvas").getContext("2d");
  c.font = F;
  const lebar = [...kata].map((k) => c.measureText(k).width / S);
  LEBAR.total = lebar.reduce((a, b) => a + b, 0) * T;
  let x = -LEBAR.total / 2;
  [...kata].forEach((k, i) => {
    const cv = document.createElement("canvas"); cv.width = Math.ceil(lebar[i] * S + 40); cv.height = S;
    const g = cv.getContext("2d"); g.font = F; g.fillStyle = "#fff"; g.fillText(k, 20, S * 0.86);
    const tx = new THREE.CanvasTexture(cv); tx.anisotropy = 8;
    const m = add(new THREE.Mesh(new THREE.PlaneGeometry((cv.width / S) * T, T), new THREE.ShaderMaterial({
      transparent: true, uniforms: { m: { value: tx }, o: { value: 1 } },
      vertexShader: `varying vec2 v;varying vec3 p;void main(){v=uv;vec4 w=modelMatrix*vec4(position,1.);p=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
      fragmentShader: `varying vec2 v;varying vec3 p;uniform sampler2D m;uniform float o;void main(){float a=texture2D(m,v).a;if(a<.02)discard;vec3 c=mix(vec3(.66,.70,.67),vec3(.90,.885,.82),v.y);gl_FragColor=vec4(c,a*o);}`,
    })));
    m.userData = { x: x + (lebar[i] * T) / 2, i }; x += lebar[i] * T; m.renderOrder = 5; huruf.push(m);
  });
}

// kelopak kamboja jatuh
const NK = HP ? 60 : 130;
const kelopak = (() => {
  const g = new THREE.PlaneGeometry(1, 1.5, 4, 6), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const v = p.getY(i) / 1.5 + 0.5, u = p.getX(i) * 2;
    p.setXYZ(i, u * 0.5 * Math.sin(Math.PI * Math.min(1, v * 0.86 + 0.1)) ** 0.7, (v - 0.5) * 1.5, 0.17 * u * u + 0.34 * Math.sin(v * 2.4) - 0.2);
  }
  const m = add(new THREE.InstancedMesh(g, new THREE.ShaderMaterial({
    side: THREE.DoubleSide,
    vertexShader: `varying vec2 v;varying vec3 n;varying float r;void main(){v=uv;r=fract(float(gl_InstanceID)*.618);n=normalize(mat3(instanceMatrix)*vec3(0,0,1));gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}`,
    fragmentShader: `varying vec2 v;varying vec3 n;varying float r;void main(){vec3 u=r<.55?vec3(.96,.40,.30):vec3(1.,.90,.80);vec3 c=mix(vec3(1.,.62,.12),u,smoothstep(.05,.45,v.y));gl_FragColor=vec4(c*(.42+.62*abs(n.y*.5+n.z*.6)),1.);}`,
  }), NK));
  m.frustumCulled = false; return m;
})();
const DK = Array.from({ length: NK }, () => ({ x: (acak() * 2 - 1) * 14, y: acak() * 44 - 23, z: acak() * 13, s: 0.05 + acak() * 0.07, v: 0.35 + acak() * 0.5, f: acak() * 6.28, w: 0.6 + acak() * 1.4 }));
const O = new THREE.Object3D();
export function gerakKelopak(t, cam, cepat) {
  DK.forEach((k, i) => {
    const z = (((k.z - t * k.v * 0.55) % 13) + 13) % 13;
    O.position.copy(B(k.x + Math.sin(t * k.w + k.f) * 0.7 + (13 - z) * 0.22 + cepat * Math.sin(k.f) * 0.3, k.y, z));
    O.rotation.set(t * k.w + k.f, t * 0.7 * k.w, k.f + t * 0.3); O.scale.setScalar(O.position.distanceTo(cam.position) < 1.1 ? 0 : k.s);
    O.updateMatrix(); kelopak.setMatrixAt(i, O.matrix);
  });
  kelopak.instanceMatrix.needsUpdate = true;
}

// kunang-kunang
{
  const N = HP ? 60 : 150, p = [], s = [];
  for (let i = 0; i < N; i++) { p.push(...B((acak() * 2 - 1) * 11, acak() * 40 - 18, 0.8 + acak() * 7).toArray()); s.push(acak() * 90); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("s", new THREE.Float32BufferAttribute(s, 1));
  add(new THREE.Points(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: U.t, px: U.px },
    vertexShader: `attribute float s;uniform float t,px;varying float a;void main(){vec3 p=position+vec3(sin(t*.4+s),sin(t*.6+s*2.)*.5,cos(t*.33+s))*.7;a=pow(max(0.,sin(t*1.1+s*7.)),3.);vec4 q=modelViewMatrix*vec4(p,1.);gl_PointSize=px*52./-q.z;gl_Position=projectionMatrix*q;}`,
    fragmentShader: `varying float a;void main(){float d=smoothstep(.5,0.,length(gl_PointCoord-.5));gl_FragColor=vec4(1.,.78,.36,a*d*d);}`,
  }))).renderOrder = 6;
}
