import puppeteer from 'puppeteer-core';import path from 'path';
const [k,n,N]=process.argv.slice(2).map(Number);
const b=await puppeteer.launch({headless:true,executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--allow-file-access-from-files','--disable-web-security']});
const p=await b.newPage();await p.setViewport({width:1080,height:1920});await p.goto('file://'+path.resolve('video.html'),{waitUntil:'networkidle0'});await p.evaluate(()=>window.READY);
for(let i=Math.floor(N*k/n);i<Math.floor(N*(k+1)/n);i++){await p.evaluate(t=>render(t),(i+.02)/30);await p.screenshot({path:`frames/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:95})}
await b.close();
