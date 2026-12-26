"""builds the page from index_original.html (only read): orilla/index.html is the trial copy, and with --live orilla/index_live.html is the one for the real site (own title, no old/new button).
The meshes go out as model/*-mesh.json (base64 lines): plain .bin files are not served to visitors on a public link."""
import json,os,sys,base64
LIVE='--live' in sys.argv
H=os.path.dirname(os.path.abspath(__file__)); t=open(os.path.join(H,'orilla','index_original.html'),encoding='utf-8',newline='').read(); lay=json.load(open(os.path.join(H,'orilla_layout.json')))
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:70]); t=t.replace(a,b)
for k in('condo','kit'):
    d=open(os.path.join(H,'orilla','model',k+'.bin'),'rb').read(); open(os.path.join(H,'orilla','model',k+'-mesh.json'),'w',newline='\n').write('[\n'+',\n'.join('"'+base64.b64encode(d[i:i+49152]).decode()+'"' for i in range(0,len(d),49152))+'\n]\n')
r('<title>Orilla del Mar</title>','<title>'+('Orilla del Mar' if LIVE else 'Orilla del Mar (ทดลองตึกใหม่)')+'</title>')
r("const CACHE='orilla-1',FILES=['./',","const CACHE='orilla-1',FILES=['./','model/condo.json','model/condo-mesh.json',")
if not LIVE: r('<button data-pub="lobby" data-t="lobbyW"></button><button data-pub="roof"','<button id="swap" hidden></button><button data-pub="lobby" data-t="lobbyW"></button><button data-pub="roof"')
# roof walk of the new tower: colliders come from the model itself
solid=[q for q in lay['solid'] if not(q[2]<436 or q[0]>2140 or q[3]<440 or q[1]>1160)]
# furniture footprints for contact shadows: touching pieces become one
bl=[list(q) for q in solid if max(q[2]-q[0],q[3]-q[1])<150 and q[3]<1100]
while True:
    for i in range(len(bl)):
        j=next((j for j in range(i+1,len(bl)) if bl[i][0]-5<bl[j][2] and bl[j][0]-5<bl[i][2] and bl[i][1]-5<bl[j][3] and bl[j][1]-5<bl[i][3] and max(max(bl[i][2],bl[j][2])-min(bl[i][0],bl[j][0]),max(bl[i][3],bl[j][3])-min(bl[i][1],bl[j][1]))<160),None)
        if j: b=bl.pop(j); a=bl[i]; bl[i]=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]; break
    else: break
bl=[b for b in bl if min(b[2]-b[0],b[3]-b[1])>14]; print('blobs',len(bl))
rof=dict(open=True,poly=[[372,440],[2205,440],[2205,1172],[372,1172]],pick=[372,440,2205,1172],walls=[],rails=[[372,440,434,1172],[2142,440,2209,1172],[372,425,2205,442],[372,1108,2205,1176]],
 solid=[[1050,953,1794,1218]]+solid,items=[],rooms=[['pool',1050,850,1794,1218,1357,880,0],['sund',434,810,1050,1110,1012,1013,-40],['lounge',925,442,1700,760,1633,640,-110],['bar',1700,442,1992,760,1702,560,100],['garden',1794,850,2142,1110,1826,866,45]])
