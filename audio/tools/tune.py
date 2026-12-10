# measure sounding pitch of each pitched sample -> JSON manifest {inst: [[note, rootMidiFloat], ...]}
import numpy as np, subprocess, sys, os, re, math, json
D = sys.argv[1]; NOTE = {'C':0,'Cs':1,'D':2,'Ds':3,'E':4,'F':5,'Fs':6,'G':7,'Gs':8,'A':9,'As':10,'B':11}
OCT_UP = {'balafon','bowpad','chimes','dantranh','glock','harmonica','marimba','ocarina','recorder','strum','vibes','vibesbow','xylo','kalimba'}
man = {}
for f in sorted(os.listdir(D)):
    m = re.match(r'([a-z]+)_([A-G]s?\d)\.mp3$', f)
    if not m: continue
    inst, note = m.group(1), m.group(2)
    mm = re.match(r'([A-G]s?)(\d)', note); midi = 12*(int(mm.group(2))+1) + NOTE[mm.group(1)] + (12 if inst in OCT_UP else 0)
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',os.path.join(D,f),'-f','f32le','-ac','1','-ar','44100','-'],capture_output=True).stdout, dtype=np.float32)
    seg = x[int(.05*44100):int(.7*44100)]; n = 1 << 18
    sp = np.abs(np.fft.rfft(seg*np.hanning(len(seg)), n)); fr = np.fft.rfftfreq(n, 1/44100)
    exp = 440*2**((midi-69)/12)
    best = None
    for h in (1, 2, 3):  # fundamental or low harmonics, whichever peak is strongest, refined
        idx = np.where((fr > exp*h*2**(-1/12)) & (fr < exp*h*2**(1/12)))[0]
        i = idx[np.argmax(sp[idx])]
        a, b, c = np.log(sp[i-1]+1e-12), np.log(sp[i]+1e-12), np.log(sp[i+1]+1e-12)
        p = .5*(a-c)/(a-2*b+c); fz = (i+p)*fr[1]/h
        if best is None or sp[i] > best[0]: best = (sp[i], fz)
    root = 69 + 12*math.log2(best[1]/440)
    man.setdefault(inst, []).append([note, round(root, 2)])
    print(f"{f:20} nominal {midi} measured {root:.2f} ({(root-midi)*100:+.0f}c)", file=sys.stderr)
for k in man: man[k].sort(key=lambda r: r[1])
print(json.dumps(man, separators=(',', ':')))
