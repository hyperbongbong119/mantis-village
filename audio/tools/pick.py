# builds the download list (inst_note -> VCSL path) from strudel's vcsl.json index
import json, sys
d = json.load(open(sys.argv[1]))
P = {  # our name: (vcsl key, [notes])
 'piano': ('steinway', ['C2','C3','F#3','C4','F#4','C5','F#5','C6']),
 'kalimba': ('kalimba2', ['G3','C#4','G4','C#5','G#5','C#6']),
 'marimba': ('marimba', ['F3','C4','G4','F5','C6']),
 'glock': ('glockenspiel', ['G4','C5','G5','C6','G6']),
 'vibes': ('vibraphone_soft', ['C3','G3','D4','A4','E5']),
 'vibesbow': ('vibraphone_bowed', ['E3','D4','A4']),
 'harp': ('harp', ['D2','C3','G3','D4','A4','E5','B5']),
 'bowpad': ('psaltery_bow', ['C4','F#4','C5','F#5']),
 'recorder': ('recorder_alto_sus', ['F3','C4','F#4','C5','E5']),
 'ocarina': ('ocarina', ['A3','D4','A4','C#5']),
 'harmonica': ('harmonica_soft', ['C3','G3','C4','G4','C5']),
 'strum': ('strumstick', ['D2','A2','E3','B3','E4','A4']),
 'dantranh': ('dantranh', ['B2','F#3','C#4','G#4']),
 'chimes': ('handchimes', ['C4','F#4','C5','F#5','C6']),
 'balafon': ('balafon_soft', ['F3','C4','F4','C5']),
 'xylo': ('xylophone_soft_pp', ['G4','C5','G5','C6']),
}
PERC = {
 'shaker': ('shaker_small', [0, 2]), 'wood': ('woodblock', [7, 2]), 'clave': ('clave', [0]), 'slit': ('slitdrum', [1, 4]),
 'frame': ('framedrum', [0, 1]), 'tamb': ('tambourine', [5]), 'sleigh': ('sleighbells', [0, 2]), 'tri': ('triangles', [4]),
 'fcym': ('fingercymbal', [0]), 'darbuka': ('darbuka', [0, 4]), 'bongo': ('bongo', [0, 6]), 'cabasa': ('cabasa', [2]),
 'marktree': ('marktrees', [4, 5]), 'ocean': ('oceandrum', [0, 1]), 'ratchet': ('ratchet', [3]), 'guiro': ('guiro', [4]),
 'horn': ('trainwhistle', [4]), 'handbell': ('handbells', [0, 1]),
}
out = []
for k, (v, notes) in P.items():
    for n in notes: out.append((k + '_' + n.replace('#', 's'), d[v][n]))
for k, (v, idx) in PERC.items():
    lst = d[v]
    for j, i in enumerate(idx): out.append((k + '_' + str(j + 1), lst[i]))
for a, b in out: print(a + '\t' + b)
