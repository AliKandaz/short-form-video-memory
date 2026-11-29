# Gate C sheets for video 19 (adapted from 18-gatec.py): the stage ladder in playing order with what changed from each picture to the next, the tester
# against its key, and the first and last frames. Free; reads <scratch>/v18/stills.
import cv2, numpy as np, sys, json
from PIL import Image, ImageDraw, ImageFont
import importlib.util, os
_s = importlib.util.spec_from_file_location('cutlib', __file__.replace('19-gatec.py', '18-cutlib.py')); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
D = os.environ.get('V19', '/tmp/claude-0/-home-user-short-form-video-memory/cedd7672-68d0-5f96-beb7-edfebc7043c8/scratchpad/v19/'.replace('-home-user-short-form-video-memory', '-home-user'))
LADDER = [  # key, view, what it shows, the clip that ends on it
 ('S0', 'tree', 'frame 0: the coin falls in', ''),
 ('K1', 'tree', 'growth: a sapling (key)', 'HOOK 0.75 s'),
 ('K2', 'tree', 'growth: a young tree (key)', 'HOOK 1.5 s'),
 ('K3', 'tree', 'growth: full tree (key)', 'HOOK 2.25 s'),
 ('H', 'tree', 'hook ends: the money tree', 'HOOK'),
 ('F1', 'tree', 'fail 1: coins shrivel to pennies', 'FC1'),
 ('S1_1', 'tree', 'a steel pipe to the water', 'W1_1 "pipe"'),
 ('S1_2', 'tree', 'a pump on top', 'W1_2 "pump"'),
 ('S1_3', 'tree', 'a drip ring; the coins gold again', 'W1_3 "ring"'),
 ('F2', 'tree', 'fail 2: a branch onto the fence', 'FC2'),
 ('S2_1', 'tree', 'a prop under the left limb', 'W2_1 "prop"'),
 ('S2_2', 'tree', 'a prop under the right limb', 'W2_2 "prop"'),
 ('S2_3', 'tree', 'a prop under the back limb', 'W2_3 "third"'),
 ('F3', 'tree', 'fail 3: hail of coins, glass', 'FC3'),
 ('S3_1', 'tree', 'the shaker clamps the trunk', 'W3_1 "shaker"'),
 ('S3_2', 'tree', 'the catching frame', 'W3_2 "frame"'),
 ('S3_3', 'tree', 'the steel bin', 'W3_3 "bin"'),
 ('S3_S', 'tree', 'the shake: tray and bin full', 'W3_S'),
 ('F4', 'tree', 'fail 4: roots crack the house', 'FC4'),
 ('S4_1', 'tree', 'a barrier sheet (cut face)', 'W4_1 "sheet"'),
 ('S4_2', 'tree', 'a second sheet', 'W4_2 "sheet"'),
 ('S4_3', 'tree', 'a third sheet', 'W4_3 "third"'),
 ('F5m', 'tree', 'fail 5: crows land (key)', 'FC5 1.5 s'),
 ('F5', 'tree', 'fail 5 ends: coins pecked off', 'FC5'),
 ('S5_1', 'tree', 'four tall poles', 'W5_1 "pole"'),
 ('S5_2', 'tree', 'the net over them', 'W5_2 "net"'),
 ('S5_3', 'tree', 'the door; crows veer off', 'W5_3 "door"'),
 ('S5_L', 'tree', 'last frame: shaken again', 'LAST'),
]
def font(n):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        try: return ImageFont.truetype(p, n)
        except Exception: pass
    return ImageFont.load_default()
def change(a, b):
    A = cv2.resize(cv2.imread(D + f'stills/{a}.png'), (360, 638), interpolation=cv2.INTER_AREA)
    B = cv2.resize(cv2.imread(D + f'stills/{b}.png'), (360, 638), interpolation=cv2.INTER_AREA)
    m = C.changed(B, A, 12); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    return 100.0 * m.mean(), m
