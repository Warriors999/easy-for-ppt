const pptxgen=require('pptxgenjs');
const path=require('path');const lang=process.argv[2]||'zh-CN';if(!['zh-CN','en-US'].includes(lang))throw new Error('Use zh-CN or en-US');const en=lang==='en-US';const translations=require('./content.en-US.json');const pptx=new pptxgen();pptx.layout='LAYOUT_WIDE';pptx.lang=lang;pptx.author='Easy for PPT';pptx.subject=en?'A presentation workflow from planning to verified delivery':'PPT 工作流从内容策划到真实交付';pptx.title=en?'Easy for PPT — From content to clear communication':'Easy for PPT — 让内容抵达表达';pptx.theme={headFontFace:en?'Arial':'Heiti SC',bodyFontFace:en?'Arial':'Heiti SC',lang};
const S=pptx.ShapeType, C={navy:'102838',dark:'0A202E',ink:'173446',slate:'4D6973',mid:'788F95',line:'CBD9D7',white:'FFFFFF',paper:'F7F5EE',pale:'E3EDE8',teal:'2A7E80',mint:'B9D3CA',orange:'C57B53',sand:'EEE4D4'};
const image=path.join(__dirname,'assets','paper-path.png');
function box(s,x,y,w,h,color,r=.14,opts={}){s.addShape(r?S.roundRect:S.rect,{x,y,w,h,rectRadius:r,line:{color:opts.stroke||color,transparency:opts.stroke?0:100,width:opts.stroke?0.8:0},fill:{color,transparency:opts.trans||0},radius:r,...opts});}
function line(s,x1,y1,x2,y2,color=C.line,width=1){s.addShape(S.line,{x:x1,y:y1,w:x2-x1,h:y2-y1,line:{color,width}})}
function dot(s,x,y,d,color){s.addShape(S.ellipse,{x,y,w:d,h:d,line:{color,transparency:100},fill:{color}})}
function txt(s,text,x,y,w,h,size,color=C.ink,bold=false,extra={}){if(en){if(/[\u4e00-\u9fff]/.test(text)){if(!translations[text])throw new Error('Missing translation: '+text);text=translations[text]}size=size>=40?38:size>=25?size*.86:size>=18?size*.89:size;}else if(text==='PPT 工作流能力展示'){text='Easy for PPT · 工作流能力展示';size=21;} s.addText(text,{x,y,w,h,fontFace:en?'Arial':'Heiti SC',fontSize:size,color,bold,margin:0,breakLine:false,vert:'mid',...extra})}
function base(section,title,n,dark=false,subtitle=''){let s=pptx.addSlide();s.background={color:dark?C.navy:C.paper};let f=dark?C.white:C.ink;txt(s,section,.68,.37,9,.27,10,dark?'8FC0BB':C.teal,true,{charSpacing:.8});txt(s,title,.68,.78,11.95,.64,28,f,true);if(subtitle)txt(s,subtitle,.7,1.50,11.7,.38,14,dark?'BCD4D0':C.slate);line(s,.68,1.99,12.65,1.99,dark?'406271':C.line,.7);txt(s,'PPT WORKFLOW   /   内容策划 · 视觉设计 · 制作交付',.68,7.16,10,.16,8,dark?'8AA8AB':C.mid);txt(s,String(n).padStart(2,'0'),12.16,7.12,.45,.2,9,dark?'9FB8B7':C.mid,false,{align:'right'});return s}
// 1 cover — native title, image independent
let s=pptx.addSlide();s.background={color:C.dark};s.addImage({path:image,altText:"Abstract paper-art path",x:5.75,y:0,w:7.58,h:7.5,sizingMethod:'crop'});box(s,0,0,6.05,7.5,C.dark,0);box(s,.7,.56,1.98,.34,'254655',.12);txt(s,'EASY FOR PPT',.89,.62,1.65,.18,9,'C2D8D4',true,{charSpacing:.7});txt(s,'从复杂内容',.7,1.67,5.0,.72,44,C.white,true);txt(s,'到清晰表达',.7,2.54,5.0,.72,44,C.white,true);box(s,.72,3.56,.86,.05,C.orange,0);txt(s,'PPT 工作流能力展示',.72,4.12,4.9,.47,23,C.white,true);txt(s,'内容策划  /  视觉设计  /  制作验收',.72,4.82,5,.35,14,'B5CCCE');txt(s,'A PRACTICAL PRESENTATION WORKFLOW',.72,6.75,4.9,.22,9,'8BAAAF',true,{charSpacing:.4});
// 2 workflow
s=base('01  /  THE JOURNEY','一条路径，让每一步都有明确作用',2,false,'从任务到交付，内容和设计可以根据反馈往返调整。');
const stages=[{x:.75,w:3.25,num:'01—03',name:'定义任务',sub:'目标 · 需求 · 资料',bg:C.navy,fg:C.white},{x:4.28,w:4.0,num:'04—06',name:'组织内容',sub:'文字大纲 · 数字便签 · 策划稿',bg:C.pale,fg:C.ink},{x:8.56,w:4.03,num:'07—09',name:'设计与交付',sub:'视觉设计 · 正式制作 · 验收交付',bg:C.sand,fg:C.ink}];
stages.forEach((a,i)=>{box(s,a.x,2.45,a.w,2.12,a.bg,.18);txt(s,a.num,a.x+.23,2.72,1.5,.28,12,i===0?'A8D1C6':C.teal,true);txt(s,a.name,a.x+.23,3.18,a.w-.46,.46,24,a.fg,true);txt(s,a.sub,a.x+.23,3.85,a.w-.46,.48,14,i===0?'D0E3DF':C.slate,false);});
line(s,1.15,5.37,12.0,5.37,'95B7B1',2);for(let i=0;i<9;i++){let x=1.15+i*1.36;dot(s,x-.065,5.305,.13,i===0||i===5||i===8?C.orange:C.teal);txt(s,String(i+1).padStart(2,'0'),x-.18,5.56,.36,.22,9,C.slate,true,{align:'center'})};txt(s,'各节点可按项目需要衔接，不必每一步都单独交文件。',.75,6.38,11.9,.36,15,C.slate);
// 3 brief
s=base('02  /  DEFINE THE TASK','做页面之前，先把问题问对',3,false,'目标、受众、使用环境与内容依据，共同决定表达方式。');
box(s,.72,2.45,4.35,3.56,C.navy,.22);txt(s,'从目标出发',1.04,2.82,3.75,.38,17,'A8D1C6',true);txt(s,'谁会看？',1.04,3.38,3.7,.47,28,C.white,true);txt(s,'希望他们理解什么？',1.04,4.04,3.7,.47,en?20:25,C.white,true);txt(s,'最后如何使用？',1.04,4.7,3.7,.47,25,C.white,true);
[['受众与目标','听众已有认知、期望和行动'],['场景与约束','时间、设备、格式和编辑需求'],['内容与依据','资料来源、事实核对与适用规范']].forEach((a,i)=>{let y=2.52+i*1.12;txt(s,'0'+(i+1),5.72,y,.48,.3,13,C.orange,true);txt(s,a[0],6.34,y,2.35,.35,20,C.ink,true);txt(s,a[1],8.70,y,3.75,.38,15,C.slate);line(s,6.34,y+.68,12.55,y+.68,C.line,.8)});
// 4 planning
s=base('03  /  CONTENT PLANNING','内容策划：从逻辑到真实页面',4,true,'三个阶段逐步具体化；发现问题时可以返回调整。');
let cols=[{x:.76,title:'文字大纲',num:'01',big:'理清逻辑',a:'梳理主题、章节与观点',b:'确定讲述顺序'},{x:4.87,title:'数字便签',num:'02',big:'重组信息',a:'拆分信息并归类分组',b:'安排主次与先后'},{x:8.97,title:'策划稿',num:'03',big:'检验页面',a:'放入真实文字与板块',b:'检查容量和阅读顺序'}];
cols.forEach((a,i)=>{txt(s,a.num,a.x,2.52,.6,.35,15,'9BC6C1',true);txt(s,a.title,a.x,3.02,3.32,.48,25,C.white,true);line(s,a.x,3.72,a.x+3.45,3.72,i===2?C.orange:'527681',2);txt(s,a.big,a.x,4.08,3.4,.4,18,i===2?'E2AE89':'B0D4CB',true);txt(s,a.a,a.x,4.73,3.4,.35,15,'D1E0DE');txt(s,a.b,a.x,5.19,3.4,.35,15,'D1E0DE')});
// 5 content transformation
s=base('04  /  FROM IDEA TO PAGE','同一条信息，如何逐步变成页面',5,false,'以“内容策划的三个层次”为例，看到每一步实际解决的问题。');
let xx=[.75,4.92,9.0];['01  一句观点','02  便签分组','03  页面安排'].forEach((a,i)=>txt(s,a,xx[i],2.35,3.5,.34,15,C.teal,true));
box(s,.75,2.9,3.55,2.58,C.sand,.18);txt(s,'核心观点',1.02,3.2,2.8,.28,13,C.slate);txt(s,'策划有三个层次',1.02,3.75,3.0,.43,21,C.ink,true);line(s,1.02,4.35,3.98,4.35,'CFBDA5',.8);txt(s,'先确定讲述顺序',1.02,4.66,2.8,.3,14,C.slate);
[['观点',4.92,2.9,C.pale],['归类',6.68,2.9,C.sand],['主次',4.92,4.05,C.sand],['顺序',6.68,4.05,C.pale]].forEach(([a,x,y,c])=>{box(s,x,y,1.56,.92,c,.15);txt(s,a,x+.15,y+.28,1.25,.32,18,C.ink,true,{align:'center'})});
box(s,9,2.9,3.58,2.58,C.white,.14,{stroke:C.line});box(s,9.21,3.1,3.16,.42,C.navy,.08);txt(s,'内容策划的三个层次',9.35,3.2,2.84,.20,11,C.white,true);[0,1,2].forEach(i=>{let x=9.21+i*1.08;box(s,x,3.72,.98,1.28,i===1?C.pale:C.paper,.08);txt(s,['大纲','便签','策划稿'][i],x+.08,4.16,.82,.25,12,C.ink,true,{align:'center'})});
txt(s,'策划稿使用真实文字与基础板块排版；视觉设计在此基础上展开。',.75,6.25,11.7,.40,15,C.slate);
// 6 layout
s=base('05  /  CONTENT-LED LAYOUT','先识别信息关系，再选择版式',6,false,'同一套视觉语言，可以根据内容采用不同的构图。');
let groups=[{x:.75,n:'总分',d:'先结论，再展开'},{x:3.82,n:'并列',d:'同尺度，便于比较'},{x:6.89,n:'递进',d:'让先后顺序可见'},{x:9.96,n:'循环',d:'表达反馈与迭代'}];
groups.forEach(a=>{txt(s,a.n,a.x,2.43,2.5,.36,20,C.ink,true);txt(s,a.d,a.x,5.57,2.5,.30,13,C.slate)});
box(s,.75,3.10,2.56,.53,C.navy,.12);box(s,.75,3.79,1.19,.76,C.mint,.12);box(s,2.12,3.79,1.19,.76,C.pale,.12);
[0,1,2].forEach(i=>box(s,3.82+i*.87,3.10,.72,1.45,i===1?C.teal:C.mint,.12));line(s,7.05,3.83,9.25,3.83,C.mint,2);[0,1,2].forEach(i=>{dot(s,7.02+i*.93,3.54,.56,i===2?C.navy:C.mint);txt(s,String(i+1),7.02+i*.93,3.70,.56,.2,14,i===2?C.white:C.ink,true,{align:'center'})});
s.addShape(S.ellipse,{x:10.51,y:3.04,w:1.45,h:1.45,rotate:0,line:{color:C.teal,width:3},fill:{color:C.paper,transparency:100}});dot(s,11.14,2.97,.2,C.orange);dot(s,10.44,4.12,.2,C.mint);dot(s,11.75,4.12,.2,C.mint);
box(s,.75,6.13,11.78,.54,C.pale,.13);txt(s,'Bento、拦腰、环绕、分隔、卡片和全图，按信息需求灵活选用。',1.00,6.27,11.2,.23,14,C.ink);
// 7 visual language
s=base('06  /  VISUAL LANGUAGE','视觉系统，让每一页属于同一个故事',7,true,'统一色彩与字体，同时让重点、节奏和构图随内容变化。');
s.addImage({path:image,altText:"Abstract paper-art path",x:.74,y:2.39,w:5.21,h:3.73,sizingMethod:'crop'});box(s,5.60,2.74,.63,.07,C.orange,0);txt(s,'秩序',6.40,2.60,2.3,.57,34,C.white,true);txt(s,'与变化',6.40,3.30,2.6,.57,34,C.white,true);txt(s,'不是给所有页面套同一张模板',6.43,4.08,5.4,.38,16,'B7D2CE');
[['色彩','区分重点'],['字体','建立层级'],['图像','服务内容'],['留白','控制密度']].forEach((a,i)=>{let x=6.43+i*1.48;line(s,x,4.82,x+1.22,4.82,'68888D',1);txt(s,a[0],x,5.07,1.25,.32,18,C.white,true);txt(s,a[1],x,5.55,1.25,.26,12,'B7D2CE')});
// 8 production
s=base('07  /  EDITABLE PRODUCTION','设计完成后，文件还要方便修改',8,false,'制作前约定文字、形状、图片和图表各自的编辑深度。');
box(s,.75,2.45,5.6,3.57,C.navy,.2);box(s,1.05,2.72,5.0,3.03,C.paper,.12);box(s,1.28,2.96,4.54,.49,C.teal,.09);txt(s,'标题与正文：原生文本',1.48,3.07,4.15,.23,13,C.white,true);box(s,1.28,3.65,2.14,1.62,C.mint,.12);box(s,3.61,3.65,1.97,1.62,C.sand,.12);txt(s,'图形',1.52,4.15,1.4,.34,20,C.ink,true);txt(s,'素材',3.87,4.15,1.4,.34,20,C.ink,true);
[['文字','可以修改标题和正文'],['图形','独立调整形状与颜色'],['图表','根据需要选择可编辑方式'],['图片','可替换或裁切的独立素材']].forEach((a,i)=>{let y=2.61+i*.80;dot(s,6.94,y+.09,.14,C.orange);txt(s,a[0],7.22,y,1.25,.33,18,C.ink,true);txt(s,a[1],8.72,y,3.76,.34,15,C.slate);line(s,7.22,y+.59,12.48,y+.59,C.line,.8)});
// 9 QA
s=base('08  /  QUALITY ASSURANCE','真正的验收，发生在导出的文件里',9,false,'内容、视觉、结构和使用表现分别检查，证据互不替代。');
box(s,.75,2.43,3.68,3.65,C.pale,.20);txt(s,'QUALITY',1.04,2.80,2.9,.3,13,C.teal,true,{charSpacing:1});txt(s,'完成制作',1.04,3.39,2.9,.52,29,C.ink,true);txt(s,'只是起点',1.04,4.08,2.9,.52,en?24:29,C.ink,true);line(s,1.04,4.91,3.91,4.91,'A6C5B7',1.2);txt(s,'实际文件可用，才准备交付',1.04,5.36,2.94,.4,14,C.slate);
[['内容与依据','核对文字、数字和来源'],['对象与结构','检查文字、图形与编辑能力'],['真实渲染','逐页检查字体、层级和遮挡'],['使用与放映','核实目标软件、保存重开和播放']].forEach((a,i)=>{let y=2.57+i*.87;txt(s,'0'+(i+1),4.95,y,.5,.29,13,C.orange,true);txt(s,a[0],5.55,y,2.7,.35,19,C.ink,true);txt(s,a[1],8.45,y,3.95,.34,14,C.slate);line(s,5.55,y+.62,12.49,y+.62,C.line,.8)});
// 10 close
s=pptx.addSlide();s.background={color:C.dark};s.addImage({path:image,altText:"Abstract paper-art path",x:6.25,y:0,w:7.08,h:7.5,sizingMethod:'crop'});box(s,0,0,6.25,7.5,C.dark,0);txt(s,'EASY FOR PPT',.74,.64,4.4,.24,10,'A8D1C6',true,{charSpacing:.8});txt(s,'好内容',.72,1.84,4.9,.72,43,C.white,true);txt(s,'值得被看见',.72,2.72,4.9,.72,en?32:43,C.white,true);box(s,.75,3.66,.90,.05,C.orange,0);txt(s,'从策划，到设计，再到可靠交付',.75,4.29,5.0,.40,18,'C4D9D6');txt(s,'清晰  /  有序  /  可用',.75,5.04,4.9,.38,15,'98BAB6');
pptx.writeFile({fileName:path.join(__dirname,`Easy-for-PPT-showcase.${lang}.pptx`)});
