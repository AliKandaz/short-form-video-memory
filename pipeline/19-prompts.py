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

# ---- loop 1, the water well: one render of the finished well; each step's own pixels are taken from it in turn
# (the pipe in the cut face, the pump at the lawn's front edge, the drip ring round the trunk: three separate spots) ----
P["W1R"] = (f"{STYLE} {LOCK} Change only this: a water well and its watering are added. At the front right of the lawn, "
            f"about 72% across the frame, a long round grey steel well pipe goes straight down into the ground: in the cut "
            f"face of the block it shows as a straight grey steel pipe running down from the front edge of the lawn, about "
            f"66% down, through the soil layers and into the band of groundwater, about 84% down. On top of the pipe, "
            f"standing on the grass right at the front edge of the lawn, sits a small squat green water pump with a round "
            f"motor, about knee-high. A black drip hose runs from the pump across the grass to the tree and lies in one flat "
            f"ring on the grass round the foot of the trunk, about two arm-spans across. The tree, the pennies on it, its "
            f"trunk and its roots stay exactly as they are. {GREEN} {KEEP} {NOONE}")
REFS["W1R"] = ["F1"]

# ---- loop 2 (rendered on H: only their own spots are taken back into the chain) ----
P["F2R"] = (f"{STYLE} {LOCK} Change only this: a side branch at the left of the crown, loaded with gold coins, has cracked "
            f"off where it joined the tree and fallen: it lies broken across the top of the wooden fence at the back left, "
            f"between the house and the trunk, about 18% to 38% across the frame, and the fence panel under it is knocked "
            f"flat onto the grass; a few gold coins lie on the grass beside it. Where the branch was, the lower left side of "
            f"the crown has a gap, with the fence and the sky showing through it, and a pale broken stub shows where it "
            f"snapped. The rest of the tree, its coins, its trunk and its roots stay exactly as they are. {GREEN} {KEEP} "
            f"{NOONE}")
P["S2R"] = (f"{STYLE} {LOCK} Change only this: three steel props now hold up the tree's main limbs. Each prop is one "
            f"straight grey steel post with a padded Y-shaped fork at its top, standing upright on the grass and holding the "
            f"underside of a limb in its fork. The first stands under the left limb, about 33% across the frame, its foot "
            f"on the grass about 60% down and its fork about 46% down. The second stands under the right limb, about 64% "
            f"across, its foot on the grass about 60% down and its fork about 45% down. The third stands further back under "
            f"the back limb, about 57% across, its foot on the grass about 55% down and its fork about 43% down. Each casts "
            f"a thin soft shadow on the grass. The tree, its coins, its trunk and its roots stay exactly as they are. "
            f"{GREEN} {KEEP} {NOONE}")
REFS.update({"F2R": ["H"], "S2R": ["H"]})

# ---- loop 3, rendered on S2_3 (uploaded): the hail of coins first, then the machines on F3 ----
P["F3R"] = (f"{STYLE} {LOCK} Change only this: many ripe gold coins have just dropped from the tree like hail: dozens of "
            f"gold coins lie scattered over the grass all round the tree, and the glass roof of the greenhouse at the right "
            f"is smashed: its roof panes are broken into jagged holes, with shards of glass lying on its frame and on the "
            f"grass beside it. The crown keeps most of its coins. The three steel props, the fallen branch, the black drip "
            f"ring, the green pump and the well pipe stay exactly as they are. {GREEN} {KEEP} {NOONE}")
REFS["F3R"] = ["S2_3"]

# ---- rendered on S2_3 as well: regions loop 3 never changes (the cut face and wall at the left; the crows, taken by colour) ----
P["F4R"] = (f"{STYLE} {LOCK} Change only this: the tree's roots have crept under the house. In the cut face of the block at "
            f"the left, thick brown roots now run from the tree's roots across to the left, through the brown earth, and "
            f"push in under the grey concrete footing of the house at the far left, which is cracked and tilted up a little; "
            f"and a jagged dark crack zigzags up the house's cream wall from its base toward the window. Everything else "
            f"stays exactly as it is: the tree and its coins, the three steel props, the fallen branch, the drip ring, the "
            f"pump and the well pipe. {GREEN} {KEEP} {NOONE}")