r("const P02={poly:","/* roof of the new tower, in the same plan pixels; solids are read off the model */\nconst ROF2="+json.dumps(rof,separators=(',',':')).replace('"open":true','"open":true')+";\nconst P02={poly:")
r("noBal(PG),LOB,ROF})","noBal(PG),LOB,ROF,ROF2})")
r("railM.opacity=show?.66:.2;","railM.opacity=show?.66:tower.on?0:.2;")
r("const pick=inst(sc,BOX,M('#fff')","""/* new tower (the lounge and lobby carry their own warm room light inside the material, so no extra lamps are needed): model/condo-mesh.json holds the building, the planting uses the page's own leaves. The old tower stays until the file has arrived, and for good if it never does */
const oldT=new THREE.Group,newT=new THREE.Group,tower={on:false,ready:false};[...condo.children].forEach(m=>m!==railI&&oldT.add(m));newT.visible=false;condo.add(oldT,newT);
{const keep=sd,a=[cards.length,trunks.length,fronds.length];sd=11;const PL="""+json.dumps(lay['plants'],separators=(',',':'))+""";
 for(const [k,x,y,z] of PL){if(k==='Shrub_Green')clump(x,y+.3,z,.62,.34,9,.62);else if(k==='Shrub_White')clump(x,y+.26,z,.6,.3,8,.55);else if(k==='FanPalm_A')palm(x,z,z>4?3.4:3,y);else if(k==='RoofTree')tree(x,z,.8,y);else{for(let i=0;i<11;i++)fronds.push([x,y+.35,z,.8,.6+(i%4)*.25,.75+(i%3)*.14,i*2.4,-.95+(i%5)*.17])}}
 const e=inst(newT,new THREE.PlaneGeometry(1,1),leafM,cards.slice(a[0]));e.geometry.setAttribute('ctr',new THREE.InstancedBufferAttribute(new Float32Array(cards.slice(a[0]).flatMap(c=>c.slice(8,12))),4));for(let i=a[0];i<cards.length;i++)e.setColorAt(i-a[0],C(cardC[i]));
 inst(newT,new THREE.CylinderGeometry(.12,.2,1,18),TM('grit','#8a7560',.95,.9),trunks.slice(a[1]));inst(newT,frondG,frondM,fronds.slice(a[2]));const pots=PL.filter(p=>p[0].startsWith('BigLeaf'));inst(newT,new THREE.CylinderGeometry(.26,.2,.42,18),M('#d9d4ca'),pots.map(p=>[p[1],p[2]+.21,p[3],1,1,1]));
 wet(bx(newT,poolX({depth:1.65,steps:4,tint:[.3,.6,.66]}),15.83,.99,5.5,2.915,31.93,7.16,false));{const q="""+json.dumps(bl,separators=(",",":"))+""".map(a=>[X((a[0]+a[2])/2),32.535,Z((a[1]+a[3])/2),(a[2]-a[0])/PX*1.25+.35,(a[3]-a[1])/PX*1.25+.35,1,0,-Math.PI/2]);const b=inst(newT,new THREE.PlaneGeometry(1,1),Object.assign(blobM.clone(),{opacity:.62}),q,false);b.receiveShadow=false}pb(newT,PAVE,985,436,2205,1075,.02,.085,false);sd=keep}
const vc=(k,s,o={})=>{const m=new THREE.MeshStandardMaterial({color:'#fff',vertexColors:true,roughness:.85,...o});if(k)TX3(m,k,s);const old=m.onBeforeCompile,key=m.customProgramCacheKey();m.onBeforeCompile=(h,g)=>{old.call(m,h,g);h.uniforms.uGw=PU.uGlow;h.uniforms.uDw=PU.uDay;h.vertexShader='varying vec3 vQ;\\n'+h.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\\nmat4 qm=modelMatrix;\\n#ifdef USE_INSTANCING\\nqm=modelMatrix*instanceMatrix;\\n#endif\\nvQ=(qm*vec4(transformed,1.)).xyz;');
 h.fragmentShader='varying vec3 vQ;uniform float uGw,uDw;float inB(vec3 a,vec3 b){vec3 q=smoothstep(a-.12,a+.12,vQ)*(1.-smoothstep(b-.12,b+.12,vQ));return q.x*q.y*q.z;}\\n'+h.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\\nfloat rm=max(inB(vec3(-7.9,32.4,-6.95),vec3(15.1,35.9,.3)),inB(vec3(-18.,.1,-1.1),vec3(-3.5,7.2,7.)));vec3 fn=normalize(cross(dFdx(vQ),dFdy(vQ)));float up=smoothstep(.5,.9,fn.y);vec2 sp=(fract(vQ.xz/vec2(2.3,2.6))-.5)*vec2(2.3,2.6);float pool=exp(-dot(sp,sp)*1.5),lv=mix(.62,.34+1.15*pool,up);vec3 dc=mix(vec3(dot(diffuseColor.rgb,vec3(.3,.6,.1))),diffuseColor.rgb,.8);totalEmissiveRadiance+=dc*rm*(vec3(1.,.8,.58)*uGw*lv*.8+vec3(1.,.93,.84)*uDw*(.2+.08*pool*up));')};m.customProgramCacheKey=()=>'nt'+key+(k?1:0);return m};
const NM={plaster:vc('stucco',.3,{roughness:.8}),wood:vc('wood',.9,{roughness:.7}),planks:vc('plank',1,{roughness:.6}),soffit:sofM,stone:vc('grit',.6,{roughness:.7}),floor:vc('marb',.45,{roughness:.35}),marble:vc('marb',.9,{roughness:.2}),rug:vc('loop',2.2,{roughness:1}),rope:vc('rope',2.6),fabric:vc('fab',3),paving:vc('grit',.6),
 gloss:vc('',0,{roughness:.2}),metal:vc('',0,{roughness:.42,metalness:.55}),matte:vc('',0),lamp:ledM,glow:ledM,rail:clear,glass:clear,lob:clear,pane:(()=>{const m=deepGlass(2.75,1.5,3.7,3.1),old=m.onBeforeCompile,sw=(s,a,b)=>{if(!s.includes(a))console.warn('glass',a);return s.replace(a,b)};m.onBeforeCompile=h=>{old(h);let f=h.fragmentShader;f=sw(f,'.35+.65*step(.22,r2)','r2<.26?.07:.4+.6*r3');f=sw(f,'mix(vec3(1.,.82,.58),vec3(1.,.9,.74),r1)','mix(vec3(1.,.74,.47),vec3(1.,.89,.72),r1)');f=sw(f,'(.42+.4*lamp)','(.12+.68*lamp)');f=sw(f,'(.05+.62*fr)','(.17+.8*fr)');h.fragmentShader=f};m.customProgramCacheKey=()=>'deepN';GL.push(m);return m})()};NM.matte.side=NM.fabric.side=2;NM.wood.color.setRGB(.98,1.02,.96);NM.planks.color.setRGB(1.5,1.32,1.12);NM.floor.color.setRGB(1,.93,.82);NM.plaster.color.setRGB(.74,.735,.72);{const m=NM.plaster,old=m.onBeforeCompile;m.onBeforeCompile=(h,g)=>{old.call(m,h,g);h.fragmentShader=h.fragmentShader.replace('#include <emissivemap_fragment>','{vec3 wn=normalize(cross(dFdx(vQ),dFdy(vQ)));float a=vQ.x+vQ.z,st=.5+.5*sin(a*5.1+sin(a*1.7)*3.)*sin(a*2.3+1.);diffuseColor.rgb*=mix(1.,.9,st*(1.-abs(wn.y))*smoothstep(.2,1.,fract((vQ.y-4.6)/3.1)));float tp=step(.8,wn.y)*step(35.2,vQ.y);vec2 jt=abs(fract(vQ.xz/2.4)-.5);diffuseColor.rgb*=mix(vec3(1.),vec3(.8,.79,.77)*(1.-.16*step(.492,max(jt.x,jt.y))),tp);}\\n#include <emissivemap_fragment>')};m.customProgramCacheKey=()=>'ntpl'}
leafM.color.set('#c3cfae');frondM.color.set('#c0d2b4');
const setTower=on=>{tower.on=on;oldT.visible=!on;newT.visible=on;L.ROF=on?L.ROF2:tower.rof;swapLabel();paint();shade()};
globalThis.swapLabel=()=>{const b=$('#swap');if(!tower.ready||!b)return;const on=tower.on;b.hidden=false;b.textContent=S.lang==='th'?(on?'ดูตึกเดิม':'ดูตึกใหม่'):on?'Old tower':'New tower'};
tower.rof=L.ROF;if($('#swap'))$('#swap').onclick=()=>{if(!S.walk)setTower(!tower.on)};
const mesh=f=>fetch(f).then(r=>r.ok?r.json():Promise.reject(Error(r.status))).then(l=>{const p=l.map(atob),u=new Uint8Array(p.reduce((n,s)=>n+s.length,0));let k=0;for(const s of p)for(let i=0;i<s.length;i++)u[k++]=s.charCodeAt(i);return u.buffer});
tower.load=Promise.all([fetch('model/condo.json').then(r=>r.ok?r.json():Promise.reject(Error(r.status))),mesh('model/condo-mesh.json')]).then(([j,b])=>{const pad=n=>n+3&~3;
 for(const m of j.meshes){const n=m.nv,g=new THREE.BufferGeometry;let at=m.at;const q=new Uint16Array(b,at,n*3);at+=pad(n*6);const nr=new Int8Array(b,at,n*3);at+=pad(n*3);const cl=new Uint8Array(b,at,n*3);at+=pad(n*3);const lx=new Uint8Array(b,at,n);at+=pad(n);
  const P=new Float32Array(n*3),N=new Float32Array(n*3),K=new Float32Array(n*3);for(let i=0;i<n*3;i++){P[i]=m.lo[i%3]+q[i]/65535*m.sp[i%3];N[i]=nr[i]/127;K[i]=(cl[i]/255)**2}
  for(const [k,a,s] of[['position',P,3],['normal',N,3],['color',K,3],['lax',Float32Array.from(lx),1]])g.setAttribute(k,new THREE.BufferAttribute(a,s));g.setIndex(new THREE.BufferAttribute(new Uint32Array(b,at,m.nt*3),1));
  const mt=NM[m.mat]||NM.matte,o=m.inst?new THREE.InstancedMesh(g,mt,m.inst.length):new THREE.Mesh(g,mt);m.inst?.forEach((e,i)=>o.setMatrixAt(i,new THREE.Matrix4().fromArray(e)));o.castShadow=!mt.transparent;o.receiveShadow=true;o.name=m.name+':'+m.mat;newT.add(o)}
 tower.ready=true;const go=()=>S.walk?setTimeout(go,500):setTower(true);go()}).catch(e=>console.warn('new tower:',e.message));
const pick=inst(sc,BOX,M('#fff')""")
r(" $$('[data-mode]').forEach(e=>"," globalThis.swapLabel?.();$$('[data-mode]').forEach(e=>")
r("window.__t={MN,","window.__t={tower,setTower,oldT,newT,NM,MN,")
# picture: calmer wind close to the camera, natural greens
r("+(vec2(nn(w*2.6+t*1.3),nn(w*2.6-t*1.1))-.5)*.07;",";vec2 o2=(vec2(nn(w*2.6+t*1.3),nn(w*2.6-t*1.1))-.5)*.07;")
r("o*=1.5*F.z*F.x/z;o=clamp(o,-9.,9.)/Q;","o*=1.5*F.z*F.x/z;o2*=1.5*F.z*F.x/z;o=(clamp(o,-5.,5.)+clamp(o2,-.8,.8))*smoothstep(1.8,7.,z)/Q;")
r("LAWN=TM('grass','#93a35a'","LAWN=TM('grass','#66794a'")
r("sheet(TM('grass','#a3ae68'","sheet(TM('grass','#6f7f54'")
# ---- people, cars and neighbouring buildings from Blender (model/kit.*); the page's own ones stay as the fallback and for the old tower
r("'model/condo-mesh.json',","'model/condo-mesh.json','model/kit.json','model/kit-mesh.json',")
r("q=inst(site,BOX,cityM,bend(all),true),p=['#f1ece3','#e2e0db','#eadfce','#dfe2e4','#f4efe6'];all.forEach((_,i)=>q.setColorAt(i,C(p[i%5])));",
  "p=['#f1ece3','#e2e0db','#eadfce','#dfe2e4','#f4efe6'],isN=(t,i)=>i>=town.length||Math.hypot(t[0],t[2])<165,qs=[0,1].map(k=>{const ix=all.map((_,i)=>i).filter(i=>isN(all[i],i)==!!k),q=inst(site,BOX,cityM,bend(ix.map(i=>all[i])),true);ix.forEach((i,j)=>q.setColorAt(j,C(p[i%5])));return q});KIT.old.push(qs[1]);KIT.near=bend(town.filter(isN));KIT.villas=bend(hs.map(([s,o,w])=>[s,0,o,w,6.4,9]));")
