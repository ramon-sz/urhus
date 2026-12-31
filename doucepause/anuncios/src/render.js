const {chromium}=require('playwright'),{spawn}=require('child_process');
(async()=>{const h=process.argv[2],stills=process.argv[3];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/video.html?h='+h);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
if(stills){for(const t of [1.8,4.5,7.8,10.6,14]){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${stills}/f${h}_${t}.jpg`,type:'jpeg'})}await b.close();return}
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-r','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',`/tmp/v${h}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<450;i++){await p.evaluate(t=>seek(t),i/30);const s=await p.screenshot({type:'jpeg',quality:95});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r));await b.close()})()