P["F5mR"] = (f"{STYLE} {LOCK} Change only this: a flock of about a dozen big black crows has landed all over the tree's "
             f"crown: they perch on the outer branches among the leaves, pecking at the gold coins, two with a coin held in "
             f"their beak, and two more black crows are flying in from the sky above the tree with their wings spread. "
             f"Everything else stays exactly as it is: the tree and its coins, the three steel props, the fallen branch, the "
             f"drip ring, the pump and the well pipe. {GREEN} {KEEP} No people. The only animals are the crows.")
REFS.update({"F4R": ["S2_3"], "F5mR": ["S2_3"]})

# F2 try B: the first branch lay across the lawn by the house, where loop 4's root barrier goes: this one lies along the top
# of the fence behind the tree, the strip beside the house left clear (rendered on S1_3, before the props).
P["F2R.B"] = (f"{STYLE} {LOCK} Change only this: a side branch at the back of the crown, loaded with gold coins, has cracked "
              f"off where it joined the tree and fallen straight back onto the wooden fence behind the tree: it lies along "
              f"the top of the fence, from about 22% to 46% across the frame, its leaves and gold coins draped over the fence "
              f"boards, and two fence boards under it are snapped and bent down; a few gold coins lie on the grass at the foot "
              f"of the fence. Nothing lies on the lawn in front of the fence, and the strip of lawn beside the house stays "
              f"clear. The rest of the tree, its coins, its trunk and its roots, the drip ring, the pump and the well pipe "
              f"stay exactly as they are. {GREEN} {KEEP} {NOONE}")
REFS["F2R.B"] = ["S1_3"]
# loop 3's machines, rendered on S2_3 (only the machines are taken back, as big objects, onto F3)
P["S3R"] = (f"{STYLE} {LOCK} Change only this: a shake-and-catch harvester now stands at the foot of the tree, in two parts, "
            f"with nobody in it. At the right, a low bright yellow self-propelled tree shaker on four black wheels, about as "
            f"long as a small car, has driven in from the right: its long arm reaches to the trunk and grips it with a "
            f"padded clamp just above the grass; its body sits on the grass in front of the right steel prop, from about 55% "
            f"to 80% across the frame and from about 55% to 65% down. At the left, a low catching frame on wheels, a wide "
            f"shallow grey steel tray sloping down toward the trunk, has rolled in from the left and meets the shaker under "
            f"the crown, from about 24% to 46% across and from about 57% to 65% down. Behind the catching frame, a big open "
            f"grey steel bin on small wheels stands on the grass, about 28% to 40% across and 51% to 57% down, with a short "
            f"conveyor from the frame's low end up to its rim. No driver, no text, no logos. The tree, its coins, the three "
            f"steel props, the drip ring, the pump and the well pipe stay exactly as they are. {GREEN} {KEEP} {NOONE}")
REFS["S3R"] = ["S2_3"]

# the catching frame and the bin again, on S3_1 (the coins already on the grass, so only the new objects differ): S3R put the
# bin by the house, where loop 4's root barrier goes, and its frame came out with a slab of redrawn lawn
P["S3R.B"] = (f"{STYLE} {LOCK} Change only this: at the left of the trunk, a low catching frame now stands on the grass: a "
              f"wide, shallow grey steel tray on small wheels, sloping down toward the trunk, lying across the front of the "
              f"lawn from about 21% to 45% across the frame and from about 62% to 66% down, its low edge against the trunk; "
              f"and behind its left end, between the tray and the fallen branch, stands an open grey steel bin on four small "
              f"wheels, about knee-high, from about 22% to 31% across and from about 55% to 61% down. Nobody is there. The "
              f"tree, its coins, the coins on the grass, the yellow shaker, the three steel props, the fallen branch, the "
              f"drip ring, the pump and the well pipe stay exactly as they are. {GREEN} {KEEP} {NOONE}")
