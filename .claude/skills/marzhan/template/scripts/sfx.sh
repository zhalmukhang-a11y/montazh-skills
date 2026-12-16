#!/bin/bash
# Синтезирует звуки (вжух, поп, дзынь, удар, клик) и тихий эмбиент-пэд → work/sfx/
set -e; mkdir -p work/sfx; cd work/sfx; F="-hide_banner -loglevel error -y"
ffmpeg $F -f lavfi -i "anoisesrc=d=0.45:c=pink:a=0.6" -af "highpass=f=300,lowpass=f=5000,afade=t=in:d=0.25:curve=exp,afade=t=out:st=0.25:d=0.2,volume=0.6" whoosh.wav
ffmpeg $F -f lavfi -i "sine=f=880:d=0.18" -af "afade=t=out:d=0.18:curve=exp,volume=0.5" pop.wav
ffmpeg $F -f lavfi -i "sine=f=1318:d=0.9" -f lavfi -i "sine=f=1760:d=0.9" -filter_complex "amix=2,afade=t=out:d=0.9:curve=exp,aecho=0.8:0.7:60:0.3,volume=0.5" ding.wav
ffmpeg $F -f lavfi -i "sine=f=60:d=0.5" -af "afade=t=out:d=0.5:curve=exp,volume=1.2" boom.wav
ffmpeg $F -f lavfi -i "anoisesrc=d=0.06:c=white:a=0.5" -af "highpass=f=2000,afade=t=out:d=0.06" click.wav
ffmpeg $F -f lavfi -i "aevalsrc='0.05*(sin(2*PI*220*t)+sin(2*PI*261.6*t)+sin(2*PI*329.6*t))*(lt(mod(t,16),4))+0.05*(sin(2*PI*174.6*t)+sin(2*PI*220*t)+sin(2*PI*261.6*t))*(gte(mod(t,16),4)*lt(mod(t,16),8))+0.05*(sin(2*PI*130.8*t)+sin(2*PI*196*t)+sin(2*PI*329.6*t))*(gte(mod(t,16),8)*lt(mod(t,16),12))+0.05*(sin(2*PI*196*t)+sin(2*PI*246.9*t)+sin(2*PI*293.7*t))*gte(mod(t,16),12)':s=44100:d=120" -af "lowpass=f=1200,aecho=0.8:0.85:400|700:0.4|0.3,aeval='val(0)*(0.25+0.75*pow(sin(PI*mod(t,4)/4),0.6))':c=same,lowpass=f=1000,volume=0.8" pad.wav
echo "звуки готовы"
