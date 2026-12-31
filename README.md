# Blender Game Asset Kit

[![Code license MIT](https://img.shields.io/badge/Code-MIT-555555)](LICENSE) [![Artwork rights reserved](https://img.shields.io/badge/Artwork-Rights_reserved-555555)](NOTICE.md) [![Blender 5.3](https://img.shields.io/badge/Blender-5.3-555555)](GUIDE.md#install) [![4 agent skills](https://img.shields.io/badge/Agent_skills-4-555555)](.agents/skills)

**[Open the 3D gallery](https://amirmdev.github.io/Blender-Game-Asset-Kit/)** · [Watch the 26s demo](docs/media/demo.mp4) · [Download the kit](https://amirmdev.github.io/Blender-Game-Asset-Kit/Blender-Game-Asset-Kit.zip)

## Install for your agent

1. [Download the kit](https://amirmdev.github.io/Blender-Game-Asset-Kit/Blender-Game-Asset-Kit.zip) and extract it. [Check prerequisites](GUIDE.md#install) for Blender, Python and Node.js.
2. Double-click **Install.cmd** on Windows or run `python install.py` from the folder.
3. Open the extracted folder in your agent and paste this prompt. Change the prop to anything you like.

```text
Read START.md. Find references, build, review and export a portable radio.
```

## Examples

| **GPT-6.3 Astra · xhigh** | **GPT-6.2 Sol · low** | **GPT-6 Luna · medium** |
|:---:|:---:|:---:|
| [![Astra · Relay 04.2 · Wireframe, mesh, normals and final](docs/gallery/relay-original/cover.png)](https://amirmdev.github.io/Blender-Game-Asset-Kit/#relay-original) | [![Twin-lens reflex film camera turnaround](docs/inspect/sol-02/spin.webp)](docs/inspect/sol-02/orbit.stl) | [![Morrow No. 7 · Micrometer turnaround](docs/inspect/morrow/spin.webp)](docs/inspect/morrow/orbit.stl) |

**[Models](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/models-1)** · **[Lighter meshes + maps](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/models-2)** · **[Kit + gallery](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.10.0)** · [Releases](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases)

[**90% fewer QA input tokens**](docs/relief/README.md#token-check) · 66,345 → 6,606 across 63 reports. [Sol repeat build](docs/MEASUREMENTS.md) · 27,769 → 629 generated tokens.

[Agent guide](START.md) · [Checks](docs/INSPECTION.md) · [Benchmarks](docs/BENCHMARKS.md) · [Bake tests](docs/relief/README.md) · [Curved surfaces](docs/relief/curved.md)

<br>

<a href="https://x.com/Increment_amir"><img align="left" width="64" height="64" src="docs/media/amir.jpg" alt="Amir Mansaray"></a>

**I’m Amir Mansaray.** I build tools for artists. [followamir.com](https://followamir.com/)<br>
[Follow me on Twitter for updates · @Increment_amir](https://x.com/Increment_amir) · Attribution is appreciated.

<br clear="left">

---

Wire pairs show the same triangles with the normal map off and on. Compare original and baked rows to see geometry savings.

[Astra](#astra) · [Sol](#sol) · [Luna](#luna)

## Astra

### **GPT-6.3 Astra · xhigh** — Relay 04.2 · Original finish

Critic · Unverified | Earlier finish | [3D](docs/inspect/relay-original/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-04/Master/Relay04_Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-04) · [Blender wire](docs/gallery/relay-original/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/relay-original/final.webp) | ![Grey](docs/gallery/relay-original/grey.webp) | ![Game wireframe, normal map off](docs/inspect/relay-original/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/relay-original/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/relay-original/0-uv.webp) | ![Normal](docs/inspect/relay-original/0-normal.webp) | ![Metallic](docs/inspect/relay-original/0-metallic.webp) | ![Roughness](docs/inspect/relay-original/0-roughness.webp) |

### **GPT-6.3 Astra · xhigh** — Relay 04.2 · Field finish

Critic · GPT-6.3 Astra · xhigh | Quality reference | [3D](docs/inspect/relay-field/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-04%20Field/Master/Relay04_Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-04%20Field) · [Blender wire](docs/gallery/relay-field/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/relay-field/final.webp) | ![Grey](docs/gallery/relay-field/grey.webp) | ![Game wireframe, normal map off](docs/inspect/relay-field/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/relay-field/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/relay-field/0-uv.webp) | ![Normal](docs/inspect/relay-field/0-normal.webp) | ![Metallic](docs/inspect/relay-field/0-metallic.webp) | ![Roughness](docs/inspect/relay-field/0-roughness.webp) |

### **GPT-6.3 Astra · xhigh** — Relay 04.1

Critic · Unverified | Preview LODs only | [3D](docs/inspect/relay-041/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-04/Iterations/04.1/Relay04_Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-04/Iterations/04.1)

| Final | Grey | Wireframe | UV |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/relay-041/final.webp) | ![Grey](docs/gallery/relay-041/grey.webp) | ![Wireframe](docs/gallery/relay-041/wire.webp) | ![UV](docs/inspect/relay-041/0-uv.webp) |

### **GPT-6.3 Astra · xhigh** — Relay 03

Critic · Unverified | Design study | [3D](docs/inspect/relay-03/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-03/Master/Relay03_Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-03/Master) · [**22.9% fewer triangles**](docs/relief/README.md#relay-03)

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Final](docs/gallery/relay-03/final.webp) | ![Grey](docs/gallery/relay-03/grey.webp) | ![Wireframe](docs/gallery/relay-03/wire.webp) |

| Game mesh | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|
| Original · 10,912 triangles | ![Original wireframe, normal map off](docs/inspect/relay-03/0-wire-off.webp) | ![Original wireframe, normal map on](docs/inspect/relay-03/0-wire-on.webp) |
| Baked · 8,416 triangles | ![Baked wireframe, normal map off](docs/inspect/relay-03/3-wire-off.webp) | ![Baked wireframe, normal map on](docs/inspect/relay-03/3-wire-on.webp) |

| Maps | UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|:---:|
| Original | ![UV](docs/inspect/relay-03/0-uv.webp) | ![Normal](docs/inspect/relay-03/0-normal.webp) | ![Metallic](docs/inspect/relay-03/0-metallic.webp) | ![Roughness](docs/inspect/relay-03/0-roughness.webp) |
| Baked | ![UV](docs/inspect/relay-03/3-uv.webp) | ![Normal](docs/inspect/relay-03/3-normal.webp) | ![Metallic](docs/inspect/relay-03/3-metallic.webp) | ![Roughness](docs/inspect/relay-03/3-roughness.webp) |

### **GPT-6.3 Astra · xhigh** — Relay 02

Critic · Unverified | Design study | [3D](docs/inspect/relay-02/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-02/Master/Relay02_Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-02/Master) · [Blender wire](docs/gallery/relay-02/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/relay-02/final.webp) | ![Grey](docs/gallery/relay-02/grey.webp) | ![Game wireframe, normal map off](docs/inspect/relay-02/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/relay-02/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/relay-02/0-uv.webp) | ![Normal](docs/inspect/relay-02/0-normal.webp) | ![Metallic](docs/inspect/relay-02/0-metallic.webp) | ![Roughness](docs/inspect/relay-02/0-roughness.webp) |

### **GPT-6.3 Astra · xhigh** — Relay 01

Critic · Unverified | First study | [3D](docs/inspect/relay-01/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-01/Relay.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-01)

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Final](docs/gallery/relay-01/final.webp) | ![Grey](docs/gallery/relay-01/grey.webp) | ![Wireframe](docs/gallery/relay-01/wire.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/relay-01/0-uv.webp) | None | ![Metallic](docs/inspect/relay-01/0-metallic.webp) | ![Roughness](docs/inspect/relay-01/0-roughness.webp) |

### **GPT-6.3 Astra · xhigh** — Vesper 9D · Studio microphone

Critic · GPT-6.3 Astra · xhigh | Studio study | [3D](docs/inspect/studio/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Studio/Final/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Studio) · [Blender wire](docs/gallery/studio/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/studio/final.webp) | ![Grey](docs/gallery/studio/grey.webp) | ![Game wireframe, normal map off](docs/inspect/studio/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/studio/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/studio/0-uv.webp) | ![Normal](docs/inspect/studio/0-normal.webp) | ![Metallic](docs/inspect/studio/0-metallic.webp) | ![Roughness](docs/inspect/studio/0-roughness.webp) |

## Sol

### **GPT-6.2 Sol · medium** — Relay · Production build

Critic · GPT-6.3 Astra · xhigh | Repeat order | [3D](docs/inspect/sol-repeat/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-Sol-Lab/05-production/job/Build/Master/Relay04_Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-Sol-Lab/05-production) · [Blender wire](docs/gallery/sol-repeat/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-repeat/final.webp) | ![Grey](docs/gallery/sol-repeat/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-repeat/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-repeat/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-repeat/0-uv.webp) | ![Normal](docs/inspect/sol-repeat/0-normal.webp) | ![Metallic](docs/inspect/sol-repeat/0-metallic.webp) | ![Roughness](docs/inspect/sol-repeat/0-roughness.webp) |

### **GPT-6.2 Sol · medium** — Relay · Independent build

Critic · GPT-6.3 Astra · xhigh | First study | [3D](docs/inspect/sol-from-name/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-Sol-Lab/01-independent/master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-Sol-Lab/01-independent) · [Blender wire](docs/gallery/sol-from-name/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-from-name/final.webp) | ![Grey](docs/gallery/sol-from-name/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-from-name/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-from-name/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-from-name/0-uv.webp) | ![Normal](docs/inspect/sol-from-name/0-normal.webp) | ![Metallic](docs/inspect/sol-from-name/0-metallic.webp) | ![Roughness](docs/inspect/sol-from-name/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Portable shortwave world receiver

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-01/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/01/Draft006/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/01) · [Blender wire](docs/gallery/sol-01/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-01/final.webp) | ![Grey](docs/gallery/sol-01/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-01/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-01/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-01/0-uv.webp) | ![Normal](docs/inspect/sol-01/0-normal.webp) | ![Metallic](docs/inspect/sol-01/0-metallic.webp) | ![Roughness](docs/inspect/sol-01/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Twin-lens reflex film camera

Critic · GPT-6.2 Sol · low | Pass | [3D](docs/inspect/sol-02/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/02/Draft005/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/02) · [Blender wire](docs/gallery/sol-02/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-02/final.webp) | ![Grey](docs/gallery/sol-02/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-02/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-02/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-02/0-uv.webp) | ![Normal](docs/inspect/sol-02/0-normal.webp) | ![Metallic](docs/inspect/sol-02/0-metallic.webp) | ![Roughness](docs/inspect/sol-02/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Analogue bench oscilloscope

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-03/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/03/Draft005/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/03) · [Blender wire](docs/gallery/sol-03/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-03/final.webp) | ![Grey](docs/gallery/sol-03/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-03/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-03/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-03/0-uv.webp) | ![Normal](docs/inspect/sol-03/0-normal.webp) | ![Metallic](docs/inspect/sol-03/0-metallic.webp) | ![Roughness](docs/inspect/sol-03/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Vintage mechanical taxi meter

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-04/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/04/Draft006/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/04) · [Blender wire](docs/gallery/sol-04/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-04/final.webp) | ![Grey](docs/gallery/sol-04/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-04/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-04/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-04/0-uv.webp) | ![Normal](docs/inspect/sol-04/0-normal.webp) | ![Metallic](docs/inspect/sol-04/0-metallic.webp) | ![Roughness](docs/inspect/sol-04/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Industrial handheld digital multimeter

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-05/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/05/Draft006/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/05) · [Blender wire](docs/gallery/sol-05/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-05/final.webp) | ![Grey](docs/gallery/sol-05/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-05/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-05/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-05/0-uv.webp) | ![Normal](docs/inspect/sol-05/0-normal.webp) | ![Metallic](docs/inspect/sol-05/0-metallic.webp) | ![Roughness](docs/inspect/sol-05/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Vintage tabletop reel-to-reel tape recorder

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-06/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/06/Draft006/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/06) · [Blender wire](docs/gallery/sol-06/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-06/final.webp) | ![Grey](docs/gallery/sol-06/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-06/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-06/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-06/0-uv.webp) | ![Normal](docs/inspect/sol-06/0-normal.webp) | ![Metallic](docs/inspect/sol-06/0-metallic.webp) | ![Roughness](docs/inspect/sol-06/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Mechanical adding machine

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-07/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/07/Draft006/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/07) · [Blender wire](docs/gallery/sol-07/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-07/final.webp) | ![Grey](docs/gallery/sol-07/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-07/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-07/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-07/0-uv.webp) | ![Normal](docs/inspect/sol-07/0-normal.webp) | ![Metallic](docs/inspect/sol-07/0-metallic.webp) | ![Roughness](docs/inspect/sol-07/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Vintage aviation artificial horizon indicator

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-08/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/08/Draft009/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/08) · [**1.0% fewer triangles**](docs/relief/curved.md#sol-08)

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-08/final.webp) | ![Grey](docs/gallery/sol-08/grey.webp) | ![Wireframe](docs/gallery/sol-08/wire.webp) |

| Game mesh | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|
| Original · 30,232 triangles | ![Original wireframe, normal map off](docs/inspect/sol-08/0-wire-off.webp) | ![Original wireframe, normal map on](docs/inspect/sol-08/0-wire-on.webp) |
| Baked · 29,936 triangles | ![Baked wireframe, normal map off](docs/inspect/sol-08/3-wire-off.webp) | ![Baked wireframe, normal map on](docs/inspect/sol-08/3-wire-on.webp) |

| Maps | UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|:---:|
| Original | ![UV](docs/inspect/sol-08/0-uv.webp) | ![Normal](docs/inspect/sol-08/0-normal.webp) | ![Metallic](docs/inspect/sol-08/0-metallic.webp) | ![Roughness](docs/inspect/sol-08/0-roughness.webp) |
| Baked | ![UV](docs/inspect/sol-08/3-uv.webp) | ![Normal](docs/inspect/sol-08/3-normal.webp) | ![Metallic](docs/inspect/sol-08/3-metallic.webp) | ![Roughness](docs/inspect/sol-08/3-roughness.webp) |

### **GPT-6.2 Sol · low** — Portable two-way maritime radio

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-09/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/09/Draft004/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/09) · [Blender wire](docs/gallery/sol-09/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-09/final.webp) | ![Grey](docs/gallery/sol-09/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-09/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-09/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-09/0-uv.webp) | ![Normal](docs/inspect/sol-09/0-normal.webp) | ![Metallic](docs/inspect/sol-09/0-metallic.webp) | ![Roughness](docs/inspect/sol-09/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Valve guitar amplifier head

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-10/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/10/Draft011/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/10) · [Blender wire](docs/gallery/sol-10/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-10/final.webp) | ![Grey](docs/gallery/sol-10/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-10/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-10/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-10/0-uv.webp) | ![Normal](docs/inspect/sol-10/0-normal.webp) | ![Metallic](docs/inspect/sol-10/0-metallic.webp) | ![Roughness](docs/inspect/sol-10/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Portable light meter

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-11/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/11/Draft007/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/11) · [Blender wire](docs/gallery/sol-11/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-11/final.webp) | ![Grey](docs/gallery/sol-11/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-11/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-11/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-11/0-uv.webp) | ![Normal](docs/inspect/sol-11/0-normal.webp) | ![Metallic](docs/inspect/sol-11/0-metallic.webp) | ![Roughness](docs/inspect/sol-11/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Mechanical parking meter

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-12/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/12/Draft011/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/12) · [**0.2% fewer triangles**](docs/relief/curved.md#sol-12)

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-12/final.webp) | ![Grey](docs/gallery/sol-12/grey.webp) | ![Wireframe](docs/gallery/sol-12/wire.webp) |

| Game mesh | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|
| Original · 48,712 triangles | ![Original wireframe, normal map off](docs/inspect/sol-12/0-wire-off.webp) | ![Original wireframe, normal map on](docs/inspect/sol-12/0-wire-on.webp) |
| Baked · 48,624 triangles | ![Baked wireframe, normal map off](docs/inspect/sol-12/3-wire-off.webp) | ![Baked wireframe, normal map on](docs/inspect/sol-12/3-wire-on.webp) |

| Maps | UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|:---:|
| Original | ![UV](docs/inspect/sol-12/0-uv.webp) | ![Normal](docs/inspect/sol-12/0-normal.webp) | ![Metallic](docs/inspect/sol-12/0-metallic.webp) | ![Roughness](docs/inspect/sol-12/0-roughness.webp) |
| Baked | ![UV](docs/inspect/sol-12/3-uv.webp) | ![Normal](docs/inspect/sol-12/3-normal.webp) | ![Metallic](docs/inspect/sol-12/3-metallic.webp) | ![Roughness](docs/inspect/sol-12/3-roughness.webp) |

### **GPT-6.2 Sol · low** — Rugged field audio recorder

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-13/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/13/Draft007/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/13) · [Blender wire](docs/gallery/sol-13/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-13/final.webp) | ![Grey](docs/gallery/sol-13/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-13/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-13/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-13/0-uv.webp) | ![Normal](docs/inspect/sol-13/0-normal.webp) | ![Metallic](docs/inspect/sol-13/0-metallic.webp) | ![Roughness](docs/inspect/sol-13/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Bench soldering station

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-14/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/14/Draft006/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/14) · [Blender wire](docs/gallery/sol-14/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-14/final.webp) | ![Grey](docs/gallery/sol-14/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-14/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-14/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-14/0-uv.webp) | ![Normal](docs/inspect/sol-14/0-normal.webp) | ![Metallic](docs/inspect/sol-14/0-metallic.webp) | ![Roughness](docs/inspect/sol-14/0-roughness.webp) |

### **GPT-6.2 Sol · low** — Mechanical panel chronometer

Critic · GPT-6.2 Sol · low | Below Relay | [3D](docs/inspect/sol-15/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/15/Draft008/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/15) · [Blender wire](docs/gallery/sol-15/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/sol-15/final.webp) | ![Grey](docs/gallery/sol-15/grey.webp) | ![Game wireframe, normal map off](docs/inspect/sol-15/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/sol-15/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/sol-15/0-uv.webp) | ![Normal](docs/inspect/sol-15/0-normal.webp) | ![Metallic](docs/inspect/sol-15/0-metallic.webp) | ![Roughness](docs/inspect/sol-15/0-roughness.webp) |

## Luna

### **GPT-6 Luna · medium** — Portable shortwave world receiver

Critic · GPT-6 Luna · medium | Below Relay | [3D](docs/inspect/luna-01/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/01/Draft005/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/01) · [Blender wire](docs/gallery/luna-01/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/luna-01/final.webp) | ![Grey](docs/gallery/luna-01/grey.webp) | ![Game wireframe, normal map off](docs/inspect/luna-01/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/luna-01/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/luna-01/0-uv.webp) | ![Normal](docs/inspect/luna-01/0-normal.webp) | ![Metallic](docs/inspect/luna-01/0-metallic.webp) | ![Roughness](docs/inspect/luna-01/0-roughness.webp) |

### **GPT-6 Luna · medium** — Twin-lens reflex film camera

Critic · GPT-6 Luna · medium | Below Relay | [3D](docs/inspect/luna-02/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/02/Draft007/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/02) · [**0.1% fewer triangles**](docs/relief/curved.md#luna-02)

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Final](docs/gallery/luna-02/final.webp) | ![Grey](docs/gallery/luna-02/grey.webp) | ![Wireframe](docs/gallery/luna-02/wire.webp) |

| Game mesh | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|
| Original · 40,652 triangles | ![Original wireframe, normal map off](docs/inspect/luna-02/0-wire-off.webp) | ![Original wireframe, normal map on](docs/inspect/luna-02/0-wire-on.webp) |
| Baked · 40,618 triangles | ![Baked wireframe, normal map off](docs/inspect/luna-02/3-wire-off.webp) | ![Baked wireframe, normal map on](docs/inspect/luna-02/3-wire-on.webp) |

| Maps | UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|:---:|
| Original | ![UV](docs/inspect/luna-02/0-uv.webp) | ![Normal](docs/inspect/luna-02/0-normal.webp) | ![Metallic](docs/inspect/luna-02/0-metallic.webp) | ![Roughness](docs/inspect/luna-02/0-roughness.webp) |
| Baked | ![UV](docs/inspect/luna-02/3-uv.webp) | ![Normal](docs/inspect/luna-02/3-normal.webp) | ![Metallic](docs/inspect/luna-02/3-metallic.webp) | ![Roughness](docs/inspect/luna-02/3-roughness.webp) |

### **GPT-6 Luna · medium** — Analogue bench oscilloscope

Critic · GPT-6 Luna · medium | Below Relay | [3D](docs/inspect/luna-03/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/03/Draft004/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/03) · [Blender wire](docs/gallery/luna-03/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/luna-03/final.webp) | ![Grey](docs/gallery/luna-03/grey.webp) | ![Game wireframe, normal map off](docs/inspect/luna-03/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/luna-03/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/luna-03/0-uv.webp) | ![Normal](docs/inspect/luna-03/0-normal.webp) | ![Metallic](docs/inspect/luna-03/0-metallic.webp) | ![Roughness](docs/inspect/luna-03/0-roughness.webp) |

### **GPT-6 Luna · medium** — Vintage mechanical taxi meter

Critic · GPT-6 Luna · medium | Below Relay | [3D](docs/inspect/luna-04/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/04/Draft006/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/04) · [Blender wire](docs/gallery/luna-04/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/luna-04/final.webp) | ![Grey](docs/gallery/luna-04/grey.webp) | ![Game wireframe, normal map off](docs/inspect/luna-04/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/luna-04/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/luna-04/0-uv.webp) | ![Normal](docs/inspect/luna-04/0-normal.webp) | ![Metallic](docs/inspect/luna-04/0-metallic.webp) | ![Roughness](docs/inspect/luna-04/0-roughness.webp) |

### **GPT-6 Luna · medium** — Industrial handheld digital multimeter

Critic · GPT-6 Luna · medium | Pass | [3D](docs/inspect/luna-05/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/05/Draft006/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/05) · [**0.6% fewer triangles**](docs/relief/README.md#luna-05)

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Final](docs/gallery/luna-05/final.webp) | ![Grey](docs/gallery/luna-05/grey.webp) | ![Wireframe](docs/gallery/luna-05/wire.webp) |

| Game mesh | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|
| Original · 19,840 triangles | ![Original wireframe, normal map off](docs/inspect/luna-05/0-wire-off.webp) | ![Original wireframe, normal map on](docs/inspect/luna-05/0-wire-on.webp) |
| Baked · 19,712 triangles | ![Baked wireframe, normal map off](docs/inspect/luna-05/3-wire-off.webp) | ![Baked wireframe, normal map on](docs/inspect/luna-05/3-wire-on.webp) |

| Maps | UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|:---:|
| Original | ![UV](docs/inspect/luna-05/0-uv.webp) | ![Normal](docs/inspect/luna-05/0-normal.webp) | ![Metallic](docs/inspect/luna-05/0-metallic.webp) | ![Roughness](docs/inspect/luna-05/0-roughness.webp) |
| Baked | ![UV](docs/inspect/luna-05/3-uv.webp) | ![Normal](docs/inspect/luna-05/3-normal.webp) | ![Metallic](docs/inspect/luna-05/3-metallic.webp) | ![Roughness](docs/inspect/luna-05/3-roughness.webp) |

### **GPT-6 Luna · medium** — Vintage tabletop reel-to-reel tape recorder

Critic · GPT-6 Luna · medium | Below Relay | [3D](docs/inspect/luna-06/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/06/Draft011/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/06) · [Blender wire](docs/gallery/luna-06/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/luna-06/final.webp) | ![Grey](docs/gallery/luna-06/grey.webp) | ![Game wireframe, normal map off](docs/inspect/luna-06/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/luna-06/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/luna-06/0-uv.webp) | ![Normal](docs/inspect/luna-06/0-normal.webp) | ![Metallic](docs/inspect/luna-06/0-metallic.webp) | ![Roughness](docs/inspect/luna-06/0-roughness.webp) |

### **GPT-6 Luna · medium** — Mechanical adding machine

Critic · No final review | Preview LODs only | [3D](docs/inspect/luna-07/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/07/Draft008/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/07)

| Final | Grey | Wireframe | UV |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/luna-07/final.webp) | ![Grey](docs/gallery/luna-07/grey.webp) | ![Wireframe](docs/gallery/luna-07/wire.webp) | ![UV](docs/inspect/luna-07/0-uv.webp) |

### **GPT-6 Luna · medium** — Vintage aviation artificial horizon indicator

Critic · No final review | Preview LODs only | [3D](docs/inspect/luna-08/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/08/Draft004/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/08)

| Final | Grey | Wireframe | UV |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/luna-08/final.webp) | ![Grey](docs/gallery/luna-08/grey.webp) | ![Wireframe](docs/gallery/luna-08/wire.webp) | ![UV](docs/inspect/luna-08/0-uv.webp) |

### **GPT-6 Luna · medium** — Portable two-way maritime radio

Critic · No final review | Preview LODs only | [3D](docs/inspect/luna-09/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/09/Draft002/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/09)

| Final | Grey | Wireframe | UV |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/luna-09/final.webp) | ![Grey](docs/gallery/luna-09/grey.webp) | ![Wireframe](docs/gallery/luna-09/wire.webp) | ![UV](docs/inspect/luna-09/0-uv.webp) |

### **GPT-6 Luna · medium** — Morrow No. 7 · Micrometer

Critic · Unverified | Transfer study | [3D](docs/inspect/morrow/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Micrometer/10-issue/Issued/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Micrometer) · [**5.6% fewer triangles**](docs/relief/README.md#morrow)

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Final](docs/gallery/morrow/final.webp) | ![Grey](docs/gallery/morrow/grey.webp) | ![Wireframe](docs/gallery/morrow/wire.webp) |

| Game mesh | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|
| Original · 27,392 triangles | ![Original wireframe, normal map off](docs/inspect/morrow/0-wire-off.webp) | ![Original wireframe, normal map on](docs/inspect/morrow/0-wire-on.webp) |
| Baked · 25,856 triangles | ![Baked wireframe, normal map off](docs/inspect/morrow/3-wire-off.webp) | ![Baked wireframe, normal map on](docs/inspect/morrow/3-wire-on.webp) |

| Maps | UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|:---:|
| Original | ![UV](docs/inspect/morrow/0-uv.webp) | ![Normal](docs/inspect/morrow/0-normal.webp) | ![Metallic](docs/inspect/morrow/0-metallic.webp) | ![Roughness](docs/inspect/morrow/0-roughness.webp) |
| Baked | ![UV](docs/inspect/morrow/3-uv.webp) | ![Normal](docs/inspect/morrow/3-normal.webp) | ![Metallic](docs/inspect/morrow/3-metallic.webp) | ![Roughness](docs/inspect/morrow/3-roughness.webp) |

### **GPT-6 Luna · medium** — Vesper 9 · Microphone

Critic · Unverified | Transfer study | [3D](docs/inspect/vesper/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/E/Issued/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/E) · [Blender wire](docs/gallery/vesper/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/vesper/final.webp) | ![Grey](docs/gallery/vesper/grey.webp) | ![Game wireframe, normal map off](docs/inspect/vesper/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/vesper/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/vesper/0-uv.webp) | ![Normal](docs/inspect/vesper/0-normal.webp) | ![Metallic](docs/inspect/vesper/0-metallic.webp) | ![Roughness](docs/inspect/vesper/0-roughness.webp) |

### **GPT-6 Luna · medium** — Route 38 · Roadside mailbox

Critic · GPT-6.3 Astra · xhigh | Blind study | [3D](docs/inspect/route/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Forge/BlindE/Issued/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Forge/BlindE) · [Blender wire](docs/gallery/route/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/route/final.webp) | ![Grey](docs/gallery/route/grey.webp) | ![Game wireframe, normal map off](docs/inspect/route/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/route/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/route/0-uv.webp) | ![Normal](docs/inspect/route/0-normal.webp) | ![Metallic](docs/inspect/route/0-metallic.webp) | ![Roughness](docs/inspect/route/0-roughness.webp) |

### **GPT-6 Luna · medium** — Vintage brass fire hose nozzle

Critic · GPT-6 Luna · medium | Earlier review passed | [3D](docs/inspect/job-01/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job01/Revision/Release/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job01) · [Blender wire](docs/gallery/job-01/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-01/final.webp) | ![Grey](docs/gallery/job-01/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-01/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-01/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-01/0-uv.webp) | ![Normal](docs/inspect/job-01/0-normal.webp) | ![Metallic](docs/inspect/job-01/0-metallic.webp) | ![Roughness](docs/inspect/job-01/0-roughness.webp) |

### **GPT-6 Luna · medium** — Cast iron bench vise

Critic · GPT-6 Luna · medium | Earlier review passed | [3D](docs/inspect/job-02/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job02/Revision/Service/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job02) · [Blender wire](docs/gallery/job-02/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-02/final.webp) | ![Grey](docs/gallery/job-02/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-02/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-02/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-02/0-uv.webp) | ![Normal](docs/inspect/job-02/0-normal.webp) | ![Metallic](docs/inspect/job-02/0-metallic.webp) | ![Roughness](docs/inspect/job-02/0-roughness.webp) |

### **GPT-6 Luna · medium** — Railroad conductor's signal lantern

Critic · GPT-6 Luna · medium | Needs work | [3D](docs/inspect/job-03/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job03/Revision/Patina/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job03) · [Blender wire](docs/gallery/job-03/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-03/final.webp) | ![Grey](docs/gallery/job-03/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-03/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-03/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-03/0-uv.webp) | ![Normal](docs/inspect/job-03/0-normal.webp) | ![Metallic](docs/inspect/job-03/0-metallic.webp) | ![Roughness](docs/inspect/job-03/0-roughness.webp) |

### **GPT-6 Luna · medium** — Vintage carpenter's wooden hand plane

Critic · GPT-6 Luna · medium | Earlier review passed | [3D](docs/inspect/job-04/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job04/Fixed/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job04) · [Blender wire](docs/gallery/job-04/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-04/final.webp) | ![Grey](docs/gallery/job-04/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-04/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-04/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-04/0-uv.webp) | ![Normal](docs/inspect/job-04/0-normal.webp) | ![Metallic](docs/inspect/job-04/0-metallic.webp) | ![Roughness](docs/inspect/job-04/0-roughness.webp) |

### **GPT-6 Luna · medium** — Portable red dry powder fire extinguisher

Critic · GPT-6 Luna · medium | Earlier review passed | [3D](docs/inspect/job-05/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job05/Fixed/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job05) · [Blender wire](docs/gallery/job-05/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-05/final.webp) | ![Grey](docs/gallery/job-05/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-05/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-05/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-05/0-uv.webp) | ![Normal](docs/inspect/job-05/0-normal.webp) | ![Metallic](docs/inspect/job-05/0-metallic.webp) | ![Roughness](docs/inspect/job-05/0-roughness.webp) |

### **GPT-6 Luna · medium** — Vintage mechanical kitchen scale

Critic · GPT-6 Luna · medium | Needs work | [3D](docs/inspect/job-06/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job06/Revision/Patina/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job06) · [Blender wire](docs/gallery/job-06/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-06/final.webp) | ![Grey](docs/gallery/job-06/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-06/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-06/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-06/0-uv.webp) | ![Normal](docs/inspect/job-06/0-normal.webp) | ![Metallic](docs/inspect/job-06/0-metallic.webp) | ![Roughness](docs/inspect/job-06/0-roughness.webp) |

### **GPT-6 Luna · medium** — Steel claw hammer

Critic · GPT-6 Luna · medium | Earlier review passed | [3D](docs/inspect/job-07/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job07/Service/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job07) · [Blender wire](docs/gallery/job-07/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-07/final.webp) | ![Grey](docs/gallery/job-07/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-07/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-07/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-07/0-uv.webp) | ![Normal](docs/inspect/job-07/0-normal.webp) | ![Metallic](docs/inspect/job-07/0-metallic.webp) | ![Roughness](docs/inspect/job-07/0-roughness.webp) |

### **GPT-6 Luna · medium** — Industrial pressure gauge

Critic · GPT-6 Luna · medium | Earlier review passed | [3D](docs/inspect/job-08/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job08/Fixed/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job08) · [Blender wire](docs/gallery/job-08/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-08/final.webp) | ![Grey](docs/gallery/job-08/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-08/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-08/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-08/0-uv.webp) | ![Normal](docs/inspect/job-08/0-normal.webp) | ![Metallic](docs/inspect/job-08/0-metallic.webp) | ![Roughness](docs/inspect/job-08/0-roughness.webp) |

### **GPT-6 Luna · medium** — Enamel stovetop kettle

Critic · GPT-6 Luna · medium | Earlier review passed | [3D](docs/inspect/job-09/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job09/Release/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job09) · [Blender wire](docs/gallery/job-09/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-09/final.webp) | ![Grey](docs/gallery/job-09/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-09/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-09/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-09/0-uv.webp) | ![Normal](docs/inspect/job-09/0-normal.webp) | ![Metallic](docs/inspect/job-09/0-metallic.webp) | ![Roughness](docs/inspect/job-09/0-roughness.webp) |

### **GPT-6 Luna · medium** — Bolt-action bicycle floor pump

Critic · GPT-6 Luna · medium | Earlier review passed | [3D](docs/inspect/job-10/orbit.stl) · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job10/Fixed/Master.blend) · [Files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job10) · [Blender wire](docs/gallery/job-10/wire.webp)

| Final | Grey | Wire · normal off | Wire · normal on |
|:---:|:---:|:---:|:---:|
| ![Final](docs/gallery/job-10/final.webp) | ![Grey](docs/gallery/job-10/grey.webp) | ![Game wireframe, normal map off](docs/inspect/job-10/0-wire-off.webp) | ![Game wireframe, normal map on](docs/inspect/job-10/0-wire-on.webp) |

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![UV](docs/inspect/job-10/0-uv.webp) | ![Normal](docs/inspect/job-10/0-normal.webp) | ![Metallic](docs/inspect/job-10/0-metallic.webp) | ![Roughness](docs/inspect/job-10/0-roughness.webp) |