REFS["S3R.B"] = ["S3_1"]; REFS["S3R.C"] = ["S3_1"]; P["S3R.C"] = P["S3R.B"]

# ---- the rest of the ladder, each rendered on the picture before it (uploaded) and only its own part taken back ----
P["S3SR"] = (f"{STYLE} {LOCK} Change only this: the yellow shaker has just shaken the tree. About half of the gold coins have "
             f"fallen from the crown: they lie heaped on the grey catching tray, and the open grey steel bin behind the tray is "
             f"heaped full of gold coins; the crown keeps the other half of its coins. Everything else stays exactly as it is: "
             f"the tree's shape, the shaker, the tray, the bin, the three steel props, the fallen branch, the coins on the "
             f"grass, the drip ring, the pump and the well pipe. {GREEN} {KEEP} {NOONE}")
P["S4R"] = (f"{STYLE} {LOCK} Change only this: three tall black plastic root-barrier panels are now sunk upright into the "
            f"ground in one straight row along the side of the house, in the strip of lawn between the house's wall and the "
            f"steel tray, about 12% to 15% across the frame: each is a stiff, flat black sheet standing on its edge, set front "
            f"to back along the house's wall, its top about knee-high above the grass. The first stands at the front edge of "
            f"the lawn: in the cut face of the block below it, its black sheet runs straight down through the soil, deeper "
            f"than the roots, from about 66% to 82% down, just right of the house's broken footing, cutting through the roots "
            f"that run under the house. The second stands just behind the first, and the third behind that, near the fence. "
            f"Everything else stays exactly as it is: the tree, its coins, the props, the fallen branch, the shaker, the tray, "
            f"the bin, the pump, the well pipe, the crack in the wall and the roots. {GREEN} {KEEP} {NOONE}")
P["F5R"] = (f"{STYLE} {LOCK} Change only this: about a third of the gold coins are gone from the tree's crown, pecked off: "
            f"bare stalks and gaps show where they hung, and a few leaves are torn. Everything else stays exactly as it is. "
            f"{GREEN} {KEEP} {NOONE}")
P["S5_1R"] = (f"{STYLE} {LOCK} Change only this: four tall straight black steel poles now stand upright at the four corners of "
              f"the lawn, round the tree and the machines, each driven into the grass and reaching well above the top of the "
              f"crown, to about 4% down the frame: two at the front edge of the lawn, about 6% and 95% across the frame, and "
              f"two at the back by the fence, about 14% and 88% across. Nothing hangs from them. Everything else stays "
              f"exactly as it is. {GREEN} {KEEP} {NOONE}")
P["S5_2R"] = (f"{STYLE} {LOCK} Change only this: a fine black bird net now hangs over the four tall poles: it is draped "
              f"over their tops like a big tent above the whole tree and falls straight down to the grass on every side, see-"
              f"through, so the tree, its coins and the machines show clearly through the mesh. Everything else stays "
              f"exactly as it is. {GREEN} {KEEP} {NOONE}")
P["S5_3R"] = (f"{STYLE} {LOCK} Change only this: a door now hangs in the front of the black bird net, between about 44% and "
              f"56% across the frame at the front edge of the lawn: a tall rectangular frame of thin black steel covered with "
              f"the same see-through mesh, on two hinges, closed. Outside the net, three black crows fly away from it into "
              f"the sky with their wings spread. Everything else stays exactly as it is. {GREEN} {KEEP} No people. The only "
              f"animals are the crows.")