r("inst(site,BOX,TM('grit','#b9b4aa',.9,.4),bend(town.flatMap(t=>","for(const k of[0,1])KIT.roof(k,inst(site,BOX,TM('grit','#b9b4aa',.9,.4),bend(town.filter((t,i)=>isN(t,i)==!!k).flatMap(t=>")
r("[t[0]+t[3]*.2,t[4]+1.2,t[2],t[3]*.3,2.2,t[5]*.4]])));","[t[0]+t[3]*.2,t[4]+1.2,t[2],t[3]*.3,2.2,t[5]*.4]]))));")
r("inst(site,hip,TM('plank','#8c7264',.95,.7),bend(hs.map(([s,o,w])=>[s,7.4,o,w+1.6,2.5,10.6])));","KIT.roof(1,inst(site,hip,TM('plank','#8c7264',.95,.7),bend(hs.map(([s,o,w])=>[s,7.4,o,w+1.6,2.5,10.6]))));")
r("const cityM=(()=>","const KIT={roof(k,q){if(k){q.isCity=true;KIT.old.push(q)}},old:[],now:[],on:false,ready:false};\nconst cityM=(()=>")
r("carMat().forEach((m,i)=>{const q=inst(site,CAR[i],m,pk,i<2);","KIT.pk=pk;carMat().forEach((m,i)=>{const q=inst(site,CAR[i],m,pk,i<2);KIT.old.push(q);")
r("sh.layers.set(1);sh.frustumCulled=false;ms.push(sh);","sh.layers.set(1);sh.frustumCulled=false;KIT.old.push(...ms);KIT.nCar=list.length;ms.push(sh);")
r("o.updateMatrix();ms.forEach((q,k)=>{if(k===3)","o.updateMatrix();if(KIT.on)KIT.car(i,o.matrix);ms.forEach((q,k)=>{if(k===3)")
r("ms.forEach(q=>q.instanceMatrix.needsUpdate=true)};run(0);","ms.forEach(q=>q.instanceMatrix.needsUpdate=true);if(KIT.on)KIT.sent()};run(0);")
r("const g2=new THREE.PlaneGeometry(1,1);g2.rotateX(-Math.PI/2);g2.translate(.36,0,0);","KIT.old.push(q);KIT.nFolk=L.length;const g2=new THREE.PlaneGeometry(1,1);g2.rotateX(-Math.PI/2);g2.translate(.36,0,0);")
r("ph.setXY(i,p[3]+Math.abs(p[2])*t*4.6,p[2]?1:0);","ph.setXY(i,p[3]+Math.abs(p[2])*t*4.6,p[2]?1:0);if(KIT.on)KIT.folk(i,ob.matrix,p[3]+Math.abs(p[2])*t*4.6,p[2]?1:0);")
r("oldT.visible=!on;newT.visible=on;","oldT.visible=!on;newT.visible=on;KIT.set?.(on);")
r("const pick=inst(sc,BOX,M('#fff')","""/* people walk with hips, knees, shoulders and elbows; cars take their paint per car; buildings are matched by size and stretched slightly to the plot */
{const JS="""+"""String.raw`mat3 rz(float a){float c=cos(a),s=sin(a);return mat3(c,s,0.,-s,c,0.,0.,0.,1.);}
void walk(inout vec3 p,inout vec3 n){vec4 w=rig*255.;float L=(w.x-128.)/127.,A=(w.z-128.)/127.,f=gait.x,g=gait.y;if(abs(L)<.01)L=0.;if(abs(A)<.01)A=0.;
 if(w.x<120.||w.x>136.){float s=sign(L),q=f*1.+(s>0.?0.:3.14159),kn=(.06+g*(.12+.85*pow(max(0.,cos(q-.25)),1.5)))*w.y/255.;mat3 R=rz(-kn);p=R*(p-vec3(0.,.50,0.))+vec3(0.,.50,0.);n=R*n;R=rz(g*(.40*sin(q)+.05)*abs(L));p=R*(p-vec3(0.,.925,0.))+vec3(0.,.925,0.);n=R*n;}
 else if(w.z<120.||w.z>136.){float s=sign(A),q=f+(s>0.?3.14159:0.);mat3 R=rz((.12+g*(.16+.12*sin(q)))*w.w/255.);p=R*(p-vec3(0.,1.145,0.))+vec3(0.,1.145,0.);n=R*n;R=rz(g*.30*sin(q)*abs(A));p=R*(p-vec3(0.,1.42,0.))+vec3(0.,1.42,0.);n=R*n;p.z-=-s*0.;p.z+=s*.035*smoothstep(1.4,.9,p.y)*abs(A);}
 p.y-=g*.066*(1.-abs(cos(f)));}`;
 const folkM=mv((()=>{const m=new THREE.MeshStandardMaterial({color:'#fff',vertexColors:true,roughness:.8});m.onBeforeCompile=h=>{h.vertexShader='attribute vec4 rig;attribute vec2 gait;\\n'+JS+'\\n'+h.vertexShader.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\\nvec3 wp=position;walk(wp,objectNormal);').replace('#include <begin_vertex>','#include <begin_vertex>\\ntransformed=wp;')};m.customProgramCacheKey=()=>'folkN';return m})());
 const cars=mvd=>{const [p,t]=carMat(false),l=new THREE.MeshStandardMaterial({color:'#fff',vertexColors:true,roughness:.12,emissive:'#fff',emissiveIntensity:.0});p.roughness=.2;p.metalness=.3;t.roughness=.22;t.metalness=.25;const a={paint:p,trim:t,lamp:l};if(mvd)for(const k in a)a[k]=mv(a[k]);return a};
 const wallM=TX3(new THREE.MeshStandardMaterial({color:'#fff',vertexColors:true,roughness:.88}),'stucco',.22);
 const winM=(()=>{const m=new THREE.MeshStandardMaterial({color:'#fff',vertexColors:true,roughness:.08,envMapIntensity:1.1});m.onBeforeCompile=h=>{h.uniforms.uGl=PU.uGlow;h.uniforms.uDy=PU.uDay;h.vertexShader='attribute float lax;flat varying float vR;\\n'+h.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nvR=fract(sin(lax*12.9898'+'\\n#ifdef USE_INSTANCING\\n+instanceMatrix[3].x*.37+instanceMatrix[3].z*.71\\n#endif\\n)*43758.5453);');h.fragmentShader='flat varying float vR;uniform float uGl,uDy;\\n'+h.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\\ndiffuseColor.rgb=mix(diffuseColor.rgb*1.4,vec3(.42,.39,.34),step(.7,vR)*.8);').replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\\ntotalEmissiveRadiance+=mix(vec3(1.,.7,.38),vec3(1.,.86,.64),fract(vR*7.))*step(.52,fract(vR*13.))*uGl*(.3+.4*fract(vR*31.));')};m.customProgramCacheKey=()=>'winN';return m})();
 KIT.load=Promise.all([fetch('model/kit.json').then(r=>r.ok?r.json():Promise.reject(Error(r.status))),mesh('model/kit-mesh.json')]).then(([j,b])=>{const pad=n=>n+3&~3,G={};
  for(const m of j.meshes){const n=m.nv,g=new THREE.BufferGeometry;let at=m.at;const q=new Uint16Array(b,at,n*3);at+=pad(n*6);const nr=new Int8Array(b,at,n*3);at+=pad(n*3);const cl=new Uint8Array(b,at,n*3);at+=pad(n*3);const lx=new Uint8Array(b,at,n);at+=pad(n);const ix=new Uint32Array(b,at,m.nt*3);at+=m.nt*12;
   const P=new Float32Array(n*3),K=new Float32Array(n*3);for(let i=0;i<n*3;i++){P[i]=m.lo[i%3]+q[i]/65535*m.sp[i%3];K[i]=(cl[i]/255)**2}
   g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(Float32Array.from(nr,v=>v/127),3));g.setAttribute('color',new THREE.BufferAttribute(K,3));g.setAttribute('lax',new THREE.BufferAttribute(Float32Array.from(lx),1));if(m.rig)g.setAttribute('rig',new THREE.BufferAttribute(new Uint8Array(b,at,n*4),4,true));g.setIndex(new THREE.BufferAttribute(ix,1));(G[m.name]??={})[m.mat]=g;if(m.dim)G[m.name].dim=m.dim}
  const grp=new THREE.Group;grp.visible=false;site.add(grp);KIT.now.push(grp);const zero=n=>Array.from({length:n},()=>[0,-50,0,1,1,1]),move=q=>{q.layers.set(1);q.frustumCulled=false;return q},tint=(q,f)=>{for(let i=0;i<q.count;i++)q.setColorAt(i,C(f(i)))};
  /* people */
  const NV=12,who=i=>[i*5%NV,i/NV|0],F=Array.from({length:NV},(_,v)=>{const n=Math.ceil(KIT.nFolk/NV),g=G['person'+v].folk,a=new THREE.InstancedBufferAttribute(new Float32Array(n*2),2);g.setAttribute('gait',a);return[move(inst(grp,g,folkM,zero(n),false)),a]});
  KIT.folk=(i,m,f,k)=>{const [v,j]=who(i),[q,a]=F[v];q.setMatrixAt(j,m);a.setXY(j,f,k);a.needsUpdate=q.instanceMatrix.needsUpdate=true};
  /* cars */
  const KD=['sedan','suv','hatch','sedan','pickup','suv','hatch'],kind=i=>KD[i*3%7],mm=cars(true),slot=[],cnt={},CQ={};for(let i=0;i<KIT.nCar;i++){const k=kind(i);slot.push([k,cnt[k]=(cnt[k]??-1)+1])}
  for(const k in cnt){CQ[k]=['paint','trim','lamp'].map(p=>move(inst(grp,G[k][p],mm[p],zero(cnt[k]+1),false)))}slot.forEach(([k,j],i)=>CQ[k][0].setColorAt(j,C(PAINT[(i*4+2)%9])));
  KIT.car=(i,m)=>{const [k,j]=slot[i];for(const q of CQ[k])q.setMatrixAt(j,m)};KIT.sent=()=>{for(const k in CQ)for(const q of CQ[k])q.instanceMatrix.needsUpdate=true};
  const ms=cars(false);for(const k of new Set(KD)){const l=KIT.pk.map((a,i)=>[a,i]).filter(([,i])=>KD[(i*2+1)%7]===k);if(l.length)['paint','trim','lamp'].forEach((p,z)=>{const q=inst(grp,G[k][p],ms[p],l.map(a=>a[0]),z<2);if(!z)l.forEach(([,i],j)=>q.setColorAt(j,C(PAINT[(i*2+1)%9])))})}
  /* buildings: phones keep the lighter ones the page draws itself */
  const small=(navigator.maxTouchPoints||0)>1&&Math.min(innerWidth,innerHeight)<900,city=new THREE.Group;KIT.small=small;if(!small){city.visible=false;site.add(city);KIT.now.push(city);
   const put=(names,list)=>{const by={};list.forEach((a,i)=>{const r=names.map(n=>{const d=G[n].dim;return[Math.abs(Math.log(a[4]/d[1]))*1.5+Math.abs(Math.log(a[3]/d[0]))+((i*7+n.charCodeAt(5))%5)*.05,n]}).sort((x,y)=>x[0]-y[0])[0][1],d=G[r].dim;(by[r]??=[]).push([[a[0],-.1,a[2],a[3]/d[0],a[4]/d[1],a[5]/d[2],a[6]],i])});
    for(const n in by)for(const p of['wall','win']){const q=inst(city,G[n][p],p==='wall'?wallM:winM,by[n].map(a=>a[0]),p==='wall');if(p==='wall')by[n].forEach(([,i],j)=>q.setColorAt(j,C(['#ffffff','#f6efe2','#e9eef0','#fff4e4','#efe6dc','#f3f6f2'][i%6]).multiplyScalar(1.22)))}};
   put(Object.keys(G).filter(n=>n.startsWith('block')),KIT.near);put(Object.keys(G).filter(n=>n.startsWith('villa')),KIT.villas)}
  KIT.set=on=>{KIT.on=on;for(const q of KIT.now)q.visible=on;for(const q of KIT.old)if(q)q.visible=!on||small&&q.parent===site&&KIT.oldCity.has(q);traffic.run(0);walkers.run(0);shade()};KIT.oldCity=new Set(KIT.old.filter(q=>q&&(q.material===cityM||q.isCity)));KIT.ready=true;const go=()=>S.walk?setTimeout(go,500):KIT.set(tower.on);go()}).catch(e=>console.warn('kit:',e.message))}
const pick=inst(sc,BOX,M('#fff')""")
r("window.__t={tower,","window.__t={KIT,tower,")
# sound: orilla/sound.js (own file, no audio assets)
r('</script>\n</body>','</script>\n<script src="sound.js"></script>\n</body>')
r("FILES=['./',","FILES=['./','sound.js',...['music','waves','wind','water','birds','night'].map(k=>`snd/${k}.mp3`),")
r('let scene3=null;','window.__app={S,L};let scene3=null;')
# ---- rooms: wall colour stays inside, painted and tiled walls, light probes, furniture from Blender (model/furn.*, made by export_furn.py)
r("stucco:()=>base(","paint:()=>big('#f4f4f4',512,512,(g,w,h)=>{blots(g,w,h,30,.008);grain(g,w,h,26000,.05)}),\n stucco:()=>base(")
r("loop:.005,stucco:.0016","loop:.005,paint:.0005,stucco:.0016")
r("const WOOD='#a3805f';Object.assign(KT,Object.fromEntries([...['#a3805f',","const WOOD='#84705f';Object.assign(KT,Object.fromEntries([...['#84705f','#a3805f',")
r("PLK=()=>TM('plank','#bd9669',.6,1)","PLK=()=>TM('plank','#ada091',.6,1)")
r("washM.opacity=.36+on*.4;","washM.opacity=.2+on*.2;")
r("const wallM=TX3(new THREE.MeshStandardMaterial({color:WALLC.wht,roughness:.95}),'stucco',.5,true);wallM.envMapIntensity=.45,lampM","""/* the chosen colour goes only on faces that look into a room of the home. Bathrooms are tiled; balcony and outer faces keep the facade's render */
const WU={c:{value:C(WALLC.wht)},b:{value:new THREE.Vector4(0,0,1,1)},m:{value:(()=>{const x=new THREE.DataTexture(new Uint8Array(256*256*4),256,256);x.needsUpdate=true;return x})()}};
const wallM=TX3(new THREE.MeshStandardMaterial({color:'#fff',roughness:.82}),'paint',.8,true);wallM.envMapIntensity=.8;wallM.shadowSide=THREE.FrontSide;M('#f7f6f3').shadowSide=THREE.FrontSide;
{const old=wallM.onBeforeCompile;wallM.onBeforeCompile=(h,g)=>{old.call(wallM,h,g);h.uniforms.wC=WU.c;h.uniforms.wB=WU.b;h.uniforms.wM=WU.m;h.uniforms.tM={value:txc.marb??(txc.marb=TXS.marb())};
 h.fragmentShader='uniform vec3 wC;uniform vec4 wB;uniform sampler2D wM,tM;float wet=0.;\\n'+h.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 {vec3 fn=normalize(vWn);vec2 q=vWp.xz+fn.xz*.2;float kd=texture2D(wM,(q-wB.xy)/wB.zw).r,in1=step(.25,kd);wet=step(.75,kd);
 vec3 c=vec3(.71,.655,.57);c=mix(c,wC,in1);{vec2 u=vec2(abs(fn.x)>abs(fn.z)?vWp.z:vWp.x,vWp.y-y0),n=u/vec2(.6,.3),e=abs(fract(n)-.5)*vec2(.6,.3),w=max(fwidth(u),vec2(.0004));vec2 id=floor(n);float g=max(smoothstep(.3-.0016-w.x,.3-.0004,e.x),smoothstep(.15-.0016-w.y,.15-.0004,e.y));
  vec3 t0;vec3 m=texture2D(tM,u*.45+fract(id*vec2(.37,.61))).rgb;t0=mix(vec3(.70,.65,.58)*mix(vec3(1.),m*m,.5)*(.96+.06*fract(dot(id,vec2(.713,.337)))),vec3(.42,.39,.35),g*.8);c=mix(c,t0,wet);}
 diffuseColor.rgb*=c;}`).replace('#include <metalnessmap_fragment>','roughnessFactor=mix(roughnessFactor,.2,wet);\\n#include <metalnessmap_fragment>')};wallM.customProgramCacheKey=()=>'wall'}
/* a small map of the home, seen from above: 0 outside, .5 room, 1 bathroom */
const wallRooms=l=>{const f=l.floors,x0=Math.min(...f.map(a=>a[1]))-.5,z0=Math.min(...f.map(a=>a[2]))-.5,sx=Math.max(...f.map(a=>a[1]+a[3]))+.5-x0,sz=Math.max(...f.map(a=>a[2]+a[4]))+.5-z0,D=WU.m.value.image.data;D.fill(0);WU.b.value.set(x0,z0,sx,sz);for(const wet of[0,1])for(const [k,x,z,w,d] of f){if(k.startsWith('bal')||(!k&&w<1.3&&d>4)||k.startsWith('bath')!==!!wet)continue;for(let j=Math.ceil((z-z0)/sz*256-.5);(j+.5)*sz/256<z+d-z0;j++)for(let i=Math.ceil((x-x0)/sx*256-.5);(i+.5)*sx/256<x+w-x0;i++)D[(j*256+i)*4]=wet?255:128}WU.m.value.needsUpdate=true};
const lampM""")
r("wallM.color.set(WALLC[S.wall]);","WU.c.value.set(L[S.walk.k].H?WALLC.wht:WALLC[S.wall]);")
r("g.ceil=new THREE.Group;g.caps=new THREE.Group;g.add(g.ceil,g.caps);const drape","wallRooms(l);g.ceil=new THREE.Group;g.caps=new THREE.Group;g.add(g.ceil,g.caps);const drape")
r("m=wet?M('#c5ccd0',.35)","m=wet?TM('marb','#a89d8f',.3,.55)")
r("a.setXY(i,a.getX(i)*w,a.getY(i)*d);p.rotation.x=-Math.PI/2;p.position.set(x+w/2,out?-.02:.002,z+d/2);","a.setXY(i,a.getX(i)*w,a.getY(i)*d);p.geometry.translate(x+w/2,-z-d/2,0);p.rotation.x=-Math.PI/2;p.position.set(0,out?-.02:.002,0);")
r("oak:new THREE.MeshStandardMaterial({map:plank('#e2bf90','#cba476'),roughness:.42}),wal:new THREE.MeshStandardMaterial({map:plank('#7d543a','#5a3a28'),roughness:.38})","oak:TM('plank','#c2b4a1',.5,.8),wal:TM('plank','#66503f',.46,.8)")
r("for(const s of q.solid){seg(q,s[0],s[1],0,H,wallM);","const wa=q.alongX?w[0]:w[1],wb=q.alongX?w[2]:w[3];for(const s of q.solid){seg(q,s[0]-(s[0]===wa?.06:0),s[1]+(s[1]===wb?.06:0),0,H,wallM);")
r("tray=w>2.4&&d>2.4,","tray=w>2.4&&d>2.4&&!k.startsWith('bath'),")
r("TV" if False else "bx(g,M('#262b33',.3),W*.86,W*.48,.04,0,1.15,-D/2+.05)","bx(g,M('#15171b',.12),W*.86,W*.48,.03,0,1.15,-D/2+.055);bx(g,M('#0b0c0e',.6),W*.86+.012,W*.48+.012,.02,0,1.15,-D/2+.045);for(const s of[-1,0,1])bx(g,DK,.004,.36,.004,s*W/3+W/6*(s?0:0),.3,D/2+.001,false);bx(g,DK,W-.02,.012,.004,0,.43,D/2+.001,false)")
r("const sheer=new THREE","""/* furniture modelled in Blender; the page's own simple pieces stay as the fallback */
const FK={load:null},F0={...F};
{const fm=(k,s,o)=>{const m=new THREE.MeshStandardMaterial({color:'#fff',vertexColors:true,roughness:.9,...o});return k?TX3(m,k,s):m},MT={fab:fm('fab',4.5),wood:fm('wood',1.1,{roughness:.5}),marb:fm('marb',.8,{roughness:.16}),metal:fm('',0,{roughness:.26,metalness:.85}),cer:fm('',0,{roughness:.13}),lamp:lampM,mirror:fm('',0,{roughness:.02,metalness:1}),water:fm('',0,{roughness:.03}),steel:fm('',0,{roughness:.4,metalness:.55}),leaf:fm('',0,{roughness:.42})};MT.fab.color.setScalar(1.22);MT.wood.color.setScalar(1.15);
 const at=(g,n,W,D,x=0,z=0,ry=0,y=0,k=1)=>{const a=FK[n],o=new THREE.Group;for(const [q,m] of a.p){const e=new THREE.Mesh(q,m);e.castShadow=m!==MT.mirror&&m!==MT.lamp;e.receiveShadow=true;o.add(e)}o.scale.set(W/a.w,k,D/a.d);o.position.set(x,y,z);o.rotation.y=ry;g.add(o)};
 const use=(n,f)=>{F[n]=(g,W,D)=>FK.on?f(g,W,D):F0[n](g,W,D)};
 use('sofa',(g,W,D)=>at(g,W>2.4?'sofa3':'sofa2',W,D));for(const n of['arm','stool','tub','wc','lng'])use(n,(g,W,D)=>at(g,n,W,D));
 use('basin',(g,W,D)=>at(g,'basin',W,D));use('coffee',(g,W,D)=>{if(W>1.2){at(g,'coffee',D*.62,W*.62,-W*.12,0,Math.PI/2)}else at(g,'coffee',W,D)});
 use('bed',(g,W,D)=>{const w2=W/2+.52,B=-D/2,br=M('#b08d57',.3,{metalness:.8});bx(g,PLK(),2*w2,1.12,.05,0,.6,B+.025);bx(g,coveM,2*w2,.012,.025,0,1.168,B+.03,false);for(const s of[-1,1]){for(let i=0;i<6;i++)bx(g,WOOD,.035,1.42,.035,s*(w2-.02-i*.07),1.89,B+.03);round(g,br,.02,.02,.08,s*(w2-.2),1.52,B+.1);round(g,lampM,.03,.03,.28,s*(w2-.2),1.53,B+.12);
  bx(g,WOOD,.42,.17,.36,s*(W/2+.28),.42,B+.23);bx(g,DK,.40,.006,.004,s*(W/2+.28),.42,B+.412,false);bx(g,MRB(),.44,.02,.38,s*(W/2+.28),.515,B+.23);round(g,'#8d7a66',.05,.075,.17,s*(W/2+.3),.61,B+.2);round(g,br,.008,.008,.08,s*(W/2+.3),.73,B+.2);round(g,sheer,.085,.125,.17,s*(W/2+.3),.84,B+.2)}at(g,'bed',W,D-.05,0,.03)});
 use('din',(g,W,D)=>{const tw=W-.7,td=D-.62;rb(g,MRB(),tw,.035,td,0,.742,0,.014);rb(g,WOOD,tw-.16,.05,td-.16,0,.70,0,.01);for(const a of[-1,1]){const q=round(g,WOOD,.11,.20,.68,a*tw*.27,.34,0);q.scale.z=1.35}for(let i=0;i<3;i++){const x=(i-1)*tw/3.05;at(g,'chair',.45,.47,x,-td/2-.06,0);at(g,'chair',.45,.47,x,td/2+.06,Math.PI);for(const s of[-1,1])at(g,'plate',.27,.27,x,s*(td/2-.17),s>0?0:Math.PI,.759)}at(g,'chair',.45,.47,-tw/2-.08,0,Math.PI/2);at(g,'chair',.45,.47,tw/2+.08,0,-Math.PI/2);at(g,'bowl',.34,.34,0,0,.4,.76)});
 /* fitted kitchen: separate doors with shadow gaps, oven, hob, sink and tap */
 use('kit',(g,W,D)=>{const n=Math.max(2,Math.round(W/.55)),c=W/n,BK='#241f1b',ST=M('#a9adb0',.3,{metalness:.85}),bl=M('#101113',.08);bx(g,BK,W-.04,.80,D-.06,0,.46,-.03);bx(g,DK,W-.04,.09,D-.12,0,.045,-.05);bx(g,MRB(),W+.01,.03,D+.01,0,.895,0);bx(g,MRB(),W,.62,.015,0,1.22,-D/2+.008);bx(g,BK,W-.04,.74,.32,0,1.90,-D/2+.16);for(const a of[-1,1]){bx(g,WOOD,.02,.745,.342,a*(W/2-.01),1.90,-D/2+.171);bx(g,WOOD,.02,.80,D-.03,a*(W/2-.01),.46,-.015)}bx(g,WOOD,W,.018,.345,0,1.522,-D/2+.172);bx(g,WOOD,W,.014,.342,0,2.278,-D/2+.171);
  for(let i=0;i<n;i++){const x=-W/2+(i+.5)*c,ov=i===n-1&&W>1.05;if(ov){bx(g,bl,c-.008,.56,.022,x,.47,D/2-.042);bx(g,ST,c-.10,.016,.018,x,.70,D/2-.012);bx(g,WOOD,c-.008,.10,.022,x,.125,D/2-.042);bx(g,ST,c-.008,.07,.022,x,.795,D/2-.042)}else{bx(g,WOOD,c-.005,.50,.022,x,.335,D/2-.042);bx(g,WOOD,c-.005,.22,.022,x,.705,D/2-.042)}bx(g,WOOD,c-.008,.735,.02,x,1.90,-D/2+.332)}
  bx(g,bl,.54,.008,.44,W/2-c/2-.02,.914,0);for(const [a,b,r] of[[-.12,-.09,.085],[.13,-.08,.065],[-.12,.11,.065],[.13,.10,.085]]){const q=round(g,M('#34363a',.4),r,r,.002,W/2-c/2-.02+a,.919,b);q.castShadow=false}
  const sx=-W/2+c*.6;bx(g,ST,.44,.004,.36,sx,.912,.01,false);bx(g,M('#4b4e51',.35,{metalness:.8}),.40,.004,.32,sx,.915,.01,false);round(g,ST,.012,.012,.26,sx,1.04,-D*.36);const tp=new THREE.Mesh(new THREE.TorusGeometry(.07,.010,10,20,Math.PI),ST);tp.rotation.y=Math.PI/2;tp.position.set(sx,1.17,-D*.36+.07);tp.castShadow=true;g.add(tp);round(g,ST,.010,.010,.05,sx,1.147,-D*.36+.14);
  round(g,'#6e5a48',.055,.05,.15,0,.985,-D*.30);for(const [a,b] of[[-.02,.1],[.02,-.1],[0,.03]]){const q=round(g,WOOD,.006,.006,.22,a,1.12,-D*.30);q.rotation.z=b}bx(g,lampM,W-.1,.008,.02,0,1.508,-D/2+.27,false)});
 for(const n of['fridge','wash','plant'])use(n,(g,W,D)=>at(g,n,W,D));
 use('desk',(g,W,D)=>{at(g,'desk',W,D);at(g,'chair',.5,.52,-.05,D/2+.12,Math.PI)});use('tv',(g,W,D)=>{F0.tv(g,W,D);rb(g,'#1b1c1f',W*.42,.055,.075,0,.53,D*.12,.02);at(g,'decor',.36,.16,W*.36,D*.1,0,.5)});
 use('ward',(g,W,D)=>{const n=Math.max(2,Math.round(W/.55)),c=W/n,w='#cbb79c',br=M('#6f5a3c',.35,{metalness:.8});bx(g,'#1d1a17',W-.03,2.22,D-.05,0,1.2,-.02);bx(g,DK,W-.04,.08,D-.08,0,.04,-.03);for(const a of[-1,1])bx(g,w,.02,2.24,D-.004,a*(W/2-.01),1.2,0);bx(g,w,W,.02,D-.004,0,2.32,0);for(let i=0;i<n;i++){const x=-W/2+(i+.5)*c,e=n%2&&i===n-1?-1:i%2?-1:1;bx(g,w,c-.007-(i%n?0:.018)-(i===n-1?.018:0),2.205,.022,x+(i?0:.009)-(i===n-1?.009:0),1.2,D/2-.014);if(i)bx(g,'#1d1a17',.008,2.205,.022,x-c/2,1.2,D/2-.0155,false);bx(g,br,.012,.95,.02,x+e*(c/2-.035),1.15,D/2+.008,false)}});
 use('shower',(g,W,D)=>{const br=M('#b08d57',.3,{metalness:.8});bx(g,TM('marb','#b9ae9f',.35,.9),W,.05,D,0,.03,0);bx(g,DK,Math.min(.6,W-.2),.004,.05,0,.057,-D/2+.14,false);bx(g,clear,W-.04,1.98,.012,0,1.05,D/2-.02,false).receiveShadow=false;for(const a of[-1,1])bx(g,br,.02,2,.024,a*(W/2-.012),1.05,D/2-.02);bx(g,br,W,.02,.024,0,2.05,D/2-.02);bx(g,br,W,.014,.024,0,.062,D/2-.02);
  bx(g,br,.022,1.15,.022,0,1.62,-D/2+.04);bx(g,br,.022,.022,.34,0,2.19,-D/2+.2);bx(g,br,.24,.014,.24,0,2.165,-D/2+.34);bx(g,br,.30,.05,.05,0,1.05,-D/2+.045);round(g,br,.018,.024,.16,.10,1.55,-D/2+.09).rotation.x=-.5;bx(g,'#a89d8f',.28,.02,.10,W/2-.2,1.12,-D/2+.06);for(const [i,c] of[[0,'#5d4a38'],[1,'#e9e4da'],[2,'#6f7a70']])round(g,c,.024,.026,.15-.02*i,W/2-.28+i*.075,1.205-.01*i,-D/2+.06)});
 use('ctr',(g,W,D)=>{F0.ctr(g,W,D);at(g,'bowl',.3,.3,-W*.28,0,0,.9)});use('isl',(g,W,D)=>{F0.isl(g,W,D);at(g,'bowl',.32,.32,-W*.1,0,0,.95)});
 FK.load=Promise.all([fetch('model/furn.json').then(r=>r.ok?r.json():Promise.reject(Error(r.status))),mesh('model/furn-mesh.json')]).then(([j,b])=>{const pad=n=>n+3&~3;for(const m of j.meshes){const n=m.nv,g=new THREE.BufferGeometry;let k=m.at;const q=new Uint16Array(b,k,n*3);k+=pad(n*6);const nr=new Int8Array(b,k,n*3);k+=pad(n*3);const cl=new Uint8Array(b,k,n*3);k+=pad(n*3);const lx=new Uint8Array(b,k,n);k+=pad(n);const Q=new Float32Array(n*3),K=new Float32Array(n*3);for(let i=0;i<n*3;i++){Q[i]=m.lo[i%3]+q[i]/65535*m.sp[i%3];K[i]=(cl[i]/255)**2}
   for(const [a,v,s] of[['position',Q,3],['normal',Float32Array.from(nr,v=>v/127),3],['color',K,3],['lax',Float32Array.from(lx),1]])g.setAttribute(a,new THREE.BufferAttribute(v,s));g.setIndex(new THREE.BufferAttribute(new Uint32Array(b,k,m.nt*3),1));(FK[m.name]??={w:m.w,d:m.d,p:[]}).p.push([g,MT[m.mat]])}roofKit();
  FK.on=true;setTimeout(()=>(window.requestIdleCallback||setTimeout)(warm),1500);if(room&&!outside()&&!held){const p={...me};enter(ri);if(!S.top){Object.assign(me,p);touch()}}}).catch(e=>console.warn('furniture:',e.message))}
const sheer=new THREE""")
r("'model/kit.json','model/kit-mesh.json',","'model/kit.json','model/kit-mesh.json','model/furn.json','model/furn-mesh.json',")
r("rb(g,'#b9bec4',W,1.75,D-.03,0,.9,0,.03)","rb(g,M('#a9acae',.36,{metalness:.75}),W,1.75,D-.03,0,.9,0,.02)")
r("TM('plank','#b98a5e',.65,1):FM[S.floor]","TM('plank','#a08b77',.65,1):FM[S.floor]")
# every home has the same number of lamps, so its shaders are shared; they are prepared in the background once the page is quiet
r("p.layers.enable(1);g.add(p);return p});","p.layers.enable(1);g.add(p);return p});while(lamps.length<NL){const p=new THREE.PointLight('#ffd9a6',0,9,1.6);p.position.set(0,2.45,0);p.userData.off=1;p.layers.enable(1);g.add(p);lamps.push(p)}")
r("lamps.forEach(p=>p.intensity=on*7);","lamps.forEach(p=>p.intensity=p.userData.off?0:on*4.6);")
r("const drop=()=>{","const NL=Math.max(...Object.values(L).filter(l=>!l.open).map(l=>l.rooms.filter(r=>['lobby','recep','liv','kit','bed','bath'].includes(r[0])).length));\nconst warm=()=>{if(room||!pipe||!rd.extensions.has('KHR_parallel_shader_compile'))return;if(!warm.out){warm.out=1;pipe.target();rd.compile(sc,cam);rd.setRenderTarget(null);setTimeout(()=>(window.requestIdleCallback||setTimeout)(warm),400);return}if(warm.room)return;warm.room=1;const l=lamps,y=Y0.value,g=build(U.find(u=>u.k==='PA')||U[0]);g.furn.traverse(o=>{if(o.isMesh)o.frustumCulled=true});sc.add(g);pipe.target();rd.compile(sc,cam);rd.setRenderTarget(null);sc.remove(g);lamps=l;Y0.value=y;touch()};\nconst drop=()=>{")
r("return{get n(){return n},","return{target(){rd.setRenderTarget(live)},get n(){return n},")
# outside: calmer timber, leaves and car paint that suit the real reflections
r("leafM.color.set('#c3cfae');frondM.color.set('#c0d2b4');","leafM.color.set('#c3cfae');frondM.color.set('#b9d0b4');leafM.envMapIntensity=frondM.envMapIntensity=.4;sofM.color.set('#8d7762');sofM.emissive.set('#d9b48a');NM.wood.color.setRGB(.86,.97,1);")
r("roughness:.22,metalness:.35,vertexColors:true,envMapIntensity:1.5","roughness:.22,metalness:.35,vertexColors:true,envMapIntensity:.9")
r("const p=new THREE.PointLight('#ffd9a6',0,9,1.6);p.position.set(x,2.45,z);","const p=new THREE.PointLight('#ffe4c4',0,9,1.6);p.position.set(x,1.9,z);")
# front door with boards, lever and lock; light switches; air slots in the ceiling border
r("if(k==='e'){seg(q,a+.05,b-.05,0,top-.05,'#6b4a35',.06);seg(q,b-.18,b-.14,.9,1.2,'#d6b36a',.14)}",
  "if(k==='e'){const n=5,e=(b-a-.1)/n,br=M('#b08d57',.32,{metalness:.8});seg(q,a+.05,b-.05,0,top-.05,'#1f1814',.04);for(let i=0;i<n;i++)seg(q,a+.05+i*e+.002,a+.05+(i+1)*e-.002,.006,top-.054,WOOD,.058);seg(q,a+.05+e-.004,a+.05+e+.004,.006,top-.054,br,.064);seg(q,b-.155,b-.085,.90,1.24,M('#121315',.16),.092);seg(q,b-.235,b-.10,.985,1.005,br,.17);seg(q,b-.115,b-.10,.985,1.005,br,.17);seg(q,a,b,0,.012,br,.13)}if(k==='d'||k==='e'){const s=q.solid.find(s=>s[0]<b+.1&&s[1]>b+.24);if(s){seg(q,b+.12,b+.2,1.08,1.2,'#fbfaf8',.134);seg(q,b+.135,b+.185,1.095,1.185,'#efede8',.139)}}")
