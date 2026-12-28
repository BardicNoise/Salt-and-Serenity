/**
 * Salt & Serenity – locked Mastless 13 effects. No legacy-09 art, geometry,
 * or independent ward transformation. All coordinates are sprite-local pixels.
 */
export const DIRECTIONS = ['north','northeast','east','southeast','south','southwest','west','northwest'];
export const EFFECTS_BASE = 'https://raw.githubusercontent.com/BardicNoise/Salt-and-Serenity/main/salt_and_serenity_ship_assets/14_mastless_sailing_effects_locked/';
export const clamp01 = x => Math.max(0,Math.min(1,Number.isFinite(x)?x:0));
function checkImage(im,w,h,name) {
  if(im.naturalWidth!==w || im.naturalHeight!==h) throw new Error('Mastless asset size mismatch: '+name);
  return im;
}
function loadImage(url,w,h) {
  return new Promise((resolve,reject)=>{
    const im=new Image(); im.crossOrigin='anonymous';
    im.onload=()=>{ try { resolve(checkImage(im,w,h,url)); } catch(e){ reject(e); } };
    im.onerror=()=>reject(new Error('Mastless missing asset: '+url));
    im.src=url;
  });
}
/** Run once before activating this set. If load fails show explicit error;
 * do not silently restore the old assets. */
export async function loadMastless13Effects(base=EFFECTS_BASE) {
  const mf=await fetch(base+'vessel_water_ward_manifest.json',{cache:'no-cache'});
  if(!mf.ok) throw new Error('Mastless manifest HTTP '+mf.status);
  const manifest=await mf.json();
  if(manifest.schemaVersion!==2) throw new Error('Wrong Mastless manifest');
  const images={};
  await Promise.all(DIRECTIONS.map(async key=>{
    const d=manifest.directions[key];
    if(!d||d.pivotPx[0]!==512||d.pivotPx[1]!==584.05) throw new Error('Bad direction: '+key);
    const [hull,ward,contact,bow,mask]=await Promise.all([
      loadImage(d.sourceSprite,1024,1024),
      loadImage(base+d.wardRender,1024,1024),
      loadImage(base+d.contactAtlas.file,...d.contactAtlas.atlasSize),
      loadImage(base+d.bowAtlas.file,...d.bowAtlas.atlasSize),
      loadImage(base+d.exclusionMask,1024,1024)
    ]);
    images[key]={hull,ward,contact,bow,mask};
  }));
  return {manifest,images};
}
export function localToWorld(matrix,p) {
  // DOMMatrix or plain {a,b,c,d,e,f}; already includes pivot offset and sprite scale.
  return {x:matrix.a*p[0]+matrix.c*p[1]+matrix.e,y:matrix.b*p[0]+matrix.d*p[1]+matrix.f};
}
/** Sprite-local to WORLD matrix with baked projection, no heading angle.
 * For visual rendering, pass in the actual ship's existing roll/bob transform
 * instead if available. Do not compose a second pivot or scale. */
export function makeSpriteMatrix(x,y,scale,roll=0,bob=0) {
  const a=Math.cos(roll)*scale,b=Math.sin(roll)*scale,c=-b,d=a;
  return {a,b,c,d,e:x-a*512-c*584.05,f:y+bob-b*512-d*584.05};
}
export function drawFrame(ctx,image,m,t,alpha) {
  if(alpha<=0)return;
  const pos=((t/m.periodSec)%1+1)%1*m.frameCount;
  const frame=Math.floor(pos), frac=pos-frame;
  const [w,h]=m.frameSize, [dx,dy,dw,dh]=m.drawRect;
  const saved=ctx.globalAlpha;
  // Continuous elapsed-time phase, never tied to velocity; phase blends frames.
  for(const [i,weight] of [[frame,1-frac],[(frame+1)%m.frameCount,frac]]) {
    if(weight<=0) continue;
    ctx.globalAlpha=saved*alpha*weight;
    ctx.drawImage(image,(i%m.columns)*w,Math.floor(i/m.columns)*h,w,h,dx,dy,dw,dh);
  }
  ctx.globalAlpha=saved;
}
/** Called with current context ALREADY transformed to 1024px sprite-local
 * space, (0,0) = top-left. Do not translate, scale or rotate in this function. */
export function drawMastlessContact(ctx,set,dir,t,speed,moored=false){
  const m=set.manifest.directions[dir],i=set.images[dir],v=moored?0:clamp01(speed);
  drawFrame(ctx,i.contact,m.contactAtlas,t,.48+.48*v);
  if(v>.006)drawFrame(ctx,i.bow,m.bowAtlas,t,v*.90);
}
/** Call directly after drawMastlessContact, same context / same direction /
 * same frame; ward uses (0,0), NOT wardMountPx (the latter is for diagnostics). */