REFS.update({"S3SR": ["S3_3"]})
REFS.update({"S4R": ["F4"]})
REFS.update({"S5_1R": ["F5"]})
# ---- the clips (Step 7: the pilot, Gate D, is HOOK and loop 5) ----
CLOCK = "The camera is locked and never moves."
SELF = "Nobody is there: the parts move by themselves."
TAIL = "Real speed. Motion starts on frame 1. No people, no characters. No animals. No text, no captions, no letters."
TAILC = ("Real speed. Motion starts on frame 1. No people, no characters. No text, no captions, no letters. The only animals "
         "are the crows.")
STAYC = ("The house, the fence, the greenhouse, the lawn and the cut face of the block stay exactly as they are: no hole, pit "
         "or trench opens anywhere.")
ONES = ("They are solid objects: they arrive whole, all at the same moment, land within the first second and then stay "
        "perfectly still. They do not melt, stretch, fade in or grow out of the ground.")
BUILT5 = "the tree and its coins, the steel props, the yellow shaker, the grey tray and bin, the black panels and the green pump"
def JN(*parts): return " ".join(p for p in parts if p)
# key -> (start still, end still, seconds, prompt, model, [middle keyframes, in order])
C = {
 "HOOK": ("S0", "H", 3, JN(STYLE,
    "The gold coin drops into the small hole in the lawn and the green watering can lifts away out of the top of the "
    "frame. At once a tree grows up out of the hole in three quick stages: a thin sapling pushes up out of the ground, it "
    "thickens into a young tree with a round green crown, and it grows into a big broad tree with a grey-brown trunk; in "
    "the last moment shiny gold coins swell out among its leaves all over the crown. Below the lawn, in the cut face of "
    "the ground, its roots spread down through the soil as it grows. The house, the fence and the greenhouse stay exactly "
    "as they are.", CLOCK, TAIL, "Sound: a soft rustle of leaves growing fast, then a bright shimmer of coins."),
    "kling4_0", ["K1", "K2", "K3"]),
 "FC5": ("S4_3", "F5", 3, JN(STYLE,
    "A flock of black crows swoops down out of the sky and lands all over the top of the tree's crown, pecking at the "
    "gold coins that hang among the leaves; then the whole flock takes off again and flies away out of the top of the "
    "frame, each crow carrying a gold coin in its beak, and the crown is left with far fewer coins. Nothing else in the "
    "picture moves or changes: the steel props, the yellow shaker, the grey tray and bin, the black panels, the green "
    "pump, the house and the greenhouse stay exactly as they are.", CLOCK, TAILC,
    "Sound: crows cawing, many wings flapping, leaves rustling."), "kling4_0", ["F5m"]),
 "W5_1": ("F5", "S5_1", 3, JN(
    "Four tall straight black steel poles drop straight down out of the sky at the same moment and drive into the ground "
    "with heavy thuds: one at each front corner of the lawn, so tall that it runs from above the top of the frame down to "
    "the grass, and one at each back corner by the fence, behind the tree.", ONES,
    f"Nothing else in the picture moves or changes: {BUILT5} stay exactly as they are.", SELF, CLOCK, STAYC, TAIL,
    "Sound: four steel poles thudding into the ground together.")),
 "W5_2": ("S5_1", "S5_2", 3, JN(
    "A huge, fine black bird net falls from above the top of the frame in one piece, drops over the tops of the four "
    "poles and falls straight down the front and the sides to the grass, like a see-through curtain coming down over the "
    "whole tree; its bottom edge lands on the grass at the front edge of the lawn, and the net hangs still. It is one net: "
    "it comes down whole and then hangs perfectly still. It does not fade in, spread or grow. Through its mesh the tree, "
    "its coins and the machines stay clearly visible and do not move.",
    f"Nothing else in the picture moves or changes: the four poles, {BUILT5} stay exactly as they are.", SELF, CLOCK,
    STAYC, TAIL, "Sound: a big net dropping with a soft whoosh and settling.")),
 "W5_3": ("S5_2", "S5_3", 3, JN(
    "A tall door frame of thin black steel tubes, covered with the same fine mesh, swings in on its hinges into the front "
    "of the net, in front of the trunk, and clicks shut. Right after, three black crows dive down at the net out of the "
    "sky, bounce off the mesh with their wings spread and veer away into the sky: one to the left, one to the right and "
    "one to the top. The door is one solid part: it arrives whole and then stays shut and perfectly still.",
    f"Nothing else in the picture moves or changes: the net, the four poles, {BUILT5} stay exactly as they are.", SELF,
    CLOCK, STAYC, TAILC, "Sound: a mesh door clicking shut, then wings beating against netting.")),
}

