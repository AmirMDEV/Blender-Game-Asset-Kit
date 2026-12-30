# Make one prop

Read this file first if someone points you at this kit. The person using it only needs to name an object. You are responsible for the rest. Keep all work in a new folder. Leave the reference models and earlier results untouched.

## 1. Check the tools

For the extracted agent ZIP or a fresh checkout, run `python install.py` once. Use `.venv/Scripts/python.exe` on Windows or `.venv/bin/python` elsewhere for the commands below. The four skills are in `.agents/skills`.

Use a local checkout of `main` and start in its root. Use [the setup guide](GUIDE.md#install) to check Blender, Python, Node.js and the browser. Run `python kit.py doctor`. Use the project environment. Blender runs in the background. Blender MCP is optional.

You need web access for real references, a way to run local commands and a way to inspect rendered images. If the host cannot do one of those things, tell the user which check is missing. Never claim a photo was inspected if only its description loaded.

## 2. Start with a name

Replace the example object and choose a new directory. Keep the directory name the same in every command below.

```sh
python portable/luna.py issue work/radio "Portable shortwave radio"
```

The script name comes from the first experiments. It runs ordinary Python and works with other agents. The selected agent does the research and design. Read `work/radio/Guide.md` before writing the two files it describes.

- Find at least two independent real sources. Inspect photos from different angles. Record the URLs, what you saw, measurements, estimates and unknowns in `Plan.json`.
- Write `model.py` from scratch. Build the outer shape and working parts before adding labels and small hardware. Check how a hand, cable or tool would reach them. Use the supplied modelling and material helpers.
- Plan where hands polish the surface, what rubs against the ground and where dirt stays trapped. Keep sheltered areas cleaner. Preserve the silhouette in geometry. Bake shallow detail into textures when it will survive the chosen resolution.

## 3. Look at the result

```sh
python portable/luna.py draft work/radio
```

Open the latest `DraftNNN/Views` images and `Evidence.json`. Inspect the front, rear, detail, angled and distant views. Compare the build quality to [Relay](reference/Hero.png) and [its back](reference/Rear.png). Give the new object its own design. Fix visible faults and repeat the draft command. Count every attempt.

Before submitting, check the size, attachment points, moving parts, screw access, lettering and manufacturing marks. A separate finishing agent can help, one writer at a time. Use [the full playbook](PLAYBOOK.md) for the detailed checks.

## 4. Lock the design and make the game files

Submit once. This locks the chosen draft. Do not change it after submission.

```sh
python portable/luna.py submit work/radio
python portable/luna.py export work/radio
python portable/luna.py inspect work/radio
python portable/streak.py review work/radio
```

Export normal, roughness and metallic maps by default. If the user asks for no normals, add `--normal-map off` to the export command. Preserve visible relief in geometry. For the automatic choice use `--normal-map auto`. See [map settings](portable/EXPORT.md).

Run `python portable/audit_brief.py work/radio/Delivery` for a short check of all three exports. Open the full reports for warnings and failures. Inspect reimports for seams, shading breaks and lost detail.

Assess **every feature** for baking. For curved solids, try [automatic receivers](portable/EXPORT.md#automatic-curved-receivers) before building a custom mesh. After export, run the [surface comparison](docs/relief/README.md#try-another-prop) at each distance unless normals are off. Check the same wireframe with normals off and on, then compare original and reduced geometry. Keep approved candidates separate from the sealed submission.

## 5. Ask for an independent review

Give a fresh critic only `work/radio/Review`. Have it read `Readme.md`, inspect every image and write `Verdict.json` there. Record the actual model ID and reasoning setting used for research, building, finishing, preflight and final review. If the host cannot provide a separate critic, report a self-check and leave independent approval open. Never award a pass for completing the commands.

Return the editable `Master.blend`, the three `.glb` files, review images, sources, decisions and a short list of remaining issues. Say which performance tests actually ran. A frame-rate target needs a timed run on the intended hardware.

For repeated trials use [the benchmark protocol](portable/STREAK.md) from the start. It records order, roles and failures. For the power station repeat order see [ORDER.md](ORDER.md).
