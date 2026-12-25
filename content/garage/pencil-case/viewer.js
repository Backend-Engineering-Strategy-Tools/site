{
const stage=document.getElementById('stage'),btn=document.getElementById('open');
const geo=b=>{const s=atob(b),u=Uint8Array.from(s,c=>c.charCodeAt(0)),i=new Int16Array(u.buffer),g=new THREE.BufferGeometry();
 g.setAttribute('position',new THREE.BufferAttribute(Float32Array.from(i,v=>v/100),3));g.computeVertexNormals();return g};
const art=()=>{const c=document.createElement('canvas');c.width=2050;c.height=720;const x=c.getContext('2d');
 const G='#e23d28',B='#1559b7',K='#17223b';x.lineCap=x.lineJoin='round';
 x.fillStyle=B;for(const[a,b,s]of[[330,300,70],[430,220,95],[550,190,105],[670,225,95],[765,300,70]]){x.beginPath();x.moveTo(a-s*.7,b+90);x.lineTo(a,b-s);x.lineTo(a+s*.7,b+90);x.fill()}
 x.fillStyle=G;x.beginPath();x.moveTo(90,470);x.quadraticCurveTo(230,440,310,340);x.quadraticCurveTo(550,120,780,340);x.quadraticCurveTo(830,400,880,385);x.quadraticCurveTo(1010,350,1020,440);x.quadraticCurveTo(1000,510,880,495);x.quadraticCurveTo(780,530,740,520);x.lineTo(740,640);x.lineTo(640,640);x.lineTo(630,540);x.lineTo(440,540);x.lineTo(430,640);x.lineTo(330,640);x.lineTo(320,510);x.quadraticCurveTo(220,500,90,470);x.fill();
 x.fillStyle=K;x.beginPath();x.arc(935,415,17,0,7);x.fill();
 x.font='700 250px "Baloo 2","Trebuchet MS",sans-serif';x.textAlign='center';x.fillText('DITT',1530,330);x.fillText('NAMN',1530,570);return c};
const start=()=>{
 const r=new THREE.WebGLRenderer({antialias:true,alpha:true});r.setPixelRatio(Math.min(devicePixelRatio,2));stage.append(r.domElement);
 const sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(28,1,10,3000),root=new THREE.Group();sc.add(root);root.rotation.order='XYZ';
 sc.add(new THREE.HemisphereLight(0xffffff,0x8899bb,.75));const d=new THREE.DirectionalLight(0xffffff,.6);d.position.set(-200,400,300);sc.add(d);
 const part=(b,col)=>{const g=geo(b),m=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:col,side:THREE.DoubleSide}));
  m.add(new THREE.LineSegments(new THREE.EdgesGeometry(g,35),new THREE.LineBasicMaterial({color:0x17223b})));return m};
 const body=new THREE.Group();body.rotation.x=-Math.PI/2;body.position.y=-30;root.add(body);
 body.add(part(box64,0x2f7de0));
 const hinge=new THREE.Group();hinge.position.set(0,47.2,40.4);body.add(hinge);
 const lid=part(lid64,0xffffff);lid.position.set(0,-47.2,-40.4);hinge.add(lid);
 const tex=new THREE.CanvasTexture(art());tex.anisotropy=8;
 const pic=new THREE.Mesh(new THREE.PlaneGeometry(205,72),new THREE.MeshBasicMaterial({map:tex,transparent:true}));pic.position.set(0,-1.55,44.95);lid.add(pic);
 let yaw=-.45,pitch=.72,a=0,to=0,raf=0;
 const calm=matchMedia('(prefers-reduced-motion: reduce)');
 const draw=()=>{raf=0;a=calm.matches||Math.abs(to-a)<.004?to:a+(to-a)*.14;hinge.rotation.x=-a;root.rotation.set(pitch,yaw,0);r.render(sc,cam);if(a!==to)ask()};
 const ask=()=>{raf=raf||requestAnimationFrame(draw)};
 const ro=new ResizeObserver(()=>{const w=stage.clientWidth,h=stage.clientHeight;r.setSize(w,h);cam.aspect=w/h;cam.position.z=Math.max(400,510/cam.aspect+110);cam.updateProjectionMatrix();ask()});ro.observe(stage);
 let p=null;stage.onpointerdown=e=>{p=[e.clientX,e.clientY];stage.setPointerCapture(e.pointerId)};
 stage.onpointermove=e=>{if(!p)return;yaw+=(e.clientX-p[0])*.01;pitch=Math.max(-.2,Math.min(1.5,pitch+(e.clientY-p[1])*.01));p=[e.clientX,e.clientY];ask()};
 stage.onpointerup=stage.onpointercancel=()=>{p=null};
 btn.onclick=()=>{to=to?0:110*Math.PI/180;btn.textContent=to?'Stäng locket':'Öppna locket';ask()};
 document.fonts.load('700 250px "Baloo 2"').then(()=>{tex.image=art();tex.needsUpdate=true;ask()}).catch(()=>{});
};
try{start()}catch(e){stage.style.height='auto';stage.textContent='3D-modellen kan inte visas i den här webbläsaren.';document.getElementById('bar').hidden=true;document.getElementById('bar').style.display='none'}
}
