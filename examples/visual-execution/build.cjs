const path=require('path');
const {build}=require('../../skills/easy-for-ppt/assets/visual-example.cjs');
build({titleFont:process.argv[2]||'Heiti SC',filename:process.argv[3]||path.join(__dirname,'visual-execution.pptx')}).catch(e=>{console.error(e.message);process.exitCode=1;});
