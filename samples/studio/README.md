# Rebuild Vesper 9D

For the v1.5 manufacturing study add `--process` to both build commands below. Use `--process --clean` for the control. Add `--decals auto` to adaptive delivery to project five labels at middle and far distance and the four registered rear screw heads at far distance. The original recipe and lower-detail omissions below remain available without these flags. See [the transfer limits](../../portable/DECALS.md).

This is an authored revision after art review. The earlier blind drawing required the red yoke configuration. Keep it for the original benchmark. Use the revised mic as an open example.

From the root of the kit, run these commands with the installed Blender executable on PATH and the kit Python environment active. Use new folders. Studio captures use the same scene units, square camera framing, sample count and lens. The clean switch removes the wear fields. `Contract.json` includes end seats, screen recess, intersections within selected parts and operator views. The lead is a short patch connection to a socket on the same desk.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P samples/studio/build.py -- . work/Final
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P samples/studio/build.py -- . work/Unworn --clean
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P portable/accept.py -- work/Final/Master.blend samples/studio/Contract.json work/Final/Acceptance.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P portable/studio.py -- work/Final/Master.blend work/Final/Proof --aspect 1 --width 1320 --samples 11 --proof --detail-mm -7 -19 126 88
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P portable/studio.py -- work/Unworn/Master.blend work/Unworn/Proof --aspect 1 --width 1320 --samples 11 --views Hero
python portable/wear_check.py work/Final/Proof work/Unworn/Proof samples/studio/Regions.json
python portable/grade.py prepare work/Art --proof work/Final/Proof --maker artist-01 --baseline docs/study/E.png --unrelated docs/luna/Final.png --clean work/Unworn/Proof/Master-Hero.png
```

Issue `work/Art/Review` to a separate reviewer. After that reviewer returns the completed card, check it. Stop on a failed command.

```sh
python portable/grade.py check work/Art
python portable/deliver.py work/Final/Master.blend work/GameBuild --size 2048 --adaptive 420 190 --aspect 1 --width 962 --samples 6 --require-parts Action Flight Star Brand Screen "Transmit paddle" "Clutch bolt" "Line cable" --profile
python portable/grade.py prepare work/GameArt --proof work/Final/Proof --maker artist-01 --baseline docs/study/E.png --unrelated docs/luna/Final.png --clean work/Unworn/Proof/Master-Hero.png --game work/GameBuild/Review
```

Have the reviewer inspect the reimports and complete the second card. Run `python portable/grade.py check work/GameArt --require-game`. A passing score and clean mesh checks do not erase a performance miss.

## Treatment decisions

- Keep openings, the lever, plug and pivot three-dimensional. Thin substitutions would change silhouette or parallax. The backing sits 4.2 mm behind the front face. Use a continuous procedural braid for the screen. Individual thread geometry would spend triangles on recessed detail.
- Bake the weave, grain and flake relief into the tangent normal atlas and finish channels at each level. There is no separate knurled grip eligible for the kit's high-to-low carrier. Use [the decision guide](../../portable/DETAIL.md) for a new drawing.
- Retain the wing and operating legend through all switches. Omit rear microtype at mid and rear screws at far. Check from the player's approach and reverse. Expect the close labels to become unreadable before the silhouette changes.
- The intended use is a busy desk. Paint fractures at the exposed front return and grille rim. The finger path polishes the plastic key. Settled dirt mutes the bottom of the slots. The hidden rubber pad stays intact.
