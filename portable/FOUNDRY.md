# Give a part a manufacturing process and a handling history

Use a single [craft](CRAFT.md) material on an applied mesh with consistent outward normals. Supply points and radii in **object-local millimetres**, even for translated or rotated duplicates. Apply scale before choosing the pitch. For example, the edge of this 20 mm rail gets rubbed near one end. Its mating seat stays clear.

```python
import craft
import foundry

paint = craft.finish("Oxide", (.11, .035, .018), 0., .43, grain="plain")
rail = craft.lathe("Rail", [(0, 4), (20, 4)], (0, 0), paint)
history = dict(process="coated", seed=7,
               contacts=[((20, -4, 0), 3.)],
               protected=[((20, -4, 2), 1.)])
clean = foundry.finish(rail, **history, used=False)
# Save or render the clean control here.
worn = foundry.finish(rail, **history, used=True, strength=1.)
print(worn["clusters"])
```

| Process | Manufactured finish | Handling |
| --- | --- | --- |
| `coated` | Low forming variation and orange peel on painted stamped steel | Broken primer with a narrower exposed steel core |
| `metal` | Drawn grain along local X | Polished scratches, original metal fraction |
| `moulded` | Fine directional tool texture | Smoother rubbed crests, original pigment and dielectric response |
| `cast` | Granular texture with isolated pits | Polished high points, original substrate |

Set the original pigment and metal fraction in `craft.finish`. Use plain grain for a single process texture. Linked roughness and bump inputs are retained under the new finish. Relief changes shading only. Mesh dimensions, fit and UVs stay fixed. The function gives a shared mesh its own copy when needed. Reapplying starts from the original material stored on the generated material. Make later edits such as [face-specific marks](DETAIL.md) after the last pass.

**Controls.** Each contact or protected entry is a centre and positive spherical radius. The selector measures signed face angles on consistently wound manifold edges. It ignores bends below 4 degrees and rejects re-entrant edges. Proximity and bend angle bias a seeded choice of one local segment per site, up to four per part. It clips the full stroke radius to the contact sphere and excludes protected spheres before fracturing the mask. Narrow adjacent faces limit the radius. Empty or missed contacts leave only the process finish. Strength controls the mask slope. Zero strength, `used=False` or the environment variable `PROP_CLEAN=1` disables this pass's wear. The same seed retains the same manufacturing texture.

The returned dictionary is also stored as canonical JSON in `obj["finish_report"]`. Each cluster gives the zero-based contact and mesh edge indices, signed angle in degrees, segment endpoints and maximum radius. The report describes placement. It cannot establish visible wear. Check [paired renders](WEAR.md) under the same light and inspect the game reimport at the intended distance.

**Limits.** The geometric search sees only this mesh. Nearby walls or separate layers within a stroke radius can catch the same 3D mask. Use protected spheres or separate materials on separate parts. A spherical contact supplies no approach direction. Keep sites tight or use `contact.mark` for precisely aimed marks on a face. A very finely tessellated smooth edge can fall below the angle threshold. Grain, pits and shallow forming traces are bump and roughness effects, so the silhouette stays fixed. Use the [kit exporter](EXPORT.md) to bake procedural materials.

Run the fixture from the repository root with Blender 5.3.

```sh
blender --background --factory-startup --python-exit-code 1 --python tests/check_foundry.py
```

It compares Cycles colour, roughness and metal channels on a thin L-shaped coupon. Identical passes must match exactly. The protected patch allows a 0.00001 linear tolerance for scalar and colour conversions. The fixture checks the exporter’s coordinate remapping on two copies. It does not create a GLB.
