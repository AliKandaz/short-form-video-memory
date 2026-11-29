# Covers for video 19 ("How to Grow a Functioning Money Tree in Your Yard"), built from frames of the video's clean master
# (no generation credits; 17-thumbnail.py's helpers). Runs from the work dir:  python3 19-thumbnail.py [A B C]
# Inputs (frames of work/19-final-clean.mp4, saved by 19-build.py's 'covers' mode): frames/tree.png (the hook's end: the
# money tree in full gold), frames/start.png (frame 0: the coin dropping into the hole), frames/finished.png (the netted
# tree with every build), frames/crows.png (failure 5: the crows on the crown), fonts/HBXCaption.ttf.
# Words and subject inside TikTok's 3:4 grid crop (y 240-1680).
#   A  the money tree in full gold with the format's hook: "GUESS / THE BILL" and the pill "$???,???"
#   B  before and after with the bill: the coin going in ("$1") above, the finished, netted tree ("$???,???") below
#   C  plain frame with no text: the crows landing on the money tree
import importlib.util, os, sys
from PIL import Image, ImageDraw
_s = importlib.util.spec_from_file_location('t17', os.path.join(os.path.dirname(os.path.abspath(__file__)), '17-thumbnail.py'))
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
W, H, YEL, WHT, GRID = T.W, T.H, T.YEL, T.WHT, T.GRID

def concept_A():   # the money tree, the format's hook
    cv = T.grade(T.place('frames/tree.png', W, H, fx=0.50, fy=0.36, ty=0.44, zoom=1.12), c=1.08, s=1.14)
    cv = T.vignette(cv, 0.20).convert('RGBA')
    T.pill(cv, 540, 345, '$???,???')
    T.backdrop(cv, (60, 1370, 1020, 1670), 150, blur=40)
    T.word(cv, 540, 1452, 'GUESS', 136, WHT)
    T.word(cv, 540, 1592, 'THE BILL', 136, YEL)
    return cv
def concept_B():   # before and after, one above the other, inside the 3:4 crop
    top = T.grade(T.place('frames/start.png', W, 960, fx=0.30, fy=0.50, ty=0.55, zoom=1.0), c=1.06, s=1.08)   # can and coin
    bot = T.grade(T.place('frames/finished.png', W, 960, fx=0.50, fy=0.36, ty=0.50, zoom=1.0), c=1.08, s=1.10)
    cv = Image.new('RGB', (W, H), (16, 26, 51)); cv.paste(top, (0, 0)); cv.paste(bot, (0, 960)); cv = cv.convert('RGBA')
    ImageDraw.Draw(cv).rectangle((0, 952, W, 968), fill=YEL)
    T.pill(cv, 540, 880, '$1', size=96)
    T.pill(cv, 540, 1062, '$???,???', size=96)
    return cv
def concept_C():   # plain frame, no text
    cv = T.grade(T.place('frames/crows.png', W, H, fx=0.50, fy=0.30, ty=0.42, zoom=1.15), c=1.05, s=1.06)
    return T.vignette(cv, 0.12).convert('RGBA')
CONCEPTS = {'A': concept_A, 'B': concept_B, 'C': concept_C}

if __name__ == '__main__':
    os.makedirs('thumb', exist_ok=True)
    for n in (sys.argv[1:] or list(CONCEPTS)):
        im = CONCEPTS[n]().convert('RGB')
        im.save(f'thumb/cover_{n}.png'); im.save(f'thumb/cover_{n}_9x16.jpg', quality=92)
        im.crop((0, GRID[0], W, GRID[1])).save(f'thumb/cover_{n}_3x4.jpg', quality=92)
        print('cover', n)