r("  bx(g.ceil,PLK(),iw,.02,id,cx,H-.012,cz,false);","  for(const y of[-.022,.022])bx(g.ceil,'#2b2a29',Math.min(1.6,iw*.55),.004,.022,cx,H-.1305,cz-d/2+.2+y,false);bx(g.ceil,PLK(),iw,.02,id,cx,H-.012,cz,false);")
# framed prints on long bare walls: never in baths, on balconies or behind tall furniture
r("function build(u){","""const ART={m:[],get(i){return this.m[i%=4]??=new THREE.MeshStandardMaterial({roughness:.75,map:wrap(cvs(384,512,(g,w,h)=>{const keep=sd;sd=101+i*37;g.fillStyle='#efe9df';g.fillRect(0,0,w,h);const P=[['#b9a58c','#6f7f7c','#c98f6b','#2f3b3f'],['#8fa7a8','#d8c7ae','#46626a','#b27a55'],['#c7b49a','#8a6f58','#e0d5c4','#3b3a38'],['#a9b3a2','#5f7365','#d9cdb8','#b98d62']][i];
 if(i%2){for(let k=0;k<7;k++){const y=h*(.34+k*.09);g.fillStyle=P[k%4];g.globalAlpha=.75;g.beginPath();g.moveTo(0,h);for(let x=0;x<=w;x+=8)g.lineTo(x,y+Math.sin(x*.012+k*1.7)*24+Math.sin(x*.031+k)*9);g.lineTo(w,h);g.fill()}g.globalAlpha=.9;g.fillStyle=P[3];g.beginPath();g.arc(w*.66,h*.2,38,0,7);g.fill()}
 else{for(let k=0;k<5;k++){g.globalAlpha=.82;g.fillStyle=P[k%4];g.beginPath();g.ellipse(w*(.3+rnd()*.4),h*(.2+k*.14),60+rnd()*70,45+rnd()*55,rnd()*3,0,7);g.fill()}g.globalAlpha=.8;g.strokeStyle=P[3];g.lineWidth=3;g.beginPath();g.moveTo(w*.2,h*.85);g.bezierCurveTo(w*.9,h*.7,w*.05,h*.35,w*.75,h*.12);g.stroke()}
 g.globalAlpha=1;grain(g,w,h,9000,.08);sd=keep}),true)})}};
function build(u){""")
r(" g.furn=new THREE.Group;g.add(g.furn);\n l.items",""" if(!l.H){let n=(u.f||0)*3;const D=WU.m.value.image.data,B=WU.b.value,kind=(x,z)=>D[(Math.min(255,Math.max(0,(z-B.y)/B.w*256|0))*256+Math.min(255,Math.max(0,(x-B.x)/B.z*256|0)))*4],tall=l.items.filter(i=>!['rug','coffee','wc','plant'].includes(i[0]));
  for(const w of l.walls){const q=split(w);for(const s of q.solid){const L=s[1]-s[0];if(L<1.7)continue;const c=(s[0]+s[1])/2,k=q.alongX?w[1]:w[0];for(const e of[-1,1]){const at=(o,p=c)=>q.alongX?[p,k+e*o]:[k+e*o,p];if([.25,.6].some(o=>[-.55,0,.55].some(p=>kind(...at(o,c+p))!==128)))continue;
   const [fx,fz]=at(.35);if(tall.some(([,x,z,W,d])=>Math.max(0,x-fx-(q.alongX?.6:.4),fx-x-W-(q.alongX?.6:.4))+Math.max(0,z-fz-(q.alongX?.4:.6),fz-z-d-(q.alongX?.4:.6))<=0))continue;
   const o=new THREE.Group,[x,z]=at(.062);o.position.set(x,1.52,z);o.rotation.y=q.alongX?(e>0?0:Math.PI):e*Math.PI/2;for(const a of[-1,1]){bx(o,'#3a2c20',.022,1.08,.035,a*.389,0,.018);bx(o,'#3a2c20',.80,.022,.035,0,a*.529,.018)}bx(o,'#f4f1ea',.756,1.036,.012,0,0,.008,false);const p=new THREE.Mesh(BP,ART.get(n++));p.scale.set(.56,.80,1);p.position.z=.016;p.receiveShadow=true;o.add(p);g.add(o)}}}}
 g.furn=new THREE.Group;g.add(g.furn);\n l.items""")
