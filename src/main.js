import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { scene, bulan, huruf, LEBAR, buatHuruf, pijar, tambahPijar, gerakKelopak, U, B, HP } from "./dunia.js";

const HOLD = new URLSearchParams(location.search).has("hold"), TENANG = matchMedia("(prefers-reduced-motion: reduce)").matches;
const SENTUH = matchMedia("(hover: none)").matches;
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const halus = (a, b, x) => ((x = clamp((x - a) / (b - a))), x * x * (3 - 2 * x)), keluar = (x) => 1 - Math.pow(1 - clamp(x), 4);

const renderer = new THREE.WebGLRenderer({ canvas: $("#dunia"), powerPreference: "high-performance" });
renderer.outputColorSpace = THREE.LinearSRGBColorSpace; // warna sudah jadi dari bake, dipakai apa adanya
const cam = new THREE.PerspectiveCamera(33, 1, 0.1, 400);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { samples: HP ? 2 : 4, type: THREE.HalfFloatType }));
composer.addPass(new RenderPass(scene, cam));
const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.4, 0.7, 0.93); composer.addPass(bloom);
const akhir = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, t: { value: 0 }, g: { value: 0 } }, vertexShader: `varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,
  fragmentShader: `varying vec2 v;uniform sampler2D tDiffuse;uniform float t,g;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
  void main(){vec3 c=clamp(texture2D(tDiffuse,v).rgb,0.,1.);c=mix(c,c*c*(3.-2.*c),.38);c*=mix(.42,1.,smoothstep(1.25,.35,length((v-.5)*vec2(1.25,1.1))));c*=1.-g;c+=(h(v*913.+fract(t))-.5)*.022;gl_FragColor=vec4(c,1.);}`,
}); composer.addPass(akhir);

// jalur kamera dalam koordinat Blender: u, posisi, target, fov, redup
const JALUR = [
  [0.0, [0, -25, 3.1], [0, 7, 7.3], 35, 0], [0.55, [-0.6, -21.5, 3.5], [0.2, 7, 7.0], 34, 0.04], [1.0, [-2.4, -13, 4.0], [1.6, 7, 7.4], 38, 0.3],
  [1.45, [-1.2, -7.4, 3.6], [0.8, 8, 7.6], 41, 0.3], [2.0, [0, -3.6, 3.9], [0, 12, 7.6], 44, 0.5], [2.55, [0, 1.2, 4.6], [0, 20, 8.2], 46, 0.34],
  [3.0, [0, 6, 4.5], [0, 25, 8.6], 47, 0.42], [3.5, [0, 9.6, 4.3], [0.6, 25, 9.6], 48, 0.22], [4.0, [-1, 12.2, 3.9], [1.9, 25, 11], 50, 0.06],
];
const kurva = (i) => new THREE.CatmullRomCurve3(JALUR.map((k) => B(...k[i])), false, "centripetal"), kp = kurva(1), kt = kurva(2);
const seksi = $$("main>section"), S = { target: 0, y: 0, mx: 0, my: 0, cx: 0, cy: 0, lahir: -1, t: 0, u: 0 };
const tinggi = () => $("#dunia").clientHeight || innerHeight; // 100lvh, jadi tetap saat bilah alamat bergerak
let puncak = [], vh = 1, vw = 1, cepat = 0;
function ukur() {
  if (vw === innerWidth && SENTUH && Math.abs(vh - innerHeight) < 160) return; // bilah alamat HP muncul/hilang: jangan ukur ulang
  vw = innerWidth; vh = innerHeight;
  const dpr = HOLD ? devicePixelRatio : Math.min(devicePixelRatio, HP ? 1.5 : 1.25);
  renderer.setPixelRatio(dpr); renderer.setSize(vw, tinggi(), false); composer.setPixelRatio(dpr); composer.setSize(vw, tinggi()); bloom.setSize((vw * dpr) / 2, (vh * dpr) / 2);
  U.px.value = (dpr * vh) / 900; cam.aspect = vw / tinggi(); puncak = seksi.map((s) => s.offsetTop); puncak.push(document.body.scrollHeight - vh);
}
function uDari(y) {
  let i = 0; while (i < 3 && y >= puncak[i + 1]) i++;
  const b = i === 3 ? Math.min(puncak[4], puncak[5]) : puncak[i + 1]; return i + clamp((y - puncak[i]) / Math.max(1, b - puncak[i]));
}

// teks dan kartu
$$("[data-baris]").forEach((h) => { h.setAttribute("aria-label", h.textContent); h.innerHTML = h.textContent.split(" ").map((k) => `<span class="k" aria-hidden="true"><i>${k}</i></span>`).join(" "); });
const baris = $$("[data-baris]").map((h) => ({ i: seksi.indexOf(h.closest("section")), k: $$("i", h) })), nav = $$("nav a"), akar = document.documentElement.style;
const potong = [["#ilalang", 0.3, 1, 1], ["#ilalang2", 0.16, -1]].map(([q, k, s, tumbuh]) => ({ e: $(q), k, s, tumbuh }));
const kartu = $$(".kartu").map((e) => {
  const l = { e, x: 0.5, y: 0.5, r: 0, tr: 0, rx: 0, ry: 0, tx: 0, ty: 0 };
  e.addEventListener("pointermove", (p) => { const b = e.getBoundingClientRect(); l.x = (p.clientX - b.left) / b.width; l.y = (p.clientY - b.top) / b.height; l.tr = Math.max(b.width, b.height) * 0.52; l.tx = l.x * 2 - 1; l.ty = l.y * 2 - 1; });
  e.addEventListener("pointerleave", () => { l.tr = l.tx = l.ty = 0; }); return l;
});
function antar(dt, a) {
  const u = S.u, set = (e, k, v) => e.style.setProperty(k, v);
  ["--h1", "--h2"].forEach((k, i) => akar.setProperty(k, keluar((a - 0.5 - i * 0.12) / 1.1)));
  $("#atas .isi").style.opacity = 1 - halus(0.3, 0.62, u);
  baris.forEach(({ i, k }) => k.forEach((e, j) => set(e, "--v", keluar((u - i + (i === 4 ? 0.42 : 0.36) - j * 0.022) / 0.26))));
  $("#gerbang .isi").style.opacity = 1 - halus(1.42, 1.62, u); $("#meru .isi").style.opacity = 1 - halus(3.46, 3.66, u);
  const e = 1 - Math.exp(-dt * 7);
  kartu.forEach((l, j) => {
    if (SENTUH) { l.x = 0.5 + 0.34 * Math.sin(S.t * 0.7 + j * 2); l.y = 0.52 + 0.26 * Math.sin(S.t * 0.93 + j); l.tr = Math.max(l.e.clientWidth, l.e.clientHeight) * 0.5; } // layar sentuh: lentera berjalan sendiri
    l.r += (l.tr - l.r) * e; l.rx += (l.tx - l.rx) * e; l.ry += (l.ty - l.ry) * e;
    set(l.e, "--v", keluar((u - 1.6 - j * 0.07) / 0.36)); set(l.e, "--r", l.r + "px"); set(l.e, "--mx", l.x * 100 + "%"); set(l.e, "--my", l.y * 100 + "%"); set(l.e, "--rx", l.rx); set(l.e, "--ry", l.ry);
  });
  potong.forEach(({ e, k, s, tumbuh }) => { const q = (S.y - e.parentElement.offsetTop) / vh, ty = tumbuh ? (1 - halus(0.72, 1.12, u) + halus(1.36, 1.62, u)) * e.clientHeight * 1.1 : q * -k * vh; e.style.transform = `translate3d(${-S.cx * 104 * k}px,${ty}px,0) rotate(${Math.sin(S.t * 0.8 + k * 20) * 0.5}deg) scaleX(${s})`; });
  nav.forEach((n, i) => n.classList.toggle("kini", Math.round(u) === i + 1)); $("#gelap").style.opacity = mix(0.4, 0.85, halus(0.5, 1, u)) * (1 - 0.7 * halus(3.3, 3.9, u));
}

const P = new THREE.Vector3(), T = new THREE.Vector3();
function maju(dt) {
  S.t += dt; U.t.value = akhir.uniforms.t.value = S.t;
  const y0 = S.y; S.y += (S.target - S.y) * (1 - Math.exp(-dt * (TENANG ? 60 : 5.2))); if (Math.abs(S.target - S.y) < 0.05) S.y = S.target;
  cepat = mix(cepat, clamp(Math.abs(S.y - y0) / vh / Math.max(dt, 0.001), 0, 3), 1 - Math.exp(-dt * 4));
  const em = 1 - Math.exp(-dt * 3); S.cx += (S.mx - S.cx) * em; S.cy += (S.my - S.cy) * em;
  const u = (S.u = uDari(S.y)), a = S.lahir < 0 ? 0 : S.t - S.lahir, i = clamp(JALUR.findIndex((k) => k[0] >= u), 1, JALUR.length - 1), K = JALUR[i - 1], Z = JALUR[i], f = clamp((u - K[0]) / (Z[0] - K[0])), g = (i - 1 + f) / (JALUR.length - 1);
  kp.getPoint(g, P); kt.getPoint(g, T); const masuk = 1 - keluar(a / 3.2);
  P.z += masuk * 5; P.y += masuk * 1.1 - S.cy * 0.32 + Math.sin(S.t * 0.5) * 0.035; P.x += S.cx * 0.75; T.x -= S.cx * 0.25;
  const lebarFov = cam.aspect < 0.7 ? 1.5 : cam.aspect < 1 ? 1.3 : cam.aspect < 1.5 ? 1.12 : 1; cam.position.copy(P); // layar lebar: geser bangunan ke kanan supaya kalimat di kiri tidak menimpa
  const geser = cam.aspect > 1.15 ? 0.13 * halus(0.55, 1, u) * (1 - halus(1.5, 2, u)) + 0.17 * halus(2.6, 3, u) * (1 - halus(3.4, 3.9, u)) : 0; const turun = cam.aspect < 1 ? 0.085 * (1 - halus(0.5, 1.1, u)) : 0; cam.setViewOffset(vw, vh, -vw * geser, -vh * turun, vw, vh);
  cam.up.set(Math.sin(S.t * 0.23) * 0.004 + S.cx * 0.006, 1, 0); cam.fov = mix(K[3], Z[3], f) * lebarFov; cam.lookAt(T); cam.updateProjectionMatrix();
  akhir.uniforms.g.value = mix(K[4], Z[4], f) * (cam.aspect < 1 ? 0.35 : 0.7); bulan.quaternion.copy(cam.quaternion);
  // huruf selalu muat di lebar layar, dihitung dari jarak kamera di posisi awal
  const muat = 2 * 16.4 * Math.tan((JALUR[0][3] * lebarFov * Math.PI) / 360) * cam.aspect, sk = Math.min(1, (0.93 * muat) / (LEBAR.total * 1.05)), sebar = halus(0, 0.85, u);
  huruf.forEach((h) => {
    const { x, i } = h.userData, m = keluar((a - 0.35 - i * 0.1) / 1.7);
    h.position.copy(B(x * (1.05 + sebar * 0.85) * sk, -8.6 - Math.abs(i - 2) * 0.12, 1.975 * sk - 0.25 + (1 - sk) * 1.9 - (1 - m) * 4.6 + sebar * 0.35)); h.scale.setScalar(sk); h.material.uniforms.o.value = 1 - halus(0.72, 1.02, u); h.visible = u < 1.04;
  });
  pijar.forEach(([m, o, s]) => { m.material.opacity = o * (0.88 + 0.12 * Math.sin(S.t * 7 + s * 5) * Math.sin(S.t * 3.1 + s)); });
  gerakKelopak(S.t, cam, cepat); antar(dt, a); composer.render(dt);
}

async function mulai() {
  await document.fonts.load("700 100px Bricolage", "NUCHO"); buatHuruf();
  const TEX = ["ki", "ka", "undakan", "tembok", "meru", "lentera", "tanah"], tl = new THREE.TextureLoader(); let n = 0;
  const catat = (p) => p.then((r) => (akar.setProperty("--p", (++n / (TEX.length + 2)) * 100 + "%"), r));
  const [glb, lampu, ...tx] = await Promise.all([catat(new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync("aset/dunia.glb")), catat(fetch("aset/lampu.json").then((r) => r.json())), ...TEX.map((k) => catat(tl.loadAsync(`aset/${k}.webp`)))]);
  tx.forEach((t) => { t.flipY = false; t.anisotropy = 8; });
  glb.scene.traverse((m) => {
    if (!m.isMesh) return; const i = TEX.indexOf(m.name);
    m.material = new THREE.MeshBasicMaterial(i >= 0 ? { map: tx[i], side: THREE.DoubleSide } : { vertexColors: true, side: THREE.DoubleSide });
    // bidang lampu terpotong jadi putih saat bake: kembalikan ke warna nyala
    if (i >= 0) m.material.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <opaque_fragment>", "float nyala=smoothstep(.62,.98,min(outgoingLight.r,outgoingLight.g));outgoingLight=mix(outgoingLight,vec3(1.,.70,.33),nyala*.92);\n#include <opaque_fragment>"); };
  });
  scene.add(glb.scene);
  lampu.forEach(([x, y, z], i) => tambahPijar(B(x, y - 0.25, z), i % 5 < 1 ? 4.2 : 3.4, 0.62));
  tambahPijar(B(0, 22.6, 6.2), 11, 0.45); tambahPijar(B(-4.6, 3.4, 5.2), 8, 0.16); tambahPijar(B(4.6, 3.4, 5.2), 8, 0.16);
  ukur(); await Promise.all($$("img").map((i) => i.decode().catch(() => 0))); S.lahir = S.t; maju(0.0001); document.body.classList.add("siap"); window.__siap = true;
  if (HOLD) return;
  S.target = S.y = scrollY; let l = performance.now(); const ulang = (n) => { maju(Math.min(0.05, (n - l) / 1000)); l = n; requestAnimationFrame(ulang); }; requestAnimationFrame(ulang);
}
addEventListener("scroll", () => { if (!HOLD) S.target = scrollY; }, { passive: true }); addEventListener("resize", ukur);
addEventListener("pointermove", (e) => { S.mx = (e.clientX / vw) * 2 - 1; S.my = (e.clientY / vh) * 2 - 1; });
window.__h47 = { maju, S, ukur, puncak: () => puncak, gulir: (y) => { scrollTo(0, y); S.target = S.y = y; } };
const menu = $("#menu"), buka = (v) => { document.body.classList.toggle("buka", v); menu.setAttribute("aria-expanded", v); menu.textContent = v ? "Tutup" : "Menu"; };
menu.addEventListener("click", () => buka(!document.body.classList.contains("buka"))); nav.forEach((a) => a.addEventListener("click", () => buka(false))); addEventListener("keydown", (e) => e.key === "Escape" && buka(false));
mulai();
