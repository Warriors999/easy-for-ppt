"""Package anonymous PNG renders in an offline, standalone ballot."""
import base64
import hashlib
from pathlib import Path
import sys
import json


def read_trial(folder):
    images = sorted(folder.glob('[A-E].png'))
    if not 2 <= len(images) <= 5:
        raise ValueError('expected 2–5 anonymous renders')
    data = [image.read_bytes() for image in images]
    trial = hashlib.sha256(b''.join(data)).hexdigest()[:16]
    return images, data, trial


def decode(folder, vote):
    images, _, trial = read_trial(folder)
    if vote.get('trial') != trial:
        raise ValueError('different trial')
    label = vote['choice']
    if label in {'平局','都需修改'}:
        return label
    if label not in {p.stem for p in images}:
        raise ValueError('invalid choice')
    return json.loads((folder/'key.json').read_text())[label]


def build(folder):
    images, data, trial = read_trial(folder)
    panels = ''.join(
        f'<figure><figcaption>{image.stem}</figcaption>'
        f'<img alt="方案 {image.stem}" src="data:image/png;base64,{base64.b64encode(blob).decode()}"></figure>'
        for image, blob in zip(images, data))
    buttons = ''.join(f'<option>{image.stem}</option>' for image in images)
    page = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>匿名看稿 · Easy for PPT</title>
<style>
body{max-width:1050px;margin:auto;padding:3vw;background:#f7f6f1;color:#102936;font:17px/1.6 system-ui}
h1{font-size:clamp(25px,4vw,38px);margin:0}figure{margin:28px 0}
figcaption{font:bold 24px/1.6 system-ui;color:#067367}img{width:100%;display:block}
select,input,button{font:inherit;padding:10px;border:1px solid #79918a;border-radius:5px}
input{flex:1;min-width:0}form{display:flex;gap:8px;flex-wrap:wrap}
button{background:#0d6058;color:white;cursor:pointer}
@media(max-width:600px){form{flex-direction:column}}
</style><h1>哪一页最容易讲清楚？</h1>
<p>先看第一眼读到什么，再看图文能否解释关系。可放大查看，选票只下载到本机。</p>
""" + panels + """
<form><select required aria-label="选择方案"><option value="">选择方案</option>""" + buttons + """
<option>平局</option><option>都需修改</option></select>
<input aria-label="理由" required pattern=".*\\S.*" maxlength="500" placeholder="哪里最有效，或哪里需要改？">
<button>导出意见</button></form>
<script>
document.querySelector('form').onsubmit=e=>{
 e.preventDefault();
 const [choice,reason]=e.target.elements;
 const vote={trial:'TRIAL_ID',choice:choice.value,reason:reason.value.trim()};
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify(vote)],{type:'application/json'}));
 a.download='vote-'+vote.trial+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
};
</script></html>""".replace('TRIAL_ID',trial)
    with (folder/'review.html').open('x',encoding='utf-8') as file:
        file.write(page)
    print(trial)


if __name__=='__main__':
    folder = Path(sys.argv[1])
    if len(sys.argv) == 2:
        build(folder)
    else:
        vote = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
        print(json.dumps(dict(vote, selected=decode(folder, vote)), ensure_ascii=False))