# street: worn paint, tyre tracks, patches, manholes, drains; finer fountain drops
r("const LINE=M('#ecebe6')","const LINE=TM('grit','#e6e4dc',.85,1.2)")
r(" for(const o of[17.1,23.9])sheet(LINE,A,[o-.05,o+.05],.082)}",''' for(const o of[17.1,23.9])sheet(LINE,A,[o-.05,o+.05],.082);
 const dk=a=>new THREE.MeshStandardMaterial({color:'#1b1b1c',roughness:.8,transparent:true,opacity:a,depthWrite:false}),tr=dk(.13),pa=dk(.3);for(const o of[17.95,19.45,21.55,23.05]){sheet(tr,A,[o-.17,o+.17],.076);sheet(tr,A,[o-.3,o+.3],.075)}
 const p=[],m=[],g=[];for(let i=0;i<34;i++)p.push([-190+i*11.7+rnd()*6,.0735,17.6+rnd()*5.6,1+rnd()*4.5,.006,.5+rnd()*1.3]);for(let i=0;i<14;i++)m.push([-150+i*23+rnd()*7,.079,i%2?18.7:22.3,.33,.01,.33]);for(let s=-190;s<230;s+=14)g.push([s,.078,23.72,.62,.01,.2]);
 inst(site,BOX,pa,bend(p),false);inst(site,new THREE.CylinderGeometry(1,1,1,28),M('#4b4c4d',.6,{metalness:.5}),bend(m),false);inst(site,BOX,M('#2c2d2e',.6,{metalness:.5}),bend(g),false)}''')
