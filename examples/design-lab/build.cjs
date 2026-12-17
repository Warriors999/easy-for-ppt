// Controlled experiment: exact editorial order of the original showcase slide.
const PPT = require('pptxgenjs');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const out = path.resolve(process.argv[2] || '.local/trial');
const original = path.join(__dirname, '../showcase/Easy-for-PPT-showcase.zh-CN.pptx');
const copy = require('../showcase/expected-text.zh-CN.json').slides[3];
const fields = copy.split('\n');
if (fields.length !== 20 || fs.existsSync(out)) throw Error('Expected 20 fields and a new directory');
fs.mkdirSync(out, {recursive:true});
fs.writeFileSync(path.join(out,'expected.json'),JSON.stringify({slides:[{text:copy,min_text_shapes:20}]}));
execFileSync(process.env.EASY_PYTHON || 'python3',['-c',`
from pptx import Presentation
import sys
p=Presentation(sys.argv[1])
ids=p.slides._sldIdLst
for i,node in enumerate(list(ids)):
    if i != 3:
        p.part.drop_rel(node.rId)
        ids.remove(node)
p.save(sys.argv[2])
`, original,path.join(out,'original.pptx')]);

const ink='0D2636', mint='91D6C8', orange='FFAC71', white='FAF9F3', soft='C5DAD9';
async function produce(vertical){
  const p=new PPT();
  p.layout='LAYOUT_WIDE';
  const s=p.addSlide();
  s.background={color:ink};
  function text(index,x,y,w,h,fontSize,color=white,bold=false){
    s.addText(fields[index],{x,y,w,h,fontSize,color,bold,fontFace:'Heiti SC',margin:0,
      paraSpaceBefore:0,paraSpaceAfter:0,valign:'middle',objectName:fields[index]});
  }
  function block(x,y,w,h,color){
    s.addShape(p.ShapeType.rect,{x,y,w,h,line:{transparency:100},fill:{color}});
  }
  function arrow(x,y,w){
    s.addShape(p.ShapeType.line,{x,y,w,h:0,line:{color:orange,width:1.7,endArrowType:'triangle'}});
  }
  text(0,.7,.39,8,.24,12,mint,true);
  text(1,.68,.82,12,.65,34,white,true);
  text(2,.7,1.59,12,.39,17,soft);
  text(3,.7,6.94,10,.25,10,soft);
  text(4,12.27,6.94,.55,.25,10,soft);
  for(let i=0;i<3;i++){
    const n=5+i*5, accent=i===2?orange:mint;
    if(vertical){
      const y=2.38+i*1.4;
      block(.7,y,11.91,.012,'456271');
      text(n,.7,y+.15,1.26,1,46,accent);
      text(n+1,2.22,y+.18,3,1,27,white,true);
      text(n+2,5.64,y+.18,2.5,1,21,accent,true);
      text(n+3,8.81,y+.26,3.95,.4,17);
      text(n+4,8.81,y+.72,3.95,.4,17,soft);
      continue;
    }
    const x=.72+4.18*i;
    // These nested marks represent document contents, notes, and a composed page.
    if(i===0){
      block(x,2.44,2.55,1.62,white);
      [1.51,1.73,1.27,1.58,1.18].forEach((w,j)=>{
        block(x+.21+(j? .27:0),2.69+j*.24,w,j?.065:.115,j?'58908D':ink);
        if(j) block(x+.21,2.69+j*.24,.09,.08,'E27E45');
      });
    }else if(i===1){
      [mint,white,orange,white,mint,orange].forEach((c,j)=>{
        const a=x+(j%3)*.92,b=2.44+Math.floor(j/3)*.87;
        block(a,b,.8,.75,c);
        block(a+.11,b+.15,.47,.065,ink);
        block(a+.11,b+.3,.33,.04,'507678');
      });
    }else{
      block(x,2.44,2.88,1.62,white);
      block(x+.16,2.59,2.56,.3,ink);
      block(x+.16,3.01,1.12,.89,mint);
      [1.24,.98,1.09].forEach((w,j)=>block(x+1.48,3.05+j*.15,w,.055,'507678'));
      block(x+1.48,3.63,1.24,.27,orange);
    }
    if(i<2) arrow(x+2.98,3.26,.85);
    text(n,x,4.47,.59,.5,19,accent,true);
    text(n+1,x+.64,4.43,2.95,.55,25,white,true);
    text(n+2,x,5.15,3.51,.39,18,accent,true);
    text(n+3,x,5.69,3.82,.36,16,soft);
    text(n+4,x,6.09,3.82,.36,16,soft);
  }
  await p.writeFile({fileName:path.join(out,vertical?'rows.pptx':'story.pptx')});
}
produce(false).then(()=>produce(true));
