# usage: python3 scripts/denoise.py work/c1
# Убирает шум машины/улицы из work/cN/cut.mp4 (оригинал сохраняет как cut_orig.mp4). Голос остаётся.
import sys, os, subprocess, soundfile as sf, noisereduce as nr
D = sys.argv[1]; src = f'{D}/cut_orig.mp4'
if not os.path.exists(src): os.rename(f'{D}/cut.mp4', src)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-ar', '48000', f'{D}/a_orig.wav'], check=True)
y, sr = sf.read(f'{D}/a_orig.wav')
o = nr.reduce_noise(y=y, sr=sr, stationary=False, prop_decrease=0.9, time_constant_s=0.8,
                    thresh_n_mult_nonstationary=1.2, freq_mask_smooth_hz=300, time_mask_smooth_ms=50)
sf.write(f'{D}/a_nr.wav', o, sr)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/a_nr.wav', '-af', 'highpass=f=90', f'{D}/a_final.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', f'{D}/a_final.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{D}/cut.mp4'], check=True)
print('Шум убран:', f'{D}/cut.mp4')
