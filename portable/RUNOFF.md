# Rain and hand wear

Call once after assembly and before saving the master. Include every visible mesh that should intercept rain. Use metres for Blender geometry and world millimetres for the hand path.

```python
import bpy, runoff

stats = runoff.apply(bpy.context.scene.objects, seed=7, contacts={
    "Handle": [(8, -25, 34, 9), (14, -25, 34, 9)]
})
```

Each sample gives X, Y, Z and radius. Overlap samples along the stroke. The nearest evaluated face inside the radius anchors the pressure, which falls off with distance and facing angle. A miss leaves no polish. Check `handHits` by object name.

Set `game_ink` or `runoff_protect` on objects or materials to protect artwork. Protected objects leave the simulation entirely. Protected material slots keep their original shader. Common print and lettering names are skipped too. Rebuild from a fresh scene with `PROP_CLEAN=1` for a clean control. Rebuild after moving parts.

## What the model measures

Vertical rays hit the uppermost evaluated triangles on a grid up to 288 cells across plus a dry border. A seeded 0.32 mm rain pulse flows toward lower neighbours over 28 steps. Water leaves open edges and evaporates. The remaining pools dry in place. Compare `exposedCells` and `pitchMm` for coverage. Check that `drainedMm3`, `evaporatedMm3` and `pooledMm3` sum to `rainMm3`. Peak flow and pool depth use the nominal rain depth as one unit.

The packed float image stores residue, rim flow and elevation. World positions survive the exporter's mesh join. The shader layers deposits and polish onto a directly connected Principled BSDF while retaining existing bump and UVs. Handled parts receive separate material copies. Inspect top faces, rim streaks, shelter and the printed marks at game size.

The height field misses subcell features and hidden channels. Wall streaks approximate flow below a rim. Wind, splash, corrosion chemistry and exact drying times are outside this model.

Run `blender -b -t 2 --factory-startup --python-exit-code 1 -P tests/check_runoff.py` from the repository root to check flow, protection, save and reopen, and the game bake.
