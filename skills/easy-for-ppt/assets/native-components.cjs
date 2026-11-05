/* Native PptxGenJS composition helpers. No assets, theme or editor is imposed.
 * Coordinates are inches; sizes are pt. Supply every contract role explicitly.
 * Call with actual content and inspect the resulting PPTX in a real renderer.
 */
'use strict';
function createSystem(pptx, contract) {
  const {width, height, fonts, sizes, colors, gap, radius} = contract;
  if (!(width > 0 && height > 0 && gap >= 0 && radius >= 0)) throw Error('Canvas, gap and radius required');
  for (const role of ['display','body','latin']) if (!fonts?.[role]) throw Error(`Missing font role: ${role}`);
  for (const role of ['title','body','label','small']) if (!(sizes?.[role] > 0)) throw Error(`Missing size role: ${role}`);
  for (const role of ['bg','ink','muted','accent','surface','line']) if (!/^[0-9a-f]{6}$/i.test(colors?.[role] || '')) throw Error(`Missing/invalid color: ${role}`);
  const S = pptx.ShapeType;
  const clone = x => JSON.parse(JSON.stringify(x)); // PptxGenJS mutates option objects.
  function valid(b) { if (![b.x,b.y,b.w,b.h].every(Number.isFinite) || b.w <= 0 || b.h <= 0) throw Error('Positive finite box required'); }
  function text(slide, copy, b, role='body', extra={}) {
    valid(b);
    const face=role==='title'?fonts.display:fonts.body;
    const runs=typeof copy==='string' && !extra.fontFace
      ? (copy.match(/[\x00-\x7F]+|[^\x00-\x7F]+/g)||[]).map(t=>({text:t,options:{fontFace:/^[\x00-\x7F]+$/.test(t)?fonts.latin:face}}))
      : copy;
    slide.addText(runs, { ...b, margin:0, fontFace:face,
      fontSize:sizes[role], color:colors.ink, valign:'mid', breakLine:false, ...clone(extra) });
  }
  function panel(slide,b,fill=colors.surface,r=radius,extra={}) {
    valid(b);
    slide.addShape(r ? S.roundRect : S.rect,{...b,rectRadius:r,
      fill:{color:fill},line:{color:fill,transparency:100},...clone(extra)});
  }
  function line(slide,x1,y1,x2,y2,arrow=false,color=colors.line,weight=1.2) {
    const dx=x2-x1,dy=y2-y1;
    slide.addShape(S.line,{x:Math.min(x1,x2),y:Math.min(y1,y2),w:Math.max(Math.abs(dx),.001),h:Math.max(Math.abs(dy),.001),
      flipH:dx<0,flipV:dy<0,line:{color,width:weight,...(arrow?{endArrowType:'triangle'}:{})}});
  }
  function dot(slide,x,y,d,color=colors.accent) {
    slide.addShape(S.ellipse,{x:x-d/2,y:y-d/2,w:d,h:d,fill:{color},line:{color,transparency:100}});
  }
  function count(items,min=1,max=6) { if (!Array.isArray(items) || items.length<min || items.length>max) throw Error(`Use ${min}–${max} items; compose/split explicitly beyond that`); }
  // Open comparison: equal geometry is deliberate, backgrounds are optional.
  function comparison(slide,b,items,{surfaces=false}={}) {
    valid(b);count(items);const w=(b.w-gap*(items.length-1))/items.length;
    if (w<=0) throw Error('Insufficient width');
    return items.map((item,i)=>{const q={x:b.x+i*(w+gap),y:b.y,w,h:b.h};
      if(surfaces)panel(slide,q);
      text(slide,item.title,{x:q.x+.12,y:q.y+.12,w:w-.24,h:.52},'label',{bold:true});
      text(slide,item.body,{x:q.x+.12,y:q.y+.84,w:w-.24,h:b.h-.96},'body');return q;});
  }
  // Sequence: arrows connect distinct content, no hidden implication of a chart.
  function steps(slide,b,items) {
    valid(b);count(items,2);const w=(b.w-gap*(items.length-1))/items.length;
    if(w<=.4 || b.h<=1.5) throw Error('Insufficient step area');
    return items.map((item,i)=>{const x=b.x+i*(w+gap),y=b.y;
      text(slide,String(i+1).padStart(2,'0'),{x,y,w:.6,h:.38},'small',{fontFace:fonts.latin,color:colors.accent});
      if(i<items.length-1)line(slide,x+.72,y+.19,x+w+gap-.13,y+.19,true,colors.line,1.5);
      text(slide,item.title,{x,y:y+.68,w,h:.65},'label',{bold:true});
      text(slide,item.body,{x,y:y+1.55,w,h:b.h-1.55},'body',{valign:'top'});return{x,y,w,h:b.h};});
  }
  function branch(slide,b,labels) {
    valid(b);count(labels,3,6);const children=labels.slice(1),w=(b.w-gap*(children.length-1))/children.length;
    const top={x:b.x+b.w*.25,y:b.y,w:b.w*.5,h:b.h*.30};panel(slide,top,colors.accent);
    text(slide,labels[0],top,'small',{color:colors.bg,align:'center'});
    const join=b.y+b.h*.48;line(slide,b.x+b.w/2,top.y+top.h,b.x+b.w/2,join);
    line(slide,b.x+w/2,join,b.x+b.w-w/2,join);
    children.forEach((label,i)=>{const q={x:b.x+i*(w+gap),y:b.y+b.h*.66,w,h:b.h*.34};
      line(slide,q.x+w/2,join,q.x+w/2,q.y,true);panel(slide,q);text(slide,label,q,'small',{align:'center'});});
  }
  // Directed four-stage cycle. Use short IDs; put long stage names outside.
  // Keeps contract size; enlarge nodes/area when labels do not fit, never auto-shrink.
  function cycle(slide,b,labels) {
    valid(b);count(labels,4,4);
    const cx=b.x+b.w/2,cy=b.y+b.h/2,rx=b.w*.37,ry=b.h*.37;
    const points=[[cx,cy-ry],[cx+rx,cy],[cx,cy+ry],[cx-rx,cy]],d=Math.min(b.w,b.h)*.23;
    points.forEach((p,i)=>{const q=points[(i+1)%4],dx=q[0]-p[0],dy=q[1]-p[1],len=Math.hypot(dx,dy),t=d*.65/len;
      line(slide,p[0]+dx*t,p[1]+dy*t,q[0]-dx*t,q[1]-dy*t,true,colors.accent,1.3);});
    points.forEach((p,i)=>{dot(slide,p[0],p[1],d,i===0?colors.accent:colors.surface);
      text(slide,labels[i],{x:p[0]-d/2,y:p[1]-d/2,w:d,h:d},'small',{align:'center',fontSize:sizes.small,color:i===0?colors.bg:colors.ink});});
  }
  // Status text is supplied, never auto-marked as passed from a geometry check.
  function checklist(slide,b,items) {
    valid(b);count(items,1,10);const row=b.h/items.length;
    if(row<.45)throw Error('Split checklist or enlarge its area');
    items.forEach((item,i)=>{const y=b.y+i*row;
      text(slide,String(i+1).padStart(2,'0'),{x:b.x,y,w:.45,h:row*.6},'small',{fontFace:fonts.latin,color:colors.accent});
      text(slide,item.title,{x:b.x+.6,y,w:b.w*.60-.6,h:row*.6},'label');
      text(slide,item.status,{x:b.x+b.w*.64,y,w:b.w*.36,h:row*.6},'small',{align:'right',color:colors.muted});
      if(i<items.length-1)line(slide,b.x+.6,y+row*.82,b.x+b.w,y+row*.82);});
  }
  return {contract:clone(contract),text,panel,line,dot,comparison,steps,branch,cycle,checklist};
}
module.exports={createSystem};
