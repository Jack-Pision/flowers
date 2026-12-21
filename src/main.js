import * as THREE from "three";
import { createBouquet } from "./bouquet.js";

const host = document.querySelector("#scene");

const renderer = new THREE.WebGLRenderer({ antialias: false, alpha: false, powerPreference: "high-performance" });
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.domElement.setAttribute("role", "img");
renderer.domElement.setAttribute("aria-label", "A tied bouquet of pale lilies against a blue-hour sky with peach clouds");
host.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const aspect = 624 / 944;
const viewHeight = 10.2;
const camera = new THREE.OrthographicCamera(-viewHeight * aspect / 2, viewHeight * aspect / 2, viewHeight / 2, -viewHeight / 2, .1, 80);
camera.position.set(0, 0, 18);
camera.lookAt(0, 0, 0);

scene.add(new THREE.AmbientLight(0xd9e4fa, 1.55));
const warmKey = new THREE.DirectionalLight(0xffdcc8, 2.7);
warmKey.position.set(0, -3.2, 8);
scene.add(warmKey);
const sunsetBounce = new THREE.PointLight(0xffc3a1, 16, 9, 2);
sunsetBounce.position.set(0, -2.5, 3);
scene.add(sunsetBounce);
const coolRim = new THREE.DirectionalLight(0xa4c4ec, 1.0);
coolRim.position.set(4, 3, -2);
scene.add(coolRim);

function skyTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 360; canvas.height = 540;
  const ctx = canvas.getContext('2d');

  // Blue-hour sky with a little peach light lingering at the horizon.
  const sky = ctx.createLinearGradient(0, 0, 0, 540);
  sky.addColorStop(0, '#192f51');
  sky.addColorStop(.25, '#2b4b73');
  sky.addColorStop(.5, '#456b91');
  sky.addColorStop(.69, '#737e9a');
  sky.addColorStop(.84, '#b1899a');
  sky.addColorStop(.94, '#d5a49f');
  sky.addColorStop(1, '#857c95');
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, 360, 540);

  const haze = ctx.createRadialGradient(185, 430, 4, 185, 430, 180);
  haze.addColorStop(0, 'rgba(255,216,186,.25)');
  haze.addColorStop(.48, 'rgba(255,191,170,.10)');
  haze.addColorStop(1, 'rgba(255,191,170,0)');
  ctx.fillStyle = haze;
  ctx.fillRect(0, 230, 360, 310);

  let seed = 417;
  const random = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  function ellipse(x, y, rx, ry, color) {
    ctx.beginPath();
    ctx.ellipse(x, y, Math.max(1, rx), Math.max(1, ry), 0, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
  }
  function cloud(cx, cy, width, height, cool, body, warm) {
    // Small overlapping patches leave the edges irregular and airy.
    ellipse(cx, cy + height*.16, width*.50, height*.25, cool);
    for (let i=0; i<13; i++) {
      const x=cx+(random()-.5)*width*.83;
      const arch=Math.sqrt(Math.max(0,1-((x-cx)/(width*.56))**2));
      const y=cy-height*.1*arch+(random()-.5)*height*.25;
      ellipse(x,y,width*(.09+random()*.12),height*(.18+random()*.14),body);
    }
    for (let i=0; i<7; i++) {
      const x=cx+(random()-.5)*width*.75;
      const y=cy+height*(.05+random()*.18);
      ellipse(x,y,width*(.07+random()*.13),height*(.045+random()*.065),warm);
    }
  }
  const distant=['rgba(35,57,96,.25)','rgba(111,143,178,.25)','rgba(179,169,189,.18)'];
  const peach=['rgba(52,69,110,.22)','rgba(149,155,182,.25)','rgba(221,165,169,.25)'];
  const horizon=['rgba(100,98,135,.20)','rgba(196,165,178,.27)','rgba(242,183,164,.30)'];
  cloud(38,100,145,23,...distant);
  cloud(315,143,168,29,...distant);
  cloud(73,229,128,22,...peach);
  cloud(310,262,142,25,...peach);
  cloud(22,337,130,24,...peach);
  cloud(333,360,132,25,...horizon);
  cloud(100,431,148,20,...horizon);
  cloud(284,465,145,18,...horizon);

  // Fine, sparse pixel variation breaks up sky transitions without coarse bands.
  for(let i=0;i<1800;i++) {
    const x=Math.floor(random()*360),y=Math.floor(random()*540);
    ctx.fillStyle=random()>.5 ? 'rgba(250,220,213,.035)' : 'rgba(62,88,130,.035)';
    ctx.fillRect(x,y,1,1);
  }
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.magFilter = THREE.NearestFilter;
  texture.minFilter = THREE.NearestFilter;
  return texture;
}

