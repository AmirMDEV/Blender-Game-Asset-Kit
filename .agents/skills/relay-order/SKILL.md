---
name: relay-order
description: Use when reproducing Relay Field from its calibrated recipe or resuming an existing Relay build in the Blender Game Asset Kit.
---

# Repeat Relay Field

From the kit root read [compact mode](../../../docs/COMPACT.md). If an existing job has a Build folder, start with `python playbook.py status JOB/Build`. Check the artist recipe before execution. Never reuse the folder with changed inputs.

- For a new job run `python kit.py doctor`. Use the requested pressure, wipe and transfer choices. The final example is `python make.py art JOB --pressure frequent --wipe left --transfer outboard`.
- Check the returned minimum region score and mechanical gaps. Inspect `JOB/Compare/index.html` and `JOB/Build/Master`. Recheck fastener exposure, the grille, grip and low guard against the side and grazing views. Share these with an independent reviewer. Preserve an intentional design change as a different comparison.
- After a genuine decision, supply the actual artist, reviewer and finding to `make.py finish` as documented. A failure at the timing check leaves useful game outputs. Preserve the captured evidence and state the missed limit.
- Return only the short measurements, review decision, remaining defects and paths. Read logs on failure. The calibrated recipe already contains product geometry decisions. For an unfamiliar product use [prop build](../prop-build/SKILL.md).
