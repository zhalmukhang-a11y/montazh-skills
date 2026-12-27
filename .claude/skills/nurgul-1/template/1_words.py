# python3 1_words.py ИСХОДНИК [язык: kk-ru | ru | kk] -> src30.mp4 (1080x1920, 30 к/с), words.json
import sys,json,subprocess,os
from asr import audio,words
f=sys.argv[1]; lang=sys.argv[2] if len(sys.argv)>2 else 'kk-ru'
p=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate:stream_side_data=rotation','-of','json',f],capture_output=True,text=True).stdout
s=json.loads(p)['streams'][0]; rot=any(d.get('rotation') for d in s.get('side_data_list',[]))
if os.path.lexists('src30.mp4'): os.remove('src30.mp4')
if (s['width'],s['height'],s['r_frame_rate'])==(1080,1920,'30/1') and not rot: os.symlink(os.path.abspath(f),'src30.mp4')
else: subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','src30.mp4'],check=True)
W=words(audio('src30.mp4'),lang); json.dump(W,open('words.json','w'),ensure_ascii=False)
print(' '.join(f'{w[0]}|{w[2]}' for w in W))
print('\nПАУЗЫ/«ээ»:',' '.join(f'{a[1]}-{b[0]}' for a,b in zip(W,W[1:]) if b[0]-a[1]>.42))
