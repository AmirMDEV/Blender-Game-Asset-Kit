# Setup and technical guide

[Back to the gallery](README.md) · [Make one prop](START.md) · [All benchmarks](docs/BENCHMARKS.md)

**[Start with a prop name alone](portable/AUTONOMY.md)** · [Ten Luna results](docs/TARGETS.md) · [Private release](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.6.0)

![Ten independent target-only designs](docs/targets/Lineup.png)

Open this checkout with a research-capable agent and give the prop-build skill a name. The artist chooses its own sources, materials and construction. The host runs local production and assigns an independent Luna critic. The kit keeps a bounded list of reviewed improvements. See [the production commands](portable/AUTONOMY.md) for standalone use.

**[Route 38 · first-run benchmark and results](docs/ROUTE.md)** · [Design in JSON](portable/PLAN.md) · [Check an entire delivery](portable/RECEIPT.md) · [Private masters and game files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.5.0)

![Route 38 production study](docs/route/Hero.png)

Run `python exercise.py route ../artist` to issue a fresh sheet-metal design assignment. The artist receives the reference section, design brief and tools without a solution. The coordinator keeps the [production card](docs/route/Production.json), historical results and independent visual review separate.

**[Vesper 9D · clean, worn and game views](docs/STUDIO.md)** · [Rebuild the desk microphone](samples/studio/README.md) · [Adaptive LODs](portable/ADAPTIVE.md) · [Independent grading](portable/GRADE.md)

![Rebuilt Vesper desk microphone](docs/studio/Hero.png)

**[Vesper 9 study](docs/TRANSFER.md)** · [View the comparisons locally](docs/Transfer.html) · [How to decide what to bake](portable/DETAIL.md) · [Browser pacing](docs/PACING.md)

Create a blind assignment with `python exercise.py vesper ../artist`. The artist gets the drawing, instructions and manufacturing tools. The kit checks the artist's written choices against measured geometry and transfers eligible detail only after the master is reviewed.

**[Open the production playbook](PLAYBOOK.md)** · [New prop](.agents/skills/prop-build/SKILL.md) · [Surface review](.agents/skills/prop-surface-review/SKILL.md) · [Delivery](.agents/skills/prop-delivery/SKILL.md) · [Repeat Relay](.agents/skills/relay-order/SKILL.md)

Run `python playbook.py check` with stock Python to verify the four project skills. Open this repository as your workspace for project discovery, or use the Markdown guides with another agent. The [Relay backup](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.1.0) contains the packed battery. The [Morrow backup](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.2.0) contains editable instruments and their three game levels.

**Unfamiliar prop trial.** [See GPT-6 Luna build the Morrow micrometer](docs/LUNA.md). Use `python exercise.py morrow ../artist` for a drawing-only assignment, or `python exercise.py unfamiliar ../artist` for a different brief. Download the repository and open [the comparison](docs/Luna.html) for linked zoom. For a different product, use [manufacturing tools](portable/CRAFT.md), [measured assembly checks](portable/FIT.md) and [general game export](portable/EXPORT.md).

Build a detailed Blender prop, inspect it in a fixed studio, then measure what survives the trip into a browser. This repository includes a working procedural example for **Relay 04.2 Field**, a portable power station.

![Relay 04.2 Field in the reference studio](reference/Hero.png)

[Download or clone, then open the offline comparison](docs/Compare.html) to inspect the side, metal, front corner and exported vents. GitHub shows the [side-by-side stills and trial records](docs/RESULTS.md) directly.

| Goal | Start here |
| --- | --- |
| Run a repeat order with a short agent brief | [Compact mode](docs/COMPACT.md) · [Production brief](ORDER.md) |
| Rebuild the approved example | Follow the commands below with `samples/field.py` |
| Give an agent the exercise without the answer | [Blind exercises](docs/TRIALS.md) · [Exact brief](PROMPT.md) |
| See what GPT-6.2 Sol medium produced | [Trial results and stills](docs/RESULTS.md) |
| Use the workflow for another object | [New prop playbook](docs/NEW-PROP.md) |
| Check a visual match | [Comparison method and limits](docs/SCORING.md) |

