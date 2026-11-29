# Video 19 (the user's own idea, "How to Grow a Functioning Money Tree in Your Yard"): picture and clip requests for
# Higgsfield.
#   python3 19-prompts.py still KEY [KEY ...]   -> requests for generate_image_batch (seedream_v5_pro, 1k)
#   python3 19-prompts.py clip  KEY [KEY ...]   -> requests for generate_video_batch (wan2_7 / kling4_0, 720p, 9:16)
# Gate A and Gate B approved by the user on 29 Nov 2026 (quote 190.13). The plan is 19-beat-sheet.md. Job ids are read from
# 19-jobs.tsv (key <tab> job id; a key with a try suffix, K0.B, replaces K0 when it is listed later). Lines are CLAUDE.md
# 6.3's, with this set's own words. Every picture after the base is an edit of the one before it, or a paste-up laid out on
# this machine (19-stage.py) and rendered clean, with only the step taken back (18-cutlib.py merge: CLAUDE.md 7.1).
#
# THE VIEW: not the usual stage view (5 Rule 2): the build is a tree, so the camera is lower, at about the height of the
# house's gutters, looking slightly down; the crown stands against the sky and the roots spread through the cut face.
import json, sys

STYLE = ("Photoreal 3D cutaway render: the ground is sliced open like a cake toward the camera, showing clean layers and what is "
"buried in them. Bright soft daylight, warm tones, soft shadows, mild depth of field, clean realistic materials, translucent "
"cyan water, tidy and uncluttered. No text, no letters, no numbers, no captions, no logos, no watermark.")
TREEW = ("a broad, round-crowned tree, like a big old apple tree: a short, sturdy grey-brown trunk that splits about head "
"height into three thick main limbs, one reaching left, one reaching right and one reaching back, under a dense round crown "
"of dark green leaves; plain shiny gold coins with no markings hang singly on short stalks all over the crown among the "
"leaves, like ripe fruit, each round, flat and about the size of an apple")
NOONE = "No people. No animals."
GREEN = "The lawn keeps exactly the same bright green."
KEEP = "Everything else identical."

P = {
 # ---- keys ----
 "K0": (f"{STYLE} Scene: a suburban back yard on a bright summer afternoon, shown as a cutaway model. At the far left "
        f"stands the back corner of a one-storey house with pale cream horizontal siding, one white-framed window and a "
        f"grey shingle roof. At the far right stands a small glass greenhouse with a white frame and a pitched glass roof. "
        f"Along the back of the yard runs a plain wooden fence of vertical boards, a little taller than a person. The middle "
        f"of the yard is a wide, freshly mown, empty green lawn with faint mowing stripes. The yard stands on a deep block "
        f"of ground cut straight down like a slice of cake toward the camera, so the cut face shows dark topsoil over even "
        f"layers of brown earth, the grey concrete footing of the house in section at the left, and near the bottom a "
        f"band of translucent cyan groundwater soaking a layer of pale gravel. Camera: from the front and a little above "
        f"the yard, at about the height of the house's gutters, looking slightly down, so the lawn is seen at a low angle "
        f"like a stage and the cut face of the block is seen square-on below it. The top of the frame is open blue sky "
        f"with a few soft white clouds, down to about 44% down. The back corner of the house fills the left edge of the "
        f"frame from 0% to about 16% across, its roof starting about 14% down. The fence runs across the back of the lawn "
        f"from about 44% to 52% down. The greenhouse fills the right edge from about 82% to 100% across and from about "
        f"40% to 58% down. The lawn fills the frame from about 50% to 64% down, from edge to edge: wide, open and empty. "
        f"Its front edge runs straight across the frame about 64% down; below it the cut face of the block runs down to "
        f"about 88%, with the band of cyan groundwater at its bottom, from about 83% to 88% down. Under the block is plain, "
        f"pale, calm ground to the bottom of the frame. There is no ground in front of the block. The lawn is empty: no "
        f"tree, no plants, no people, no animals, no tools, no furniture."),
 "KT": (f"Photoreal 3D render of a single tree standing alone on plain, pale, flat ground in bright soft daylight with "
        f"soft shadows, like a reference picture. It is {TREEW}. About sixty coins, spread evenly over the crown, catch the "
        f"light. Seen from the front and a little above the ground, the whole tree in frame from the top of its crown to "
        f"the foot of its trunk, with plain ground all round it. Clean realistic materials, mild depth of field. No text, "
        f"no letters, no numbers, no captions, no logos, no watermark. No people, no animals."),
}
REFS = {"K0": [], "KT": []}
ASPECT = {"KT": "3:4"}

# K0 try A came back corner-on (the block's front edge bends at the middle, two cut faces show) and the fence stopped half
# way: try B pins the camera square to the block and runs the fence the whole width.
P["K0.B"] = P["K0"].replace(
    "Camera: from the front and a little above the yard, at about the height of the house's gutters, looking slightly down, "
    "so the lawn is seen at a low angle like a stage and the cut face of the block is seen square-on below it.",
    "Camera: exactly from the front, square to the block, a little above the yard at about the height of the house's "
    "gutters, looking slightly down, so the lawn is seen at a low angle like a stage. The front edge of the lawn and the cut "
    "face below it run perfectly straight and level across the whole frame, from the left edge to the right edge, parallel "
    "to the bottom of the picture: the block's front face is one flat rectangle facing the camera, and no corner or side "
    "face of the block shows.").replace(
    "The fence runs across the back of the lawn from about 44% to 52% down.",
    "The fence runs straight across the whole back of the lawn, from the house at the left to the greenhouse at the right, "
    "from about 44% to 52% down.")
