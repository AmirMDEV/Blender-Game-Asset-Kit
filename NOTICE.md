# Provenance and rights

This kit packages the AI-assisted Relay design, procedural production scripts and Blender renders for review. The power station is a fictional visual prop. It is unsuitable as a manufacturing drawing or an electrical specification.

The package contains project code and original render examples. Blender, Blender MCP, third-party skills, system fonts, browser executables, KTX binaries and installed dependency trees are separate. Python and npm dependencies retain their own terms. The generated inspection page embeds the Babylon.js engine and loader, including their notices. Keep those notices with distributed copies of the page.

No public reuse licence has been granted for the project code or artwork in this snapshot. The owner can set terms for code and art separately before publication.

## Reference trail

- Earlier workflow research included [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) and [arjun988/blender-skills](https://github.com/arjun988/blender-skills). The driver runs through Blender background Python.
- The optical approximations in `tools/optics.py` follow the project material notes. The reference families are [polycarbonate](https://refractiveindex.info/?book=polycarbonate&page=Sultanova&shelf=organic), [Sylgard 184](https://cmst.be/sites/cmst.local/files/doc/docjm.pdf#page=66) and [aluminium](https://github.com/polyanskiy/refractiveindex.info-database/blob/main/database/data/main/Al/nk/Rakic.yml). These inform the shader and do not imply measurements of a physical Relay unit.
- Each supplied reference image is a Blender render. Personal Blender path and text metadata have been removed from the distribution copies. Pixels were checked for equality after removal. Historical comparison hashes describe the original render files.
