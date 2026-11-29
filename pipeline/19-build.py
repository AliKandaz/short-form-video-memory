# Video 19 ("How to Grow a Functioning Money Tree in Your Yard"): the edit (CLAUDE.md 6.2 Steps 7, 9 and 10; 29 Nov 2026).
# 18-build.py's machinery (place2, MINSTART and the masked three-frame join, the nearest source frame, the slow push-in,
# 16-overlays.py's captions, label and counter, the mix with each clip's own sound), with what video 19 needs:
# - per-clip frame rates: the hook and failure 5 are kling4_0 clips at 24 frames a second (wan2_7's are 30);
# - no colour shift: every stage picture was made on the one before with no tone drift (19-beat-sheet.md, Gate C);
# - SPARE: a generated sound put where a clip's own sound was left out (FC5 had a voice-like noise; W5_2 was nearly silent);
# - the bill of 19-bill.md, and the spoken total shown as $120,000.
#
#   python3 19-build.py <work dir> pilot [words]    (pilot-map: the time map and the beats only)
#     the Gate D pilot: the opening (frame 0 to the first "But") and loop 5, the hardest fix (its "But" to the close), as the
#     edit will play them -> work/pilot.mp4, work/pilot_voiceonly.mp4, work/pilot_natural.mp4 (the clips as they came, with
#     their own sound), work/pilot_hook.jpg (0, 0.5, 1 and 2 s), work/pilot_steps.jpg, work/pilot_B_raw.mp4 and
#     work/pilot_B_map.json (analysis/joins_check.py). [words]: the narration version, audio/narr_<words>.wav and
#     audio/words_<words>.json (19-narr.py); 'pilot' by default.
import importlib.util, json, os, re, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WORK, MODE = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'pilot')
os.chdir(WORK); os.makedirs('work', exist_ok=True)
def _imp(name, f):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m); return m
ov = _imp('ov', '16-overlays.py'); pr = _imp('pr', '19-prompts.py')
W, H, FPS = ov.W, ov.H, ov.FPS
SW, SH = 720, 1276                       # wan2_7's 720p frame

def run(args): subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + args, check=True)

# ---- the words: the narration as heard at Gate C (steps-timing.py: beats and step beats kept) ----
NV = sys.argv[3] if len(sys.argv) > 3 else 'pilot'
NARR = f'audio/narr_{NV}.wav'
WORDS = [(d['a'], d['b'], d['w']) for d in json.load(open(f'audio/words_{NV}.json'))]
def norm(w): return re.sub(r"[^a-z0-9'\-]", '', w.lower())
def at(word, after=0.0, end=False):
    """The start (or end) of the first `word` that starts at or after `after`."""
    for a, b, w in WORDS:
        if a >= after - 1e-6 and norm(w) == word: return b if end else a
    raise KeyError(word)
BUTS = [a for a, b, w in WORDS if norm(w) == 'but']

# ---- the clips: when each step lands and when it has settled ----
# Read on 26 Nov 2026 off each clip's sheet at 8 frames a second, close strips and the motion inside its part's own box
# (the heaps are 0.5% of the frame: steps-check.py's whole-frame `settle` sees only the first frames' fade, so check.json
# carries the boxes' reading for W3_2 and W3_3).
CHECK = json.load(open('work/check.json'))
def nframes(k): return CHECK[k]['frames']
def cfps(k): return CHECK[k].get('fps', FPS)             # kling4_0: 24
def lastf(k): return (nframes(k) - 1) / cfps(k)
def seg(k, s0, s1, v0, v1, **kw): return dict(k=k, s0=s0, s1=s1, v0=v0, v1=v1, **kw)
READ = {  # clip: (source time of the landing, what lands), read on 29 Nov 2026 off strips and motion in each part's own box
    'HOOK': (2.30, 'the can pours and the coin drops in (0-0.3 s), the can lifts away, a sprout at 0.6 s, a young tree at 1.2 s, '
                   'the full tree at 1.6-2.0 s, the coins swell out from 2.3 s; settled by 2.6 s'),
    'FC5':  (1.00, 'crows swoop in from the top from 0.3 s and are on the crown by 1.0 s; they peck; the flock takes off at 1.8 s '
                   'and is gone by 2.67 s'),
    'W5_1': (0.40, 'the two front poles slide down from above the frame and touch the grass at 0.40 s; the back two drop in '
                   'behind the crown and settle by 1.40 s'),
    'W5_2': (1.20, 'the net falls from the top from 0.3 s as one dark sheet over the poles, reaches the grass by 1.0-1.2 s and '
                   'settles into the see-through mesh by 2.45 s'),
    'W5_3': (0.83, 'the door swings in on its hinges from 0.1 s and shuts at 0.83 s; crows dive at the net from 1.0 s and veer '
                   'off, still flying at the end'),
}
SETTLE = {'HOOK': 2.60, 'FC5': 2.67, 'W5_1': 1.40, 'W5_2': 2.45, 'W5_3': 2.97}

MINSTART, STEP_BEAT, XFADE = 4 / FPS, 0.20, 3
KLING = {k for k, v in pr.C.items() if len(v) > 4 and v[4] == 'kling4_0'}
def minstart(k): return 1 / 24 if k in KLING else MINSTART     # kling4_0 has no fade-in frames (its frame 0 is its picture)
PLAIN_JOIN = {'FC2'}   # joins mixed whole: the incoming part creeps slowly from frame 1, so a mask would snap it
XMASK = 8.0                              # grey levels a frame: more than this, the incoming clip is moving there (not mixed)
def place2(items, end):
    """17-build.py's: items are dicts with k, land (source time of the landing), at (video time the landing falls on),
    settle, and optionally s0 (first source time shown; at least MINSTART), speed and to (last source time shown). Each clip
    plays from at - (land - s0) / speed to `to`, or until the next clip starts, then rests on its last frame shown.
    Returns (segments, report); report rows are (clip, starts, lands, settled at, next starts, beat on the finished step)."""
    out, rep = [], []
    it = [{'s0': minstart(x['k']), 'speed': 1.0, **x} for x in items]
    for x in it: x['s0'] = max(x['s0'], x.get('minstart', minstart(x['k']))); x['v0'] = x['at'] - (x['land'] - x['s0']) / x['speed']
    for i, x in enumerate(it):
        vn = it[i + 1]['v0'] if i + 1 < len(it) else end
        to = x.get('to', x['settle']); v_done = x['v0'] + (to - x['s0']) / x['speed']
        v_settled = x['v0'] + (x['settle'] - x['s0']) / x['speed']
        v1 = min(v_done, vn); out.append(seg(x['k'], x['s0'], x['s0'] + (v1 - x['v0']) * x['speed'], x['v0'], v1))
        if v1 < vn - 1e-6:
            nx = it[i + 1] if i + 1 < len(it) else None
            if nx is not None and nx.get('prehold'):        # the rest shows the next clip's first frame: the switch between
                out.append(seg(nx['k'], nx['s0'], nx['s0'], v1, vn))   # two renderings falls where nothing moves (19)
            else:
                out.append(seg(x['k'], x['s0'] + (v1 - x['v0']) * x['speed'], x['s0'] + (v1 - x['v0']) * x['speed'], v1, vn))
        rep.append((x['k'], x['v0'], x['at'], v_settled, vn, vn - v_settled))
    return out, rep
