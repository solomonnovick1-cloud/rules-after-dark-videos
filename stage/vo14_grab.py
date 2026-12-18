"""FINALE: copy the 12 Speko blob WAVs (ascending blob timestamp = call order) to vo14/rawNN.wav. Run: python3 -I vo14_grab.py <results dir>"""
import glob, re, shutil, sys
d = sys.argv[1]
fs = [f for f in sorted(glob.glob(d + "/mcp-Speko-blob-*.wav"), key=lambda f: int(re.search(r"blob-(\d+)-", f).group(1))) if int(re.search(r"blob-(\d+)-", f).group(1)) >= 1797628592000]
assert len(fs) == 12, len(fs)
for i, f in enumerate(fs, 1):
    shutil.copy(f, f"/home/claude/work/vo14/raw{i:02d}.wav")
