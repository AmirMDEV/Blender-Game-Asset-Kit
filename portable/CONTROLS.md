# Operator controls

`controls.py` makes compact panel hardware from artist supplied dimensions and finishes. Dimensions and positions are millimetres; the operator side is negative Y. Each call returns a list of its created objects, all tagged with `game_lod`.

```python
import controls as ctl

# center=(x, panel_y, z). Layers take separate material objects.
dial = ctl.selector('Mode', (0, 0, 22), 13, 12,
                    (steel, knurl, enamel), rubber, amber, white,
                    ticks=12,
                    labels=['OFF','1','2','3'], unit='MODE', lod=1)
key = ctl.push_key('Start', (26, 0, 9), (14, 9, 5),
                   (recess, body, chrome, white), 'START', led=green)
plate = ctl.nameplate('Identity', (-25, 0, 8), (30, 12),
                      (dark, alloy, white), 'LUNA', '24 V  •  3 A', screws=True)
```

`selector(name, center, radius, height, metals, gasket, accent, ink, *, ticks=12, labels=None, unit=None, lod=2, segments=72)` builds a seated dark gasket, returned mounting shoulder, tapered reeded grip, accent ring, cap and high contrast pointer. Labels are evenly spaced around the face, starting at top and proceeding clockwise. Set `labels` to `None` to omit numerals; `unit` is optional. Choose radius and label length together to avoid crowding.

`push_key(name, center, size, materials, text, led=None, lod=2)` builds a rounded, stepped key with seated trim, fitted type and an optional status lamp. Give `(width, height, full depth)` and `(recess, body, cap, letter)`. Allow at least 0.55 mm for the assembly.

`nameplate(name, center, size, materials, title, spec=None, screws=False, lod=0)` makes a fitted stepped plate with centered title and optional second line and seated corner screws. Its `size` is `(width,height)` and materials are `(bed, face, lettering)`.

Use node-backed `craft.finish` materials and keep labels sized for the intended camera distance. The helper supplies static game-ready detail; it does not add animation, wiring, panel backing or automatic layout. Check neighboring control envelopes before placing parts.
