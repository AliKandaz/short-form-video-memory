# Video 19: the stage pictures laid out on this machine (free). Each function draws or pastes ONE step onto the picture
# before it, or takes only the step's own pixels back from a render (18-cutlib.py merge), so every stage differs from the
# one before by its step alone and the view holds (CLAUDE.md 7.1).
#   PYTHONPATH=<lib> python3 19-stage.py <step> [args]      (reads and writes <scratch>/v19/stills)
import sys, os, importlib.util, cv2, numpy as np
_s = importlib.util.spec_from_file_location('cutlib', __file__.replace('19-stage.py', '18-cutlib.py')); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
D = os.environ.get('V19', '/tmp/claude-0/-home-user-short-form-video-memory/cedd7672-68d0-5f96-beb7-edfebc7043c8/scratchpad/v19/')
W, H = 768, 1360
def rd(k): return cv2.imread(D + f'stills/{k}.png')
def wr(k, im):
    cv2.imwrite(D + f'stills/{k}.png', im); cv2.imwrite(D + f'sheets/{k}_s.jpg', cv2.resize(im, (540, 956)), [cv2.IMWRITE_JPEG_QUALITY, 88])

def shift_of(a, b, mask):
    """The shift (dx, dy) that moves a onto b, read by phase correlation where mask is set."""
    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32); gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32)
    win = cv2.createHanningWindow((W, H), cv2.CV_32F) * mask.astype(np.float32)
    (dx, dy), r = cv2.phaseCorrelate(ga * mask, gb * mask, win); return dx, dy, r
def tone_to(src, ref, mask):
    """src's colours matched to ref's (median and spread per Lab channel) over mask."""
    sl = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(np.float32); rl = cv2.cvtColor(ref, cv2.COLOR_BGR2LAB).astype(np.float32)
    m = mask > 0; out = sl.copy()
    for c in range(3):
        ms, mr = np.median(sl[..., c][m]), np.median(rl[..., c][m])
        ss = np.median(np.abs(sl[..., c][m] - ms)) * 1.4826 + 1e-3; sr = np.median(np.abs(rl[..., c][m] - mr)) * 1.4826 + 1e-3
        out[..., c] = (sl[..., c] - ms) * np.clip(sr / ss, 0.85, 1.18) + mr
    return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