# ---- the rest (Step 8, after Gate D, approved 29 Nov 2026) ----
ONE1 = ("It is one solid object: it arrives whole, lands within the first second and then stays perfectly still. It does not "
        "melt, stretch, fade in or grow out of the ground.")
B1 = "the tree, its trunk and its coins"
B2 = "the tree and its coins, the well pipe, the green pump and the black drip ring"
B3 = "the tree and its coins, the three steel props, the fallen branch, the well pipe, the pump and the drip ring"
B4 = ("the tree and its coins, the three steel props, the yellow shaker, the grey tray and bin heaped with coins, the fallen "
      "branch, the pump and the drip ring")
def still(b): return f"Nothing else in the picture moves or changes: {b} stay exactly as they are."
C.update({
 "FC1": ("H", "F1", 3, JN(
    "The hot summer sun beats down: all the shiny gold coins hanging in the tree's crown shrink and darken into small dull "
    "copper pennies, and the leaves droop a little.",
    "Nothing else moves: the trunk, the roots in the cut face, the lawn, the house, the fence and the greenhouse stay exactly "
    "as they are.", CLOCK, TAIL, "Sound: a dry metallic crinkling, leaves rustling.")),
 "W1_1": ("F1", "S1_1", 2, JN(
    "A long round grey steel well pipe slides straight down into the ground at the front right of the lawn: in the cut face "
    "of the block it runs down through the layers of earth into the band of cyan groundwater, and its top stops just above "
    "the grass.", ONE1, still(B1), SELF, CLOCK, STAYC, TAIL, "Sound: a steel pipe sliding down into earth with a deep scrape.")),
 "W1_2": ("S1_1", "S1_2", 2, JN(
    "A small squat green water pump with a round motor drops straight down out of the sky onto the top of the steel pipe at "
    "the front edge of the lawn and lands with a heavy clunk.", ONE1,
    still(B1 + ", and the steel pipe"), SELF, CLOCK, STAYC, TAIL, "Sound: a heavy pump landing on a steel pipe with a clunk.")),
 "W1_3": ("S1_2", "S1_3", 3, JN(
    "A black drip hose drops onto the grass and lies flat in one ring round the foot of the trunk, its end running across "
    "the grass to the green pump; it lands whole within the first second and lies still. Then, all over the crown, the "
    "small copper pennies swell back into big shiny gold coins and the leaves lift.",
    "Nothing else moves: the trunk, the steel pipe, the pump, the house, the fence and the greenhouse stay exactly as they "
    "are.", SELF, CLOCK, STAYC, TAIL, "Sound: a rubber hose landing on grass, then water trickling.")),
 "FC2": ("S1_3", "F2", 3, JN(
    "A side branch at the back of the crown, heavy with gold coins, cracks at its base and falls straight back onto the "
    "wooden fence behind the tree: it lands along the foot of the fence, two fence boards under it snap and bend down, and "
    "a few gold coins drop onto the grass beside it. The rest of the tree stays where it is.",
    "Nothing else moves: the well pipe, the pump, the drip ring, the house and the greenhouse stay exactly as they are.",
    CLOCK, TAIL, "Sound: a branch cracking, wooden fence boards crashing down.")),
 "W2_1": ("F2", "S2_1", 2, JN(
    "A straight grey steel prop with a padded Y-shaped fork at its top drops straight down out of the sky and lands "
    "standing upright on the grass under the tree's left limb, its fork holding the limb, with a solid clank.", ONE1,
    still(B2 + ", and the fallen branch"), SELF, CLOCK, STAYC, TAIL, "Sound: a steel post landing upright with a clank.")),
 "W2_2": ("S2_1", "S2_2", 2, JN(
    "A second straight grey steel prop with a padded Y-shaped fork drops straight down out of the sky and lands standing "
    "upright on the grass under the tree's right limb, its fork holding the limb, with a solid clank.", ONE1,
    still(B2 + ", the fallen branch and the first prop"), SELF, CLOCK, STAYC, TAIL,
    "Sound: a steel post landing upright with a clank.")),
 "W2_3": ("S2_2", "S2_3", 3, JN(
    "A third straight grey steel prop with a padded Y-shaped fork drops straight down out of the sky and lands standing "
    "upright on the grass under the back limb, just right of the trunk and behind it, with a solid clank. Then the heavy "
    "limbs settle gently onto the three props, and the tree stands steady.", ONE1,
    still(B2 + ", the fallen branch and the first two props"), SELF, CLOCK, STAYC, TAIL,
    "Sound: a steel post locking, then a low creak of wood.")),
 "FC3": ("S2_3", "F3", 3, JN(
    "The ripe gold coins rain down from the crown like hail: dozens drop through the leaves and bounce across the lawn all "
    "round the tree, and a dozen hit the glass roof of the greenhouse at the right, whose roof panes shatter into jagged "
    "holes. The tree stays where it is.",
    "Nothing else moves: the three steel props, the fallen branch, the pump, the drip ring and the house stay exactly as "
    "they are.", CLOCK, TAIL, "Sound: coins raining onto grass, glass shattering.")),
 "W3_1": ("F3", "S3_1", 3, JN(
    "A low bright yellow self-propelled tree shaker on four black wheels, with nobody in it, rolls in from the right edge "
    "of the frame across the grass and stops in front of the right prop, its long arm reaching to the trunk and its padded "
    "clamp closing round the trunk just above the grass with a thud. It is one solid machine: it arrives whole, stops "
    "within the first second and a half and then stays perfectly still.",
    still(B3 + ", the coins on the lawn and the broken greenhouse"), CLOCK, STAYC, TAIL,
    "Sound: a diesel machine rolling on grass, a clamp closing with a thud.")),
 "W3_2": ("S3_1", "S3_2", 3, JN(
    "A low, wide grey steel catching tray on small wheels rolls in from the left edge of the frame across the grass and "
    "stops in front of the trunk, its low end against the trunk. It is one solid object: it arrives whole, stops within "
    "the first second and a half and then stays perfectly still.",
    still(B3 + ", the yellow shaker and the coins on the lawn"), SELF, CLOCK, STAYC, TAIL,
    "Sound: a steel frame rolling on rubber wheels, then a clank as it stops.")),
 "W3_3": ("S3_2", "S3_3", 2, JN(
    "An open grey steel bin on four small wheels rolls in from the left edge of the frame and stops on the grass behind "
    "the left end of the grey tray.", ONE1, still(B3 + ", the yellow shaker, the grey tray and the coins on the lawn"),
    SELF, CLOCK, STAYC, TAIL, "Sound: a steel bin rolling to a stop with a clank.")),
 "W3_S": ("S3_3", "S3_S", 3, JN(
    "The yellow shaker shakes the trunk hard: the whole crown shivers, and about half of its gold coins rain down onto the "
    "grey tray, where they heap up, and pour into the open bin, which fills to the top. The shaker, the tray and the bin "
    "stay where they are, and the tree keeps its shape.",
    "Nothing else moves: the props, the fallen branch, the pump, the drip ring, the house and the greenhouse stay exactly as "
    "they are.", SELF, CLOCK, TAIL, "Sound: a machine shaking hard, coins pouring onto steel.")),
 "FC4": ("S3_S", "F4", 3, JN(
    "In the cut face of the block at the left, thick brown roots creep from the tree's roots across to the left through "
    "the earth and push in under the grey concrete footing of the house, which cracks and tilts up; then a jagged dark "
    "crack zigzags up the house's cream wall from its base toward the window.",
    still(B4), CLOCK, TAIL, "Sound: a deep creak of roots, concrete cracking.")),
 "W4_1": ("F4", "S4_1", 2, JN(
    "A tall flat black plastic sheet slides straight down into the ground at the front edge of the lawn by the house: in "
    "the cut face of the block it shows as a black panel running down through the earth between the house's broken "
    "footing and the tree's roots.", ONE1, still(B4 + ", the roots and the cracked footing"), SELF, CLOCK, TAIL,
    "Sound: a stiff plastic sheet sliding into soil with a thump.")),
 "W4_2": ("S4_1", "S4_2", 2, JN(
    "A second tall flat black plastic panel slides straight down into the lawn beside the house, just behind the grey "
    "tray's left end, and stands upright, its top about knee-high above the grass.", ONE1,
    still(B4 + ", the first black sheet and the cut face"), SELF, CLOCK, STAYC, TAIL,
    "Sound: a stiff plastic sheet sliding into soil with a thump.")),
 "W4_3": ("S4_2", "S4_3", 3, JN(
    "A third tall flat black plastic panel slides straight down into the lawn beside the house, at the left, nearer the "
    "camera than the second, and stands upright, its top about knee-high above the grass.", ONE1,
    still(B4 + ", the first two black panels and the cut face"), SELF, CLOCK, STAYC, TAIL,
    "Sound: a stiff plastic sheet sliding into soil with a thump.")),
 "LAST": ("S5_3", "S5_L", 3, JN(
    "Inside the black net, the yellow shaker shakes the trunk again: the crown shivers and a shower of gold coins drops "
    "from it onto the grey tray and into the bin. Outside the net, three black crows circle in the sky, flapping. The net, "
    "its door, the poles and everything inside stay where they are.", CLOCK,
    "Real speed. Motion starts on frame 1. No people, no characters. No text, no captions, no letters. The only animals "
    "are the crows.", "Sound: a machine shaking, coins pouring onto steel, crows cawing in the distance.")),
})