def item(k, at_, to=None):
    land = READ[k][0]
    return dict(k=k, land=land, settle=SETTLE.get(k, CHECK[k]['settle']), at=at_, to=lastf(k) if to is None else to)

# ---- colour: each still's shift against S0 on its sunlit lawn and (lightness only) on its pale ground (17-build.py) ----
GROUND = (0.10, 0.90, 0.90, 0.98)       # the pale ground under the block
LAWN_K, GROUND_K, NOFIX = 0.7, 0.5, set(pr.C)         # 19: no colour shift (no drift between the pictures)
def lawn_mask(lab):
    a = cv2.GaussianBlur(lab[..., 1], (0, 0), 3); b = cv2.GaussianBlur(lab[..., 2], (0, 0), 3)
    return np.clip((130.0 - a) / 8.0, 0, 1) * np.clip((b - 136.0) / 8.0, 0, 1)
def lab_stats(img):
    lab = cv2.cvtColor(cv2.resize(img, (SW, SH), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2LAB).astype(np.float32)
    y0, y1 = int(0.12 * SH), int(0.52 * SH)
    reg = lab[y0:y1].reshape(-1, 3); m = lawn_mask(lab)[y0:y1].reshape(-1) > 0.9
    px = reg[m]; lit = px[px[:, 0] >= np.percentile(px[:, 0], 50)]
    x0, g0, x1, g1 = GROUND
    return np.median(lit, 0), lab[int(g0 * SH):int(g1 * SH), int(x0 * SW):int(x1 * SW)].reshape(-1, 3).mean(0)
_stats, _ref = {}, []
def still_shift(key):
    if not _ref: _ref.extend(lab_stats(cv2.imread('stills/S0.png')))
    if key not in _stats: _stats[key] = lab_stats(cv2.imread(f'stills/{key}.png'))
    (rl, rg), (sl, sg) = _ref, _stats[key]
    return LAWN_K * (rl - sl), np.array([float(np.clip(GROUND_K * (rg[0] - sg[0]), -6, 6)), 0.0, 0.0], np.float32)
def progress(k):
    st = np.array(CHECK[k]['step'], np.float32); c = np.cumsum(st); return c / max(c[-1], 1e-6)
def colour_fix(f, dl, dg):
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
    wgt = lawn_mask(lab)[..., None]
    lab += wgt * dl + (1 - wgt) * dg
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

# ---- the camera in the edit: a slow push-in through a loop, never snapped back (5 Rule 5) ----
RATE, BASE = 0.006, 1.004               # BASE: 720x1276 x 1.5 is 6 px short of 1920
FOCUS = (0.50, 0.45)                    # the foot of the crown, over the trunk: it stays where it is
END_PUSH = None                         # (t0, t1, zoom at t1): the last shot pushes in on the lift (set in map_full)
BREATHE_A, BREATHE_P = 0.05, 22.0       # 'breathe': in to 1.05 and back out over 22 s (at most 0.71% a second)
def zoom(t, acts):
    for a0, a1, mode in acts:
        if a0 <= t < a1 + 1e-6 and mode == 'breathe':
            return 1 + BREATHE_A * (1 - np.cos(2 * np.pi * (t - a0) / BREATHE_P)) / 2
        if a0 <= t < a1 + 1e-6 and mode == 'push':
            z = 1 + RATE * (t - a0)
            if END_PUSH and t >= END_PUSH[0]:             # eased (smoothstep) from the running push to END_PUSH[2]
                t0, t1, z1 = END_PUSH; z0 = 1 + RATE * (t0 - a0); p = min(1.0, (t - t0) / (t1 - t0))
                z = z0 + (z1 - z0) * p * p * (3 - 2 * p)
            return z
    return 1.0

VIEWS = []                              # (from, to, view) in video time; each view pushes in toward its own point
def focus_at(t):
    for a, b, v in VIEWS:
        if a <= t < b: return FOCUS_AT.get(v, FOCUS)
    return FOCUS
def M_at(t, acts):
    """The affine map from a 720p clip frame to the edit's 1080x1920 frame at video time t: the upscale and the push-in."""
    fx, fy = focus_at(t)
    z = BASE * zoom(t, acts); sc = (W / SW) * z; cx, cy = fx * SW, fy * SH
    return np.float32([[sc, 0, W * fx - cx * sc], [0, sc, H * fy - cy * sc]])

class Clip:
    """Reads a clip's frames in order (the time map only ever goes forward in a clip), keeping the last one read."""
    def __init__(self, k): self.cap = cv2.VideoCapture(f'clips/{k}.mp4'); self.i = -1; self.f = None
    def get(self, j):
        while self.i < j:
            ok, f = self.cap.read()
            if not ok: break
            self.i += 1; self.f = f
        return self.f

def render(segs, t0, t1, acts, out):
    """The clean picture from video time t0 to t1."""
    n = int(round((t1 - t0) * FPS)); clips = {}; shifts = {}
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-vf', 'unsharp=5:5:0.6:5:5:0.0', '-c:v', 'libx264', '-crf', '16',
                          '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    def picture(k, ts, t):
        j = min(nframes(k) - 1, max(0, int(round(ts * cfps(k)))))        # the nearest source frame, never a blend
        if k not in clips or clips[k].i > j: clips[k] = Clip(k)
        f = clips[k].get(j)
        if f.shape[1] != SW: f = cv2.resize(f, (SW, SH), interpolation=cv2.INTER_AREA)
        if k not in NOFIX:
            if k not in shifts: a, b = pr.C[k][0], pr.C[k][1]; shifts[k] = (still_shift(a), still_shift(b), progress(k))
            (la, ga), (lb, gb), pg = shifts[k]; w = float(pg[min(j, len(pg) - 1)])
            f = colour_fix(f, la + w * (lb - la), ga + w * (gb - ga))
        return cv2.warpAffine(f, M_at(t, acts), (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    def moving(k, j0, t):
        """Where the incoming clip moves over the frames to be mixed (its source frames j0 .. j0 + XFADE + 1, all past
        wan2_7's four fade-in frames), as a soft mask in the edit's frame."""
        c = cv2.VideoCapture(f'clips/{k}.mp4'); fr = []; j = 0
        while j <= j0 + XFADE + 1:
            ok, f = c.read()
            if not ok: break
            if j >= j0: fr.append(cv2.GaussianBlur(f, (0, 0), 1.5).astype(np.float32))
            j += 1
        mv = np.zeros(fr[0].shape[:2], np.float32)
        for a_, b_ in zip(fr, fr[1:]): mv = np.maximum(mv, np.abs(a_ - b_).mean(2))
        m = cv2.GaussianBlur(cv2.dilate(np.clip((mv - XMASK) / XMASK, 0, 1), np.ones((21, 21), np.uint8)), (0, 0), 4)
        return cv2.warpAffine(m, M_at(t, acts), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    prev, last, hold, xf, mask = None, None, None, 0, None
    for i in range(n):
        t = t0 + i / FPS; s = next((x for x in segs if x['v0'] <= t + 1e-9 < x['v1']), segs[-1])
        ts = s['s0'] + (s['s1'] - s['s0']) * (t - s['v0']) / max(s['v1'] - s['v0'], 1e-9)
        g = picture(s['k'], ts, t)
        # a join into another clip of the same view: two renderings of one picture differ in their fine texture and
        # shading, so the first XFADE frames are mixed with the last frame shown (the step before has settled). The mix is
        # masked by the incoming clip's own motion over those frames (26 Nov 2026): where its part moves (W3_1's cradle
        # and W3_L's hull start at once) the incoming frame is taken whole, so no part is shown twice; everywhere else, the
        # hull at rest included, the two renderings are mixed. A plain mix showed the hull twice for two frames (the
        # pilot's first build, joins at 31.99 and 38.19 s); a mask on the difference between the two frames, or on motion
        # that took in wan2_7's fade-in frames, switched the floating hull's shading in one frame (31.99 s).
        if XFADE and prev is not None and s['k'] != prev['k'] and s.get('view') == prev.get('view'):
            hold, xf = last, XFADE; mask = moving(s['k'], min(nframes(s['k']) - 1, int(round(ts * cfps(s['k'])))), t)
        if xf and hold is not None:
            w = (XFADE - xf + 1) / (XFADE + 1)
            a = np.full(mask.shape + (1,), w, np.float32) if s['k'] in PLAIN_JOIN else (w + (1 - w) * np.clip(mask, 0, 1))[..., None]
            g = np.clip(hold.astype(np.float32) * (1 - a) + g.astype(np.float32) * a, 0, 255).astype(np.uint8); xf -= 1
        prev, last = s, g
        p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait()

# ---- overlays (17-build.py's) ----
CAP_Y, CAP_FS, MAXW = 1440, 114, 900
CAPFONT = ImageFont.truetype('fonts/HBXCaption.ttf', round(ov.em(CAP_FS)))
MERGE = [(('a', 'hundred', 'and', 'twenty', 'thousand', 'dollars'), '$120,000')]   # a long spoken number shows as digits (7.4)
def cap(w): return re.sub(r"[^A-Za-z0-9'\-]", '', w).upper()
def caption_events(t0, t1):
    ev = []; words = [list(w) for w in WORDS if t0 - 0.01 <= w[0] < t1]; prev_end = t0
    nm = [norm(w[2]) for w in words]; i = 0; merged = []
    while i < len(words):
        hit = next(((sq, txt) for sq, txt in MERGE if tuple(nm[i:i + len(sq)]) == sq), None)
        if hit: merged.append([words[i][0], words[i + len(hit[0]) - 1][1], hit[1]]); i += len(hit[0])
        else: merged.append([words[i][0], words[i][1], cap(words[i][2])]); i += 1
    for i, (s, e, txt) in enumerate(merged):
        s = max(s, prev_end); nxt = merged[i + 1][0] if i + 1 < len(merged) else None
        end = nxt if (nxt is not None and nxt - e <= 0.35) else e + 0.18
        end = min(max(end, s + 0.12), t1); prev_end = end
        sc = min(100, int(100 * MAXW / max(CAPFONT.getlength(txt), 1)))
        ev.append(f"Dialogue: 2,{ov.ts(s - t0)},{ov.ts(end - t0)},Caption,,0,0,0,,{{\\an5\\pos(540,{CAP_Y})"
                  f"\\fscx{int(sc * 0.92)}\\fscy{int(sc * 0.92)}\\t(0,70,\\fscx{sc}\\fscy{sc})}}{txt}")
    return ev
ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,HBX Caption,114,&H00FFFFFF,&H00FFFFFF,&H00000000,&H8C000000,0,0,0,0,100,100,0,0,1,7,5,5,60,60,0,1
""" + ov.STYLES + """
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
# the bill (19-bill.md): $1 (a golden dollar) at frame 0, then one jump per fix as its name is said ("This is a ...", "These
# are ..."); the total $121,134. A term wider than 940 px goes on two lines (5).
BILL = [('WATER WELL', 'well', 7875), ('TREE PROPS', 'props', 609), ('TREE SHAKER', 'shaker', 109000),
        ('ROOT BARRIER', 'barrier', 1100), ('BIRD NETTING', 'netting', 2549)]
START_PRICE = 1
def fixes(t1):
    """(label, start of "This"/"These", end of the sentence, price) for each fix whose sentence starts before t1."""
    out = []; t = 0.0
    for lab, last, add in BILL:
        starts = []
        for w in ('this', 'these'):
            try: starts.append(at(w, after=t))
            except KeyError: pass
        if not starts: break
        a = min(starts)
        if a >= t1: break
        b = at(last, after=a, end=True); out.append((lab, a, b, add)); t = b
    return out
def ass_file(t0, t1, path, final=None):
    fx = fixes(t1); ev = caption_events(t0, t1)
    ev += ov.label_events([(lab, a, b + 0.35) for lab, a, b, add in fx], t0, t1)
    ev += ov.bill_events({'start': START_PRICE, 'steps': [(a, add) for lab, a, b, add in fx], 'final': final, 'end': t1}, t0, t1)
    open(path, 'w').write(ASS_HEAD + '\n'.join(ev) + '\n')
    return fx

# ---- sound ----
BED_UNDER, FX_UNDER, TICK_OFF = 13.0, 11.0, -6.0    # dB under the voice by active RMS (measure the result on the whole
                                                      # video: the pilot's short windows read 27 dB at 15 and 20 at 8 because
                                                      # of their fades; the whole video at 8 read 15 dB, the voice and bed alone)
POST_GAIN, LIMIT = 0.0, 0.79
MAXBOOST, QUIET, MUTE, FX_OFF = 3.0, -35.0, {'FC5'}, {}   # FC5: a recogniser hears a whole sentence in it (29 Nov 2026)
SND_CUT = {}
# a clip whose own sound is left out gets a generated one where its picture is: (file, source time in the clip it starts at)
SPARE = {'FC5': ('audio/spare_crows.mp3', 0.25), 'W5_2': ('audio/spare_net.mp3', 0.30)}
def rms_db(path, ss=None, t=None):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error'] + (['-ss', f'{ss:.3f}'] if ss is not None else []) +
                                     ['-i', path] + (['-t', f'{t:.3f}'] if t is not None else []) +
                                     ['-ac', '1', '-ar', '22050', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    fr = a[:len(a) // 1102 * 1102].reshape(-1, 1102); e = np.sqrt((fr ** 2).mean(1) + 1e-12)
    act = e[e > e.max() * 0.1]
    return 20 * np.log10(np.sqrt((act ** 2).mean()))
def bed_loop():
    """bed.mp3 made into a seamless loop: its last second crossfaded into its first."""
    out = 'audio/bed_loop.wav'
    if os.path.exists(out): return out
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'audio/bed.mp3', '-ac', '1', '-ar', '48000', '-f',
                                      'f32le', '-'], capture_output=True).stdout, np.float32).copy()
    F = 48000; y = x[:len(x) - F].copy(); p = np.linspace(0, np.pi / 2, F)
    y[:F] = x[:F] * np.sin(p) + x[len(x) - F:] * np.cos(p)
    import wave
    with wave.open(out, 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    return out
LEFT_OUT = {}
def mix(segs, fx, t0, t1, out, voice_only=False, final=None, tail=0.0):
    """The voice from t0; the bed; each clip's own sound where its picture is; the counter's tick at each jump; the till as
    the final bill grows. The window is t0..t1 (+ `tail` seconds of picture after the narration, e.g. the street card)."""
    T = t1 - t0 + tail; v_db = rms_db(NARR)
    inputs = ['-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', NARR]
    fc = [f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,afade=t=out:st={max(0, t1 - t0 - 0.04):.3f}:d=0.04,"
          f"apad=whole_dur={T:.3f},atrim=0:{T:.3f},asetpts=PTS-STARTPTS[v]"]
    parts = ['[v]']
    if not voice_only:
        bed = bed_loop(); g = v_db - BED_UNDER - rms_db(bed)
        inputs += ['-stream_loop', '-1', '-i', bed]
        fc.append(f"[1:a]aresample=48000,highpass=f=70,pan=stereo|c0=c0|c1=c0,atrim=0:{T:.3f},asetpts=PTS-STARTPTS,"
                  f"volume={g:.2f}dB,afade=t=in:d=0.3,afade=t=out:st={max(0, T - 0.5):.3f}:d=0.5[bed]"); parts.append('[bed]')
        n = 2; lv = {}
        for x in ([] if os.environ.get('NOFX') else segs):
            k, s0, s1, v0, v1 = x['k'], x['s0'], x['s1'], x['v0'], x['v1']
            if s1 - s0 < 0.05 or v1 <= t0 or v0 >= t1: continue
            if v0 < t0: s0 += (t0 - v0) * (s1 - s0) / (v1 - v0); v0 = t0
            if v1 > t1: s1 -= (v1 - t1) * (s1 - s0) / (v1 - v0); v1 = t1
            if k not in lv: lv[k] = rms_db(f'clips/{k}.mp4')
            if k in MUTE or lv[k] < QUIET: LEFT_OUT[k] = round(lv[k], 1); continue
            g = min(v_db - FX_UNDER - lv[k], MAXBOOST) + FX_OFF.get(k, 0.0)
            if k in SND_CUT and s0 >= SND_CUT[k]: continue
            if k in SND_CUT and s1 > SND_CUT[k]: v1 = v0 + (SND_CUT[k] - s0) * (v1 - v0) / (s1 - s0); s1 = SND_CUT[k]
            d = int(round((v0 - t0) * 1000)); L = s1 - s0; sp = L / (v1 - v0)
            tempo = f"atempo={sp:.4f}," if abs(sp - 1) > 0.01 else ""
            inputs += ['-ss', f'{s0:.3f}', '-t', f'{L:.3f}', '-i', f'clips/{k}.mp4']
            fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,{tempo}afade=t=in:d=0.03,"
                      f"afade=t=out:st={max(0, v1 - v0 - 0.06):.3f}:d=0.06,volume={g:.2f}dB,adelay={d}|{d}[c{n}]")
            parts.append(f'[c{n}]'); n += 1
        for k, (path, off) in SPARE.items():                 # a generated sound where a clip's own was left out
            if not os.path.exists(path) or os.environ.get('NOFX'): continue
            sg = next((x for x in segs if x['k'] == k and x['s0'] <= off <= x['s1'] and x['s1'] > x['s0']), None)
            if sg is None: continue
            tv = sg['v0'] + (off - sg['s0']) * (sg['v1'] - sg['v0']) / (sg['s1'] - sg['s0'])
            if not (t0 <= tv < t1): continue
            g = v_db - FX_UNDER - rms_db(path); d = int(round((tv - t0) * 1000)); inputs += ['-i', path]
            fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,volume={g:.2f}dB,adelay={d}|{d}[c{n}]")
            parts.append(f'[c{n}]'); n += 1
        g = v_db - FX_UNDER - rms_db('audio/tick.mp3') + TICK_OFF
        for lab, a, b, add in fx:                     # the counter's tick as the price drops into the pill
            tt = a + ov.CHIP_IN + ov.CHIP_HOLD
            if not (t0 <= tt < t1): continue
            d = int(round((tt - t0) * 1000)); inputs += ['-i', 'audio/tick.mp3']
            fc.append(f"[{n}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,atrim=0:0.12,volume={g:.2f}dB,adelay={d}|{d}[c{n}]")
            parts.append(f'[c{n}]'); n += 1
        if final is not None and t0 <= final < t1:   # the till (keys, then the bell) as the total grows
            g = v_db - FX_UNDER - rms_db('audio/till.mp3'); d = int(round((final + 0.15 - t0) * 1000))
            inputs += ['-i', 'audio/till.mp3']
            fc.append(f"[{n}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,afade=t=out:st=1.7:d=0.3,volume={g:.2f}dB,adelay={d}|{d}[c{n}]")
            parts.append(f'[c{n}]'); n += 1
    fc.append(''.join(parts) + f"amix=inputs={len(parts)}:normalize=0:duration=first,atrim=0:{T:.3f},"
              f"afade=t=out:st={max(0, T - 0.25):.3f}:d=0.25,"
              f"loudnorm=I=-14:TP=-1.5:LRA=11,volume={POST_GAIN}dB,alimiter=limit={LIMIT}:level=false,aresample=48000[a]")
    run(inputs + ['-filter_complex', ';'.join(fc), '-map', '[a]', '-ac', '2', '-c:a', 'pcm_s16le', out])

def loudness(path):
    log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', log); tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', log)
    return (float(i[-1]) if i else None), (float(tp[-1]) if tp else None)

def sheet(video, marks, out, cols=None, tw=270, th=480):
    cols = cols or len(marks); rows = (len(marks) + cols - 1) // cols
    img = Image.new('RGB', (cols * tw, rows * (th + 34)), (16, 26, 51)); dr = ImageDraw.Draw(img)
    f2 = ImageFont.truetype('fonts/HBXCaption.ttf', 20); cap_ = cv2.VideoCapture(video)
    for i, (t, txt) in enumerate(marks):
        cap_.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * FPS))); ok, f = cap_.read()
        x, y = (i % cols) * tw, (i // cols) * (th + 34)
        img.paste(Image.fromarray(cv2.cvtColor(cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)), (x, y + 34))
        dr.text((x + 6, y + 6), f'{t:.2f} s  {txt}', font=f2, fill=(255, 214, 46))
    img.save(out, quality=90)

def natural(keys, out):
    """The clips one after another as they came, with their own sound, each named at the top."""
    ins, fc = [], []
    for i, k in enumerate(keys):
        ins += ['-i', f'clips/{k}.mp4']
        fc.append(f"[{i}:v]fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
                  f"drawtext=fontfile=fonts/HBXCaption.ttf:text='{k.replace('_', ' ')}  (AS IT CAME, ITS OWN SOUND)':fontsize=34:"
                  f"fontcolor=0xFFD62E:borderw=3:bordercolor=black:x=(w-text_w)/2:y=200[v{i}];"
                  f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(len(keys))) + f'concat=n={len(keys)}:v=1:a=1[v][a]')
    run(ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20',
               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out])

