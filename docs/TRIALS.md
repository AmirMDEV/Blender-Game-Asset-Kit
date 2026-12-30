# Give a fresh agent a production job

For a low-token production repeat run `python exercise.py compact ../production`. Give the artist [the short order](../ORDER.md) with the resulting folder. This mode includes the calibrated Relay recipe, so score it separately from both blind modelling exercises. [Compact instructions](COMPACT.md) describe the human review point.

Use two clean sessions of the same model, effort and tool access. Keep the studio, prompt and review criteria fixed. Create the workspaces outside the checkout.

```sh
python exercise.py independent ../artist-a
python exercise.py guided ../artist-b
```

Each folder contains `PROMPT.md` and `Inputs.json` with file hashes and the reading order. Give each artist only its folder and the installed dependencies. Run the Python and npm setup there or provide an isolated environment with the same packages. `RELAY_DEPS` may point to a directory containing the pinned `node_modules`. Do not expose the answer, previous outputs, Git history or the other session. Copying inputs alone provides no access control. Use separate containers or user accounts for a controlled blind study.

| Exercise | Artist owns | Supplied tools |
| --- | --- | --- |
| [Independent](INDEPENDENT.md) | Construction, materials, UVs, exports and all product code | Brief, stills, review studio, surface and timing utilities |
| [Guided](GUIDED.md) | Four form functions, three wear functions, critique and build decisions | Same brief and stills, detailed dimensions, Relay manufacturing library, checks and driver |

## Reviewer protocol

- Read the brief verbatim. Answer setup questions without revealing the completed implementation. Capture the first attempt before critique. Keep a note of every intervention and the render that justified it.
- Inspect the clay before surfacing. Review the full-size hero, handle, screen and low contact area. Cite a location and a visible symptom for every correction. Give a specific observation when accepting or declining conversion.
- From the evaluator's copy of the repository run `python tools/compare.py reference PATH_TO_SEVEN_RENDERS NEW_REPORT_DIR`. Never rescale or align a candidate to improve its result. For the independent exercise the evaluator supplies this check. Keep failed scores and compare the revised version in another folder.
- Require an actual packed master, rendered reimports of all levels, surface reports, and timed draws of visible instances. A passing screenshot alone proves none of these. For guided work require `python kit.py verify OUTPUT --release`. Record performance on the same machine with other rendering jobs stopped.
- Treat the different toolkits as the experimental variable. Rebuilding from dimensions with a supplied procedural library tests following a manufacturing brief. Independent modelling tests a broader design skill. Keep conclusions limited to the runs performed.

See [trial results](RESULTS.md) for the observed differences. For an unfamiliar product use the [new prop playbook](NEW-PROP.md).
