# Calibrated Relay production

Start from an empty scene. Use the supplied manufacturing profile, then pick the contact story. This mode includes the approved shape recipe. It is for production repeats. Use guided or independent mode for a test of modelling ability.

1. Choose `--pressure light|regular|frequent`, `--wipe left|centre|right` and `--transfer inboard|centre|outboard`. Run `python make.py art job --pressure frequent --wipe right --transfer inboard` with your choices. The driver compiles the recipe, checks dependencies, builds clay, validates fit, creates the master and measures it.
2. Have a second reviewer inspect `job/Build/Master` and `job/Compare/index.html`. Check both sides, fasteners, fan openings, legibility and the grip. If the reviewer rejects it, preserve the job and use a new folder for the repair.
3. After acceptance run `python make.py finish job --author ARTIST --reviewer REVIEWER --finding "Actual reviewed observations and remaining limits"` using the actual names and finding. This runs additional lighting, three LODs, baking, audit, reimport, compression, desktop timing and verification. Inspect the delivered `job/Build/Inspect.html`. Report failures. Do not invent approval.

The same source and choices can resume a stage. Machine checks print a compact summary. Read `Art.log` or `Delivery.log` only for failures. A separate reviewer supplies the art judgement. No online service is called to design the object.

The finish command also measures the near grille directly on the exported triangles. All 36 slots need a recessed surface and all 32 adjacent strips must stay solid. If desktop timing falls short, run `python check_pacing.py` with the same browser to measure an empty page. Report both results. The empty page cannot override the 60 FPS requirement.