TAG = ("drawtext=fontfile=fonts/HBXCaption.ttf:text='{}':fontsize=40:fontcolor=0xFFD62E:borderw=4:bordercolor=black:"
       "x=(w-text_w)/2:y=110")
def window(name, segs, t0, t1, acts, tag):
    """One stretch of the video as the edit will play it: work/<name>_raw.mp4 (clean), work/<name>.mp4 (captions, label,
    counter, the full mix), work/<name>_voice.mp4 (the same with the voice only)."""
    if not (os.environ.get('REUSE') and os.path.exists(f'work/{name}_raw.mp4')): render(segs, t0, t1, acts, f'work/{name}_raw.mp4')
    fx = ass_file(t0, t1, f'work/{name}.ass')
    mix(segs, fx, t0, t1, f'work/{name}_mix.wav'); mix(segs, fx, t0, t1, f'work/{name}_vo.wav', voice_only=True)
    for wav, out in ((f'work/{name}_mix.wav', f'work/{name}.mp4'), (f'work/{name}_vo.wav', f'work/{name}_voice.mp4')):
        run(['-i', f'work/{name}_raw.mp4', '-i', wav, '-vf', f'ass=work/{name}.ass:fontsdir=fonts,' + TAG.format(tag),
             '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k',
             '-ar', '48000', '-shortest', out])
    return fx
