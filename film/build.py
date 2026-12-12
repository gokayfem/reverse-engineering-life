from pathlib import Path
import json
src=Path(__file__).resolve().parent
sources={p.stem:p.read_text() for p in sorted(src.glob('*.glsl'))}
engine_bundle='const LifeSources='+json.dumps(sources)+';\n'+'\n'.join((src/name).read_text() for name in ['engine.js','simulation.js','scenes.js'])+'\n'
bundle=engine_bundle+(src/'viewer.js').read_text()
if __name__=='__main__':
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><title>Reverse Engineering Life</title><meta name="viewport" content="width=device-width, initial-scale=1"><style>
*{box-sizing:border-box} [hidden]{display:none!important}body{color-scheme:dark;background:#101112;color:#eef0ed;margin:0 auto;padding:24px clamp(15px,5vw,65px);max-width:1520px;font:14px -apple-system,BlinkMacSystemFont,Arial,sans-serif}h1{font-size:clamp(22px,3vw,34px);margin:6px 0 20px;letter-spacing:-.045em}button,select,input{font:inherit;color:inherit;padding:8px 12px;cursor:pointer;background:#1a1c1e;border:1px solid #393c3e;border-radius:8px}p{line-height:1.5;color:#cbcfcf}
'''+(src/'life.css').read_text()+'''</style><header class="lf-small">REVERSE ENGINEERING LIFE &nbsp; / &nbsp; WEBGL 2</header><h1></h1><section id="life"></section><script>
'''+bundle+'''
function study(key){
 const i=LifeSeries.items.find(i=>i.key===key&&!i.film)||LifeSeries.items[0];
 document.querySelector('h1').textContent=i.title;
 LifeSeries.mount(document.querySelector('#life'),i,study,true);
}
study(location.hash.slice(1));
</script></html>'''
    (src/'studio.html').write_text(html)