# W1_1 try B (29 Nov): try A's pipe rose up out of the groundwater, which reads as growing; this one is driven down from above
C["W1_1.B"] = ("F1", "S1_1", 2, JN(
    "A long round grey steel well pipe is driven straight down into the ground at the front right corner of the lawn, like "
    "a post: it comes down from above the lawn and slides downward, its lower end going down through the cut face of the "
    "block, through the layers of earth, into the band of cyan groundwater, until only its top stands just above the grass. "
    "It moves downward the whole time: it does not rise up from below.", ONE1, still(B1), SELF, CLOCK, STAYC, TAIL,
    "Sound: a steel pipe driven down into earth with a deep scrape."))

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
            ck = key if key in C else k
            a, b, secs, prompt = C[ck][:4]
            model = C[ck][4] if len(C[ck]) > 4 else "wan2_7"; mids = C[ck][5] if len(C[ck]) > 5 else []
            medias = [{"role": "start_image", "value": J[a]}] + [{"role": "image_references", "value": J[m]} for m in mids]
            if b: medias.append({"role": "end_image", "value": J[b]})
            prm = {"model": model, "resolution": "720p", "aspect_ratio": "9:16", "duration": secs, "medias": medias,
                   "prompt": prompt}
            if model == "kling4_0": prm["mode"] = "image-to-video"
        if "FOLDER" in J: prm["folder_id"] = J["FOLDER"]
        out.append({"index": i, "params": prm})
    print(json.dumps(out, ensure_ascii=False))
