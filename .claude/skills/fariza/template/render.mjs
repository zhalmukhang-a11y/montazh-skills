// node render.mjs still 1.2 13 40  -> work/still_<t>.png (кадры для проверки дизайна)
// node render.mjs                  -> out/final.mp4 (база + титры + work/mix.wav)
import puppeteer from 'puppeteer-core';
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';

const [mode, ...ts] = process.argv.slice(2);
const CHROME = ['/usr/bin/google-chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  'C:/Program Files/Google/Chrome/Application/chrome.exe'].find(f => fs.existsSync(f));
if (!CHROME) { console.error('Не нашёл Google Chrome.'); process.exit(1); }
const { duration, subs, head, ev } = JSON.parse(fs.readFileSync('work/data.json', 'utf8'));
fs.mkdirSync('work/frames', { recursive: true }); fs.mkdirSync('out', { recursive: true });

const browser = await puppeteer.launch({ headless: true, executablePath: CHROME, args: ['--allow-file-access-from-files'] });
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 1920 });
await page.goto('file://' + path.resolve('style.html'), { waitUntil: 'networkidle0' });
// предзагрузка всех стикеров, чтобы картинка не опаздывала на смене
const files = [...new Set(ev.st.map(s => s.f))];
await page.evaluate(fs_ => Promise.all(fs_.map(f => new Promise(r => { const i = new Image(); i.onload = i.onerror = r; i.src = 'a/st/' + f + '.svg'; document.getElementById('pre').appendChild(i); }))), files);
await page.evaluate((s, h) => { window.SUBS = s; window.HEAD = h[0]; window.EV = h[1]; }, subs, [head, ev]);
await page.evaluate(() => document.fonts.ready);

if (mode === 'still') {
  for (const t of ts.map(Number)) {
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', 'work/base.mp4', '-ss', String(t), '-frames:v', '1', 'work/_bg.png']);
    await page.evaluate(t => render(t), t);
    await page.screenshot({ path: 'work/_ov.png', omitBackground: true });
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', 'work/_bg.png', '-i', 'work/_ov.png', '-filter_complex', 'overlay', `work/still_${t}.png`]);
  }
  console.log('Кадры: work/still_*.png');
} else {
  fs.readdirSync('work/frames').forEach(f => fs.rmSync('work/frames/' + f));
  const n = Math.round(duration * 30);
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => render(t), i / 30);
    await page.screenshot({ path: `work/frames/f${String(i).padStart(5, '0')}.png`, omitBackground: true });
    if (i % 150 === 0) console.log(`титры: ${Math.round(i / n * 100)}%`);
  }
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', 'work/base.mp4', '-framerate', '30', '-i', 'work/frames/f%05d.png', '-i', 'work/mix.wav',
    '-filter_complex', '[0:v][1:v]overlay=eof_action=pass[v]', '-map', '[v]', '-map', '2:a',
    '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/final.mp4']);
  console.log('Готово: out/final.mp4');
}
await browser.close();
