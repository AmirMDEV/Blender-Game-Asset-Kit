# Press forms

`press.py` adds reusable manufactured geometry to an artist's Blender Python recipe. Import after adding `portable` to `sys.path`. Positions, lengths, radii and station sizes are millimetres, matching `craft`; each function returns a mesh object with its material and `game_lod` tag.

```python
import craft as c, press as p
c.reset()
shell = c.finish('Satin shell', (.16,.19,.21), .72, .31, 'brushed')
rubber = c.finish('Elastomer', (.035,.04,.042), 0, .66, 'rubber')

# A tapered, softly cornered manufactured housing, axis along X.
body = p.loft('Housing', [(0,34,22,4), (2,36,24,4.5),
                          (48,32,21,4), (51,29,19,3)], shell)
# A closed bezel through a face normal to X, centered at (x,y,z).
rim = p.frame('Bezel', (51,0,0), (18,13,2.8), (13,8,1.8), 1.2, shell)
# Fastener is positioned in xyz and built along +X with a real hex pocket.
fastener = p.screw('Fastener', (8,7,0), 2.4, 1.8, shell, drive='hex')
# Existing craft diamond knurl exposed with a shorter artist-facing name.
wheel = p.grip('Adjuster', 16, 22, 5, (0,0), rubber, teeth=36)
# A low, soft moulded rail uses the loft station format.
rib = p.moulding('Grip rib', [(0,2,3,1), (2,5,4,1.6),
                              (14,5,4,1.6), (16,2,3,1)], rubber)
```

## Calls

Frame edges default to a rolled profile with three segments per quarter turn. The outside dimensions and clear aperture stay fixed. Use `lip=0` for a stamped flat sheet, or a small positive radius in mm. The helper rejects a bore that would break through a rounded corner. Loft stations may also run in descending order.

- `loft(name, stations, mat, axis='X', lod=2, corner_steps=3)` creates a capped solid with smoothly rounded rectangular cross sections. Each station is `(position, width, depth, corner_radius[, u, v])`; optional `u,v` shifts that section in its perpendicular plane. Keep station order increasing. `axis` can be X, Y or Z.
- `frame(name, center, outer, inner, thickness, mat, axis='X', lod=2, steps=4)` makes a closed bezel with a true opening. `center` is `(x,y,z)`; `outer` and `inner` are `(width,height,corner_radius)` in the plane perpendicular to `axis`.
- `screw(name, center, radius, height, mat, drive='cross', lod=2, segments=32, recess=.45, axis='X', direction=1)` makes a shouldered fastener at xyz `center`. It points along `axis` in `direction` (+1 or -1). Drives are modeled as real recessed slot, cross or hex pockets with flat floors. End caps stay flat shaded; the pocket depth, drive, axis and direction are also stored as object metadata.
- `grip(...)` forwards to `craft.knurl` for the existing diamond turning. It uses `craft.knurl`'s axial interval and center convention.
- `moulding(...)` shares the rounded loft station format for ribs, pads and soft rails.

Use separate meshes for material changes and assembly parts. Keep small detail `game_lod` values appropriate to the intended visibility, and inspect the actual export silhouette before adding dense subdivisions.
