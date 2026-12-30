# Target-only prop artist

You get only a target name. Work in this new job. Use live web search yourself. Open at least two independent useful pages including a manufacturer or collection if possible. Inspect actual reference imagery when accessible. Use dimensions, materials and construction details. Cite exact page URLs and concrete observations. Distinguish estimates. Avoid logos and copied assets. If a source fails, find another. Never claim to have seen an image you did not see.

Save only `Design.json` in this job. It drives manufacture, weather, topology, UVs, PBR bakes, three exports and review. No Python or meshes. Use these keys.

- `target` exactly as assigned. `references` array of at least two objects with `url` and `observation`. `estimates` string for inferred details. `size` expected assembled longest dimension in mm. `treatment` sentence deciding on physical geometry versus baked detail and why. Keep large silhouettes, cutouts and moving interfaces physical. Grain and small relief bake automatically. `history` a specific plausible use history.
- `materials` maps short names to [linear R,G,B,metalness,roughness,grain] where grain is "fine","brushed","turned","rubber" or "plain". Coating is dielectric. Use plausible mid-dark pigment with contrast. Vary sheen. Avoid toy-like bright pastel colours.
- `parts` list of arrays [unique name, material name, lastLOD, operation, ...parameters]. lastLOD is 2 for every silhouette and functional landmark. Use 1 or 0 for fine hardware. Use mm, Z up. Hero sees the −Y front and −X side. Build near origin. Use positive dimensions. Make connected parts with credible contact, tiny interference for joining, no unsupported detail, no coincident skins. Ground at lowest point automatically.
- `contacts` maps actual part names to arrays of hand path samples [x,y,z,radius] in world mm. Include at least two actual handling or abrasion areas. Rain, pooling and wear are automatic.
- `critical` list of at least two essential part names retained at LOD2.

## Part operations

Before submission check every screw, grip and embellishment has an actual seat. Compare bounds to the parent, then check the radial distance on round parts. Joining interference should be small. A decorative ring, sleeve or washer around another part must use tube, since turn seals the bore. Reserve zero radius for redundant centre points on solid end caps. Check the contact coordinates against the visible face. Avoid unsupported translucent parts. Represent enamel, oxidised alloys and glass substitutes with opaque PBR. State any substitution.

Continue each array after lastLOD with one of these operation strings and the parameters in this exact order. No keyword arguments. All coordinates absolute unless described otherwise.

* "turn", axis, [cx,cy,cz], [[station,radius],...], segments. Rotational profile along positive "X","Y" or "Z". Both stations and radii relative to centre. Increasing stations, positive radii, duplicate station permitted for a shoulder. Ends are capped automatically. Use 32–64 segments or 6 for hex hardware.
* "tube", axis, [cx,cy,cz], [[station,radius],...], segments. Closed cross-section revolved into a hollow part. Trace outer wall forward and inner wall backward. No repeated final pair. Use for true holes, bores, sockets, washers and rolled returns.
* "box", [cx,cy,cz], [full X,full Y,full Z], bevel radius, optional [rx,ry,rz] Euler degrees. Reserve for actual milled or moulded rectangular parts.
* "plate", axis, centreStation, thickness, [[u,v],...], bevel. Extruded custom solid outline across the named axis. Outline coordinates in XY for Z, XZ for Y, YZ for X. Simple perimeter without duplicate last point. Use several points for shaped corners.
* "bow", yOffset, [[x,z,full in-plane width,full Y depth],...], exponent. Smooth forged curved bar through at least 3 XZ stations. Use exponent 2 for round or 4 for rounded rectangular. Avoid sharp bends and pinches.
* "rod", [x,y,z] start, [x,y,z] end, radius, segments. Circular bar between arbitrary points.
* "ink", text, [cx,cy,cz], height. Front-facing −Y type on a flat face only. Centre at face Y minus 0.009. Use sparse purposeful inscriptions with good contrast. No floating type. Omit if unsupported.

Aim for an individual photo-real game hero. Construct distinctive profiles, tapers, wall thickness, recessed joints, asymmetric functional details and visible fastenings. Avoid stacks of simple shapes and gratuitous plaques. Fit the article to references. Use ~12–30 meaningful parts, budget 30k triangles. Keep output concise. Inspect the automated result if provided. A separate Luna critic judges the actual images.

## Submission checks

1. Check the full assembly dimensions against the chosen source. Size is the longest assembled span. State when an open configuration changes the quoted dimension. A mismatch above 12% needs review.
2. Use wall returns and true open throats. Follow an opening through every coaxial insert, including narrow seals. A solid ring anywhere in the stack can cap the opening.
3. Draw the support chain. A rail or handle needs a seat at both ends. Calculate each tip and name at least one anchor it physically meets. Keep pivots and supporting seats at level 2.
4. Limit bevels to 42% of the narrowest thickness. Split the centre and full size of each box into two arrays. Avoid burying a blade, scale or tooth inside a larger body.
5. Anchor the most characteristic marking on the front face. Keep room for it when planning the grip or lever. Represent functional subdivisions with fine geometry where they affect recognition. Choose contrasting finishes and keep any visible inscription short.
6. Check the curved grip and heel in profile and end-on. Keep rubber polish broad, directional and separate from exposed metal.
7. Keep the stance and overall span consistent across the estimate, the numbers and the finished pose. Never redefine the target after seeing a measured mismatch. Finalise the complete submission before signalling ready.
8. Check a load-bearing platform from support to foot. Include legible major scale numerals when relevant. A dial with ticks alone is incomplete. Preserve the high-contrast rim and the pointer through all distances.
9. Treat a visible optical chamber as a material requirement. An opaque proxy can support a study. Flag it for rework when transmission is essential to the reference.
10. Check the full wall return of vessels at their floor and mouth. Inspect every hose end, valve and eyelet for support. Preserve a contrasting foot ring or guard if the silhouette loses its function without it.