**Scope.** The studio, mesh inspection and browser measurements are reusable. Relay has its own manufacturing code, print stencils, materials, cage mapping and art checks. Guided mode asks an artist to write seven functions for shape and wear. A different product needs its own design work. The reference PNGs are for review only. The build starts in an empty Blender scene and creates fresh meshes, graphics and surface maps.

## Install

**Quick install** · [Download the agent ZIP](https://amirmdev.github.io/Blender-Game-Asset-Kit/Blender-Game-Asset-Kit.zip), extract it and open the folder containing `START.md`. Install Blender, Python and Node.js first. Put Blender on PATH or set `BLENDER_EXE` to its executable.

Double-click **Install.cmd** on Windows or run `python install.py`. The installer creates a local Python environment, installs the locked Node packages and downloads Chromium if needed. It checks the four project skills and runs the tool diagnostic. When it says **Ready**, open this folder in your agent and ask it to read [START.md](START.md). For subsequent commands use the virtual environment below.

The compact ZIP includes the production tools and references. Use the [online gallery](https://amirmdev.github.io/Blender-Game-Asset-Kit/) for the visual benchmarks. Use a full checkout for gallery tests or offline browsing.

The tested host is Windows x64. Start in the extracted repository root. Allow several GB for tools, temporary bakes and revisions. The build runs without a personal skills directory, hosted AI service, API key, Blender MCP or an open Blender window. An agent that can run local commands and inspect PNGs is sufficient. Blender MCP is optional for live inspection.

| Dependency | Tested setup |
| --- | --- |
| Blender | 5.3.1 with Cycles and the glTF importer/exporter. Put `blender` on PATH or set `BLENDER_EXE` to the executable. The renderer tries OptiX, then CUDA, with CPU fallback. |
| Python | CPython 3.14 x64 outside Blender. Use the pinned versions in `requirements.txt`. Other versions need compatible wheels, especially Embree and Numba. |
| Node.js and npm | Node 24 on PATH. `npm ci` installs Babylon.js and Khronos glTF Validator from the lockfile. |
| Browser | Hardware-accelerated Chromium with WebGL 2. Set `RELAY_BROWSER` to a Chromium executable or install the Playwright browser below. |
| Typefaces | For a close match use locally licensed `bahnschrift.ttf`, `arialbd.ttf` and `consolab.ttf` in Windows Fonts or one `RELAY_FONTS` directory. The DejaVu fallback changes lettering and may affect scores. |
| Compressed output | Install Khronos KTX-Software 4.4.2 and put `ktx` on PATH or set `RELAY_KTX` to the executable. The compression test fetches integrity-checked Babylon decoder files from the npm registry. |

PowerShell example. Set any custom paths before running the diagnostic. KTX is checked when compression runs. Internet access is needed to install packages and fetch decoder files.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm ci --ignore-scripts
# Skip this download if RELAY_BROWSER points to an installed browser.
python -m playwright install chromium
python kit.py doctor
python -B -m unittest discover -s tests -v
# Blender regression covering a scale, a failed measurement, hidden marks and 12 reimport views
python -B tests/check_portable.py
```

If activation is unavailable, use `.\.venv\Scripts\python.exe` for each Python command. On other systems use the matching virtual environment path. Platform parity beyond the tested host remains open. **Read every recipe before executing it.** A recipe is ordinary Python with your process permissions.

## Produce a repeat order

Use this route when the existing Relay design is approved. One short specification selects three wear controls. `make.py` uses the calibrated recipe, runs the mechanical and image checks, then waits for independent review. It performs no language model calls. A clean project uses fresh geometry and textures on every build.

```sh
python make.py art job --pressure frequent --wipe left --transfer outboard
```

Open `job/Compare/index.html` and inspect `job/Build/Master`. The kit rejects misaligned ventilation, hidden fasteners and incorrect clearances before surfacing. A reviewer must still check for clipping in the complete product. After approval use the [finish command](docs/COMPACT.md). The short path creates the same deliverables listed below under `job/Build`. Job logs carry the diagnostic detail so an agent can return only the final measurements.

## Build and review stage by stage

```sh
python kit.py clay build/field --recipe samples/field.py
python kit.py master build/field --recipe samples/field.py
python kit.py lights build/field
python tools/compare.py reference build/field/Master build/field/Comparison
```

1. Inspect `Design/Fit.json`, `Clay/Hero.png` and `Clay/Side.png` for real openings, stable highlights, seams and handle clearance. Keep the approved shape locked through surfacing.
2. Read the seven `Master` renders at full size. Compare the raised grip ribs, brushed bridge, deck wipe, C1 scratches and broken dirt on the foot. Check `Master/Probes.json`, `Lighting` and `Comparison/index.html`. The score is one piece of evidence.
3. Get an independent reviewer to look at the actual images. Record their identity and specific conclusion. If the master needs work, change the recipe and start a fresh revision.

```powershell
$author = Read-Host "Artist"
$reviewer = Read-Host "Independent reviewer"
$finding = Read-Host "Specific visual findings and remaining limitations"
python kit.py approve build/field --author $author --reviewer $reviewer --finding $finding
python kit.py game build/field
python inspect_delivery.py build/field
python kit.py verify build/field
```

The review record links the decision to the master receipt. It relies on honest attribution. Inspect the Hero, Grazing and Side renders of each reimported GLB and open `QA/Surface.html` and `Inspect.html` locally. The inspector embeds its dependencies and assets. Resolve blocking errors and record every remaining advisory before release.

## Profile the delivery

```sh
python kit.py compress build/field
python kit.py profile build/field
python kit.py verify build/field --release
```

Run profiling with the GPU idle. Five 30-second desktop browser runs cover a single near prop, 40 copies of each level and a narrow desktop viewport. Inspect frame-time percentiles and long frames even when mean FPS passes 60. The timing runs use the regular GLBs. The separate KTX2 check validates browser upload. Neither test predicts a full game frame budget or physical device performance.

The delivery inspection reads the exported positions from the near GLB. It tests all 36 slot centres and 32 adjacent solid sections. A painted slot on a flat plane fails this check. See [measured results](docs/MEASUREMENTS.md) for export quality, timing and token use.

**Current example.** The last production build passed 12 reimport checks. It missed the release threshold at 56.78–56.87 FPS. An empty page on the same host averaged 56.79 FPS. Use `python check_pacing.py` for that independent diagnostic when investigating timing. The release requirement remains 60 FPS.

| Output under `build/field` | Use |
| --- | --- |
| `Master/Relay04_Master.blend` | Packed high-detail source. Edit the recipe for repeatable form and wear changes. |
| `Game/Relay04_Game.blend`, `Game/*.glb` | Three single-material runtime levels and validation results |
| `Bakes`, `Compressed` | Original map sets, encoded variants and upload evidence |
| `QA`, `Review` | Exported UVs, normals, tangent checks and 12 reimport comparisons |
| `Browser`, `Evidence`, `Logs` | Frame samples, stage hashes and diagnostic output |

### Recovery

Run the interrupted command again using the same recipe and build folder. Completed steps are checked against SHA-256 receipts. Partial outputs from a pending step go to `Recovery`. For source edits or a clean retest, use a fresh folder. The comparison tool also requires a new output directory. Preserve failed results. A release check cannot substitute for art direction, and a matching file hash cannot prove authorship.

[Changes](CHANGELOG.md) · [Provenance and rights](NOTICE.md)
