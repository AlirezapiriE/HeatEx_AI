import streamlit as st
import streamlit.components.v1 as components

def render_animated_exchanger(height: int = 680):
    """Interactive Three.js cutaway model of a shell-and-tube heat exchanger.
    Conceptual geometry; dimensions and flow routing are not yet linked to the
    thermal calculation engine.
    """
    html = r"""
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
html,body{margin:0;background:#07111f;color:#e8f1fb;font-family:Arial,sans-serif;overflow:hidden}
#wrap{position:relative;width:100%;height:680px;background:radial-gradient(ellipse at 50% 42%,#142b40 0%,#081321 68%,#050b13 100%);border:1px solid #29445b;border-radius:16px;overflow:hidden}
#view{width:100%;height:100%}
#hud{position:absolute;left:16px;top:14px;z-index:3;display:flex;gap:8px;flex-wrap:wrap;max-width:75%}
.pill{background:#102338dd;border:1px solid #31516c;border-radius:9px;padding:7px 10px;font-size:12px;letter-spacing:.2px}
.pill b{color:#fff}
#legend{position:absolute;right:16px;top:14px;z-index:3;background:#0c1c2ddd;border:1px solid #31516c;border-radius:10px;padding:10px 12px;font-size:12px;line-height:1.9}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}
#controls{position:absolute;left:16px;bottom:14px;z-index:3;display:flex;gap:7px;flex-wrap:wrap}
button{background:#16344c;color:#eaf5ff;border:1px solid #3b627d;border-radius:8px;padding:8px 11px;cursor:pointer;font-size:12px}
button:hover{background:#20506e}
#hint{position:absolute;right:16px;bottom:17px;color:#8fa9bd;font-size:11px;z-index:3}
#loading{position:absolute;inset:0;display:grid;place-items:center;color:#b7cadd;font-size:14px;z-index:2;pointer-events:none}
</style>
</head>
<body>
<div id="wrap">
 <div id="view"></div>
 <div id="loading">در حال ساخت مدل سه‌بعدی مبدل حرارتی…</div>
 <div id="hud">
  <div class="pill"><b>SHELL & TUBE</b> · برش مهندسی سه‌بعدی</div>
  <div class="pill">پوسته · تیوب‌شیت · دسته‌لوله · بافل‌ها · کانال‌ها</div>
 </div>
 <div id="legend">
  <div><span class="dot" style="background:#ff4b35"></span>سیال گرم – سمت پوسته</div>
  <div><span class="dot" style="background:#20a9ff"></span>سیال سرد – داخل لوله‌ها</div>
  <div><span class="dot" style="background:#d7e2eb"></span>اجزای مکانیکی</div>
 </div>
 <div id="controls">
  <button id="play">توقف جریان</button>
  <button id="cut">تغییر حالت برش</button>
  <button id="baffles">نمایش/پنهان‌کردن بافل‌ها</button>
  <button id="reset">نمای اولیه</button>
 </div>
 <div id="hint">با ماوس بچرخانید · اسکرول برای بزرگ‌نمایی</div>
</div>
<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/examples/js/controls/OrbitControls.js"></script>
<script>
(()=>{
const loading=document.getElementById('loading');
if(!window.THREE){loading.textContent='کتابخانه سه‌بعدی بارگذاری نشد؛ اتصال اینترنت را بررسی کنید.';return;}
const host=document.getElementById('view');
const scene=new THREE.Scene(); scene.fog=new THREE.Fog(0x081321,22,52);
const camera=new THREE.PerspectiveCamera(38,host.clientWidth/host.clientHeight,.1,150);
camera.position.set(13,9,16);
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.setSize(host.clientWidth,host.clientHeight);
renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.outputColorSpace=THREE.SRGBColorSpace; host.appendChild(renderer.domElement);
const controls=new THREE.OrbitControls(camera,renderer.domElement);
controls.enableDamping=true; controls.target.set(0,0,0); controls.minDistance=8; controls.maxDistance=36;
scene.add(new THREE.HemisphereLight(0xbddcff,0x172434,2.0));
const key=new THREE.DirectionalLight(0xffffff,2.4);key.position.set(8,12,10);key.castShadow=true;scene.add(key);
const fill=new THREE.PointLight(0x2d8fff,90,35);fill.position.set(-8,3,-5);scene.add(fill);
const warmLight=new THREE.PointLight(0xff4c2d,70,30);warmLight.position.set(7,-2,4);scene.add(warmLight);
const metal=new THREE.MeshStandardMaterial({color:0x9fb2c2,metalness:.78,roughness:.28});
const darkMetal=new THREE.MeshStandardMaterial({color:0x43596a,metalness:.72,roughness:.36});
const shellMat=new THREE.MeshStandardMaterial({color:0x52758d,metalness:.65,roughness:.32,transparent:true,opacity:.20,side:THREE.DoubleSide,depthWrite:false});
const blue=new THREE.MeshStandardMaterial({color:0x159dff,emissive:0x075da8,emissiveIntensity:1.1,metalness:.18,roughness:.25});
const red=new THREE.MeshStandardMaterial({color:0xff5138,emissive:0x8d1608,emissiveIntensity:1.0,metalness:.15,roughness:.28});
const white=new THREE.MeshStandardMaterial({color:0xd7e4ed,metalness:.72,roughness:.25});
const group=new THREE.Group();scene.add(group);
function cylinderBetween(parent,a,b,r,mat,radial=24){
 const d=new THREE.Vector3().subVectors(b,a),m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,d.length(),radial),mat);
 m.position.copy(a).add(b).multiplyScalar(.5);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;
}
function cylX(parent,x1,x2,y,z,r,mat,radial=24){
 return cylinderBetween(parent,new THREE.Vector3(x1,y,z),new THREE.Vector3(x2,y,z),r,mat,radial);
}
function ringX(parent,x,y,z,ro,ri,depth,mat){
 const mesh=new THREE.Mesh(new THREE.CylinderGeometry(ro,ro,depth,48,1,true),mat);
 mesh.rotation.z=Math.PI/2;mesh.position.set(x,y,z);parent.add(mesh);
 const inner=new THREE.Mesh(new THREE.TorusGeometry(ri,Math.max(.035,depth*.16),8,48),darkMetal);
 inner.rotation.y=Math.PI/2;inner.position.set(x,y,z);parent.add(inner);
}
function diskX(parent,x,y,z,r,depth,mat){
 const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,depth,48),mat);m.rotation.z=Math.PI/2;m.position.set(x,y,z);m.castShadow=true;parent.add(m);return m;
}
// Main shell, represented as a transparent cutaway cylinder and end flanges.
const shell=new THREE.Mesh(new THREE.CylinderGeometry(2.45,2.45,10.4,64,1,true),shellMat);
shell.rotation.z=Math.PI/2;shell.castShadow=true;group.add(shell);
for(const x of [-5.25,5.25]){
 const flange=new THREE.Mesh(new THREE.CylinderGeometry(2.62,2.62,.24,64),darkMetal);
 flange.rotation.z=Math.PI/2;flange.position.x=x;group.add(flange);
 const gasket=new THREE.Mesh(new THREE.CylinderGeometry(2.49,2.49,.08,64),white);
 gasket.rotation.z=Math.PI/2;gasket.position.x=x+(x<0?-.16:.16);group.add(gasket);
 for(let i=0;i<16;i++){const a=i*Math.PI*2/16;const bolt=new THREE.Mesh(new THREE.CylinderGeometry(.075,.075,.34,12),metal);bolt.rotation.z=Math.PI/2;bolt.position.set(x,2.62*Math.cos(a),2.62*Math.sin(a));group.add(bolt);}
}
// Tube bundle: triangular pitch, with visible tube ends and continuous tubes.
const tubeGroup=new THREE.Group();group.add(tubeGroup);
const tubeYs=[];
for(let row=-3;row<=3;row++){
 for(let col=-3;col<=3;col++){
  const y=row*.53+(col%2)*.265,z=col*.53;
  if(y*y+z*z<1.55*1.55){
   tubeYs.push([y,z]);
   cylX(tubeGroup,-4.95,4.95,y,z,.105,white,12);
   for(const x of [-5.02,5.02]){
    const end=new THREE.Mesh(new THREE.TorusGeometry(.105,.025,8,20),blue);end.rotation.y=Math.PI/2;end.position.set(x,y,z);tubeGroup.add(end);
   }
  }
 }
}
// Baffles: segmented plates with alternating windows, plus tie rods.
const baffleGroup=new THREE.Group();group.add(baffleGroup);
for(let i=0;i<5;i++){
 const x=-3.9+i*1.95;
 const plate=new THREE.Mesh(new THREE.CylinderGeometry(2.22,2.22,.12,64,1,true),new THREE.MeshStandardMaterial({color:0xc1ccd5,metalness:.65,roughness:.4,side:THREE.DoubleSide}));
 plate.rotation.z=Math.PI/2;plate.position.x=x;baffleGroup.add(plate);
 // broad alternating cutaway window is visually represented by a dark crescent opening.
 const win=new THREE.Mesh(new THREE.BoxGeometry(.18,2.5,2.8),new THREE.MeshBasicMaterial({color:0x0b1926,transparent:true,opacity:.92}));
 win.position.set(x, i%2===0?1.65:-1.65,0);baffleGroup.add(win);
}
for(let j=0;j<4;j++){
 const y=[-1.55,-1.55,1.55,1.55][j],z=[-.75,.75,-.75,.75][j];
 cylX(group,-4.9,4.9,y,z,.055,darkMetal,10);
}
// Front channel head / bonnet, rear channel and tube sheets.
diskX(group,-5.62,0,0,2.18,.55,metal);
diskX(group,-5.94,0,0,2.02,.10,darkMetal);
diskX(group,5.62,0,0,2.18,.55,metal);
diskX(group,5.94,0,0,2.02,.10,darkMetal);
for(const x of [-5.35,5.35]){
 const ts=new THREE.Mesh(new THREE.CylinderGeometry(2.18,2.18,.18,64),white);ts.rotation.z=Math.PI/2;ts.position.x=x;group.add(ts);
}
// Channel pass divider on front head, visible through translucent head.
const divider=new THREE.Mesh(new THREE.BoxGeometry(.08,3.7,.12),darkMetal);divider.position.set(-5.72,0,0);group.add(divider);
// Nozzles: shell-side top/bottom and channel-side inlet/outlet.
function nozzle(x,y,z,h,r,mat){
 const base=new THREE.Mesh(new THREE.CylinderGeometry(r*1.45,r*1.45,.18,32),darkMetal);base.position.set(x,y,z);base.rotation.z=Math.PI/2;group.add(base);
 const n=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,32),mat);n.position.set(x,y+(y>0?1:-1)*h/2,z);group.add(n);
 const lip=new THREE.Mesh(new THREE.TorusGeometry(r,.045,8,32),white);lip.position.set(x,y+(y>0?1:-1)*h,z);lip.rotation.x=Math.PI/2;group.add(lip);
}
nozzle(-2.7,2.35,0,1.05,.38,red);
nozzle(2.7,-2.35,0,1.05,.38,red);
nozzle(-5.65,1.45,0,1.0,.32,blue);
nozzle(-5.65,-1.45,0,1.0,.32,blue);
nozzle(5.65,1.45,0,1.0,.32,blue);
nozzle(5.65,-1.45,0,1.0,.32,blue);
// Saddles and feet.
for(const x of [-2.8,2.8]){
 const saddle=new THREE.Mesh(new THREE.BoxGeometry(.65,.35,3.2),darkMetal);saddle.position.set(x,-2.45,0);group.add(saddle);
 for(const z of [-1.15,1.15]){const foot=new THREE.Mesh(new THREE.BoxGeometry(.22,1.0,.22),metal);foot.position.set(x,-2.95,z);group.add(foot);}
}
// Animated flow particles: blue inside tubes; red around tubes on shell side.
const particles=new THREE.Group();group.add(particles);
const particleGeo=new THREE.SphereGeometry(.075,12,10);
const flow=[];
for(let i=0;i<90;i++){
 const isBlue=i<46, mat=isBlue?blue:red;
 const m=new THREE.Mesh(particleGeo,mat);particles.add(m);
 flow.push({mesh:m,blue:isBlue,phase:Math.random(),lane:i});
}
let running=true,cut=true,showBaffles=true;
function placeFlow(t){
 for(const p of flow){
  const u=(p.phase+t*(p.blue?.22:.15))%1;
  if(p.blue){
   const lane=p.lane%tubeYs.length, yz=tubeYs[lane];
   p.mesh.position.set(-4.85+u*9.7,yz[0],yz[1]);
  }else{
   const a=(p.lane*2.399+t*.65),rad=1.55+0.24*Math.sin(t*1.8+p.lane);
   const x=-4.7+u*9.4;
   p.mesh.position.set(x,rad*Math.cos(a),rad*Math.sin(a));
  }
 }
}
const grid=new THREE.GridHelper(28,28,0x31516a,0x1a3044);grid.position.y=-3.55;scene.add(grid);
const axes=new THREE.AxesHelper(1.4);axes.position.set(-6,-3.45,-3);scene.add(axes);
document.getElementById('play').onclick=()=>{running=!running;document.getElementById('play').textContent=running?'توقف جریان':'ادامه جریان';};
document.getElementById('cut').onclick=()=>{cut=!cut;shell.material.opacity=cut?.20:.72;shell.material.transparent=cut;};
document.getElementById('baffles').onclick=()=>{showBaffles=!showBaffles;baffleGroup.visible=showBaffles;};
document.getElementById('reset').onclick=()=>{camera.position.set(13,9,16);controls.target.set(0,0,0);controls.update();};
let clock=new THREE.Clock(),elapsed=0;
function animate(){
 requestAnimationFrame(animate);const dt=Math.min(clock.getDelta(),.05);if(running)elapsed+=dt;
 placeFlow(elapsed);controls.update();renderer.render(scene,camera);
}
animate();loading.style.display='none';
function resize(){const w=host.clientWidth,h=host.clientHeight;camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h);}
new ResizeObserver(resize).observe(host);
})();
</script>
</body>
</html>
"""
    components.html(html, height=height, scrolling=False)