export function drawMastlessBoatAndWard(ctx,set,dir,installed=true) {
  const i=set.images[dir];
  ctx.drawImage(i.hull,0,0,1024,1024);
  if(installed)ctx.drawImage(i.ward,0,0,1024,1024);
}
export function getSternEmitter(set,dir,spriteToWorld) {
  const d=set.manifest.directions[dir];
  return localToWorld(spriteToWorld,d.sternWakeOriginPx);
}
/**
 * Single world-space wake. Samples remain in WORLD coords. The caller passes
 * the actual local->world matrix used by its current sprite. The caller also
 * passes current speed/maxSpeed and an elapsed clock. All widths are WORLD
 * units; rendering uses the world->screen scale once. No legacy wake sprites.
 */
export class MastlessWake {
  constructor(){this.points=[];this.lastEmission=-Infinity;this.maxPoints=160;}
  clear(){this.points.length=0;this.lastEmission=-Infinity;}
  update(now,speed,moored,emitter,worldUnitsPerSpritePx,heading,travelEnabled=true){
    const v=clamp01(speed);
    while(this.points.length && now-this.points[0].t>6.0)this.points.shift();
    if(moored||!travelEnabled||v<.035)return;
    const previous=this.points[this.points.length-1];
    const interval=.055+.075*(1-v);
    if(now-this.lastEmission<interval)return;
    // Restart strip after a pause or a teleport; never bridge remote locations.
    const breakBefore=!previous||now-previous.t>.4||Math.hypot(emitter.x-previous.x,emitter.y-previous.y)>worldUnitsPerSpritePx*90;
    if(previous&&!breakBefore&&Math.hypot(emitter.x-previous.x,emitter.y-previous.y)<worldUnitsPerSpritePx*1.2)return;
    const h=Math.hypot(heading.x,heading.y)||1;
    this.points.push({x:emitter.x,y:emitter.y,t:now,speed:v,scale:worldUnitsPerSpritePx,hx:heading.x/h,hy:heading.y/h,breakBefore});
    if(this.points.length>this.maxPoints)this.points.shift();
    this.lastEmission=now;
  }
  draw(ctx,now,worldToScreen,screenUnitsPerWorld){
    // Draw in screen coordinates BELOW the contact/hull stack.
    // Stroked segments overlap as one cohesive turbulent ribbon (not twin streams).
    const p=this.points;
    ctx.save();ctx.lineCap='round';ctx.lineJoin='round';
    for(let k=1;k<p.length;k++){
      const cur=p[k],prev=p[k-1];if(cur.breakBefore)continue;
      const age=now-cur.t;if(age<0||age>=6)continue;
      const life=6,fade=Math.pow(Math.max(0,1-age/life),1.5);
      const ripple=1+.13*Math.sin(cur.t*5.9+now*3.4);
      const w=(17+cur.speed*32+age*10)*cur.scale*screenUnitsPerWorld*ripple;
      const a=worldToScreen(prev),b=worldToScreen(cur);
      ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);
      ctx.lineWidth=Math.max(.3,w*1.8);ctx.strokeStyle='rgba(119,203,201,'+(.035+.12*cur.speed)*fade+')';ctx.stroke();
      ctx.lineWidth=Math.max(.3,w);ctx.strokeStyle='rgba(185,236,231,'+(.10+.19*cur.speed)*fade+')';ctx.stroke();
      ctx.lineWidth=Math.max(.3,w*.38);ctx.strokeStyle='rgba(226,250,245,'+(.13+.28*cur.speed)*fade*(.75+.25*Math.sin(now*5+cur.t*9))+')';ctx.stroke();
    }
    ctx.restore();
  }
}
export function debugMastless(ctx,set,dir){
  const d=set.manifest.directions[dir];ctx.save();
  ctx.lineWidth=3;ctx.strokeStyle='#82f0ee';ctx.beginPath();
  d.immersionContourPx.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();ctx.stroke();
  function dot(p,color){ctx.fillStyle=color;ctx.strokeStyle='#071b24';ctx.lineWidth=1.5;ctx.beginPath();ctx.arc(...p,8,0,Math.PI*2);ctx.fill();ctx.stroke();}
  dot(d.pivotPx,'#ff6ce4');dot(d.bowDisplacementOriginPx,'#367cff');dot(d.sternWakeOriginPx,'#4af66d');dot(d.wardMountPx,'#ffce6b');
  ctx.restore();
}
