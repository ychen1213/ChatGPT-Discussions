// Optional QA. Requires Node, playwright and Chrome. Use CHROME_PATH to override.
const {chromium}=require('playwright'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const file=s=>path.resolve(__dirname,'..',s);
const csv=n=>fs.readFileSync(file(n),'utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split(','));
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
try{
 const p=await browser.newPage({viewport:{width:1080,height:1050},deviceScaleFactor:1.5});
 await p.context().setOffline(true);p.setDefaultTimeout(6500);
 const errors=[];p.on('pageerror',e=>errors.push(String(e)));
 const text=id=>p.locator('#'+id).innerText();
 const tab=id=>p.locator('#'+id+' tbody tr').evaluateAll(rows=>rows.map(r=>[...r.cells].map(c=>c.innerText)));
 const go=n=>p.goto(pathToFileURL(file('tools/PH-'+n+'.html')).toString());
 const upload=async(a,b,n)=>{
 const content=fs.readFileSync(file(n),'utf8').replace(/\r/g,'').trim();
 await p.locator('#'+a).setInputFiles(file(n));
 await p.waitForFunction(([b,t])=>document.querySelector('#'+b).value.trim()===t,[b,content])};
 const pic=async(css,n,h=700)=>{
 const L=p.locator(css).first(); await L.scrollIntoViewIfNeeded();
 const {x,y,width,height}=await L.boundingBox();let scroll=await p.evaluate(()=>window.scrollY);
 await p.screenshot({clip:{x,y:scroll+y,width,height:Math.min(height,h)},fullPage:true,path:file('fig/'+n+'.png')});
 console.log(n,Math.round(width),Math.round(height))};
 const log={};
 await go('first');
 for(const [round,src,sim] of [['initial','03-calibration','02-rcwa/step1'],['polar','03-calibration','02-rcwa/step2'],['rank','03-calibration','02-rcwa/short'],['valid','04-validation','05-results/frozen']]){
 await upload('siteFile','points',src+'/sites.csv');await upload('modelFile','library',sim+'.csv');
 await p.locator('#tol').fill('5');await p.locator('#run').click();
 assert.equal(await text('err'),'');
 log[round]={counts:await text('counts'),base:await tab('base'),ranks:await tab('rank')};
 if(round==='initial'){
 await pic('#user','ui-load');await pic('section:has(#base)','ui-base',328);await pic('#detail','ui-detail');
 console.log(JSON.stringify(log.initial.base));}
 if(round==='polar'){
 log.pairSP=await tab('polar'); await pic('#pol','ui-SP');
 await p.locator('#pair').selectOption('6');log.pairSD=await tab('polar');await pic('#pol','ui-SD');
 console.log(JSON.stringify(log.pairSD))}
 if(round==='rank'||round==='valid')await pic('#rank','ui-'+round,round==='rank'?398:510);
 }
 await go('sites');
 for(const part of ['03-calibration','04-validation']){
 await upload('siteFile','sites',part+'/sites.csv');
 if(part[0]+part[1]==='03'){
 await p.locator('#simInput summary').click();await upload('modelFile','models','05-results/responses.csv');}
 await p.locator('#recalc').click();assert.equal(await text('errors'),'');
 await p.locator('#noise').fill('0.837');await p.locator('#wafer').selectOption('0');
 if(part.startsWith('03')){await pic('#inputs','ui-siteInput');await pic('.charts','ui-charts');await pic('#betas','ui-beta',320)}
 log[part]={betas:await tab('betas')};
 const a=csv(part+'/spatial.csv');
 for(const target of ['C2','C4','S','P','D','C3']){
 await p.locator('#held').selectOption(target);
 let rows=await tab('scores');assert.equal(rows.length,15);
 for(let [name,num,err] of rows){
 const py=a.find(r=>r[0]===target&&r[1]===name);
 assert.ok(Math.abs(+py[3]-Number(err))<.00051,[target,name,py[3],err].join(' '))}
 log[part][target]=rows;
 if(target==='C3'&&part.startsWith('04'))await pic('section:has(#scores)','ui-scores',562)
 }}
 assert.deepEqual(errors,[]);
 console.log('180 spatial checks passed',log.valid.ranks.map(a=>a.slice(0,2)));
 fs.writeFileSync(file('05-results/ui.json'),JSON.stringify(log,null,2));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
