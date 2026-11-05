'use strict';
const path=require('path');
const pptxgen=require(require.resolve('pptxgenjs',{paths:[process.cwd(),__dirname]}));
const {createSystem}=require('./native-components.cjs');
function build({titleFont='Heiti SC',filename=path.resolve('visual-execution.pptx')}={}) {
const pptx=new pptxgen();pptx.layout='LAYOUT_WIDE';pptx.author='Easy for PPT';pptx.lang='zh-CN';
pptx.title='Easy for PPT — 视觉执行代表页';
pptx.theme={headFontFace:titleFont,bodyFontFace:'Heiti SC',lang:'zh-CN'};
const contract={width:13.333333,height:7.5,fonts:{display:titleFont,body:'Heiti SC',latin:'Arial'},sizes:{title:34,body:20,label:22,small:14},colors:{bg:'F6F3EC',ink:'173E40',muted:'526C6A',accent:'A35C3D',surface:'E1E8DF',line:'B2C5BD'},gap:.34,radius:.12};
const ui=createSystem(pptx,contract),C=contract.colors;
const text=(s,t,x,y,w,h,role='body',opts={})=>ui.text(s,t,{x,y,w,h},role,opts);
function base(n,kicker,title,dark=false){const s=pptx.addSlide();s.background={color:dark?C.ink:C.bg};
  text(s,kicker,.72,.45,9,.25,'small',{fontFace:'Arial',fontSize:11,color:dark?'C2D7CF':C.accent,charSpacing:1.1});
  text(s,title,.70,.98,12,.66,'title',{color:dark?C.bg:C.ink});
  text(s,'EASY FOR PPT  /  VISUAL EXECUTION',.72,7.05,10,.18,'small',{fontFace:'Arial',fontSize:9,color:dark?'B2C5BD':C.muted});
  text(s,String(n).padStart(2,'0'),12.05,7.00,.55,.26,'small',{fontFace:'Arial',align:'right',color:dark?'B2C5BD':C.muted});return s;}
// 1: a path whose nodes show actual kinds of working material.
let s=base(1,'01  /  CONTENT BECOMES A PAGE','从文字到页面，先验证内容结构');
text(s,'逻辑清楚，才有结构；\n放进页面，才知道容量。',.74,1.90,11.6,.90,'body',{color:C.muted,fontSize:21});
const qs=ui.steps(s,{x:.76,y:3.10,w:11.8,h:3.10},[
  {title:'文字大纲',body:'检查逻辑'},
  {title:'数字便签板块大纲',body:'检查页面分配'},
  {title:'策划稿',body:'检查真实容量'}]);
qs.forEach((q,i)=>{const x=q.x,y=5.47;
  if(i===0){[0,1,2].forEach(j=>{ui.dot(s,x+.09+j*.14,y+j*.24,.06,C.accent);ui.line(s,x+.30+j*.14,y+j*.24,x+2.6-j*.32,y+j*.24,false,C.ink,1.7);});}
  if(i===1){[['观点',0,0],['证据',1.03,0],['页面',2.06,0]].forEach(([t,dx,dy])=>{ui.panel(s,{x:x+dx,y:y-.18,w:.88,h:.69},C.surface,.09);text(s,t,x+dx+.1,y-.03,.68,.25,'small',{fontSize:14,align:'center'});});}
  if(i===2){ui.panel(s,{x,y:y-.24,w:2.7,h:1.03},'FFFFFF',.10,{line:{color:C.line,width:.8}});ui.panel(s,{x:x+.16,y:y-.08,w:2.38,h:.17},C.ink,.03);ui.panel(s,{x:x+.16,y:y+.23,w:1.43,h:.40},C.surface,.04);ui.panel(s,{x:x+1.75,y:y+.23,w:.79,h:.40},C.surface,.04);}
});
// 2: the relationships are visible, not just named on four cards.
s=base(2,'02  /  RELATIONSHIPS, MADE VISIBLE','视觉设计要承担解释任务');
const rows=[['总分','主结论＋支撑分项'],['并列','等宽分栏＋一致尺度'],['递进','顺序节点＋方向连接'],['循环','闭合路径＋明确起点']];
rows.forEach(([name,desc],i)=>{const y=2.02+i*1.10;text(s,name,.77,y+.22,1.1,.45,'label',{bold:true});text(s,desc,7.10,y+.23,5.2,.44,'body');
 const b={x:2.54,y:y+.06,w:3.2,h:.78};
 if(i===0){const mini=createSystem(pptx,{...contract,gap:.12,sizes:{...contract.sizes,small:14}});mini.branch(s,b,['主','支撑','支撑','支撑']);}
 if(i===1)[0,1,2].forEach(j=>ui.panel(s,{x:2.54+j*1.08,y:y+.12,w:.91,h:.65},C.surface,.09));
 if(i===2){[0,1,2].forEach(j=>{const x=2.64+j*1.12;ui.dot(s,x+.21,y+.45,.42,j===2?C.ink:C.surface);text(s,String(j+1),x,y+.32,.42,.25,'small',{fontFace:'Arial',fontSize:14,align:'center',color:j===2?C.bg:C.ink});if(j<2)ui.line(s,x+.49,y+.45,x+.97,y+.45,true,C.ink,1.5);});}
 if(i===3)ui.cycle(s,{x:3.14,y:y-.07,w:2,h:1.02},['1','2','3','4']);
 if(i<3)ui.line(s,.75,y+.99,12.55,y+.99,false,C.line,.6);
});
// 3: the page demonstrates how evidence states differ without fake check marks.
s=base(3,'03  /  EVIDENCE BEFORE DELIVERY','交付前，检查真实文件',true);
text(s,'验证发生在\n真实文件里',.74,2.50,4.25,1.65,'title',{fontSize:38,color:C.bg});
text(s,'内容、字形、对象与渲染\n分别核验，证据互不替代。',.78,4.60,4.12,1.05,'body',{fontSize:20,color:'C2D7CF'});
const dark=createSystem(pptx,{...contract,sizes:{...contract.sizes,label:20,small:16},colors:{...C,bg:C.ink,ink:C.bg,muted:'C2D7CF',accent:'D6A68B',line:'426662'}});
dark.checklist(s,{x:5.46,y:2.20,w:7.10,h:4.60},[
 ['内容逐字核对','须对照源文案'],['字体及换行','须检查实际字样'],['原生编辑','须检查对象'],['真实PPTX渲染','须检查渲染页'],['目标编辑器保存重开','当前未测'],['放映','当前未测']
].map(([title,status])=>({title,status})));
// Slide content is a method example, not a statement that every item passed.
return pptx.writeFile({fileName:filename});
}
module.exports={build};
if(require.main===module) build({titleFont:process.argv[2]||'Heiti SC',filename:process.argv[3]||path.resolve('visual-execution.pptx')}).catch(e=>{console.error(e.message);process.exitCode=1;});
