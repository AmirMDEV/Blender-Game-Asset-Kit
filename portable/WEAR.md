# Make use visible

Describe a real action, its path, frequency and force. Use the same object in both renders. Compare a sheltered area of the same coating. Take a clean frame first, disable only the wear toggle for that control and keep the same sampling settings. A clean brief can omit damage.

| Cause | Evidence | Failure |
| --- | --- | --- |
| Desk edge or handling impact | A broken edge of primer with a narrower substrate highlight | Isolated dark dots in the middle of undamaged paint |
| Thumb sliding over a printed key | Broad lower roughness, softened ink, one or two fine scratches | Bare metal below dyed plastic |
| Dust settling on a shelf | Darker, rougher residue concentrated at the roots | The same noise on the entire case |
| Repeated storage against a hard surface | Interrupted scores along the actual point of contact | Identical parallel lines across gaps or material boundaries |

Use `aging.contact(mat, [((x,y,z),(rx,ry,rz))])` on a craft finish to expose layers in local millimetres. Use `primer=None` for unpainted surfaces and `metal=0` for insulating substrates. Set both `primer=None, core=None` for residue alone. Use `aging.abrasion(mat, [(start,end,radius)])` for interrupted scratches. Confirm the marks hit the evaluated shape. Materials shared across parts use each mesh's local frame. Check tangents and texture filtering in the actual reimport. Use `aging.braid` for a cylindrical woven backing where the camera resolves the pitch. Keep openings in the surrounding cage.

## Check the paired views

Render both versions with `portable/studio.py`. Choose named regions on the clean Hero before evaluating differences. Write a JSON file like this, with left, top, right and bottom fractions measured from the image's top left.

```json
{"frameWidth":420,"regions":{"corner":[0.3,0.8,0.5,0.9],"grip":[0.5,0.6,0.7,0.8]}}
```

Run `python portable/wear_check.py Worn/Proof Clean/Proof Regions.json`. This checks matching camera frames, bounds, vertex count and resolution. At the chosen **frame** width a region needs four pixels with an absolute difference of at least 24 in any 8-bit RGB channel. The threshold screens out empty or barely changed patches. It cannot verify matching geometry or lights, filter every source of noise or judge whether the change makes sense. Repeat with a clean vs clean control, which must fail. Check that the original model and render conditions were genuinely matched. Use the [independent review](GRADE.md) to assess cause and placement.
