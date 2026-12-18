"""NIGHT 8: map the 12 saved Speko results (ascending file mtime = call order; this session's file names are random letters, not timestamps)
to vo13/rawNN.wav. Run: python3 -I vo13_grab.py [results dir]"""
import glob, json, os, re, shutil, subprocess, sys
sys.path.insert(0, "/home/claude/work")
import script18 as S
d = sys.argv[1] if len(sys.argv) > 1 else "/root/.claude/projects/-home-claude-rules-after-dark-videos/7ce21a7d-3e27-5f0d-9e67-53a3e81b06e0/tool-results/"
fs = sorted(glob.glob(d + "mcp-Speko-audio_synthesize-*.txt"), key=os.path.getmtime)
assert len(fs) == len(S.LINES), len(fs)
os.makedirs("/home/claude/work/vo13", exist_ok=True)
for lid, f in zip(sorted(S.LINES), fs):
    arr = json.load(open(f))
    blob = None
    for a in arr:
        mm = re.search(r"(/[^\s\"']*mcp-Speko-blob-[^\s\"']*\.wav)", a.get("text", ""))
        if mm:
            blob = mm.group(1); break
    assert blob and os.path.exists(blob), f
    dst = f"/home/claude/work/vo13/raw{lid:02d}.wav"
    shutil.copy(blob, dst)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst], capture_output=True, text=True).stdout.strip()
    print(f"{lid:2d} {float(dur):6.2f}s  {S.LINES[lid]}")
