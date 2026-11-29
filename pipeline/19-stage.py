# Video 19: the stage pictures laid out on this machine (free). Each function draws or pastes ONE step onto the picture
# before it, or takes only the step's own pixels back from a render (18-cutlib.py merge), so every stage differs from the
# one before by its step alone and the view holds (CLAUDE.md 7.1).
#   PYTHONPATH=<lib> python3 19-stage.py <step> [args]      (reads and writes <scratch>/v19/stills)
import sys, os, importlib.util, cv2, numpy as np
_s = importlib.util.spec_from_file_location('cutlib', __file__.replace('19-stage.py', '18-cutlib.py')); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
D = os.environ.get('V19', '/tmp/claude-0/-home-user/cedd7672-68d0-5f96-beb7-edfebc7043c8/scratchpad/v19/')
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

if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
