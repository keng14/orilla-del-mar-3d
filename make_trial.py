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
r('<title>Orilla del Mar</title>','<title>'+('Orilla del Mar' if LIVE else 'Orilla del Mar (ทดลองตึกใหม่)')+'</title>\n<meta name="claude:search" content="3D showroom for the Orilla del Mar beachfront residences. Turn the building around, choose a floor and a unit, read the floor plans, look at pictures, change the time of day and walk through the lobby and the roof. Condo and apartment viewer in Thai, English, Chinese and Russian.">')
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
open(os.path.join(H,'orilla','index_live.html' if LIVE else 'index.html'),'w',encoding='utf-8',newline='').write(t); print('ok',len(t.encode()))
