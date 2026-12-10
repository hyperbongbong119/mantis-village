#!/bin/bash
# proc.sh <dl dir> <out dir>: trim/mono/normalise/encode VCSL samples
IN=$1; OUT=$2; mkdir -p $OUT
len() { case $1 in
 piano*|pianosoft*) echo 4.5;; kalimba*) echo 2.2;; marimba*) echo 1.8;; glock*) echo 2.6;; vibes_*) echo 3.6;; vibesbow*) echo 5;;
 harp*) echo 3.2;; bowpad*) echo 5;; recorder*) echo 3.6;; ocarina*) echo 3.2;; harmonica*) echo 3.6;; strum*) echo 3.2;; dantranh*) echo 3.2;;
 chimes*) echo 3.6;; balafon*) echo 1.6;; xylo*) echo 1.6;; shaker*) echo 0.7;; wood*) echo 0.4;; clave*) echo 0.5;; slit*) echo 1.2;; frame*) echo 1.2;;
 tamb*) echo 1.3;; sleigh*) echo 1.6;; tri*) echo 2.6;; fcym*) echo 3.2;; darbuka*) echo 0.9;; bongo*) echo 0.7;; cabasa*) echo 0.9;; marktree*) echo 6.5;;
 ocean*) echo 9;; ratchet*) echo 1.6;; guiro*) echo 1.6;; horn*) echo 2.6;; handbell*) echo 3.2;; *) echo 3;; esac; }
for f in $IN/*.wav; do n=$(basename $f .wav); L=$(len $n); F=$(python3 -c "print(round($L*0.45,2))"); S=$(python3 -c "print(round($L-$F,2))")
  case $n in ocean*) TR="";; *) TR="silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.004,";; esac
  PK=$(ffmpeg -v info -i $f -af "pan=mono|c0=.5*c0+.5*c1,volumedetect" -f null - 2>&1 | grep max_volume | awk '{print $5}')
  G=$(python3 -c "print(-1.0-($PK))")
  ffmpeg -v error -y -i $f -af "pan=mono|c0=.5*c0+.5*c1,volume=${G}dB,${TR}atrim=0:$L,afade=t=in:d=0.003,afade=t=out:st=$S:d=$F,aresample=44100" -c:a libmp3lame -q:a 6 -ac 1 $OUT/$n.mp3 || echo "FAIL $n"
done