r("K=70,dr=","K=130,dr=");r("position*vec3(.016,.03,.016)","position*vec3(.0095,.034,.0095)")
# roofs of the lounge and the cabana: upstand, membrane, plant, hatch, skylights
r("const pick=inst(sc,BOX,M('#fff')",'''const roofKit=()=>{if(!FK.cond||newT.kit)return;newT.kit=1;const x0=-8.37,x1=15.56,z0=-7.15,z1=1.13,Y=36.28,W=TM('stucco','#d9d5cc',.9,.4),G=TM('grit','#a8a49b',.97,.45),A=M('#a9adb0',.4,{metalness:.7}),D=M('#3a3d40',.6,{metalness:.4});
 const rim=(a,b,c,d,y,h)=>{for(const z of[c,d])bx(newT,W,b-a,h,.2,(a+b)/2,y+h/2,z+(z===c?.1:-.1));for(const x of[a,b])bx(newT,W,.2,h,d-c-.4,x+(x===a?.1:-.1),y+h/2,(c+d)/2);bx(newT,G,b-a-.4,.04,d-c-.4,(a+b)/2,y+.02,(c+d)/2);for(const z of[c,d])bx(newT,A,b-a+.04,.02,.24,(a+b)/2,y+h+.01,z+(z===c?.1:-.1));for(const x of[a,b])bx(newT,A,.24,.02,d-c-.4,x+(x===a?.1:-.1),y+h+.01,(c+d)/2)};
 rim(x0,x1,z0,z1,Y,.34);rim(11.5,17.8,2.77,7.23,35.12,.16);
 const l=[];for(let i=0;i<8;i++)l.push([x0+2.2+i*1.25+(i>3?.9:0),Y+.16,z0+1.5,1,1,1]);for(const [g,m] of FK.cond.p)inst(newT,g,m,l);bx(newT,D,11.6,.12,.12,x0+7.1,Y+.1,z0+1.2);bx(newT,D,11.6,.12,.12,x0+7.1,Y+.1,z0+1.8);
 /* pipe tray, ducts, hatch, skylights, vents */
 bx(newT,A,12.6,.06,.4,x0+7.3,Y+.2,z0+2.6);for(let i=0;i<4;i++)bx(newT,'#ece9e2',12.4,.05,.055,x0+7.3,Y+.25,z0+2.46+i*.09);for(let i=0;i<7;i++)bx(newT,D,.06,.18,.5,x0+1.3+i*2,Y+.09,z0+2.6);
 bx(newT,A,1.1,.75,2.9,x0+15.6,Y+.62,z0+2.4);bx(newT,A,2.6,.6,.7,x0+17.4,Y+.55,z0+2.6);for(const x of[-.4,.4])for(const z of[1.3,3.5])bx(newT,D,.08,.26,.08,x0+15.6+x,Y+.13,z0+z);bx(newT,W,1.1,.5,1.1,x1-1.7,Y+.25,z0+1.6);bx(newT,A,1.2,.07,1.2,x1-1.7,Y+.54,z0+1.6);
 const gl=M('#2a3942',.06,{metalness:.2});for(let i=0;i<3;i++){const x=x0+5.5+i*5.2;bx(newT,W,2.2,.3,1.3,x,Y+.15,z1-2.3);bx(newT,A,2.26,.05,1.36,x,Y+.32,z1-2.3);bx(newT,gl,2.06,.03,1.16,x,Y+.345,z1-2.3)}
 for(const [x,z] of[[2,4.6],[8.7,5.2],[13.6,4.4],[19.4,5.6]]){round(newT,A,.09,.09,.6,x0+x,Y+.3,z0+z);round(newT,A,.17,.17,.05,x0+x,Y+.66,z0+z)}for(const [x,z] of[[x0+.1,z0+.1],[x1-.1,z0+.1]])round(newT,A,.012,.02,1.6,x,Y+1.1,z);batch(newT);shade()};
const pick=inst(sc,BOX,M('#fff')''')
# far edge of the sea: no thin line over nearer walls
r("+fz*1.5+.12)discard;","+min(fz*1.5,.4+az*.01)+.12)discard;")
# light probes: rooms reflect themselves, the tower's glass reflects the real beach, palms and street
r("const env=()=>{const n=pm.fromScene(envS,0,1,1000);sc.environment=n.texture;envT?.dispose();envT=n;touch()};","""const env=()=>{const n=pm.fromScene(envS,0,1,1000);sc.environment=n.texture;envT?.dispose();envT=n;PB.key='';touch();if(room)probe()};
const PB={key:'',t:null,out:{value:null},on:{value:0}},cubes={};
const probe=()=>{const ins=!!room&&!outside();if(!ins&&(KIT.small||S.q==='low')){PB.on.value=0;return}let at=V(-2,12,34),key='out';if(ins){const l=L[S.walk.k],px=me.x*PX+1288,pz=me.z*PX+760;let b=0,bd=1e9;l.rooms.forEach((r,i)=>{const d=Math.hypot(Math.max(0,Math.abs(px-r[4])-r[6]/2),Math.max(0,Math.abs(pz-r[5])-r[7]/2));if(d<bd-1e-6){bd=d;b=i}});if(S.top)b=0;const r=l.rooms[b];at=V(X(r[4]),room.position.y+1.5,Z(r[5]));key=S.walk.id+S.walk.k+b+S.top+S.wall+S.floor+S.furn+S.drape}
 if(key===PB.key)return;PB.key=key;const n=ins?257:256,q=cubes[n]??=(()=>{const t=new THREE.WebGLCubeRenderTarget(256,{type:THREE.HalfFloatType});return{t,c:new THREE.CubeCamera(.05,1500,t)}})();const cv0=condo.visible,h0=halo.visible,s0=sky.position.clone();if(!ins)condo.visible=false;halo.visible=false;sky.position.copy(at);sc.environment=envT.texture;pipe?.rest();rd.shadowMap.needsUpdate=true;q.c.position.copy(at);q.c.update(rd,sc);
 condo.visible=cv0;halo.visible=h0;sky.position.copy(s0);const e=pm.fromCubemap(q.t.texture);sc.environment=e.texture;PB.t?.dispose();PB.t=e;if(!ins){PB.out.value=q.t.texture;PB.on.value=1}rd.shadowMap.needsUpdate=true;dirty=2};""")