def concat(parts, out):
    ins = sum((['-i', p] for p in parts), [])
    fc = ''.join(f'[{i}:v]setsar=1[v{i}];[{i}:a]aresample=48000[a{i}];' for i in range(len(parts)))
    fc += ''.join(f'[v{i}][a{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=1[v][a]'
    run(ins + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
               '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])

if MODE in ('pilot', 'pilot-map'):              # pilot-map: only the time map and the beats, nothing rendered
    # A: the opening. The hook plays from its frame 0 (its picture: no join before it) to the first "But", then rests.
    A0, A1 = 0.0, BUTS[0] - 0.02
    segA = [seg('HOOK', 0.0, lastf('HOOK'), 0.0, lastf('HOOK')), seg('HOOK', lastf('HOOK'), lastf('HOOK'), lastf('HOOK'), A1)]
    # B: loop 5, from 0.3 s before its "But" to the close ("That's your money tree"). Each step on the word that names it:
    B0, B1 = BUTS[4] - 0.30, at("that's", after=BUTS[4]) - 0.02
    items = [item('FC5', at('crow', after=BUTS[4])),            # the crows are on the crown on "crow"
             dict(item('W5_1', at('pole', after=BUTS[4])), prehold=True),   # the front poles touch the grass on "pole";
                                                                # its first frame is shown from the moment the crows have gone
             item('W5_2', at('net', after=BUTS[4])),            # the net reaches the grass on "net"
             item('W5_3', at('door', after=BUTS[4]))]           # the door shuts on "door"; the crows dive and veer off after
    segB, rep = place2(items, B1)
    segB = [seg('FC5', minstart('FC5'), minstart('FC5'), B0, segB[0]['v0'])] + segB if segB[0]['v0'] > B0 else segB
    for x in segA + segB: x['view'] = 'tree'
    print('loop 5, each clip (video time):  starts  lands   settled  next starts  beat on the finished step')
    for k, v0, vl, vs, vn, beat in rep:
        print(f'  {k:5s}  {v0:6.2f}  {vl:6.2f}  {vs:6.2f}   {vn:6.2f}      {beat:+5.2f} s' + ('   << the next clip cuts in' if beat < STEP_BEAT - 0.01 else ''))
    print('time map (clip, source from, source to, video from, video to):')
    for x in segA + segB:
        print(f"  {x['k']:5s} {x['s0']:5.2f} {x['s1']:5.2f}  {x['v0']:6.2f} {x['v1']:6.2f}" + ('  rest' if x['s1'] == x['s0'] else ''))
if MODE == 'pilot':
    fxA = window('pilot_A', segA, A0, A1, [(A0, A1, 'push')], 'THE OPENING')
    fxB = window('pilot_B', segB, B0, B1, [(B0, B1, 'push')], f'LOOP 5, FROM {B0:.1f} S')
    concat(['work/pilot_A.mp4', 'work/pilot_B.mp4'], 'work/pilot.mp4')
    concat(['work/pilot_A_voice.mp4', 'work/pilot_B_voice.mp4'], 'work/pilot_voiceonly.mp4')
    natural(['HOOK', 'FC5', 'W5_1', 'W5_2', 'W5_3'], 'work/pilot_natural.mp4')
    WD = ('crow', 'pole', 'net', 'door')
    steps = [[x['k'], x['at'] - B0, w] for x, w in zip(items, WD)]
    json.dump(dict(segs=[{**x, 'v0': x['v0'] - B0, 'v1': x['v1'] - B0} for x in segB], end=B1 - B0, steps=steps),
              open('work/pilot_B_map.json', 'w'), indent=0)
    sheet('work/pilot_A.mp4', [(0.0, 'frame 0'), (0.5, ''), (1.0, ''), (2.0, '')], 'work/pilot_hook.jpg')
    lab = [f for f in fxB if f[1] >= B0]
    marks = [(x['at'] - B0 + 0.05, f'{x["k"]}: "{w.upper()}"') for x, w in zip(items, WD)]
    marks += [(lab[0][1] - B0 + 0.6, 'label, counter'), (B1 - B0 - 0.05, 'last frame')] if lab else []
    sheet('work/pilot_B.mp4', marks, 'work/pilot_steps.jpg', cols=3)
    print('fixes in loop 5:', [(l, round(a, 2), round(b, 2), add) for l, a, b, add in lab])
    print('clip sounds left out (active level, dB):', LEFT_OUT or 'none')
    print('loudness pilot (LUFS, true peak dBFS):', loudness('work/pilot.mp4'))

# ---- the whole video (Step 9, 29 Nov 2026) ----
def item2(k, at_, s0=None, to=None, speed=None, minstart=None, prehold=False):
    x = dict(k=k, land=READ[k][0], settle=SETTLE.get(k, CHECK[k]['settle']), at=at_, to=lastf(k) if to is None else to)
    if s0 is not None: x['s0'] = s0
    if speed is not None: x['speed'] = speed
    if minstart is not None: x['minstart'] = minstart
    if prehold: x['prehold'] = True
    return x
CARD = 1.5
INK_, YEL_ = (16, 26, 51), (255, 214, 46)
STREET_BEFORE = [16, 17, 18]      # the build videos already on the street (pipeline/street/NN.jpg); 19 drops into lot 4
def street_card(tile_png, out, built=3, lots=6):
    """17-build.py's street card: every build so far as a tile, this one dropping into its lot."""
    os.makedirs('work/street', exist_ok=True)
    F1 = ImageFont.truetype('fonts/HBXCaption.ttf', 76); F2 = ImageFont.truetype('fonts/HBXCaption.ttf', 58)
    cols = 3; tw, th, gap = 270, 480, 36; rows = -(-lots // cols)
    gx = (W - cols * tw - (cols - 1) * gap) // 2; gy = 430
    tile = Image.open(tile_png).convert('RGB').resize((tw, th), Image.LANCZOS)
    prev = [Image.open(f'{HERE}/street/{n:02d}.jpg').convert('RGB').resize((tw, th), Image.LANCZOS) for n in STREET_BEFORE]
    for i in range(round(CARD * FPS)):
        t = i / FPS; im = Image.new('RGB', (W, H), INK_); d = ImageDraw.Draw(im)
        for x in range(0, W, 90): d.line([(x, 0), (x, H)], fill=(22, 34, 64), width=1)
        for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=(22, 34, 64), width=1)
        d.text((W // 2, 300), "OUR STREET", font=F1, fill=(255, 255, 255), anchor='mm')
        for k in range(lots):
            x0 = gx + (k % cols) * (tw + gap); y0 = gy + (k // cols) * (th + gap)
            if k < len(prev):
                im.paste(prev[k], (x0, y0)); d.rectangle([x0 - 4, y0 - 4, x0 + tw + 3, y0 + th + 3], outline=YEL_, width=5)
            elif k == built - 1:
                p = min(1.0, max(0.0, (t - 0.15) / 0.35)); e = 1 - (1 - p) ** 3
                d.rectangle([x0, y0, x0 + tw, y0 + th], outline=(60, 78, 120), width=3)
                if p > 0:
                    yy = int(y0 - 90 * (1 - e)); im.paste(tile, (x0, yy)); d.rectangle([x0 - 4, yy - 4, x0 + tw + 3, yy + th + 3], outline=YEL_, width=6)
            else:
                for xx in range(x0, x0 + tw, 26):
                    d.line([(xx, y0), (min(xx + 13, x0 + tw), y0)], fill=(90, 110, 160), width=3)
                    d.line([(xx, y0 + th), (min(xx + 13, x0 + tw), y0 + th)], fill=(90, 110, 160), width=3)
                for yy in range(y0, y0 + th, 26):
                    d.line([(x0, yy), (x0, min(yy + 13, y0 + th))], fill=(90, 110, 160), width=3)
                    d.line([(x0 + tw, yy), (x0 + tw, min(yy + 13, y0 + th))], fill=(90, 110, 160), width=3)
                d.text((x0 + tw // 2, y0 + th // 2), "?", font=F1, fill=(60, 78, 120), anchor='mm')
        d.text((W // 2, gy + rows * (th + gap) + 40), "WHAT DO WE BUILD NEXT?", font=F2, fill=YEL_, anchor='mm')
        im.save(f'work/street/{i:03d}.png')
    run(['-framerate', str(FPS), '-i', 'work/street/%03d.png', '-vf', 'fade=t=in:st=0:d=0.12,setsar=1', '-c:v', 'libx264',
         '-crf', '16', '-pix_fmt', 'yuv420p', '-r', str(FPS), out])
# The other clips, read on 29 Nov 2026 off strips and the motion inside each part's own box (work/boxmotion.py)
READ.update({
    'FC1':  (1.00, 'the gold coins turn copper from 0.3 s and are small dull pennies by 1.0 s; they darken to 2.3 s'),
    'W1_1': (1.40, 'try B: the pipe appears above the lawn at 0.3 s and is driven straight down through the cut face into the '
                   'water, in place at 1.4 s; still by 1.5 s (try A rose up out of the water)'),
    'W1_2': (0.85, 'the pump falls from the top of the frame from 0.5 s and lands on the pipe at 0.85 s; still by 1.27 s'),
    'W1_3': (0.30, 'the drip ring drops round the trunk at 0.15-0.3 s; then the pennies glow back into gold coins, 0.6-2.3 s'),
    'FC2':  (1.40, 'the branch sways from 0.2 s, breaks at 0.6 s and lands at the fence foot at 1.4 s; still by 1.8 s'),
    'W2_1': (0.60, 'the left prop tumbles in from the upper left from 0.4 s, lands at 0.6 s and stands still by 1.0 s'),
    'W2_2': (0.70, 'the right prop drops straight down from 0.4 s and stands at 0.7 s; still by 1.23 s'),
    'W2_3': (0.40, 'the back prop pops up behind the trunk at 0.13-0.4 s; still by 0.8 s'),
    'FC3':  (1.00, 'coins rain from the top of the crown from 0.15 s, bounce over the lawn and smash the greenhouse roof by 1.0 s; '
                   'the last coins roll to 2.4 s'),
    'W3_1': (1.10, 'the shaker rolls in from the right edge at 0.45 s and clamps the trunk at 1.1 s; still by 1.5 s'),
    'W3_2': (1.20, 'the tray rolls in from the left edge at 0.5 s and stops at the trunk at 1.2 s; still by 1.8 s'),
    'W3_3': (0.60, 'the bin rolls in from the left at 0.33 s and stops at 0.6 s; still by 1.1 s'),
    'W3_S': (0.90, 'the crown shivers from 0.2 s; coins pour onto the tray and into the bin, most by 0.9 s, the last by 2.6 s'),
    'FC4':  (1.07, 'roots push under the footing from 0.2 s, the footing breaks and tilts by 0.7 s, the wall cracks at 1.0-1.07 s'),
    'W4_1': (1.10, 'the black sheet drops into the cut face at 0.87 s and sits in place at 1.1 s; the roots round it still by 1.4 s'),
    'W4_2': (0.60, 'the second panel flies in from the left at 0.2 s and lands upright at 0.6 s; still by 1.3 s'),
    'W4_3': (0.70, 'the third panel tumbles in from the left edge at 0.13 s and lands upright at 0.7 s; still by 1.0 s'),
    'LAST': (0.13, 'the shaker shakes; coins drop onto the tray; the crows circle outside the net to the end'),
})
SETTLE.update({'FC1': 2.30, 'W1_1': 1.50, 'W1_2': 1.27, 'W1_3': 2.30, 'FC2': 1.80, 'W2_1': 1.00, 'W2_2': 1.23, 'W2_3': 0.80,
               'FC3': 2.40, 'W3_1': 1.50, 'W3_2': 1.80, 'W3_3': 1.10, 'W3_S': 2.60, 'FC4': 1.67, 'W4_1': 1.40, 'W4_2': 1.30,
               'W4_3': 1.00, 'LAST': 2.97})
WORD = {'FC1': 'but', 'W1_1': 'pipe', 'W1_2': 'pump', 'W1_3': 'ring', 'FC2': 'but', 'W2_1': 'prop', 'W2_2': 'prop',
        'W2_3': 'third', 'FC3': 'but', 'W3_1': 'shaker', 'W3_2': 'frame', 'W3_3': 'bin', 'W3_S': 'tree', 'FC4': 'but',
        'W4_1': 'sheet', 'W4_2': 'sheet', 'W4_3': 'third', 'FC5': 'crow', 'W5_1': 'pole', 'W5_2': 'net', 'W5_3': 'door',
        'LAST': "that's"}
def fail_at(k, but):
    """A failure starts moving on its "But": its landing falls (land - s0) after it."""
    return but - 0.05 + (READ[k][0] - minstart(k))
def LOOPS(B):
    nth = lambda w, n, after: [a for a, b, x in WORDS if a >= after - 1e-6 and norm(x) == w][n]
    return [
        [item2('FC1', fail_at('FC1', B[0]), prehold=True),           # after the kling hook: the switch in the rest
         item2('W1_1', at('pipe', after=B[0])), item2('W1_2', at('pump', after=B[0])), item2('W1_3', at('ring', after=B[0]))],
        [item2('FC2', fail_at('FC2', B[1])),
         item2('W2_1', nth('prop', 0, B[1])), item2('W2_2', nth('prop', 1, B[1])), item2('W2_3', at('third', after=B[1]))],
        [item2('FC3', fail_at('FC3', B[2])),
         item2('W3_1', at('shaker', after=B[2])), item2('W3_2', at('frame', after=B[2])), item2('W3_3', at('bin', after=B[2])),
         item2('W3_S', at('tree', after=at('bin', after=B[2])) + 0.17)],   # the shake under "This is a tree shaker." and its beat
        [item2('FC4', fail_at('FC4', B[3])),
         item2('W4_1', nth('sheet', 0, B[3])), item2('W4_2', nth('sheet', 1, B[3])), item2('W4_3', at('third', after=B[3]))],
        [item2('FC5', at('crow', after=B[4]), prehold=True),           # after wan2_7's W4_3: the switch in the rest
         item2('W5_1', at('pole', after=B[4]), prehold=True), item2('W5_2', at('net', after=B[4])),
         item2('W5_3', at('door', after=B[4]))],
    ]
def map_full():
    """One view all through: the hook, then each loop from its "But" (the failure on its word, each step on the word that
    names it), the last shot from "That's" to the end."""
    B = BUTS; END = WORDS[-1][1] + 0.30
    T, rep = [], []
    def stretch(items, t0, t1):
        s, r = place2(items, t1)
        first = items[0]; s0 = max(first.get('s0', minstart(first['k'])), minstart(first['k']))
        if s[0]['v0'] > t0 + 1e-6: s = [seg(first['k'], s0, s0, t0, s[0]['v0'])] + s
        for x in s: x['view'] = 'tree'
        T.extend(s); rep.extend(r)
    hook_end = lastf('HOOK')
    T.append(dict(seg('HOOK', 0.0, hook_end, 0.0, hook_end), view='tree'))
    L = LOOPS(B)
    stretch(L[0], hook_end, B[1] - 0.02)
    for i in (1, 2, 3):
        stretch(L[i], B[i] - 0.02, B[i + 1] - 0.02)
    C5 = at("that's", after=B[4])
    stretch(L[4], B[4] - 0.02, C5 - 0.02)
    stretch([item2('LAST', C5 + READ['LAST'][0])], C5 - 0.02, END)
    acts = [(0.0, END + 1, 'breathe')]
    return T, rep, acts, END, dict(final=at('the', after=C5))
if MODE in ('full', 'full-map'):
    segs, rep, acts, END, mk = map_full()
    print('each clip (video time):  starts  lands   settled  next starts  beat on the finished step')
    for k, v0, vl, vs, vn, beat in rep:
        print(f'  {k:6s} {v0:6.2f}  {vl:6.2f}  {vs:6.2f}   {vn:6.2f}      {beat:+5.2f} s' + ('   << cuts in' if beat < STEP_BEAT - 0.01 else ''))
    print('end', round(END, 2))
    json.dump(dict(segs=segs, end=END, steps=[[k, vl, ''] for k, v0, vl, vs, vn, beat in rep]), open('work/full_map.json', 'w'), indent=0)
if MODE == 'full':
    rows = []
    for k, v0, vl, vs, vn, beat in rep:                   # each step against the word it was placed on
        if k not in WORD: continue
        hits = [x for x in WORDS if norm(x[2]) == WORD[k]]; a_, b_, w_ = min(hits, key=lambda x: abs(x[0] - vl))
        rows.append((k, round(vl, 2), w_.strip('.,?:'), round(a_, 2), round(vl - a_, 2), round(beat, 2)))
    json.dump(dict(segs=segs, end=END, steps=[[r[0], r[1], r[2]] for r in rows], marks=mk), open('work/full_map.json', 'w'), indent=0)
    if not (os.environ.get('REUSE') and os.path.exists('work/full_raw.mp4')): render(segs, 0.0, END, acts, 'work/full_raw.mp4')
    fx = ass_file(0.0, END, 'work/full.ass', final=mk['final'])
    run(['-sseof', '-0.1', '-i', 'work/full_raw.mp4', '-update', '1', '-frames:v', '1', 'work/last_clean.png'])
    street_card('work/last_clean.png', 'work/card.mp4', built=len(STREET_BEFORE) + 1)
    venc = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
    run(['-i', 'work/full_raw.mp4', '-i', 'work/card.mp4', '-filter_complex',
         '[0:v]ass=work/full.ass:fontsdir=fonts,setsar=1[a];[1:v]setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]', '-map', '[v]'] + venc +
        ['work/full_burn_card.mp4'])
    run(['-i', 'work/full_raw.mp4', '-i', 'work/card.mp4', '-filter_complex',
         '[0:v]setsar=1[a];[1:v]setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]', '-map', '[v]'] + venc + ['work/full_clean_card.mp4'])
    mix(segs, fx, 0.0, END, 'work/full_mix.wav', final=mk['final'], tail=CARD)
    mix(segs, fx, 0.0, END, 'work/full_voice.wav', voice_only=True, tail=CARD)
    aenc = ['-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest']
    run(['-i', 'work/full_burn_card.mp4', '-i', 'work/full_mix.wav'] + aenc + ['work/19-final.mp4'])
    run(['-i', 'work/full_burn_card.mp4', '-i', 'work/full_voice.wav'] + aenc + ['work/19-final-voiceonly.mp4'])
    run(['-i', 'work/full_clean_card.mp4', '-i', 'work/full_mix.wav'] + aenc + ['work/19-final-clean.mp4'])
    sheet('work/19-final.mp4', [(0.0, 'frame 0'), (0.5, ''), (1.0, ''), (2.0, '')], 'work/final_hook.jpg')
    sheet('work/19-final.mp4', [(r[1] + 0.05, f'{r[0]}: "{r[2].upper()}"') for r in rows], 'work/final_steps.jpg', cols=6, tw=180, th=320)
    print('each step against its word:'); [print(f'  {r[0]:6s} lands {r[1]:6.2f}  "{r[2]}" {r[3]:6.2f}  ({r[4]:+.2f} s)  beat after {r[5]:+.2f} s') for r in rows]
    print('fixes:', [(l, round(a, 2), round(b, 2), add) for l, a, b, add in fx])
    print('clip sounds left out (active level, dB):', LEFT_OUT or 'none')
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'work/19-final.mp4'],
                               capture_output=True, text=True).stdout)
    print(f'final {dur:.2f} s; loudness (LUFS, true peak dBFS):', loudness('work/19-final.mp4'))
if MODE == 'covers':                                  # frames of the clean master for 19-thumbnail.py, and the street tile
    os.makedirs('frames', exist_ok=True)
    for name, t in (('start', 0.20), ('tree', 3.10), ('crows', 49.85), ('finished', 63.40)):
        run(['-ss', f'{t:.2f}', '-i', 'work/19-final-clean.mp4', '-frames:v', '1', f'frames/{name}.png'])
    run(['-i', 'work/last_clean.png', '-q:v', '3', f'{HERE}/street/19.jpg'])
    subprocess.run([sys.executable, f'{HERE}/19-thumbnail.py'], check=True)
if MODE == 'bedtest':                                 # NOFX=1: the voice and the bed only, to read the bed's level alone
    segs, rep, acts, END, mk = map_full()
    mix(segs, [], 0.0, END, 'work/bedtest.wav')
