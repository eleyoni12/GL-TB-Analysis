const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const [,,mode,a,b,port]=process.argv; // mode: list "t1,t2,..." or range
const PORT=+port||8130;
const mime={'.js':'text/javascript','.mjs':'text/javascript','.html':'text/html','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'};
const srv=http.createServer((q,res)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){res.writeHead(404);res.end();return}res.writeHead(200,{'Content-Type':mime[path.extname(f)]||'application/octet-stream'});res.end(d)})}).listen(PORT);
(async()=>{const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('PAGEERR',e.message));p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('c:',t)});
await p.goto(`http://localhost:${PORT}/index.html`);await p.waitForFunction('window.ready',{timeout:120000});
let jobs=[];
if(mode==='list'){jobs=a.split(',').map(x=>({t:+x,f:`test_${(+x).toFixed(2)}.jpg`}))}
else{const s=+a,e=+b;for(let i=s;i<e;i++)jobs.push({t:i/24,f:`frames/f${String(i).padStart(5,'0')}.jpg`})}
let n=0;for(const j of jobs){await p.evaluate(`render(${j.t})`);await p.screenshot({path:j.f,type:'jpeg',quality:93});n++;if(n%50==0)console.log('done',n,'/',jobs.length)}
await br.close();srv.close();})();