r("if(pipe.n<pipe.max&&performance.now()-act>140)pipe.add();","if(pipe.n<pipe.max&&performance.now()-act>140){if(!pipe.n)probe();pipe.add()}")
r("h.uniforms.uI=U.uI;h.uniforms.uDy=PU.uDay;h.uniforms.uSn=PU.uSun;\n","h.uniforms.uI=U.uI;h.uniforms.uDy=PU.uDay;h.uniforms.uSn=PU.uSun;h.uniforms.uEC=PB.out;h.uniforms.uEk=PB.on;\n")
r("varying vec3 vWp,vWn;uniform float uI,uDy;uniform vec3 uSn;","varying vec3 vWp,vWn;uniform samplerCube uEC;uniform float uEk,uI,uDy;uniform vec3 uSn;")
r("sk=mix(gd,sk,smoothstep(tr-.015,tr+.015,rr.y));","sk=mix(gd,sk,smoothstep(tr-.015,tr+.015,rr.y));if(uEk>.5)sk=min(textureCube(uEC,rr).rgb,vec3(2.5))*.85;")
r("rc=mix(rc,rc*vec3(.86,.98,1.),uDy);","rc=mix(rc,rc*vec3(.95,1.,.98),uDy);")
r(".lerp(hemi.color,.28);",".lerp(hemi.color,inn()?.72:.42);")
r("depthWrite:false});clear.roughness=.32;","depthWrite:false});clear.color.set('#8ea0a4');clear.roughness=.08;clear.envMapIntensity=1.2;clear.onBeforeCompile=h=>{h.fragmentShader=h.fragmentShader.replace('#include <opaque_fragment>','{float fz=pow(1.-abs(dot(normalize(vViewPosition),normal)),4.);diffuseColor.a=mix(diffuseColor.a*.75,.72,fz);}\\n#include <opaque_fragment>')};")
r("window.__t={KIT,","window.__t={warm,FK,PB,probe,KIT,")
open(os.path.join(H,'orilla','index_live.html' if LIVE else 'index.html'),'w',encoding='utf-8',newline='').write(t); print('ok',len(t.encode()))
