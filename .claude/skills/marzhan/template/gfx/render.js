const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
// usage: node render2.js data.json out(.mov|dir for stills) mode [args]
(async()=>{
 const [dataF,out,mode,...rest]=process.argv.slice(2);const D=fs.readFileSync(dataF,'utf8');
 const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
 await pg.addInitScript(`window.DATA=${D}`);
 await pg.goto('file://'+__dirname+'/index.html');await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(300);
 if(mode==='stills'){for(const t of rest.map(Number)){await pg.evaluate(t=>render(t),t);await pg.screenshot({path:`${out}/s_${t}.png`,omitBackground:true});}}
 else{const f0=+rest[0],f1=+rest[1];
  const ff=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-c:v','png','-pix_fmt','rgba',out],{stdio:['pipe','inherit','inherit']});
  for(let i=f0;i<f1;i++){await pg.evaluate(t=>render(t),i/30);const buf=await pg.screenshot({omitBackground:true});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%300==0)console.log('frame',i);}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));}
 await b.close();})();
