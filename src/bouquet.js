import * as THREE from 'three';

// Botanical references: Lilium has two whorls of three tepals, six stamens,
// and one three-lobed stigma. See the sources in README.md.
const PI = Math.PI;
const v = (p) => new THREE.Vector3(...p);
const smooth = (t) => t*t*(3-2*t);
const clamp = THREE.MathUtils.clamp;

export function createBouquet() {
  const bouquet = new THREE.Group();
  const flowers = [];
  const budsInBouquet = [];
  const bendingMeshes = [];
  const ribbonEnds = [];
  const petalTime = {value: 0};
  const petalMotion = {value: 0};
  const stemMaterial = new THREE.MeshStandardMaterial({color:0x40513d, roughness:.95});
  const lightStem = new THREE.MeshStandardMaterial({color:0x71805c, roughness:.96});
  const leafMaterials = [0x40563e,0x526347,0x687453,0x394c3b].map(color => new THREE.MeshStandardMaterial({color,side:THREE.DoubleSide,roughness:.93}));
  const filamentMaterial = new THREE.MeshStandardMaterial({color:0xd4c99d,roughness:.9});
  const antherMaterial = new THREE.MeshStandardMaterial({color:0xc97920,roughness:.85});
  const stigmaMaterial = new THREE.MeshStandardMaterial({color:0xa6a55e,roughness:.9});
  const petalMaterial = new THREE.MeshStandardMaterial({
    color:0xffffff, vertexColors:true, roughness:.76,
    side:THREE.DoubleSide, emissive:0x4c281e, emissiveIntensity:.08,
  });
  // Only the outer ends of the thin tepals flex; their throats stay attached.
  petalMaterial.onBeforeCompile = (shader) => {
    shader.uniforms.petalTime = petalTime;
    shader.uniforms.petalMotion = petalMotion;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float petalTime;\nuniform float petalMotion;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        float tip = smoothstep(0.35, 1.25, length(position.xy));
        float phase = atan(position.y, position.x) * 1.6;
        float breeze = 0.7 * sin(petalTime * 0.50 + phase)
                     + 0.3 * sin(petalTime * 0.77 + phase * 1.5);
        transformed.z += petalMotion * tip * 0.024 * breeze;
      `);
  };

  function addBendingMesh(mesh) {
    const position = mesh.geometry.getAttribute('position');
    position.setUsage(THREE.DynamicDrawUsage);
    bendingMeshes.push({position, rest: position.array.slice()});
    // The light breeze may move the mesh slightly beyond its rest bounds.
    mesh.frustumCulled = false;
    return mesh;
  }

  function tube(group, points, radius, material, segments=24) {
    const curve = new THREE.CatmullRomCurve3(points.map(p => Array.isArray(p) ? v(p) : p));
    const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve,segments,radius,7,false),material);
    if(group === bouquet) addBendingMesh(mesh);
    group.add(mesh);
    return mesh;
  }

  // Each tepal is a continuous curved surface: a narrow throat, an expanding
  // tube, a broad blade and a gently recurved tip. The cross section cups up
  // at the edges; small independent offsets keep the six lobes distinct.
  function tepalGeometry(angle, index, variant, openness) {
    const along=48, across=20, positions=[], colors=[], indices=[];
    const outer = index >= 3;
    const length = (outer ? 1.75 : 1.65) * (1 + .045*Math.sin(index*4.8+variant));
    const broadness = (outer ? .47 : .50) * (1 + .055*Math.cos(index*3.2+variant));
    const baseColor = new THREE.Color(outer ? 0xe7d6d7 : 0xf3e8e3);
    const shadow = new THREE.Color(0x9e908b);
    const throat = new THREE.Color(0xa2aa7a);
    const blush = new THREE.Color(0xd7b3bf);
    for(let i=0;i<=along;i++) {
      const t=i/along;
      const flare=smooth(clamp((t-.13)/.87,0,1));
      const curl=smooth(clamp((t-.69)/.31,0,1));
      const radius=.06 + openness*(.12*t + .91*flare + .30*curl);
      const axial=length*(.93*t - .34*curl);
      const width=broadness*(Math.sin(PI*t)**1.25)*(0.78+0.22*flare);
      const lean=.065*Math.sin(index*2.9+variant)*Math.sin(PI*t)*t;
      for(let j=0;j<=across;j++) {
        const u=j/across*2-1;
        const sideways=u*width+lean;
        const cupping=-.14*Math.pow(Math.abs(u),2)*Math.sin(PI*t);
        const undulate=.028*Math.sin(t*PI*3.2+variant+index)*Math.pow(Math.abs(u),2)*Math.sin(PI*t);
        const x=Math.cos(angle)*radius-Math.sin(angle)*sideways;
        const y=Math.sin(angle)*radius+Math.cos(angle)*sideways;
        positions.push(x,y,axial+cupping+undulate);
        const c=baseColor.clone();
        c.lerp(throat,Math.pow(1-t,3.4)*.50);
        c.lerp(blush,outer*.15+Math.pow(Math.abs(u),2)*.10);
        c.lerp(shadow,Math.pow(Math.abs(u),3)*.10);
        const centralVein=Math.exp(-u*u*45)*.045;
        const fineVeins=(.5+.5*Math.sin(u*42+Math.sin(t*5)*2))*Math.sin(PI*t)*.025;
        c.multiplyScalar(.91+centralVein+fineVeins+.045*Math.sin(t*PI));
        colors.push(c.r,c.g,c.b);
      }
    }
    for(let i=0;i<along;i++) for(let j=0;j<across;j++) {
      const a=i*(across+1)+j,b=a+across+1;
      indices.push(a,b,a+1,b,b+1,a+1);
    }
    const geometry=new THREE.BufferGeometry();
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geometry.setIndex(indices);
    geometry.computeVertexNormals();
    return geometry;
  }

  function addLily(position, aim, scale, variant, openness=1) {
    const flower=new THREE.Group();
    flower.position.copy(v(position));
    flower.userData.restPosition=flower.position.clone();
    flower.scale.setScalar(scale);
    flower.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),v(aim).normalize());
    flower.userData.restQuaternion=flower.quaternion.clone();
    // The outer whorl is offset by 60 degrees relative to the inner whorl.
    for(let i=0;i<6;i++) {
      const angle=(i%3)*PI*2/3+(i>=3?PI/3:0)+.035*Math.sin(variant+i*2);
      flower.add(new THREE.Mesh(tepalGeometry(angle,i,variant,openness),petalMaterial));
    }
    const cup=new THREE.Mesh(new THREE.SphereGeometry(.125,12,8),stigmaMaterial);
    cup.scale.set(1,1,.7); cup.position.z=.12; flower.add(cup);
    // Six pale filaments bow out from the throat, each with a long orange anther.
    for(let i=0;i<6;i++) {
      const a=i*PI/3+.18, spread=.25+.035*(i%2);
      const start=new THREE.Vector3(Math.cos(a)*.045,Math.sin(a)*.045,.13);
      const mid=new THREE.Vector3(Math.cos(a)*spread*.55,Math.sin(a)*spread*.55,.45);
      const end=new THREE.Vector3(Math.cos(a)*spread,Math.sin(a)*spread,.81+.035*Math.sin(i+variant));
      tube(flower,[start,mid,end],.012,filamentMaterial,14);
      const anther=new THREE.Mesh(new THREE.SphereGeometry(1,10,8),antherMaterial);
      anther.scale.set(.027,.073,.025);
      anther.position.copy(end);
      anther.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),new THREE.Vector3(-Math.sin(a),Math.cos(a),.18).normalize());
      flower.add(anther);
    }
    // Single style with a three-lobed tip.
    tube(flower,[[0,0,.14],[.015,.012,.5],[.03,.02,.91]],.015,stigmaMaterial,14);
    for(let i=0;i<3;i++) {
      const a=i*PI*2/3;
      const lobe=new THREE.Mesh(new THREE.SphereGeometry(.034,8,6),stigmaMaterial);
      lobe.position.set(.03+.023*Math.cos(a),.02+.023*Math.sin(a),.91);
      flower.add(lobe);
    }
    bouquet.add(flower); flowers.push(flower);
  }

  function addLeaf(base, tip, width, twist, material) {
    const start=v(base), end=v(tip), delta=end.clone().sub(start);
    const tangent=delta.clone().normalize();
    let sideways=new THREE.Vector3(-tangent.y,tangent.x,0).normalize();
    if(sideways.lengthSq()<.001) sideways.set(1,0,0);
    const normal=new THREE.Vector3().crossVectors(tangent,sideways).normalize();
    const verts=[],idx=[],along=24,across=8;
    for(let i=0;i<=along;i++) {
      const t=i/along, half=width*Math.sin(PI*t)**.85;
      const center=start.clone().lerp(end,t).addScaledVector(normal,.13*Math.sin(PI*t));
      for(let j=0;j<=across;j++) {
        const u=j/across*2-1;
        const p=center.clone().addScaledVector(sideways,half*u).addScaledVector(normal,.08*(1-u*u)*Math.sin(PI*t)+twist*u*t);
        verts.push(p.x,p.y,p.z);
      }
    }
    for(let i=0;i<along;i++) for(let j=0;j<across;j++) {
      const a=i*(across+1)+j,b=a+across+1;idx.push(a,b,a+1,b,b+1,a+1);
    }
    const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));geo.setIndex(idx);geo.computeVertexNormals();
    bouquet.add(addBendingMesh(new THREE.Mesh(geo,material)));
    const mid=start.clone().lerp(end,.52).addScaledVector(normal,.19);
    tube(bouquet,[start,mid,end],.009,lightStem,12);
  }

  function addBud(position,aim,scale) {
    const bud=new THREE.Group();bud.position.copy(v(position));bud.scale.setScalar(scale);
    bud.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),v(aim).normalize());
    bud.userData.restPosition=bud.position.clone();
    bud.userData.restQuaternion=bud.quaternion.clone();
    // Lathe along z creates an elongated pointed closed lily bud.
    const profile=[[.045,0],[.14,.12],[.23,.36],[.21,.62],[.13,.86],[0,1.08]].map(([r,z])=>new THREE.Vector2(r,z));
    const geo=new THREE.LatheGeometry(profile,16,0,2*PI);geo.rotateX(PI/2);
    bud.add(new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:0xc7cbb0,roughness:.9})));
    for(let i=0;i<3;i++) {
      const a=i*2*PI/3;
      tube(bud,[[.04*Math.cos(a),.04*Math.sin(a),.03],[.2*Math.cos(a),.2*Math.sin(a),.35],[.12*Math.cos(a),.12*Math.sin(a),.86]],.008,lightStem,12);
    }
    bouquet.add(bud); budsInBouquet.push(bud);
  }

  const blooms=[
    {p:[-1.05,2.63,-.20],aim:[-.73,.46,.51],s:.95,k:1.1,o:.94},
    {p:[.30,2.65,-.35],aim:[.30,.67,.68],s:.90,k:4.3,o:.94},
    {p:[1.30,1.55,-.55],aim:[.72,.18,.67],s:.88,k:2.8,o:.95},
    {p:[-.65,1.18,.26],aim:[-.12,.10,.98],s:1.03,k:2.1,o:1.02},
    {p:[.86,-.06,.02],aim:[.25,.05,.97],s:1.0,k:3.6,o:1.0},
    {p:[-1.0,-.60,-.10],aim:[-.67,-.04,.74],s:.96,k:5.2,o:.96},
    {p:[.10,-1.45,.18],aim:[.16,-.39,.91],s:.93,k:6.7,o:.98},
  ];
  const bindingY=-3.65;
  // Several individual stems meet at the hand-tied point and extend below it.
  blooms.forEach((f,i)=>{
    const base=[(i-3)*.075,-5.12,-.35+i*.018];
    const knot=[(i-3)*.045,bindingY,-.3+i*.02];
    const shoulder=[f.p[0]*.62,f.p[1]-.95,-.46+i*.035];
    tube(bouquet,[base,knot,shoulder,[f.p[0],f.p[1],f.p[2]-.15]],.027+(i%3)*.004,stemMaterial,40);
  });
  const buds=[
    {p:[-1.86,3.2,-.5],aim:[-.55,.58,.61],s:.59},
    {p:[1.42,3.12,-.6],aim:[.5,.55,.67],s:.58},
    {p:[-1.68,.20,-.58],aim:[-.64,.12,.75],s:.53},
    {p:[1.72,-.96,-.5],aim:[.62,-.1,.78],s:.48},
  ];
  buds.forEach((b,i)=>{
    tube(bouquet,[[(i-1.5)*.06,-4.9,-.5],[(i-1.5)*.06,bindingY,-.5],[b.p[0]*.65,b.p[1]-.8,-.65],b.p],.018,stemMaterial,32);
    addBud(b.p,b.aim,b.s);
  });
  // Leaves attach to the stems and project through the bouquet at varied depths.
  const leaves=[
    [[-.18,-3.2,-.35],[-1.32,-2.02,-.38],.16,.08], [[.12,-3.1,-.38],[1.34,-2.0,-.4],.18,-.08],
    [[-.35,-2.3,-.36],[-1.72,-1.27,-.32],.18,.08], [[.25,-2.2,-.43],[1.67,-1.25,-.4],.18,.06],
    [[-.53,-1.4,-.42],[-1.88,-.32,-.38],.16,-.06], [[.47,-1.5,-.5],[1.79,-.55,-.44],.16,.08],
    [[-.55,-.32,-.5],[-1.76,.55,-.48],.17,.08], [[.45,-.42,-.52],[1.65,.5,-.5],.16,-.04],
    [[-.52,.65,-.5],[-1.64,1.52,-.55],.15,.07], [[.37,.76,-.55],[1.6,1.75,-.58],.15,-.07],
    [[-.7,1.64,-.5],[-1.67,2.34,-.5],.13,.05], [[.57,1.64,-.6],[1.57,2.4,-.65],.13,-.07],
  ];
  leaves.forEach(([base,tip,width,twist],i)=>addLeaf(base,tip,width,twist,leafMaterials[i%leafMaterials.length]));
  blooms.forEach(f=>addLily(f.p,f.aim,f.s,f.k,f.o));

  // A flared paper sleeve wraps the lower stems. The cone is flattened in
  // depth so the open lilies remain in front of its upper edge.
  const paperMaterial=new THREE.MeshStandardMaterial({
    color:0xc8a9a0,roughness:1,side:THREE.DoubleSide,
  });
  const paper=new THREE.Mesh(new THREE.CylinderGeometry(1.72,.07,3.12,48,1,true),paperMaterial);
  paper.position.set(0,-3.12,-.35);
  paper.scale.z=.28;
  paper.name='bouquet-paper-cone';
  bouquet.add(paper);

  // Overlapping triangular sheets and fine folds make the cone read as paper.
  function paperFold(points,color) {
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(points.flat(),3));
    geo.setIndex([0,1,2]);geo.computeVertexNormals();
    const mesh=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color,roughness:1,side:THREE.DoubleSide}));
    bouquet.add(mesh);
  }
  paperFold([[-1.69,-1.58,-.34],[.20,-2.26,.18],[.02,-4.67,-.30]],0xd5bcb0);
  paperFold([[1.69,-1.58,-.34],[-.16,-2.37,.19],[.02,-4.67,-.29]],0xb99391);
  paperFold([[-1.69,-1.58,-.33],[-.42,-2.01,.09],[.02,-4.67,-.28]],0xe0c8b8);

  // A narrow linen ribbon visibly gathers the wrapped bouquet.
  const ribbonMaterial=new THREE.MeshStandardMaterial({color:0x95747a,roughness:1,side:THREE.DoubleSide});
  const band=new THREE.Mesh(new THREE.CylinderGeometry(.64,.61,.27,32,1,true),ribbonMaterial);
  band.position.set(0,bindingY,-.35);band.scale.z=.30; bouquet.add(band);
  const knot=new THREE.Mesh(new THREE.SphereGeometry(.15,12,8),ribbonMaterial);
  knot.scale.set(1,.7,.55);knot.position.set(.04,bindingY+.02,.30);bouquet.add(knot);
  function ribbonTail(points,width,flutter=false) {
    const verts=[],idx=[];
    points.forEach((p,i)=>{verts.push(p[0]-width/2,p[1],p[2],p[0]+width/2,p[1],p[2]);if(i){const a=(i-1)*2;idx.push(a,a+1,a+2,a+1,a+3,a+2);}});
    const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));geo.setIndex(idx);geo.computeVertexNormals();
    const mesh=new THREE.Mesh(geo,ribbonMaterial);
    if(flutter) {
      const position=geo.getAttribute('position');position.setUsage(THREE.DynamicDrawUsage);
      ribbonEnds.push({position,rest:position.array.slice()});mesh.frustumCulled=false;
    }
    bouquet.add(mesh);
  }
  // This front-facing strip sits above the overlapping paper folds.
  ribbonTail([[0,bindingY+.12,.21],[0,bindingY-.12,.21]],1.24);
  ribbonTail([[.06,-3.68,.23],[.26,-4.07,.20],[.22,-4.54,.17]],.16,true);
  ribbonTail([[-.06,-3.68,.23],[-.18,-4.05,.20],[-.12,-4.42,.17]],.13,true);

  const swayAxis = new THREE.Vector3(0,0,1);
  const swayRotation = new THREE.Quaternion();
  const movingHeads = [...flowers,...budsInBouquet];

  // One continuous wind field moves the stems and their attached flower heads.
  // The smooth falloff goes to zero at the ribbon, so the binding stays still.
  function windAt(x, y, time) {
    const h=clamp((y-bindingY)/7.4,0,1.15);
    // Two slow, overlapping waves create a changing breeze instead of a
    // single mechanical loop. The delay increases with height.
    const swell=.80+.20*Math.sin(time*.075+x*.16);
    const sway=swell*(.070*Math.sin(time*.27-y*.30)+.020*Math.sin(time*.53-y*.48+x*.5));
    return sway*h*h;
  }

  function updateWind(time, enabled = true) {
    petalTime.value=time;
    petalMotion.value=enabled ? 1 : 0;
    for(const {position,rest} of bendingMeshes) {
      const array=position.array;
      for(let i=0;i<array.length;i+=3) {
        array[i]=rest[i]+(enabled ? windAt(rest[i],rest[i+1],time) : 0);
        array[i+1]=rest[i+1];
        array[i+2]=rest[i+2];
      }
      position.needsUpdate=true;
    }
    for(const {position,rest} of ribbonEnds) {
      const array=position.array;
      for(let i=0;i<array.length;i+=3) {
        const freedom=clamp((bindingY-rest[i+1])/.9,0,1);
        const drift=enabled ? freedom*freedom*Math.sin(time*.56+rest[i+1]*1.4) : 0;
        array[i]=rest[i]+.04*drift;
        array[i+1]=rest[i+1];
        array[i+2]=rest[i+2]+.012*drift;
      }
      position.needsUpdate=true;
    }
    for(const object of movingHeads) {
      const rest=object.userData.restPosition;
      object.position.copy(rest);
      if(enabled) object.position.x+=windAt(rest.x,rest.y,time);
      // The head turns a moment after the stem, giving the bloom weight.
      const delayed=time-.35;
      const slope=(windAt(rest.x,rest.y+.04,delayed)-windAt(rest.x,rest.y-.04,delayed))/.08;
      const tilt=enabled ? -clamp(slope,-.035,.035) : 0;
      swayRotation.setFromAxisAngle(swayAxis,tilt);
      object.quaternion.copy(object.userData.restQuaternion).premultiply(swayRotation);
    }
  }

  return {group:bouquet,flowers,updateWind};
}