const sky = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 10.95), new THREE.MeshBasicMaterial({ map: skyTexture(), depthWrite: false }));
sky.position.set(0, 0, -4);
scene.add(sky);

function createGlow() {
  const canvas=document.createElement('canvas');
  canvas.width=128; canvas.height=128;
  const ctx=canvas.getContext('2d');
  const glow=ctx.createRadialGradient(64,64,1,64,64,62);
  glow.addColorStop(0,'rgba(255,210,188,.25)');
  glow.addColorStop(.4,'rgba(245,184,180,.09)');
  glow.addColorStop(1,'rgba(245,184,180,0)');
  ctx.fillStyle=glow;ctx.fillRect(0,0,128,128);
  const map=new THREE.CanvasTexture(canvas);map.colorSpace=THREE.SRGBColorSpace;
  const material=new THREE.MeshBasicMaterial({map,transparent:true,opacity:.4,depthWrite:false});
  const mesh=new THREE.Mesh(new THREE.PlaneGeometry(4.9,4.9),material);
  mesh.position.set(0,-2.35,-3.93);
  scene.add(mesh);
  return mesh;
}

function createCloudVeil() {
  const canvas=document.createElement('canvas');
  canvas.width=512;canvas.height=512;
  const ctx=canvas.getContext('2d');
  // Faint, soft wisps drift over the more distant cloud banks.
  const wisps=[
    [30,84,78,8],[84,91,40,5],[275,112,88,8],[322,119,70,5],
    [1,207,75,7],[51,213,57,4],[315,245,102,7],[373,252,62,4],
    [48,320,81,6],[115,326,52,4],[298,342,87,7],[352,349,65,4],
  ];
  ctx.fillStyle='rgba(246,211,204,.20)';
  wisps.forEach(([x,y,w,h])=>{
    ctx.beginPath();
    ctx.ellipse(x+w*.5,y+h*.5,w*.5,h*.55,0,0,Math.PI*2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(x+w*.45,y+h*.18,w*.25,h*.55,0,0,Math.PI*2);
    ctx.fill();
  });
  const map=new THREE.CanvasTexture(canvas);map.colorSpace=THREE.SRGBColorSpace;
  map.magFilter=THREE.NearestFilter;map.minFilter=THREE.NearestFilter;
  const mesh=new THREE.Mesh(new THREE.PlaneGeometry(8.2,10.95),new THREE.MeshBasicMaterial({map,transparent:true,opacity:.34,depthWrite:false}));
  mesh.position.set(0,0,-3.88);scene.add(mesh);return mesh;
}

function createDust() {
  const count=20, values=new Float32Array(count*3), alphaValues=new Float32Array(count), sizes=new Float32Array(count), colors=new Float32Array(count*3), origins=[];
  // Fixed seeds keep the composition consistent on every load.
  let seed=9361;
  const random=()=>{seed=(seed*16807)%2147483647;return (seed-1)/2147483646;};
  for(let i=0;i<count;i++) {
    origins.push({x:(random()-.5)*5.9,y:(random()-.5)*12,phase:random()*Math.PI*2,speed:.014+random()*.015});
    sizes[i]=1.8+random()*2.2;
    const warmth=random();
    colors[i*3]=.86+warmth*.14;
    colors[i*3+1]=.69+warmth*.12;
    colors[i*3+2]=.64-warmth*.18;
  }
  const geometry=new THREE.BufferGeometry();
  const positions=new THREE.BufferAttribute(values,3);
  positions.setUsage(THREE.DynamicDrawUsage);geometry.setAttribute('position',positions);
  const opacity=new THREE.BufferAttribute(alphaValues,1);
  opacity.setUsage(THREE.DynamicDrawUsage);geometry.setAttribute('aOpacity',opacity);
  geometry.setAttribute('aSize',new THREE.BufferAttribute(sizes,1));
  geometry.setAttribute('aTint',new THREE.BufferAttribute(colors,3));
  const material=new THREE.ShaderMaterial({
    transparent:true,depthWrite:false,
    vertexShader:`
      attribute float aOpacity;
      attribute float aSize;
      attribute vec3 aTint;
      varying float vOpacity;
      varying vec3 vTint;
      void main() {
        vOpacity=aOpacity;
        vTint=aTint;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);
        gl_PointSize=aSize;
      }
    `,
    fragmentShader:`
      varying float vOpacity;
      varying vec3 vTint;
      void main() {
        float distanceFromCenter=length(gl_PointCoord-vec2(0.5));
        float halo=1.0-smoothstep(0.08,0.5,distanceFromCenter);
        gl_FragColor=vec4(vTint,vOpacity*halo);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  });
  const points=new THREE.Points(geometry,material);points.frustumCulled=false;scene.add(points);
  return {points,positions,opacity,origins};
}

const glow = createGlow();
const cloudVeil = createCloudVeil();
const dust = createDust();
const {group: bouquet, updateWind} = createBouquet();
scene.add(bouquet);

const pixelSize = 2;
const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)');
let frameId = null;
let elapsed = 0;
let lastFrame = null;

function resize() {
  const rect = host.getBoundingClientRect();
  const width = Math.max(1, Math.floor(rect.width / pixelSize));
  const height = Math.max(1, Math.floor(rect.height / pixelSize));
  renderer.setSize(width, height, false);
  renderer.domElement.style.width = `${rect.width}px`;
  renderer.domElement.style.height = `${rect.height}px`;
  renderer.render(scene,camera);
}
const observer = new ResizeObserver(resize);
observer.observe(host);
resize();

function updateScene(t, moving) {
  updateWind(t,moving);
  glow.material.opacity=moving ? .36+.035*Math.sin(t*.067)+.015*Math.sin(t*.107+1.2) : .36;
  glow.position.x=moving ? .06*Math.sin(t*.043) : 0;
  cloudVeil.position.x=moving ? .14*Math.sin(t*.05) : 0;
  dust.points.visible=moving;
  if(moving) {
    const array=dust.positions.array, opacity=dust.opacity.array;
    dust.origins.forEach((particle,i)=>{
      array[i*3]=particle.x+.055*Math.sin(t*.19+particle.phase)+.018*Math.sin(t*.43+particle.phase*1.7);
      // The wrap happens outside the camera's vertical view.
      array[i*3+1]=((particle.y+t*particle.speed+18)%12)-6;
      array[i*3+2]=1.9;
      const shimmer=.5+.5*Math.sin(t*.32+particle.phase);
      const edge=Math.min(1,Math.max(0,(5.9-Math.abs(array[i*3+1]))/.8));
      opacity[i]=(.10+.30*shimmer*shimmer)*edge;
    });
    dust.positions.needsUpdate=true;
    dust.opacity.needsUpdate=true;
  }
}

function renderFrame(now) {
  frameId=null;
  if(lastFrame!==null) elapsed+=Math.min((now-lastFrame)/1000,.05);
  lastFrame=now;
  updateScene(elapsed,true);
  renderer.render(scene,camera);
  frameId=requestAnimationFrame(renderFrame);
}

function updatePlayback() {
  if(frameId!==null) cancelAnimationFrame(frameId);
  frameId=null;
  lastFrame=null;
  if(motionPreference.matches || document.hidden) {
    if(motionPreference.matches) updateScene(0,false);
    renderer.render(scene,camera);
    return;
  }
  frameId=requestAnimationFrame(renderFrame);
}

if(motionPreference.addEventListener) motionPreference.addEventListener('change',updatePlayback);
else motionPreference.addListener(updatePlayback);
document.addEventListener('visibilitychange',updatePlayback);
updatePlayback();
