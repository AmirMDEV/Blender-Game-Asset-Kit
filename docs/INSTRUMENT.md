# Calibrated tools and controls

Use the [craft library](../portable/CRAFT.md) with `import instrument as ins` from the same folder. Use a dimensioned section whenever an exterior control sets a value. Compute a reading from geometry independently of any label. For a test where no physical drawing is available, build a new station schedule from the reference before writing a generator. Identify estimates and avoid copying another product's dimensions blindly.

## Place wear and text on a real face

For a flat rear identification plate use `ins.rear_badge(name,legend,text,x,z,width,height,inner,outer,radius,size,backing,ink)`. The first two arguments name the solid and the text object. Choose the inner Y inside the bridge, the outer Y beyond it. Use the two materials as the last arguments. This operation makes both a closed, rounded plate and the upright inscription on its positive Y surface. Reserve adequate margins for the text. Do not add duplicate type or another backing surface.

For an unmodified `c.return_bend` use `ins.rail_wear(obj,site,fraction,radii,strength=.65)`. It interpolates a genuine mesh edge instead of guessing a 3D location. Use `lower-front`, `bottom` or `lower-back` along the bridge from left to right. Use `left-front` or `left-back` down the left upright, `right-front` or `right-back` up the right. The fraction ranges from 0 to 1 along the straight section. Radii are positive XYZ millimetres. Keep the witness clear of an overlying pad or bearing. Use separate materials when the same coordinates would affect another part.

Use `ins.wear_on(obj, center, radii, max_miss=.5, strength=.65)` after making the surface. Give a point in local millimetres near a real contact. The helper projects to the nearest face and rejects guesses more than half a millimetre away by default. Use a single-finish mesh with no modifiers. Inspect the returned point against the mating part and the final camera. A hidden point is still a bad choice. Prefer a dedicated material. Shared shaders affect every matching local coordinate.

Use `ins.end_ink(name,text,x,y,z,height,mat,lod=0,side=1)` for a flat end normal to +X. Use `side=-1` for −X. Set the centre 0.009 mm outside the end. Require visibility from that same signed direction and check the thickness along the normal. A front label on an end cap can pass a proximity check while protruding like a fin.

## Reserve functional surfaces

**Reserve the measuring surfaces.** The scale function supplies every index and numeral. Give those two surfaces exclusively to that function. Put brand, model, range and unit text on the ID plate only. A second zero, maker mark or drum inscription will collide with calibrated text. Keep the moving land fixed-radius even where the datum starts. Use a single lock ring on the guide, with a groove reserved for it.

Give an end grip its own empty interval. Split the support shaft into a neck before the grip and a cap after the grip. The patterned surface must remain exposed. A flat plate faces the viewer on one side only. Use the most negative Y of the **front** badge minus .009 for the front text and rivets at that front face. Use the most positive Y of the **rear** badge plus .009 for rear ink. Check the reverse view for missing lettering.

For high magnification, start with a dark, rich enamel (linear RGB, strongest channel around 0.07 to 0.11), contrasting satin land and a less reflective grip. Protect the scale contrast from bright highlights. Use a slightly worn lower edge and thumb contact near the grip. Place the wear in geometry coordinates on a real surface, such as the lowest point of a bow station, and verify it in a close crop. Keep edge wear broken and restrained. Each actual chip, polish or scuff needs a location and an action.

- `ins.plaque(name,x,z,width,height,front,back,radius,mat,lod=2)` makes a closed rounded identification plate in XZ. Front is more negative Y. Its back must seat on solid material. Use `c.ink` at y = front − 0.009 mm, regular horizontal orientation. Ensure the whole label fits between mounting points. `ins.rivet(name,x,y,z,radius,mat,lod=1)` puts a domed fastener on the face at y.
- `ins.scale(name, center, fixed_radius, moving_radius, zero_x, value, pitch, count, land, ink, lod=0)` engraves a pair of **existing** cylindrical surfaces. Its fixed index points to the reading at x = zero_x + value. The fixed cylinder must start at least 1.2 mm before zero_x. Keep both radii constant where marked. The moving land starts at the reading and extends by land mm. Its grip begins after the land. Marks follow the actual surface with major numbers every five increments. Use a dark matte ink on a light satin barrel. The function returns the axial reading edge.
- For a shaft, reserve a separate lathe or knurl interval per piece. A solid knurl cannot wrap another solid of comparable diameter. Use physically changing profile stations rather than intersecting cylinders. Keep cylindrical mating surfaces aligned. Design the shape of the casting around the bearing seats. Keep the sight line between operator, index and graduation clear.

## Check the section

Review the following before making the first proof.

1. Keep full axial intervals, however small, at `lod=2`. Hiding a full-width ring at far distance can split the tool in two. Tag small overlaid detail, face lettering, stamps and secondary fasteners separately. Never place two markings on the same datum. Use `ins.scale` once. Keep every scribed land cylindrical across all of its ticks.
2. Use `ins.rear_ink(name,text,x,y,z,height,mat,lod=0)` for an upright reverse inscription on a flat pad. Use one solid connected lever with thickness or a functional lock ring alone. A plane cannot serve as a projecting lever. Use closed parts and give the end cap its own axial range so bright end faces never coincide.
3. Enamel over metal has a dielectric outer layer. Set metal to 0 for the coating. Use a different treatment for chipped through areas. Give the finish a history with `ins.wear(material, center, radii, strength=.65)`. This adds a small broken contact patch at a local mm position to the colour, metal and roughness channels. For a 3 mm rub, use radii around (1.5,.5,.35) mm on a known exposed surface. For rubbed paint that stays intact, use `exposed=(r,g,b), metal=0, rough=.24`. Inspect the patch. Tie it to a point of contact with a surface or hand. A generic shader grain alone is insufficient.
4. Verify each axial interface and support. Use `--single-assembly` for seated tools and reconcile every isolated group. Inspect a front view at full scale and one near detail crop. A 3D lettering mesh must not cut into a curved cylinder. Check the rear inscription from the rear.

No extra guide marks on a calibrated scale. Keep the inscription heights, margins and contrast readable at hero resolution. Keep frame station widths gradual through the bends to avoid pinched highlights. Add hand wear only where the substrate and story justify it.

Use [pair tests](../portable/FIT.md). Check every link between moving parts, contacts and bearings. Enable independent mesh checks for the main opening and the surrounding support path. Inspect isolated groups including multi-part groups. A detached label and its fasteners can form one group. Inspect the straight front view to catch an occupied opening, labels crossing air and hidden graduations. In the detail view confirm the visible number, tick direction and scale pitch. The reverse must show a credible manufactured body.

## Keep the trial honest

Record which input was provided. A design drawing fixes manufacturing decisions, a supplied function handles repetition, and a procedural product recipe encodes the whole solution. Keep these categories distinct. An artist following a new drawing from an empty file can demonstrate execution. Only an unaided design exercise measures independent layout decisions.
