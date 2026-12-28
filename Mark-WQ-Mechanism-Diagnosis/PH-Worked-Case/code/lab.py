"""Build the portable lesson. Only the labelled synthetic example tables are embedded."""
import json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def data(f):return (D/f).read_text(encoding='utf-8-sig')
sources={k:data(v) for k,v in {'first':'tools/PH-first.html','sites':'tools/PH-sites.html','T':'03-calibration/sites.csv','V':'04-validation/sites.csv','step1':'02-rcwa/step1.csv','step2':'02-rcwa/step2.csv','short':'02-rcwa/short.csv','responses':'05-results/responses.csv','frozen':'05-results/frozen.csv'}.items()}
template=r"""<!DOCTYPE html>
<html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';frame-src 'self' about:;script-src 'unsafe-inline';style-src 'unsafe-inline';img-src data:;connect-src 'none'">
<title>PH 逐点四色 · 七步实训</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#193b4e;background:#f2f7f8;font:15px/1.65 system-ui,"Microsoft YaHei",sans-serif}header{background:#11364b;color:#fff;padding:14px 3vw;display:flex;align-items:center;gap:25px}header strong{letter-spacing:1px;font-size:18px}header span{color:#bae5df;font-size:13px} header a{margin-left:auto;color:white}main{display:grid;grid-template-columns:265px minmax(0,1fr);height:calc(100dvh - 59px)}aside{padding:17px 16px;background:white;border-right:1px solid #d6e4e7;overflow:auto}nav{display:grid;gap:4px}button,select{font:inherit;color:inherit;cursor:pointer;border:1px solid #c8dadc;padding:7px 11px;background:white;border-radius:6px}nav button{width:100%;text-align:left;display:flex;align-items:center;gap:15px;border:0;padding:9px 13px}nav b{font:600 13px monospace;color:#43908a}button:hover{background:#edf5f5}nav [aria-current=true],button.next{background:#00776e;color:white}nav [aria-current=true] b{color:#beebe2}button:disabled{opacity:.4;cursor:default}hr{border:0;border-top:1px solid #d2e3e4;margin:16px 0}h1{font-size:18px;margin:0}#ref{font-size:13px;color:#00776e;font-weight:bold}#instruction{font-size:14px;line-height:1.8}code{word-break:break-all;font-size:13px}#files{font-size:12.5px;color:#536d7b;line-height:1.8}section{display:flex;flex-direction:column;min-height:0;min-width:0}.bar{padding:12px 18px;display:flex;gap:8px;align-items:center;background:white;border-bottom:1px solid #d6e4e7;flex-wrap:wrap}.bar button{font-size:13px}#prev{margin-left:auto}summary{font-size:14px;font-weight:600;cursor:pointer;color:#00675f}details{border-left:3px solid #e6a04c;background:#fff7ec;padding:9px 13px;font-size:14px}#answer{margin:8px 0}iframe{width:100%;flex:1;min-height:0;border:0}small{display:block;font-size:12px;color:#5b7481;margin-top:10px}#state{color:#637f89;font-size:12px}a{color:#006961}#smallnav{display:none}
@media(max-width:890px){header span,nav,hr,#files,small{display:none}#smallnav{display:block;width:100%;margin-bottom:7px}header{padding:9px 13px}header strong{font-size:15px}main{height:auto;display:block}aside{padding:12px}#instruction{margin:5px 0}.bar{padding:10px}h1{font-size:15px}iframe{min-height:76dvh}#state{display:none}}
</style>
<header><strong>PH / WQ　七步实训</strong><span>三维仿真 × 合成量测　·　全程离线</span><a href="PH-WQ-Guide.pdf" target="_blank">打开图文教材 ↗</a></header>
<main><aside><nav></nav><select id="smallnav" aria-label="选择步骤"></select><hr>
<div id="ref"></div><p id="instruction"></p><details id="reveal"><summary>核对本步结果</summary><p id="answer"></p></details><hr>
<div id="files"></div><small>页面已将案例填到原程序的文本框，文件选择框显示空白是正常的。切换步骤会清除手动修改。</small>
<small>本练习使用虚拟晶圆。要换自己的数据，请单独打开 <a href="tools/PH-first.html" target="_blank">PH-first</a> 或 <a href="tools/PH-sites.html" target="_blank">PH-sites</a>。</small>
</aside><section><div class="bar"><h1></h1><span id="state"></span>
<button id="prev">上一步</button><button id="input">看输入</button><button id="reset">重算本步</button><button id="next" class="next">下一步</button></div>
<iframe title="预填合成数据的离线计算器"></iframe></section></main>
<script>
const files=@@DATA@@;
const lessons=[
['共同倍率','T','step1','base','10–12','观察三个结构在同一颜色需要的倍率。哪一色的三个数最难用同一个乘数解释？','C3 的最小残差是 26.15%。S 需要 1.734 倍，D 只需要 1.090 倍。只有共同倍率的模型不足。'],
['预测斜向结构','T','step2','pol','13','用 S 和 P 解偏振混合，再预测未参与求解的 D。留意 C4 的占比是否在物理范围内。','C3 的 D 预测高 9.31%，C4 显示界外。两点的偏振响应接近时，向外预测会放大误差。'],
['交换留出结构','T','step2','pol','14','这次用 S 和 D 拟合，预测 P。对比三色的有效正交占比和上一组外推结果。','三色 p 约为 7.07%、6.37%、6.35%。P 的三个有符号误差均在 ±2.3% 以内。不能据此直接认定机台漏光。'],
['候选竞争','T','short','rank','15–16、21','分别看直接误差和最差 E。比较 B06 与 A06。试着把容差改成 2，再回到候选表。','允许每色缩放时，三套谱的 6% 混合都能通过示例 5% 门槛。B06 的直接误差较低，但候选差距小于数值敏感性。'],
['片内变化','T','responses','charts','17–19','观察 T01 的片内图，再向下看协方差和遮挡表。先遮 C3，再遮 C2。对比 B_dh 和 B_dhp。','T 组遮 C3，B_dh 为 0.874 个对数点。遮 C2 后第三个方向使误差增大。P4 参照分母不稳。'],
['遮挡验证','V','responses','scores','20、22','换为六片独立 V，仿真方向不变。先看 C3，再把“暂时遮住”换为不同颜色或整类 Mark。','C3 的基准为 3.632，B_dh 降至 0.923。A_dh 为 0.947，差距很小。片内预测不能确定绝对 k。'],
['冻结绝对预测','V','frozen','rank','23–28','只读“直接误差”。比较 lock_B06、noG_B06 和 noG_A06。看完在教材第 24 节检查阶数，再揭盲。','冻结 A、B、C 在 28/6 下为 1.50%、1.31%、2.27%。切到 32/7 后 C 超过 5%。共同倍率单独不足，优先复核偏振，材料与增益仍有多解。']
];
const $=s=>document.querySelector(s),frame=$('iframe');
let step=0;
function load(i){
 step=i;const [title,set,model,target,ref,ask,ans]=lessons[i],sp=model==='responses';
 $('h1').textContent=title;$('#state').textContent='正在计算';$('#ref').textContent='教材第 '+ref+' 节';$('#instruction').textContent=ask;$('#answer').textContent=ans;$('#reveal').open=false;
 $('#files').innerHTML='本步已预填<br><code>'+(set==='T'?'03-calibration':'04-validation')+'/sites.csv<br>'+(sp||model==='frozen'?'05-results':'02-rcwa')+'/'+model+'.csv</code>';
 $('#prev').disabled=i===0;$('#next').textContent=i===lessons.length-1?'回到第一步':'下一步';$('#smallnav').value=i;
 [...$('nav').children].forEach((b,j)=>b.setAttribute('aria-current',i===j));
 frame.onload=()=>{
   if(i!==step)return;
   const d=frame.contentDocument,g=id=>d.getElementById(id);
   function choose(id,v){g(id).value=v;g(id).dispatchEvent(new frame.contentWindow.Event('change'))}
   if(sp){g('sites').value=files[set];g('models').value=files[model];g('noise').value='0.837';g('held').value='C3';g('recalc').click()}
   else{g('points').value=files[set];g('library').value=files[model];g('tol').value='5';g('pair').value=i===2?'6':'3';g('run').click()}
   const err=g(sp?'errors':'err').textContent;$('#state').textContent=err|| (set==='T'?'训练  ·  12 片 408 点':'留出  ·  6 片 204 点');
   if(!err)requestAnimationFrame(()=>{
     const el=target==='charts'?d.querySelector('.charts'):g(target);
     frame.contentWindow.scrollTo(0,el.getBoundingClientRect().top+frame.contentWindow.scrollY-(target==='scores'?200:target==='rank'?62:35));
   })
 };
 frame.srcdoc=files[sp?'sites':'first'];
}
lessons.forEach(([title],i)=>{let b=document.createElement('button');b.innerHTML='<b>0'+(i+1)+'</b>'+title;b.onclick=()=>load(i);$('nav').append(b);$('#smallnav').add(new Option((i+1)+'　'+title,i))});
$('#smallnav').onchange=e=>load(+e.target.value);$('#prev').onclick=()=>load(step-1);$('#reset').onclick=()=>load(step);$('#next').onclick=()=>load((step+1)%lessons.length);
$('#input').onclick=()=>{const d=frame.contentDocument;if(d.getElementById('simInput'))d.getElementById('simInput').open=true;frame.contentWindow.scrollTo(0,0)};
load(0)
</script></html>"""
(D/'开始实训.html').write_text(template.replace('@@DATA@@',json.dumps(sources,ensure_ascii=False).replace('<',r'\u003c')),encoding='utf8')