def despeck(img, y1=0.44):
    """Small dark specks in the sky (tiny birds the base drew) painted out: the pictures have no animals."""
    sky = img[:int(y1 * H)].copy(); g = cv2.cvtColor(sky, cv2.COLOR_BGR2GRAY).astype(np.float32)
    med = cv2.medianBlur(sky, 15); gm = cv2.cvtColor(med, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hsv = cv2.cvtColor(sky, cv2.COLOR_BGR2HSV); blue = (hsv[..., 0] > 90) & (hsv[..., 0] < 125)
    sp = ((gm - g) > 18) & cv2.dilate(blue.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
    n, lab, st, _ = cv2.connectedComponentsWithStats(sp.astype(np.uint8), 8); mk = np.zeros(sp.shape, np.uint8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] <= 40: mk[lab == i] = 255
    mk[:, :int(0.19 * W)] = 0; mk[int(0.36 * H):, int(0.79 * W):] = 0          # open sky only: not the house, not the greenhouse
    mk = cv2.dilate(mk, np.ones((5, 5), np.uint8)); out = img.copy()
    out[:int(y1 * H)] = cv2.inpaint(sky, mk, 4, cv2.INPAINT_TELEA); print(f'despeck: {int((mk > 0).sum())} px painted out')
    return out

def plate():
    """PLATE: the base (K0 try B) moved and toned onto H's framing: the yard with no tree."""
    base, h = rd('K0B'), rd('H')
    # align on what the tree cannot touch: the lower part of the frame (cut face, groundwater, plain ground) away from the roots
    am = C.boxes(h.shape, [(0.0, 1.0, 0.64, 1.0)]).astype(bool) & ~C.boxes(h.shape, [(0.24, 0.76, 0.60, 0.84)]).astype(bool)
    dx, dy, r = shift_of(base, h, am.astype(np.float32))
    M = np.float32([[1, 0, dx], [0, 1, dy]]); moved = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    # tone: matched on the parts of the frame outside the tree's box
    tm = ~C.boxes(h.shape, [(0.04, 1.0, 0.02, 0.70), (0.24, 0.76, 0.60, 0.84)]).astype(bool)
    toned = tone_to(moved, h, tm)
    ch = C.changed(h, toned, 18)
    ch = cv2.morphologyEx(ch.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    ch = cv2.dilate(ch, np.ones((25, 25), np.uint8)) > 0
    ch |= C.boxes(h.shape, [(0.20, 0.80, 0.655, 0.86), (0.0, 0.62, 0.585, 0.665)]).astype(bool)   # the whole root zone, the shadow
    # a smooth correction field: H minus the moved base, measured all round the tree region and spread across it, so the
    # base's sky, fence and lawn meet H's without a seam (a render redraws the sky's gradient: one global match left a blotch)
    valid = (~cv2.dilate(ch.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)).astype(np.float32)
    diff = (h.astype(np.float32) - toned.astype(np.float32)) * valid[..., None]
    sig = 45; num = cv2.GaussianBlur(diff, (0, 0), sig); den = cv2.GaussianBlur(valid, (0, 0), sig)[..., None] + 1e-4
    field = num / den
    fixed = np.clip(toned.astype(np.float32) + field, 0, 255)
    soft = cv2.GaussianBlur(ch.astype(np.float32), (0, 0), 5)[..., None]
    out = (h.astype(np.float32) * (1 - soft) + fixed * soft).astype(np.uint8)
    out = despeck(out)
    wr('PLATE', out); wr('PLATE_moved', toned)
    print(f'PLATE: base moved {dx:+.2f},{dy:+.2f} px (r {r:.2f}); tree region {100*ch.mean():.1f}% of the frame')

# ---- the tree's masks, read once from H against the plate ----
def masks():
    """work/m_crown, m_trunk, m_roots, m_shadow: where H's tree is, from H against PLATE."""
    h, pl = rd('H'), rd('PLATE')
    ch = C.changed(h, pl, 16); ch = cv2.morphologyEx(ch.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    ch = cv2.morphologyEx(ch, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(bool)
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    lawnish = C.lawnlike_any(h) & C.lawnlike_any(pl)
    # the shadow on the lawn: darker in H than in the plate, grass in both, below the crown
    lh = cv2.cvtColor(h, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32); lp = cv2.cvtColor(pl, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
    shadow = lawnish & (lh < lp - 8) & (yy > 0.52) & (yy < 0.665)
    roots = ch & (yy >= 0.66) & (yy < 0.86) & (xx > 0.2) & (xx < 0.8)
    crown = ch & (yy < 0.53) & ~shadow
    trunk = ch & (yy >= 0.40) & (yy < 0.64) & (xx > 0.40) & (xx < 0.58) & ~shadow & ~lawnish
    for k, m in (('crown', crown), ('trunk', trunk), ('roots', roots), ('shadow', shadow)):
        cv2.imwrite(D + f'work/m_{k}.png', (m * 255).astype(np.uint8)); print(k, f'{100*m.mean():.1f}%')
def m(k): return cv2.imread(D + f'work/m_{k}.png', 0) > 127
def grown(k, r=0): return cv2.dilate(m(k).astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0 if r else m(k)

def take(prev, gen, out, *boxes, mask=None, grow=0, thr=12):
    """out = prev with only gen's changed pixels inside the boxes (or the named mask, grown) taken back (18-cutlib merge)."""
    a, g = rd(prev), rd(gen)
    allow = C.boxes(a.shape, [tuple(map(float, b.split(','))) for b in boxes]) if boxes else np.zeros(a.shape[:2], np.uint8)
    if mask: allow = (allow > 0) | grown(mask, int(grow))
    res, share, off = C.merge(a, g, allow.astype(np.uint8), thr=thr)
    wr(out, res); print(f'{out}: {100*share:.1f}% of the frame taken from {gen} (tone offset {np.round(off, 1)})')

# ---- the growth keyframes: K3's tree (no coins) scaled down about its foot, its roots about the top of the cut face ----
FOOT = (0.48 * W, 0.612 * H)            # the trunk's foot on the grass
ROOTTOP = (0.48 * W, 0.664 * H)          # where the roots meet the top of the cut face
def scaled(img, mask, f, about):
    cx, cy = about; M = np.float32([[f, 0, cx * (1 - f)], [0, f, cy * (1 - f)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA), cv2.warpAffine(mask.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR)
def young(out, f):
    """A younger tree: K3 (the full tree, no coins) at scale f on the plate, its shadow and roots scaled to match."""
    pl, k3 = rd('PLATE').astype(np.float32), rd('K3').astype(np.float32); f = float(f)
    hsv = cv2.cvtColor(rd('K3'), cv2.COLOR_BGR2HSV).astype(int)
    pale = (hsv[..., 2] > 165) & (hsv[..., 1] < 90)                               # siding, sky, cloud: not the tree
    blue = (hsv[..., 0] >= 90) & (hsv[..., 0] <= 125) & (hsv[..., 1] > 40)
    tree = ((grown('crown', 1) | grown('trunk', 1)) & ~pale & ~blue).astype(np.uint8)
    tree = cv2.morphologyEx(tree, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32)
    # the shadow: H's darkening of the lawn, scaled about the foot (as a ratio map)
    ratio = np.ones((H, W), np.float32); sm = m('shadow')
    lh = cv2.cvtColor(rd('H'), cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32); lp = cv2.cvtColor(rd('PLATE'), cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
    ratio[sm] = np.clip(lh[sm] / np.maximum(lp[sm], 1), 0.3, 1.0)
    dark = cv2.GaussianBlur(1.0 - ratio, (0, 0), 5)                               # soft edges: no straight cut in the scaled shadow
    dark *= np.clip((np.mgrid[0:H, 0:W][1] / W) / 0.30, 0, 1) ** 1.5              # H's shadow runs off the left edge: fade its far end
    ratio = 1.0 - dark
    cx, cy = FOOT; M = np.float32([[f, 0, cx * (1 - f)], [0, f, cy * (1 - f)]])
    rs = cv2.warpAffine(ratio, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=1.0)
    out_img = pl * rs[..., None]
    ti, ta = scaled(k3, tree, f, FOOT); ta = cv2.GaussianBlur(ta, (0, 0), 0.6)[..., None]
    out_img = out_img * (1 - ta) + ti * ta
    ri, ra = scaled(rd('H').astype(np.float32), grown('roots', 1).astype(np.float32), f, ROOTTOP)
    ra = cv2.GaussianBlur(ra, (0, 0), 0.6)[..., None] * (np.mgrid[0:H, 0:W][0] >= 0.664 * H)[..., None]
    out_img = out_img * (1 - ra) + ri * ra
    wr(out, np.clip(out_img, 0, 255).astype(np.uint8)); print(f'{out}: the tree at {f:.2f} of its size')

def take_obj(prev, gen, out, *boxes, exclude=None):
    """out = prev with only gen's new OBJECT pixels (not grass) inside the boxes taken back (18-cutlib merge_obj)."""
    a, g = rd(prev), rd(gen)
    allow = C.boxes(a.shape, [tuple(map(float, b.split(','))) for b in boxes]) > 0
    if exclude: allow &= ~grown(exclude, 4)
    res, share = C.merge_obj(a, g, allow.astype(np.uint8)); wr(out, res); print(f'{out}: {100*share:.2f}% of the frame taken from {gen} (objects only)')
def take_masked(prev, gen, out, boxes, minus=(), exclude=None):
    """take() with a region: boxes minus boxes, and minus a named mask."""
    a, g = rd(prev), rd(gen)
    allow = C.boxes(a.shape, boxes) > 0
    if minus: allow &= ~(C.boxes(a.shape, minus) > 0)
    if exclude: allow &= ~grown(exclude, 4)
    res, share, off = C.merge(a, g, allow.astype(np.uint8)); wr(out, res); print(f'{out}: {100*share:.1f}% of the frame taken from {gen} (tone offset {np.round(off, 1)})')
def crown_from(img_key, src_key, out):
    """out = img with H-like crown pixels copied exactly from src (the coins back to gold: S1_3 takes H's crown)."""
    a, b = rd(img_key).astype(np.float32), rd(src_key).astype(np.float32)
    mk = cv2.GaussianBlur(grown('crown', 3).astype(np.float32), (0, 0), 1.5)[..., None]
    wr(out, np.clip(a * (1 - mk) + b * mk, 0, 255).astype(np.uint8)); print(f'{out}: the crown copied from {src_key}')

def hsvof(img): return cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(int)
def houselike(img):
    h = hsvof(img); return (h[..., 2] > 165) & (h[..., 1] < 70) & (h[..., 0] >= 10) & (h[..., 0] <= 40)
def skylike(img):
    h = hsvof(img); return (h[..., 0] >= 90) & (h[..., 0] <= 125) & (h[..., 1] >= 25) & (h[..., 2] > 120)
def fencelike(img):
    h = hsvof(img); return (h[..., 0] >= 8) & (h[..., 0] <= 25) & (h[..., 1] >= 50) & (h[..., 2] > 110)
def feather_paste(a, b, mk, sig=1.2):
    mk = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), sig)[..., None]
    return np.clip(a.astype(np.float32) * (1 - mk) + b.astype(np.float32) * mk, 0, 255).astype(np.uint8)

def f2():
    """F2: the side branch fallen on the fence. The crown's notch is the render's own gap (sky only, so no coin is mistaken
    for background), taken with a soft edge through the leaves; the branch and the broken fence come from F2.R; the house stays."""
    a, g = rd('S1_3'), rd('F2R')
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    gap = grown('crown', 0) & skylike(g) & (xx < 0.47) & (yy > 0.22)
    gap = cv2.morphologyEx(gap.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(gap, 8); big = np.zeros_like(gap)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 400: big[lab == i] = 1
    reg = cv2.dilate(big, np.ones((19, 19), np.uint8)).astype(np.float32)
    reg = cv2.GaussianBlur(reg, (0, 0), 4)[..., None]
    out = np.clip(a.astype(np.float32) * (1 - reg) + g.astype(np.float32) * reg, 0, 255).astype(np.uint8)
    box = C.boxes(a.shape, [(0.0, 0.42, 0.468, 0.637)]) > 0
    box &= ~grown('trunk', 3)
    res, share, off = C.merge(out, g, box.astype(np.uint8), thr=12)
    keep_house = box & houselike(g) & houselike(a)
    res = feather_paste(res, out, keep_house, 0.8)
    wr('F2', res); print(f'F2: notch {100*big.mean():.1f}% of the frame (taken with a soft edge); branch box {100*share:.1f}%')

def props(out_keys=('S2_1', 'S2_2', 'S2_3'), prev='F2', gen='S2R'):
    """The three props, each taken from S2.R by its grey steel colour only (no leaves), with its shadow carried over as a
    darkening ratio of S2.R against H on the grass."""
    g, h0 = rd(gen), rd('H'); hs = hsvof(g)
    steel = (hs[..., 1] < 55) & (hs[..., 2] > 70) & (hs[..., 2] < 225)
    lg = cv2.cvtColor(g, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32); lh = cv2.cvtColor(h0, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
    grassy = C.lawnlike_any(g) & C.lawnlike_any(h0)
    BOX = {'S2_1': (0.305, 0.39, 0.436, 0.645), 'S2_2': (0.615, 0.69, 0.428, 0.640), 'S2_3': (0.583, 0.612, 0.455, 0.606)}
    SHB = {'S2_1': (0.33, 0.50, 0.600, 0.650), 'S2_2': (0.655, 0.80, 0.600, 0.645), 'S2_3': (0.60, 0.70, 0.585, 0.615)}
    cur = rd(prev)
    for k in out_keys:
        bx = C.boxes(g.shape, [BOX[k]]) > 0
        mk = bx & steel & (C.changed(g, cur, 10)); mk &= ~grown('trunk', 2)
        mk = cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(mk, 8); keep = np.zeros_like(mk)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] >= 25: keep[lab == i] = 1
        keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 3), np.uint8)).astype(bool)
        # shadow: where S2.R's grass is darker than H's, near this prop's foot, applied to the current picture as a ratio
        sb = C.boxes(g.shape, [SHB[k]]) > 0
        ratio = np.ones((H, W), np.float32); sm = sb & grassy & (lg < lh - 7)
        ratio[sm] = np.clip(lg[sm] / np.maximum(lh[sm], 1), 0.45, 1.0); ratio = cv2.GaussianBlur(ratio, (0, 0), 1.0)
        cur = np.clip(cur.astype(np.float32) * ratio[..., None], 0, 255).astype(np.uint8)
        # tone-match the steel to the current picture's light (S2.R and the chain differ a little)
        if k == 'S2_3':                                                            # the render hid this one: the right prop, moved back
            src = BOX['S2_2']; x0, x1, y0, y1 = int(src[0] * W), int(src[1] * W), int(src[2] * H), int(src[3] * H)
            rk = cv2.imread(D + 'work/prop_right_mask.png', 0) > 0
            cut = np.dstack([g[y0:y1, x0:x1], (rk[y0:y1, x0:x1] * 255).astype(np.uint8)])
            f = 0.86; cut = cv2.resize(cut, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            cx, yb = 0.597 * W, 0.602 * H; cur, _ = C.paste(cur, cut, cx - cut.shape[1] / 2.0, yb, 1.0, shadow=0, feather=0.6)
            ratio = np.ones((H, W), np.float32); cv2.line(ratio, (int(cx), int(yb - 2)), (int(cx + 0.05 * W), int(yb + 3)), 0.72, 3)
            cur = np.clip(cur.astype(np.float32) * cv2.GaussianBlur(ratio, (0, 0), 1.5)[..., None], 0, 255).astype(np.uint8)
            wr(k, cur); print(f'{k}: the right prop copied back to 59.7% across, x{f}'); continue
        if k == 'S2_2': cv2.imwrite(D + 'work/prop_right_mask.png', (keep * 255).astype(np.uint8))
        cur = feather_paste(cur, g, keep, 0.6); wr(k, cur); print(f'{k}: prop {100*keep.mean():.2f}% of the frame, shadow {100*sm.mean():.2f}%')

def big_mask(prev, gen, box, min_frac=0.0015, thr=16, close=9):
    """The big new object(s) of gen against prev inside box: changed pixels, closed, the components of at least min_frac of the
    frame kept, holes filled. Scattered small things (coins on the grass, redrawn leaves) are left out."""
    bx = C.boxes(gen.shape, [box]) > 0
    ch = C.changed(gen, prev, thr) & bx
    ch = cv2.morphologyEx(ch.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    ch = cv2.morphologyEx(ch, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ch, 8); keep = np.zeros_like(ch)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= min_frac * W * H: keep[lab == i] = 1
    ff = keep.copy(); m2 = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, m2, (0, 0), 1)
    keep = keep | (1 - ff)                                                          # holes filled
    return keep.astype(bool) & bx
def take_big(prev, gen, out, box, min_frac=0.0015, thr=16, grow=2, exclude=None):
    a, g = rd(prev), rd(gen); mk = big_mask(a, g, tuple(map(float, box.split(','))) if isinstance(box, str) else box, min_frac, thr)
    if exclude: mk &= ~grown(exclude, 2)
    mk = cv2.dilate(mk.astype(np.uint8), np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
    res, share, off = C.merge(a, g, mk, use_changed=False, feather=1.2)
    wr(out, res); print(f'{out}: {100*share:.2f}% of the frame taken from {gen} as one object (tone offset {np.round(off, 1)})')
def coins_from(prev, gen, out, box, exclude=None, within=None):
    """Gold coins only (by colour) from gen inside box (and inside the mask `within`, if given): the hail of coins on the
    grass; the heaps in the tray and the bin."""
    a, g = rd(prev), rd(gen); hs = hsvof(g)
    gold = (hs[..., 0] >= 12) & (hs[..., 0] <= 34) & (hs[..., 1] >= 70) & (hs[..., 2] >= 120)
    mk = gold & (C.boxes(g.shape, [box]) > 0) & C.changed(g, a, 14)
    if within is not None: mk &= within
    if exclude: mk &= ~grown(exclude, 3)
    mk = cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    mk = cv2.dilate(mk, np.ones((3, 3), np.uint8)).astype(bool)
    wr(out, feather_paste(a, g, mk, 0.7)); print(f'{out}: {100*mk.mean():.2f}% of the frame of coins taken from {gen}')

def f2b():
    """F2 (try B): the branch along the foot of the fence behind the tree, from F2.R try B; the strip by the house stays clear."""
    a, g = rd('S1_3'), rd('F2RB')
    box = C.boxes(a.shape, [(0.185, 0.50, 0.462, 0.566)]) > 0
    box &= ~grown('trunk', 3)
    res, share, off = C.merge(a, g, box.astype(np.uint8), thr=12, feather=3.0)
    wr('F2', res); print(f'F2: {100*share:.1f}% of the frame taken from F2.R try B (tone offset {np.round(off, 1)})')

def f3():
    """F3: the hail of coins on the grass (gold only, from F3.R) and the smashed greenhouse roof."""
    coins_from('S2_3', 'F3R', 'F3_c', (0.08, 0.95, 0.555, 0.664), exclude='trunk')
    a = rd('F3_c'); yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    old_branch = (xx < 0.38) & (yy < 0.60)                                         # F3.R was drawn on the first branch: none of its coins
    b = rd('S2_3'); a[old_branch] = b[old_branch]
    wr('F3_c', a)
    take('F3_c', 'F3R', 'F3', '0.80,1.0,0.355,0.60')

def props_mask():
    """Where the three props are (S2_3 against F2), so a grey object taken later never takes a prop along."""
    m = C.changed(rd('S2_3'), rd('F2'), 10); m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    cv2.imwrite(D + 'work/m_props.png', (m * 255).astype(np.uint8)); return m
def take_steel(prev, gen, out, box, min_frac=0.0008, shadow_box=None):
    """A grey steel object (and its dark wheels) from gen inside box: grey and changed, the props left out; holes filled;
    its shadow carried over as a darkening ratio on the grass below it."""
    a, g = rd(prev), rd(gen); hs = hsvof(g); bx = C.boxes(g.shape, [box]) > 0
    grey = (hs[..., 1] < 62) & (hs[..., 2] > 70) & (hs[..., 2] < 240)
    dark = hs[..., 2] < 70
    ch = C.changed(g, a, 12)
    pm = cv2.imread(D + 'work/m_props.png', 0) > 0 if os.path.exists(D + 'work/m_props.png') else props_mask()
    mk = bx & grey & ch & ~pm & ~grown('trunk', 2)
    mk = cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(mk, 8); keep = np.zeros_like(mk)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= min_frac * W * H: keep[lab == i] = 1
    near = cv2.dilate(keep, np.ones((15, 15), np.uint8)).astype(bool)
    keep = keep.astype(bool) | (near & dark & ch & bx & ~pm)                      # the wheels and the dark inside
    ff = keep.astype(np.uint8).copy(); m2 = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, m2, (0, 0), 1); keep |= (ff == 0)
    cur = a
    if shadow_box:
        lg = cv2.cvtColor(g, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32); la = cv2.cvtColor(a, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
        sb = (C.boxes(g.shape, [shadow_box]) > 0) & C.lawnlike_any(g) & C.lawnlike_any(a) & (lg < la - 7) & ~keep
        ratio = np.ones((H, W), np.float32); ratio[sb] = np.clip(lg[sb] / np.maximum(la[sb], 1), 0.45, 1.0)
        cur = np.clip(cur.astype(np.float32) * cv2.GaussianBlur(ratio, (0, 0), 1.2)[..., None], 0, 255).astype(np.uint8)
    res, share, off = C.merge(cur, g, keep.astype(np.uint8), use_changed=False, feather=0.8)
    wr(out, res); print(f'{out}: {100*keep.mean():.2f}% of the frame taken from {gen} (steel; tone offset {np.round(off, 1)})')

def global_tone(a, g):
    """g's colours shifted onto a's, by the median Lab difference over everything that did not change (no ring: a ring round
    a new object is mostly its own shadow)."""
    un = ~C.changed(g, a, 10); un = cv2.erode(un.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    gl = cv2.cvtColor(g, cv2.COLOR_BGR2LAB).astype(np.float32); al = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
    off = np.median(al[un], 0) - np.median(gl[un], 0)
    return cv2.cvtColor(np.clip(gl + off, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR), off
def tray_bin(ysplit=0.5635):
    """S3_2 and S3_3 from S3.R try C (rendered on S3_1, so the coins on the grass match). One mask holds both new objects (and
    their shadows); it is split where the bin's wheels meet the tray's back rim. The tray is pulled in toward the trunk (x0.82
    about its right end) so the strip by the house stays clear for the root barrier; the left prop stays in front of it; then
    the bin goes in behind it, as the render placed it."""
    a, g0 = rd('S3_1'), rd('S3RC'); pm = cv2.imread(D + 'work/m_props.png', 0) > 0
    g, off = global_tone(a, g0); print('tone offset (global, unchanged parts):', np.round(off, 1))
    M = big_mask(a, g, (0.06, 0.50, 0.50, 0.668), min_frac=0.002, thr=16, close=9) & ~grown('trunk', 1)
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    front = pm & (xx > 0.28) & (xx < 0.40)
    binm = M & (yy < ysplit) & (xx < 0.345) & ~front
    tray = M & ~binm & ~front & (yy >= ysplit - 0.004)
    cols = tray.sum(0); xs_ = np.where(cols >= 26)[0]                                 # the tray's body starts where its
    tray[:, :xs_.min()] = False                                                      # columns fill: a thin rim line ran
                                                                                     # on to the left of it (cut, 29 Nov)
    for nm, mk in (('tray', tray), ('bin', binm)):
        ys, xs = np.where(mk); print(f'{nm} in the render: x {xs.min()/W:.3f}-{(xs.max()+1)/W:.3f}  y {ys.min()/H:.3f}-{(ys.max()+1)/H:.3f}')
    ys, xs = np.where(tray); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    cut = np.dstack([g[y0:y1, x0:x1], (tray[y0:y1, x0:x1] * 255).astype(np.uint8)])
    f = 0.82; cut = cv2.resize(cut, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    out, box = C.paste(a, cut, x1 - cut.shape[1], y1, 1.0, shadow=0, feather=0.7)
    out = feather_paste(out, a, front, 0.5)
    wr('S3_2', out); print('S3_2: the tray at', C.pct(box, W, H))
    res = feather_paste(out, g, cv2.dilate(binm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool), 0.8)
    res = feather_paste(res, out, front, 0.5)
    wr('S3_3', res); print(f'S3_3: the bin, {100*binm.mean():.2f}% of the frame')

def f4():
    """F4: the roots under the house's footing and the cracked footing (the cut face at the left) and the crack up the wall,
    from F4.R (drawn on the first S2_3: these regions are the same in both)."""
    take('S3_S', 'F4R', 'F4_c', '0.0,0.37,0.655,0.905', thr=10)
    take('F4_c', 'F4R', 'F4', '0.0,0.066,0.27,0.552', thr=10)                     # the wall only: below 0.552 F4R has a plank

def dark_mask(prev, gen, box, vmax=70, smax=95, thr=22, min_px=150, close=5, base=None):
    """Black objects new in gen (panels, crows) inside box: dark, not very saturated, changed against prev (or against
    `base`, the picture gen was drawn on), components of at least min_px, holes filled."""
    hs = hsvof(gen); bx = C.boxes(gen.shape, [box]) > 0
    ch = C.changed(gen, prev if base is None else base, thr)
    mk = bx & (hs[..., 2] < vmax) & (hs[..., 1] < smax) & ch
    mk = cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(mk, 8); keep = np.zeros_like(mk)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= min_px: keep[lab == i] = 1
    ff = keep.copy(); m2 = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, m2, (0, 0), 1); keep = keep | (1 - ff)
    return keep.astype(bool) & bx
def take_dark(prev, gen, out, box, base=None, grow=1, **kw):
    if isinstance(box, str): box = tuple(float(v) for v in box.split(','))
    kw = {k: float(v) if isinstance(v, str) else v for k, v in kw.items()}
    a, g = rd(prev), rd(gen); mk = dark_mask(a, g, box, base=rd(base) if base else None, **kw)
    if grow: mk = cv2.dilate(mk.astype(np.uint8), np.ones((2 * grow + 1, 2 * grow + 1), np.uint8)).astype(bool)
    wr(out, feather_paste(a, g, mk, 0.7)); print(f'{out}: {100*mk.mean():.2f}% of the frame (dark objects) taken from {gen}')

def pluck(prev, out, seed='19', probs='0.75,0.5,0.25', cuts='0.2,0.3'):
    """Coins pecked off (F5): gold coin blobs in the crown are filled, each with leaves cloned from a nearby patch that
    holds no coin and best matches the ring round the hole (a tiny patch match, no render). The share removed falls with
    height: probs for y < cuts[0], < cuts[1], and below."""
    a = rd(prev); hs = hsvof(a); rng = np.random.default_rng(int(seed))
    pr = [float(v) for v in probs.split(',')]; ct = [float(v) for v in cuts.split(',')]
    box = np.zeros((H, W), bool); box[int(0.03 * H):int(0.45 * H), int(0.15 * W):int(0.86 * W)] = True
    coin = box & (hs[..., 0] >= 12) & (hs[..., 0] <= 34) & (hs[..., 1] >= 70) & (hs[..., 2] >= 120)
    nc, lc, sc, _ = cv2.connectedComponentsWithStats(coin.astype(np.uint8), 8)   # real coins, not sunlit leaf glints
    anycoin = cv2.dilate(np.isin(lc, [j for j in range(1, nc) if sc[j, 4] >= 10]).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    sk = skylike(a).astype(np.uint8); ns, ls, ss, _ = cv2.connectedComponentsWithStats(sk, 8)   # open sky only, not
    sk = np.isin(ls, [j for j in range(1, ns) if ss[j, 4] >= 1500])                            # bluish leaf glints
    sky = cv2.dilate(sk.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0   # edge coins stay: no sky in or near a fill
    n, lab, st, cen = cv2.connectedComponentsWithStats(coin.astype(np.uint8), 8)
    o = a.astype(np.float32).copy(); lab_img = cv2.cvtColor(a, cv2.COLOR_BGR2Lab).astype(np.float32)
    done = 0; k5 = np.ones((7, 7), np.uint8); k9 = np.ones((13, 13), np.uint8)
    for i in range(1, n):
        if st[i, 4] < 15: continue
        y = cen[i, 1] / H; p_ = pr[0] if y < ct[0] else pr[1] if y < ct[1] else pr[2]
        if rng.random() > p_: continue
        x0, y0, w0, h0 = st[i, :4]; pad = 10
        X0, Y0, X1, Y1 = max(x0 - pad, 0), max(y0 - pad, 0), min(x0 + w0 + pad, W), min(y0 + h0 + pad, H)
        blob = (lab[Y0:Y1, X0:X1] == i).astype(np.uint8)
        hole = cv2.dilate(blob, k5) > 0; ring = (cv2.dilate(blob, k9) > 0) & ~hole
        if (sky[Y0:Y1, X0:X1] & (cv2.dilate(blob, k9) > 0)).any(): continue
        best = None
        for dy in range(-30, 31, 3):
            for dx in range(-30, 31, 3):
                if abs(dx) + abs(dy) < 14: continue
                sy0, sx0 = Y0 + dy, X0 + dx; sy1, sx1 = sy0 + (Y1 - Y0), sx0 + (X1 - X0)
                if sy0 < 0 or sx0 < 0 or sy1 > H or sx1 > W: continue
                near = cv2.dilate(hole.astype(np.uint8), k5) > 0
                if (anycoin[sy0:sy1, sx0:sx1] & near).any() or (sky[sy0:sy1, sx0:sx1] & near).any(): continue
                cost = np.abs(lab_img[sy0:sy1, sx0:sx1][ring] - lab_img[Y0:Y1, X0:X1][ring]).mean()
                if best is None or cost < best[0]: best = (cost, sy0, sx0)
        if best is None: continue
        _, sy0, sx0 = best
        al = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.0)[..., None]
        src = a[sy0:sy0 + (Y1 - Y0), sx0:sx0 + (X1 - X0)].astype(np.float32)
        o[Y0:Y1, X0:X1] = o[Y0:Y1, X0:X1] * (1 - al) + src * al; done += 1
    o = np.clip(o + 0.5, 0, 255).astype(np.uint8); wr(out, o)
    print(f'{out}: {done} coins pecked off the crown of {prev}')

# the net's four poles (drawn, not taken from a render: S5_1R put them short and mid-lawn). (x centre, foot y, top y, width px)
POLES = {'FL': (0.035, 0.648, -0.02, 15), 'FR': (0.962, 0.648, -0.02, 15), 'BL': (0.150, 0.474, 0.110, 9), 'BR': (0.800, 0.472, 0.110, 9)}
def bigparts(mk, min_px):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mk.astype(np.uint8), 8)
    return np.isin(lab, [j for j in range(1, n) if st[j, 4] >= min_px])
def pole_rgba(w, h, seed=0):
    """A matte black steel pole w px wide and h px tall: the render's shade (about 30-48 of 255), a soft highlight at 62%
    across, darker edges, anti-aliased sides, a little grain."""
    rng = np.random.default_rng(seed); u = (np.arange(w * 4) + 0.5) / (w * 4)            # 4x across, then averaged
    shade = 31 + 15 * np.exp(-((u - 0.62) / 0.13) ** 2) - 9 * (np.abs(u - 0.5) * 2) ** 3
    col = np.stack([shade + 2, shade + 1, shade], -1)                                     # BGR, faintly cool
    col = col.reshape(w, 4, 3).mean(1)
    img = np.repeat(col[None], h, 0) + rng.normal(0, 1.6, (h, w, 1))
    img *= np.linspace(1.06, 0.97, h)[:, None, None]                                      # a touch lighter up top (sky)
    a = np.ones((h, w), np.float32); a[:, 0] = a[:, -1] = 0.55
    return np.clip(img, 0, 255).astype(np.float32), a
def poles(prev='F5', out='S5_1'):
    a = rd(prev).astype(np.float32); o = a.copy()
    sky = bigparts(skylike(rd(prev)), 1500); fence = bigparts(fencelike(rd(prev)), 400)
    lawn = C.lawnlike_any(rd(prev))
    for k, (xc, yf, yt, w) in POLES.items():
        y0, y1 = max(int(yt * H), 0), int(yf * H); h = y1 - y0; x0 = int(round(xc * W - w / 2))
        img, al = pole_rgba(w, h, seed=hash(k) % 1000)
        if k.startswith('B'):                                                             # behind the tree: only over sky
            vis = (sky | (fence & (np.arange(H)[:, None] > 0.40 * H)))[y0:y1, x0:x0 + w]  # and the fence boards
            row = (vis.mean(1) > 0.6).astype(np.uint8)                                    # a row shows whole or not at all;
            row = cv2.morphologyEx(row[:, None], cv2.MORPH_CLOSE, np.ones((9, 1), np.uint8))  # gaps of a few rows closed,
            row = cv2.morphologyEx(row, cv2.MORPH_OPEN, np.ones((5, 1), np.uint8))[:, 0]       # specks dropped
            row = cv2.GaussianBlur(row.astype(np.float32)[:, None], (0, 0), 0.8)[:, 0]
            al = al * row[:, None]
        else:                                                                             # a soft shadow to the right on the grass
            sh = np.zeros((H, W), np.float32); L = int(0.12 * W)
            for i in range(L):
                t = i / L; cx = int(xc * W + i); cy = int(yf * H + 0.004 * H * t)
                if 0 <= cx < W: cv2.circle(sh, (cx, cy), 3, 0.50 * (1 - t) ** 1.3, -1)
            cv2.ellipse(sh, (int(xc * W), int(yf * H)), (int(w * 0.9), 4), 0, 0, 360, 0.45, -1)  # contact
            sh = cv2.GaussianBlur(sh, (0, 0), 1.8) * lawn
            o *= (1 - sh)[..., None]
        reg = o[y0:y1, x0:x0 + w]
        o[y0:y1, x0:x0 + w] = reg * (1 - al[..., None]) + img * al[..., None]
    wr(out, np.clip(o + 0.5, 0, 255).astype(np.uint8)); print(f'{out}: four poles drawn on {prev}')

def shake():
    """S3_S: S3_3 with the crown (half its coins) from S3SR, then the coins heaped in the tray and in the bin, only inside
    each container and the band above it (29 Nov: a box took coins and dark rims off the grass beside the tray)."""
    a = rd('S3_3'); g = rd('S3SR'); pm = cv2.imread(D + 'work/m_props.png', 0) > 0
    allow = grown('crown', 3) & ~pm & ~grown('trunk', 2)
    res, share, off = C.merge(a, g, allow.astype(np.uint8), thr=10, feather=2.0)
    print(f'crown: {100*share:.1f}% of the frame (tone offset {np.round(off, 1)})'); wr('S3_Sc', res)
    tray = C.changed(rd('S3_2'), rd('S3_1'), 12); binm = C.changed(rd('S3_3'), rd('S3_2'), 12)
    yy = np.arange(H)[:, None]
    tz = cv2.dilate(tray.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    tz |= np.roll(tz, -int(0.012 * H), 0) | np.roll(tz, -int(0.024 * H), 0)               # the heap above the rim
    bz = cv2.dilate(binm.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    bz |= np.roll(bz, -int(0.012 * H), 0) | np.roll(bz, -int(0.024 * H), 0)
    coins_from('S3_Sc', 'S3SR', 'S3_St', (0.13, 0.49, 0.55, 0.668), within=tz)
    coins_from('S3_St', 'S3SR', 'S3_S', (0.18, 0.36, 0.48, 0.575), within=bz)
def panels():
    """S4_1-S4_3: the three root-barrier panels from S4R, each by its dark colour inside its own box, behind the tray."""
    g = rd('S4R')
    tray = C.changed(rd('S3_2'), rd('S3_1'), 12)
    tray = cv2.morphologyEx(tray.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)).astype(bool)
    for prev, out, box, mp, hull in (('F4', 'S4_1', (0.095, 0.275, 0.640, 0.888), 400, False),
                                     ('S4_1', 'S4_2', (0.160, 0.240, 0.520, 0.648), 300, True),   # from 0.160: panel A's edge is at 0.158
                                     ('S4_2', 'S4_3', (0.072, 0.158, 0.520, 0.648), 300, True)):   # not the render's plank at 0.055
        p = rd(prev); mk = dark_mask(p, g, box, vmax=75, smax=110, thr=20, min_px=mp)
        if hull:                                                                     # a flat panel: its biggest piece, filled
            n, lab, st, _ = cv2.connectedComponentsWithStats(mk.astype(np.uint8), 8)  # to its outline (the colour cut left
            big = lab == (1 + np.argmax(st[1:, 4]))                                    # holes where the panel caught light)
            cs, _ = cv2.findContours(big.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            mk = np.zeros((H, W), np.uint8); cv2.fillPoly(mk, [cv2.convexHull(np.vstack(cs))], 1); mk = mk.astype(bool)
        mk = cv2.dilate(mk.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~tray
        wr(out, feather_paste(p, g, mk, 0.7)); ys, xs = np.where(mk)
        print(f'{out}: {100*mk.mean():.2f}% of the frame; x {xs.min()/W:.3f}-{(xs.max()+1)/W:.3f}  y {ys.min()/H:.3f}-{(ys.max()+1)/H:.3f}')

# ---- the net (drawn: a see-through net taken back from a render would bring the render's tree and coins with it) ----
def mesh(pitch, width, amp, seed, scale=2, cell=64):
    """Coverage (0-1) of a diamond mesh of thin strands, pitch and strand width in px, its strands wavering by amp px."""
    h, w = H * scale, W * scale; rng = np.random.default_rng(seed)
    def field():
        f = cv2.resize(rng.normal(0, 1, (H // cell + 2, W // cell + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        return f / (f.std() + 1e-6) * amp * scale
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); xx += field(); yy += field()
    p, half = pitch * scale, width * scale / 2
    cov = 0
    for t in (xx + yy, xx - yy):
        d = np.abs(((t / np.sqrt(2)) % p) - p / 2); d = p / 2 - d                       # distance to the nearest strand
        cov = np.maximum(cov, np.clip(half + 0.5 * scale - d, 0, scale) / scale)
    return cv2.resize(cov.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
P_ = {k: (v[0] * W, v[1] * H, v[2] * H) for k, v in POLES.items()}                        # px: x, foot y, top y
def line_y(x, a, b):  # y of the straight line a-b at x (a, b as (x, y) px)
    return a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
def net_masks(img):
    """Front: the face between the front poles, from the top of the frame to its hem on the lawn. Back: what lies outside
    the cage behind it (sky, house, fence, greenhouse, and the lawn beyond the side hems), seen through a second layer."""
    xs = np.arange(W)[None, :].astype(np.float32); ys = np.arange(H)[:, None].astype(np.float32)
    fl, fr, bl, br = P_['FL'], P_['FR'], P_['BL'], P_['BR']
    hem = 0.646 * H
    front = ((xs >= fl[0] - 6) & (xs <= fr[0] + 6) & (ys <= hem)).astype(np.float32)
    sky = bigparts(skylike(img), 1500); house = bigparts(houselike(img), 800); fence = bigparts(fencelike(img), 400)
    green = np.zeros((H, W), bool); green[int(0.36 * H):int(0.575 * H), int(0.815 * W):] = True
    green &= ~C.lawnlike_any(img) & ~(hsvof(img)[..., 1] > 90)                             # glass and white frame, not leaves
    lawn = C.lawnlike_any(img)
    outL = (xs < bl[0]) & (ys < line_y(xs, (fl[0], fl[1]), (bl[0], bl[1]))) & lawn           # lawn beyond the left hem
    outR = (xs > br[0]) & (ys < line_y(xs, (fr[0], fr[1]), (br[0], br[1]))) & lawn           # and beyond the right one
    back = (sky | house | fence | green | outL | outR) & (front > 0)
    back = cv2.morphologyEx(back.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32)
    return front, cv2.GaussianBlur(back, (0, 0), 0.8), lawn
def rope(dark, a, b, width, alpha, sag=0.0, steps=200):
    """A rope or a hem from a to b (px), sagging by sag px in the middle, drawn into the darkening map."""
    pts = []
    for i in range(steps + 1):
        t = i / steps; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)
        pts.append((int(round(x * 4)), int(round(y * 4))))
    big = np.zeros((H * 4, W * 4), np.float32)
    cv2.polylines(big, [np.array(pts, np.int32)], False, alpha, int(width * 4), cv2.LINE_AA)
    return np.maximum(dark, cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA))
def net(prev='S5_1', out='S5_2'):
    img = rd(prev); a = img.astype(np.float32)
    front, back, lawn = net_masks(img)
    m1 = mesh(9.0, 1.0, 1.1, 7) * front                                                    # the face nearest the camera:
    m2 = mesh(6.5, 0.8, 0.8, 11) * back                                                    # strands sag gently; the far
    dark = 0.70 * m1                                                                       # faces finer and fainter
    dark = 1 - (1 - dark) * (1 - 0.35 * m2) * (1 - 0.04 * back)
    fl, fr, bl, br = P_['FL'], P_['FR'], P_['BL'], P_['BR']
    hem = np.zeros((H, W), np.float32); rng = np.random.default_rng(5)
    for i in range(3):                                                                     # the net gathered on the grass
        y = 0.646 * H - i * 1.6
        hem = rope(hem, (fl[0], y + rng.normal(0, 0.6)), (fr[0], y + rng.normal(0, 0.6)), 1.6, 0.55 - 0.12 * i, sag=rng.normal(0, 1.2))
    ropes = np.zeros((H, W), np.float32)
    ropes = rope(ropes, (fl[0], -5), (bl[0], bl[2]), 1.6, 0.70)                            # the roof's edges, against the sky
    ropes = rope(ropes, (fr[0], -5), (br[0], br[2]), 1.6, 0.70)
    ropes = rope(ropes, (bl[0], bl[2]), (br[0], br[2]), 1.4, 0.60, sag=0.012 * H)
    sky = bigparts(skylike(img), 1500)
    ropes *= cv2.dilate(sky.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)   # hidden behind the crown
    hems = np.zeros((H, W), np.float32)                                                    # the side and back hems on the lawn
    hems = rope(hems, (fl[0], fl[1] - 2), (bl[0], bl[1]), 2.2, 0.45)
    hems = rope(hems, (fr[0], fr[1] - 2), (br[0], br[1]), 2.2, 0.45)
    hems = rope(hems, (bl[0], bl[1]), (br[0], br[1]), 2.0, 0.40)
    hems *= cv2.erode(lawn.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    dark = 1 - (1 - dark) * (1 - hem) * (1 - ropes) * (1 - hems)
    o = a * (1 - dark[..., None]) + np.array([14, 15, 16], np.float32) * dark[..., None]      # strands are near-black, not 0
    wr(out, np.clip(o + 0.5, 0, 255).astype(np.uint8))
    print(f'{out}: the net drawn on {prev} (front face {100*front.mean():.0f}% of the frame, far faces {100*back.mean():.0f}%)')
    cv2.imwrite(D + 'work/m_netfront.png', (front * 255).astype(np.uint8)); cv2.imwrite(D + 'work/m_netback.png', (back * 255).astype(np.uint8))

# ---- the door in the net, and the crows outside it ----
DOOR = (0.43, 0.57, 0.472, 0.646)                                                          # x0, x1, top, foot (fractions)
def tube_v(o, x, y0, y1, w, seed=1):
    img, al = pole_rgba(w, y1 - y0, seed); xs = int(round(x - w / 2))
    o[y0:y1, xs:xs + w] = o[y0:y1, xs:xs + w] * (1 - al[..., None]) + img * al[..., None]
def tube_h(o, y, x0, x1, w, seed=2):
    img, al = pole_rgba(w, x1 - x0, seed); img = np.transpose(img, (1, 0, 2))[::-1]; al = al.T[::-1]
    ys = int(round(y - w / 2)); o[ys:ys + w, x0:x1] = o[ys:ys + w, x0:x1] * (1 - al[..., None]) + img * al[..., None]
def door(prev='S5_2', out='S5_3d'):
    """A framed mesh door in the front of the net: a frame of thin black tubes with a middle rail, two hinges on the left
    and a steel latch on the right; the net's own mesh shows inside it."""
    o = rd(prev).astype(np.float32); x0, x1, yt, yf = int(DOOR[0] * W), int(DOOR[1] * W), int(DOOR[2] * H), int(DOOR[3] * H)
    sh = np.zeros((H, W), np.float32); cv2.rectangle(sh, (x0, yf - 1), (x1, yf + 3), 0.35, -1)
    o *= (1 - cv2.GaussianBlur(sh, (0, 0), 1.5) * C.lawnlike_any(rd(prev)))[..., None]
    tube_v(o, x0, yt, yf, 4, 3); tube_v(o, x1, yt, yf, 4, 4)
    tube_h(o, yt + 2, x0 - 2, x1 + 2, 4, 5); tube_h(o, yf - 2, x0 - 2, x1 + 2, 4, 6); tube_h(o, (yt + yf) // 2, x0, x1, 3, 7)
    for f in (0.2, 0.8):                                                                   # hinges
        y = int(yf - f * (yf - yt)); o[y - 5:y + 5, x0 - 5:x0 + 2] = np.array([24, 25, 27], np.float32)
        o[y - 5:y - 4, x0 - 5:x0 + 2] += 22
    y = int(yf - 0.5 * (yf - yt))                                                          # the latch, bright steel
    lat = np.zeros((H, W), np.float32); cv2.rectangle(lat, (x1 - 9, y - 9), (x1 - 6, y + 7), 1.0, -1)
    lat = cv2.GaussianBlur(lat, (0, 0), 0.6)[..., None]; o = o * (1 - lat) + np.array([168, 170, 172], np.float32) * lat
    wr(out, np.clip(o + 0.5, 0, 255).astype(np.uint8)); print(f'{out}: the door drawn on {prev}')
def crow_sprites():
    """The two flying crows of F5mR, cut out against the sky (dark, changed against S2_3, holes filled), as BGRA."""
    r, b = rd('F5mR'), rd('S2_3'); hs = hsvof(r)
    mk = ((hs[..., 2] < 80) & (hs[..., 1] < 110) & C.changed(r, b, 14)).astype(np.uint8); mk[int(0.16 * H):] = 0
    mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    out = []
    for bx in ((0.065, 0.335, 0.02, 0.14), (0.715, 0.96, 0.025, 0.146)):
        x0, x1, y0, y1 = int(bx[0] * W), int(bx[1] * W), int(bx[2] * H), int(bx[3] * H)
        m = mk[y0:y1, x0:x1].copy(); ff = m.copy(); m2 = np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8)
        cv2.floodFill(ff, m2, (0, 0), 1); m = m | (1 - ff)
        a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.6)
        out.append(np.dstack([r[y0:y1, x0:x1].astype(np.float32), a]))
    return out                                                                             # [faces right, faces left]
def add_crows(prev, out, places):
    """places: (sprite 0|1, centre x, centre y, scale, flip) in frame fractions. The crows are outside the net, nearer the
    camera, so no mesh covers them."""
    o = rd(prev).astype(np.float32); sp = crow_sprites()
    for k, cx, cy, sc, flip in places:
        s_ = cv2.resize(sp[int(k)], None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        if flip: s_ = s_[:, ::-1]
        h, w = s_.shape[:2]; x0, y0 = int(cx * W - w / 2), int(cy * H - h / 2)
        X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
        s2 = s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; al = s2[..., 3:4]
        o[Y0:Y1, X0:X1] = o[Y0:Y1, X0:X1] * (1 - al) + s2[..., :3] * al
    wr(out, np.clip(o + 0.5, 0, 255).astype(np.uint8)); print(f'{out}: {len(places)} crows outside the net')
CROWS_3 = [(1, 0.17, 0.27, 0.80, 0), (0, 0.80, 0.21, 0.75, 0), (0, 0.47, 0.045, 0.55, 1)]    # veering off the net
CROWS_L = [(0, 0.12, 0.10, 0.60, 0), (1, 0.86, 0.33, 0.70, 0), (1, 0.62, 0.02, 0.50, 1)]     # circling outside it
def s5_3():
    door('S5_2', 'S5_3d'); add_crows('S5_3d', 'S5_3', CROWS_3)
def s5_l():
    """The last shot's end: shaken again (more coins off the crown, under the net), the crows elsewhere outside."""
    pluck('F5', 'F5L', '23', '0.55,0.5,0.45')
    poles('F5L', 'S5_L1'); net('S5_L1', 'S5_L2'); door('S5_L2', 'S5_L3'); add_crows('S5_L3', 'S5_L', CROWS_L)

if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