def strip(rows_per_sheet=10, tw=216):
    th = int(tw * 1360 / 768); out = []; F, f2 = font(15), font(13)
    for s0 in range(0, len(LADDER), rows_per_sheet):
        part = LADDER[s0:s0 + rows_per_sheet]; cols = 5; rows = (len(part) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * (tw + 12) + 12, rows * (th + 86) + 12), (18, 20, 24)); d = ImageDraw.Draw(sheet)
        for i, (k, view, what, clip) in enumerate(part):
            n = s0 + i; x = 12 + (i % cols) * (tw + 12); y = 12 + (i // cols) * (th + 86)
            im = cv2.imread(D + f'stills/{k}.png'); prev = LADDER[n - 1] if n else None
            tile = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
            note = ''
            if prev and prev[1] == view and clip:
                pc, m = change(prev[0], k); note = f'changed {pc:.1f}%'
                red = cv2.resize(m.astype(np.uint8), (tw, th), interpolation=cv2.INTER_NEAREST) > 0
                edge = cv2.morphologyEx(red.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
                tile[edge] = (40, 40, 235)
            elif prev and prev[1] != view: note = 'cut to a new view'
            elif not prev: note = 'first frame'
            sheet.paste(Image.fromarray(cv2.cvtColor(tile, cv2.COLOR_BGR2RGB)), (x, y))
            d.text((x, y + th + 4), f'{n + 1}. {k}', font=F, fill=(255, 214, 46))
            d.text((x, y + th + 23), what[:34], font=f2, fill=(235, 235, 235))
            d.text((x, y + th + 41), (clip + '  ' if clip else '') + note, font=f2, fill=(160, 200, 255))
        p = D + f'sheets/19-gateC-ladder-{s0 // rows_per_sheet + 1}.jpg'; sheet.save(p, quality=86); out.append(p)
    return out

def tester():
    """The tree's key (KT) beside the tree as it stands in the ladder: the same tree, its coins as the story has them."""
    F = font(16); tiles = []
    kt = cv2.imread(D + 'stills/KT.png'); kt = cv2.resize(kt, (360, int(360 * kt.shape[0] / kt.shape[1])))
    tiles.append(('KT: the key', kt))
    crops = [('H: the hook ends', 'H'), ('F1: pennies', 'F1'), ('S1_3: gold again', 'S1_3'), ('S2_3: on its props', 'S2_3'),
             ('S3_S: after the shake', 'S3_S'), ('F5m: the crows', 'F5m'), ('S5_L: last frame', 'S5_L')]
    for lab, k in crops:
        im = cv2.imread(D + f'stills/{k}.png')
        if im is None: continue
        h, w = im.shape[:2]; c = im[int(0.02 * h):int(0.66 * h), int(0.0 * w):int(1.0 * w)]
        tiles.append((lab, cv2.resize(c, (360, int(360 * c.shape[0] / c.shape[1])))))
    cols = 4; rows = (len(tiles) + cols - 1) // cols; th = max(t.shape[0] for _, t in tiles)
    sheet = Image.new('RGB', (cols * 372 + 12, rows * (th + 30) + 12), (18, 20, 24)); d = ImageDraw.Draw(sheet)
    for i, (lab, t) in enumerate(tiles):
        x = 12 + (i % cols) * 372; y = 12 + (i // cols) * (th + 30)
        sheet.paste(Image.fromarray(cv2.cvtColor(t, cv2.COLOR_BGR2RGB)), (x, y)); d.text((x, y + t.shape[0] + 4), lab, font=F, fill=(255, 214, 46))
    p = D + 'sheets/19-gateC-tester.jpg'; sheet.save(p, quality=86); return p
def firstlast():
    a = cv2.imread(D + 'stills/S0.png'); b = cv2.imread(D + 'stills/S5_L.png')
    pair = np.hstack([a, np.zeros((a.shape[0], 16, 3), np.uint8) + 24, b]); p = D + 'sheets/19-gateC-first-last.jpg'
    cv2.imwrite(p, cv2.resize(pair, None, fx=0.75, fy=0.75, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88]); return p

if __name__ == '__main__':
    print('\n'.join(strip())); print(tester()); print(firstlast())
