// node render_subs.mjs work/c1              -> out/c1.mp4 (нарезка + графика + финал, громкость под Reels)
// node render_subs.mjs work/c1 still 2 9.5 -> work/c1/still_2.png … (проверочные кадры)
import puppeteer from 'puppeteer-core';
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';

const [D, mode, ...ts] = process.argv.slice(2);  // D = папка клипа, напр. work/c1
const CHROME = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome'].find(f => fs.existsSync(f));
if (!CHROME) { console.error('Не нашёл Google Chrome. Установи его с google.com/chrome и запусти снова.'); process.exit(1); }
const OV = JSON.parse(fs.readFileSync(D + '/overlay.json', 'utf8')); const duration = OV.duration;
const VIDS = OV.inserts.filter(i => i.mode === 'vid');
const VIN = VIDS.flatMap(i => ['-i', i.video]);
const VF = VIDS.map((i, k) => { const d = (i.t1 - i.t0).toFixed(2), x = `(iw-ih*9/16)*${i.cx}`;
  return `[${k + 2}:v]trim=start=${i.ss}:duration=${d},setpts=PTS-STARTPTS+${i.t0}/TB,crop=ih*9/16:ih:${x}:0,scale=1080:1920,setsar=1,format=yuva420p,fade=t=in:st=${i.t0}:d=0.25:alpha=1,fade=t=out:st=${(i.t1 - 0.25).toFixed(2)}:d=0.25:alpha=1[b${k}];[vv${k}][b${k}]overlay=eof_action=pass[vv${k + 1}];`; }).join('');
const BLUR = OV.inserts.filter(i => (i.mode || 'full') === 'full').map(i => `between(t,${i.t0 + 0.05},${i.t1 - 0.05})`).concat(OV.endAt ? [`gte(t,${OV.endAt})`] : []).join('+') || '0';
fs.mkdirSync(D + '/subframes', { recursive: true }); fs.mkdirSync('out', { recursive: true });

const browser = await puppeteer.launch({ headless: true, executablePath: CHROME, args: ['--allow-file-access-from-files'] });
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 1920 });
await page.goto('file://' + path.resolve('subs.html'), { waitUntil: 'networkidle0' });
await page.evaluate(() => document.fonts.ready);
await page.evaluate(d => setup(d), OV);

if (mode === 'still') {
  for (const t of ts.map(Number)) {
    const bl = OV.inserts.some(i => (i.mode || 'full') === 'full' && t > i.t0 && t < i.t1) || (OV.endAt && t >= OV.endAt);
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(OV.endAt ? Math.min(t, OV.endAt - 0.1) : t), '-i', D + '/cut.mp4', '-frames:v', '1', ...(bl ? ['-vf', 'boxblur=22:2,eq=brightness=-0.05'] : []), D + '/_bg.png']);
    await page.evaluate(t => render(t), t);
    await page.screenshot({ path: D + '/_sub.png', omitBackground: true });
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', D + '/_bg.png', '-i', D + '/_sub.png', '-filter_complex', 'overlay', `${D}/still_${t}.png`]);
  }
  console.log(`Кадры: ${D}/still_*.png`);
} else {
  fs.readdirSync(D + '/subframes').forEach(f => fs.rmSync(D + '/subframes/' + f));
  const n = Math.round(duration * 30);
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => render(t), i / 30);
    await page.screenshot({ path: `${D}/subframes/s${String(i).padStart(5, '0')}.png`, omitBackground: true });
    if (i % 30 === 0) process.stdout.write(`\rсубтитры: ${Math.round(i / n * 100)}%`);
  }
  console.log('\nсклеиваю…');
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', D + '/cut.mp4', '-framerate', '30', '-i', D + '/subframes/s%05d.png', ...VIN,
    '-filter_complex', `[0:v]tpad=stop_mode=clone:stop_duration=${OV.endAt ? (duration - OV.endAt + 0.1).toFixed(2) : 0},split[va][vb];[vb]boxblur=22:2,eq=brightness=-0.05[bl];[va][bl]overlay=enable='${BLUR}'[vv0];${VF}[vv${VIDS.length}][1:v]overlay=eof_action=pass[v];[0:a]apad=whole_dur=${duration.toFixed(2)},loudnorm=I=-14:TP=-1.5[a]`, '-t', duration.toFixed(2), '-map', '[v]', '-map', '[a]',
    '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'out/' + path.basename(D) + '.mp4']);
  console.log('Готово: out/' + path.basename(D) + '.mp4');
}
await browser.close();