REFS["K0.B"] = []

# ---- the base is K0 try B (square to the block: the lawn's front edge straight across 10%-80% at 66% down; the block turns a
# corner only under the greenhouse at the far right). Measured: sky to 44% down; the fence 13%-82% across, 44%-53% down; the
# greenhouse 82%-100% across, 39%-57% down; the house 0%-17% across, roof from 15% down, its footing in the cut face at the far
# left; the lawn 53%-66% down; the cut face 66%-81%, the groundwater band 81%-87%; plain ground from 88%.
LOCK = ("Same scene as the first reference image. Keep exactly the same camera position, zoom and framing as that image: the "
"house, the wooden fence, the greenhouse, the lawn, the cut face of the block and the band of groundwater stay exactly where "
"they are, the same size and the same shape.")
TREE2 = "The tree is the same tree as in the second reference image: " + TREEW + "."
P.update({
 "H": (f"{STYLE} {LOCK} Change only this: a big tree now stands in the middle of the lawn, its trunk about 48% across the "
       f"frame and its foot on the grass about 61% down. {TREE2} It is big: its round crown fills the frame from about 14% "
       f"to 86% across and from about 6% to 50% down, in front of the sky and the fence; below the crown its bare trunk "
       f"stands on the grass from about 50% to 61% down. In the cut face of the block below it, the tree's roots spread "
       f"through the dark topsoil and the brown earth: thick brown roots branching down and out from under the trunk, from "
       f"about 36% to 62% across, reaching down to about 79%, just above the groundwater. The lawn stays whole around the "
       f"trunk. {GREEN} {KEEP} {NOONE}"),
})
REFS.update({"H": ["K0", "KT"]})

# ---- the hook: frame 0 on the plate, and the growth's last keyframe (the tree with no coins) ----
P.update({
 "S0": (f"{STYLE} {LOCK} Change only this: in the middle of the lawn, about 48% across the frame and 61% down, there is a "
        f"small, fresh round hole in the grass, about as wide as a dinner plate, with a little heap of loose brown earth "
        f"beside it. A shiny gold coin with no markings, about the size of an apple, is just dropping into the hole, a "
        f"hand's width above it, catching the sun. A green metal watering can floats in the air just above and to the "
        f"right of the hole, tipped forward, pouring a stream of water down onto the hole; nobody holds it. The lawn stays "
        f"whole apart from that one small hole, and the cut face of the block does not change. {GREEN} {KEEP} {NOONE}"),
 "K3": (f"{STYLE} {LOCK} Change only this: all the gold coins are gone from the tree: the crown is only dense dark green "
        f"leaves, with no coins anywhere and no gaps where they hung. The tree keeps exactly the same size, shape and place, "
        f"and its trunk, its limbs and its roots in the cut face stay exactly as they are. {GREEN} {KEEP} {NOONE}"),
})
REFS.update({"S0": ["PLATE"], "K3": ["H"]})

P["F1"] = (f"{STYLE} {LOCK} Change only this: every gold coin on the tree has shrivelled: each is now a small, dull, dark "
           f"copper-brown penny about half its size, still hanging on its stalk in the same place among the leaves; and the "
           f"leaves droop and curl a little and look dry and dull. The tree keeps exactly the same size, shape and place, and "
           f"its trunk, its limbs and its roots in the cut face stay exactly as they are. {GREEN} {KEEP} {NOONE}")
REFS["F1"] = ["H"]

C = {}   # the clips, written at Step 7

def jobs():
    J = {}
    try:
        for l in open(__file__.replace("19-prompts.py", "19-jobs.tsv")):
            if l.startswith("# Higgsfield folder "): J["FOLDER"] = l.split()[3]
            if l.strip() and not l.startswith("#") and not l.startswith("key"):
                k, j = l.split("\t")[:2]; J[k.split(".")[0]] = j.strip()
    except FileNotFoundError:
        pass
    return J

if __name__ == "__main__":
    kind, keys = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith("--")]; J = jobs(); out = []
    for i, key in enumerate(keys):
        k = key.split(".")[0]
        if kind == "still":
            prm = {"model": "seedream_v5_pro", "resolution": "1k", "aspect_ratio": ASPECT.get(k, "9:16"),
                   "prompt": P[key] if key in P else P[k]}
            refs = REFS[key] if key in REFS else REFS[k]
            if refs: prm["medias"] = [{"role": "image_references", "value": J[r]} for r in refs]
        else:
            a, b, secs, prompt = C[k][:4]
            model = C[k][4] if len(C[k]) > 4 else "wan2_7"
            prm = {"model": model, "resolution": "720p", "aspect_ratio": "9:16", "duration": secs,
                   "medias": [{"role": "start_image", "value": J[a]}] + ([{"role": "end_image", "value": J[b]}] if b else []),
                   "prompt": prompt}
        if "FOLDER" in J: prm["folder_id"] = J["FOLDER"]
        out.append({"index": i, "params": prm})
    print(json.dumps(out, ensure_ascii=False))
