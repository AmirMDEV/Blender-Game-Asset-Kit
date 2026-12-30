# Blender Game Asset Kit

![Relay power station, twin-lens camera and micrometer in finished, grey and wireframe layers](docs/gallery/cover.png)

Give an AI agent the name of a real object. It finds photos, builds a 3D model in Blender, adds materials and wear, then makes three versions for a game.

I’m **Amir Mansaray**. I build tools for artists and enjoy photography. I made this kit to see how closely an AI can match a real object, and to show where it still needs help. [@Increment_amir on X](https://x.com/Increment_amir) · [followamir.com](https://followamir.com/)

## Make your first prop

Give your agent access to this private repo and a computer where it can run Blender. Copy the prompt below and change the last line.

```text
Open https://github.com/AmirMDEV/Blender-Game-Asset-Kit
Read START.md on the main branch. Follow it from start to finish.
Find your own reference photos. Build and review the prop from scratch.
Return the Blender file, game models, pictures and a short quality report.

My prop is a portable shortwave radio.
```

Your agent needs web access and a way to open images and run commands. The [setup guide](GUIDE.md#install) lists Blender, Python, Node.js and the browser tools. Blender MCP is optional.

**What you get** · A `.blend` file you can edit and three `.glb` files for close, middle and distant views. Check frame rate in your own scene before claiming 60 FPS.

[Agent instructions](START.md) · [Full playbook](PLAYBOOK.md) · [Setup](GUIDE.md#install) · [Benchmark files](docs/BENCHMARKS.md)

## See how the models were built

**Final** shows the materials and wear. **Grey** makes the shape easier to see. **Wireframe** shows the triangles Blender draws. Each row uses the same camera for all three pictures.

To slide between layers, download [the main branch](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/archive/refs/heads/main.zip), unzip it and open **Gallery.html**. You can search by prop, switch views or include working drafts. No server or Blender installation is needed to browse.

The **artist** builds the model. A **finisher** can improve it. A **preflight reviewer** checks the work while changes are still possible. The final **critic** judges the pictures after the model is locked.

Each role shows the exact model and reasoning setting where known. `xhigh` means extra high effort. Sol Light uses `low`. **Unverified** means the old records do not confirm a role. **Below Relay** means the model missed at least one check against the power station.

**The results so far** · One of 15 Sol Light props and one of six Luna props passed the Relay test. Neither reached five passes in a row. The gallery includes failures so you can see where the process needs work.

[Astra](#astra) · [Sol](#sol) · [Luna](#luna) · [All scores and files](docs/BENCHMARKS.md)

## Astra

Start with Relay 04.2 Field. This is the quality reference for the later tests. Earlier Relay versions show how the shape and finish changed.

### Relay 04.2 · Field finish

**Artist** gpt-6.3-astra · xhigh · **Critic** gpt-6.3-astra · xhigh

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Relay 04.2 · Field finish final](docs/gallery/relay-field/final.webp) | ![Relay 04.2 · Field finish grey](docs/gallery/relay-field/grey.webp) | ![Relay 04.2 · Field finish wire](docs/gallery/relay-field/wire.webp) |

**Quality reference** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-04%20Field/Master/Relay04_Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-04%20Field)

### Relay 04.2 · Original finish

**Artist** gpt-6.3-astra · xhigh · **Critic** Unverified

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Relay 04.2 · Original finish final](docs/gallery/relay-original/final.webp) | ![Relay 04.2 · Original finish grey](docs/gallery/relay-original/grey.webp) | ![Relay 04.2 · Original finish wire](docs/gallery/relay-original/wire.webp) |

**Earlier finish** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-04/Master/Relay04_Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-04)

### Relay 04.1

**Artist** gpt-6.3-astra · xhigh · **Critic** Unverified

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Relay 04.1 final](docs/gallery/relay-041/final.webp) | ![Relay 04.1 grey](docs/gallery/relay-041/grey.webp) | ![Relay 04.1 wire](docs/gallery/relay-041/wire.webp) |

**Design study** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-04/Iterations/04.1/Relay04_Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-04/Iterations/04.1)

### Relay 03

**Artist** gpt-6.3-astra · xhigh · **Critic** Unverified

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Relay 03 final](docs/gallery/relay-03/final.webp) | ![Relay 03 grey](docs/gallery/relay-03/grey.webp) | ![Relay 03 wire](docs/gallery/relay-03/wire.webp) |

**Design study** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-03/Master/Relay03_Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-03/Master)

### Relay 02

**Artist** gpt-6.3-astra · xhigh · **Critic** Unverified

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Relay 02 final](docs/gallery/relay-02/final.webp) | ![Relay 02 grey](docs/gallery/relay-02/grey.webp) | ![Relay 02 wire](docs/gallery/relay-02/wire.webp) |

**Design study** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-02/Master/Relay02_Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-02/Master)

### Relay 01

**Artist** gpt-6.3-astra · xhigh · **Critic** Unverified

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Relay 01 final](docs/gallery/relay-01/final.webp) | ![Relay 01 grey](docs/gallery/relay-01/grey.webp) | ![Relay 01 wire](docs/gallery/relay-01/wire.webp) |

**First study** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-01/Relay.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-01)

### Vesper 9D · Studio microphone

**Artist** gpt-6.3-astra · xhigh · **Critic** gpt-6.3-astra · xhigh

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vesper 9D · Studio microphone final](docs/gallery/studio/final.webp) | ![Vesper 9D · Studio microphone grey](docs/gallery/studio/grey.webp) | ![Vesper 9D · Studio microphone wire](docs/gallery/studio/wire.webp) |

**Studio study** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Studio/Final/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Studio)

[Back to the top](#blender-game-asset-kit)

## Sol

The first two builds used medium effort. The independent prop tests used low effort, called Sol Light. A separate Sol Light critic reviewed each locked submission.

### Relay · Production build

**Artist** gpt-6.2-sol · medium · **Critic** gpt-6.3-astra · xhigh

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Relay · Production build final](docs/gallery/sol-repeat/final.webp) | ![Relay · Production build grey](docs/gallery/sol-repeat/grey.webp) | ![Relay · Production build wire](docs/gallery/sol-repeat/wire.webp) |

**Repeat order** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-Sol-Lab/05-production/job/Build/Master/Relay04_Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-Sol-Lab/05-production)

### Relay · Independent build

**Artist** gpt-6.2-sol · medium · **Critic** gpt-6.3-astra · xhigh

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Relay · Independent build final](docs/gallery/sol-from-name/final.webp) | ![Relay · Independent build grey](docs/gallery/sol-from-name/grey.webp) | ![Relay · Independent build wire](docs/gallery/sol-from-name/wire.webp) |

**First study** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Relay-Sol-Lab/01-independent/master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Relay-Sol-Lab/01-independent)

### Portable shortwave world receiver

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Portable shortwave world receiver final](docs/gallery/sol-01/final.webp) | ![Portable shortwave world receiver grey](docs/gallery/sol-01/grey.webp) | ![Portable shortwave world receiver wire](docs/gallery/sol-01/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/01/Draft006/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/01)

### Twin-lens reflex film camera

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Twin-lens reflex film camera final](docs/gallery/sol-02/final.webp) | ![Twin-lens reflex film camera grey](docs/gallery/sol-02/grey.webp) | ![Twin-lens reflex film camera wire](docs/gallery/sol-02/wire.webp) |

**Pass** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/02/Draft005/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/02)

### Analogue bench oscilloscope

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Analogue bench oscilloscope final](docs/gallery/sol-03/final.webp) | ![Analogue bench oscilloscope grey](docs/gallery/sol-03/grey.webp) | ![Analogue bench oscilloscope wire](docs/gallery/sol-03/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/03/Draft005/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/03)

### Vintage mechanical taxi meter

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vintage mechanical taxi meter final](docs/gallery/sol-04/final.webp) | ![Vintage mechanical taxi meter grey](docs/gallery/sol-04/grey.webp) | ![Vintage mechanical taxi meter wire](docs/gallery/sol-04/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/04/Draft006/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/04)

### Industrial handheld digital multimeter

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Industrial handheld digital multimeter final](docs/gallery/sol-05/final.webp) | ![Industrial handheld digital multimeter grey](docs/gallery/sol-05/grey.webp) | ![Industrial handheld digital multimeter wire](docs/gallery/sol-05/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/05/Draft006/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/05)

### Vintage tabletop reel-to-reel tape recorder

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vintage tabletop reel-to-reel tape recorder final](docs/gallery/sol-06/final.webp) | ![Vintage tabletop reel-to-reel tape recorder grey](docs/gallery/sol-06/grey.webp) | ![Vintage tabletop reel-to-reel tape recorder wire](docs/gallery/sol-06/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/06/Draft006/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/06)

### Mechanical adding machine

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Preflight** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Mechanical adding machine final](docs/gallery/sol-07/final.webp) | ![Mechanical adding machine grey](docs/gallery/sol-07/grey.webp) | ![Mechanical adding machine wire](docs/gallery/sol-07/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/07/Draft006/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/07)

### Vintage aviation artificial horizon indicator

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Preflight** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vintage aviation artificial horizon indicator final](docs/gallery/sol-08/final.webp) | ![Vintage aviation artificial horizon indicator grey](docs/gallery/sol-08/grey.webp) | ![Vintage aviation artificial horizon indicator wire](docs/gallery/sol-08/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/08/Draft009/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/08)

### Portable two-way maritime radio

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Preflight** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Portable two-way maritime radio final](docs/gallery/sol-09/final.webp) | ![Portable two-way maritime radio grey](docs/gallery/sol-09/grey.webp) | ![Portable two-way maritime radio wire](docs/gallery/sol-09/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/09/Draft004/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/09)

### Valve guitar amplifier head

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Preflight** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Valve guitar amplifier head final](docs/gallery/sol-10/final.webp) | ![Valve guitar amplifier head grey](docs/gallery/sol-10/grey.webp) | ![Valve guitar amplifier head wire](docs/gallery/sol-10/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/10/Draft011/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/10)

### Portable light meter

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Preflight** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Portable light meter final](docs/gallery/sol-11/final.webp) | ![Portable light meter grey](docs/gallery/sol-11/grey.webp) | ![Portable light meter wire](docs/gallery/sol-11/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/11/Draft007/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/11)

### Mechanical parking meter

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Preflight** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Mechanical parking meter final](docs/gallery/sol-12/final.webp) | ![Mechanical parking meter grey](docs/gallery/sol-12/grey.webp) | ![Mechanical parking meter wire](docs/gallery/sol-12/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/12/Draft011/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/12)

### Rugged field audio recorder

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Preflight** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Rugged field audio recorder final](docs/gallery/sol-13/final.webp) | ![Rugged field audio recorder grey](docs/gallery/sol-13/grey.webp) | ![Rugged field audio recorder wire](docs/gallery/sol-13/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/13/Draft007/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/13)

### Bench soldering station

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Bench soldering station final](docs/gallery/sol-14/final.webp) | ![Bench soldering station grey](docs/gallery/sol-14/grey.webp) | ![Bench soldering station wire](docs/gallery/sol-14/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/14/Draft006/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/14)

### Mechanical panel chronometer

**Artist** gpt-6.2-sol · low · **Finisher** gpt-6.2-sol · low · **Critic** gpt-6.2-sol · low

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Mechanical panel chronometer final](docs/gallery/sol-15/final.webp) | ![Mechanical panel chronometer grey](docs/gallery/sol-15/grey.webp) | ![Mechanical panel chronometer wire](docs/gallery/sol-15/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Sol-Light/15/Draft008/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Sol-Light/15)

[Back to the top](#blender-game-asset-kit)

## Luna

The first group uses the same quality test as Sol Light. Three unfinished props have no final verdict. The earlier studies at the end used different rules.

### Portable shortwave world receiver

**Artist** gpt-6-luna · medium · **Finishing review** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Portable shortwave world receiver final](docs/gallery/luna-01/final.webp) | ![Portable shortwave world receiver grey](docs/gallery/luna-01/grey.webp) | ![Portable shortwave world receiver wire](docs/gallery/luna-01/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/01/Draft005/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/01)

### Twin-lens reflex film camera

**Artist** gpt-6-luna · medium · **Finishing review** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Twin-lens reflex film camera final](docs/gallery/luna-02/final.webp) | ![Twin-lens reflex film camera grey](docs/gallery/luna-02/grey.webp) | ![Twin-lens reflex film camera wire](docs/gallery/luna-02/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/02/Draft007/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/02)

### Analogue bench oscilloscope

**Artist** gpt-6-luna · medium · **Finishing review** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Analogue bench oscilloscope final](docs/gallery/luna-03/final.webp) | ![Analogue bench oscilloscope grey](docs/gallery/luna-03/grey.webp) | ![Analogue bench oscilloscope wire](docs/gallery/luna-03/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/03/Draft004/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/03)

### Vintage mechanical taxi meter

**Artist** gpt-6-luna · medium · **Finishing review** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vintage mechanical taxi meter final](docs/gallery/luna-04/final.webp) | ![Vintage mechanical taxi meter grey](docs/gallery/luna-04/grey.webp) | ![Vintage mechanical taxi meter wire](docs/gallery/luna-04/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/04/Draft006/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/04)

### Industrial handheld digital multimeter

**Artist** gpt-6-luna · medium · **Finishing review** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Industrial handheld digital multimeter final](docs/gallery/luna-05/final.webp) | ![Industrial handheld digital multimeter grey](docs/gallery/luna-05/grey.webp) | ![Industrial handheld digital multimeter wire](docs/gallery/luna-05/wire.webp) |

**Pass** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/05/Draft006/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/05)

### Vintage tabletop reel-to-reel tape recorder

**Artist** gpt-6-luna · medium · **Finishing review** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vintage tabletop reel-to-reel tape recorder final](docs/gallery/luna-06/final.webp) | ![Vintage tabletop reel-to-reel tape recorder grey](docs/gallery/luna-06/grey.webp) | ![Vintage tabletop reel-to-reel tape recorder wire](docs/gallery/luna-06/wire.webp) |

**Below Relay** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/06/Draft011/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/06)

### Mechanical adding machine

**Artist** gpt-6-luna · medium · **Finishing review** gpt-6-luna · medium · **Critic** No final review

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Mechanical adding machine final](docs/gallery/luna-07/final.webp) | ![Mechanical adding machine grey](docs/gallery/luna-07/grey.webp) | ![Mechanical adding machine wire](docs/gallery/luna-07/wire.webp) |

**Unsubmitted** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/07/Draft008/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/07)

### Vintage aviation artificial horizon indicator

**Artist** gpt-6-luna · medium · **Finishing review** gpt-6-luna · medium · **Critic** No final review

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vintage aviation artificial horizon indicator final](docs/gallery/luna-08/final.webp) | ![Vintage aviation artificial horizon indicator grey](docs/gallery/luna-08/grey.webp) | ![Vintage aviation artificial horizon indicator wire](docs/gallery/luna-08/wire.webp) |

**Unsubmitted** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/08/Draft004/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/08)

### Portable two-way maritime radio

**Artist** gpt-6-luna · medium · **Critic** No final review

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Portable two-way maritime radio final](docs/gallery/luna-09/final.webp) | ![Portable two-way maritime radio grey](docs/gallery/luna-09/grey.webp) | ![Portable two-way maritime radio wire](docs/gallery/luna-09/wire.webp) |

**Unsubmitted** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Streak/09/Draft002/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Streak/09)

### Morrow No. 7 · Micrometer

**Artist** gpt-6-luna · medium · **Critic** Unverified

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Morrow No. 7 · Micrometer final](docs/gallery/morrow/final.webp) | ![Morrow No. 7 · Micrometer grey](docs/gallery/morrow/grey.webp) | ![Morrow No. 7 · Micrometer wire](docs/gallery/morrow/wire.webp) |

**Transfer study** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Micrometer/10-issue/Issued/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Micrometer)

### Vesper 9 · Microphone

**Artist** gpt-6-luna · medium · **Critic** Unverified

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vesper 9 · Microphone final](docs/gallery/vesper/final.webp) | ![Vesper 9 · Microphone grey](docs/gallery/vesper/grey.webp) | ![Vesper 9 · Microphone wire](docs/gallery/vesper/wire.webp) |

**Transfer study** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/E/Issued/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/E)

### Route 38 · Roadside mailbox

**Artist** gpt-6-luna · medium · **Critic** gpt-6.3-astra · xhigh

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Route 38 · Roadside mailbox final](docs/gallery/route/final.webp) | ![Route 38 · Roadside mailbox grey](docs/gallery/route/grey.webp) | ![Route 38 · Roadside mailbox wire](docs/gallery/route/wire.webp) |

**Blind study** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/Forge/BlindE/Issued/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/Forge/BlindE)

### Vintage brass fire hose nozzle

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vintage brass fire hose nozzle final](docs/gallery/job-01/final.webp) | ![Vintage brass fire hose nozzle grey](docs/gallery/job-01/grey.webp) | ![Vintage brass fire hose nozzle wire](docs/gallery/job-01/wire.webp) |

**Earlier review passed** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job01/Revision/Release/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job01)

### Cast iron bench vise

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Cast iron bench vise final](docs/gallery/job-02/final.webp) | ![Cast iron bench vise grey](docs/gallery/job-02/grey.webp) | ![Cast iron bench vise wire](docs/gallery/job-02/wire.webp) |

**Earlier review passed** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job02/Revision/Service/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job02)

### Railroad conductor's signal lantern

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Railroad conductor's signal lantern final](docs/gallery/job-03/final.webp) | ![Railroad conductor's signal lantern grey](docs/gallery/job-03/grey.webp) | ![Railroad conductor's signal lantern wire](docs/gallery/job-03/wire.webp) |

**Needs work** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job03/Revision/Patina/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job03)

### Vintage carpenter's wooden hand plane

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vintage carpenter's wooden hand plane final](docs/gallery/job-04/final.webp) | ![Vintage carpenter's wooden hand plane grey](docs/gallery/job-04/grey.webp) | ![Vintage carpenter's wooden hand plane wire](docs/gallery/job-04/wire.webp) |

**Earlier review passed** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job04/Fixed/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job04)

### Portable red dry powder fire extinguisher

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Portable red dry powder fire extinguisher final](docs/gallery/job-05/final.webp) | ![Portable red dry powder fire extinguisher grey](docs/gallery/job-05/grey.webp) | ![Portable red dry powder fire extinguisher wire](docs/gallery/job-05/wire.webp) |

**Earlier review passed** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job05/Fixed/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job05)

### Vintage mechanical kitchen scale

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Vintage mechanical kitchen scale final](docs/gallery/job-06/final.webp) | ![Vintage mechanical kitchen scale grey](docs/gallery/job-06/grey.webp) | ![Vintage mechanical kitchen scale wire](docs/gallery/job-06/wire.webp) |

**Needs work** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job06/Revision/Patina/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job06)

### Steel claw hammer

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Steel claw hammer final](docs/gallery/job-07/final.webp) | ![Steel claw hammer grey](docs/gallery/job-07/grey.webp) | ![Steel claw hammer wire](docs/gallery/job-07/wire.webp) |

**Earlier review passed** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job07/Service/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job07)

### Industrial pressure gauge

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Industrial pressure gauge final](docs/gallery/job-08/final.webp) | ![Industrial pressure gauge grey](docs/gallery/job-08/grey.webp) | ![Industrial pressure gauge wire](docs/gallery/job-08/wire.webp) |

**Earlier review passed** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job08/Fixed/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job08)

### Enamel stovetop kettle

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Enamel stovetop kettle final](docs/gallery/job-09/final.webp) | ![Enamel stovetop kettle grey](docs/gallery/job-09/grey.webp) | ![Enamel stovetop kettle wire](docs/gallery/job-09/wire.webp) |

**Earlier review passed** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job09/Release/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job09)

### Bolt-action bicycle floor pump

**Artist** gpt-6-luna · medium · **Critic** gpt-6-luna · medium

| Final | Grey | Wireframe |
|:---:|:---:|:---:|
| ![Bolt-action bicycle floor pump final](docs/gallery/job-10/final.webp) | ![Bolt-action bicycle floor pump grey](docs/gallery/job-10/grey.webp) | ![Bolt-action bicycle floor pump wire](docs/gallery/job-10/wire.webp) |

**Earlier review passed** · [Blender model](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/blob/benchmarks/Luna-Transfer/TargetOnly/Job10/Fixed/Master.blend) · [Files and notes](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks/Luna-Transfer/TargetOnly/Job10)

[Back to the top](#blender-game-asset-kit)

## Check the results

A pass needs at least 3 out of 4 for shape, assembly, finish, detail and how well the game copy matches. A serious visible fault also blocks a pass. Judge the pictures for yourself. One review does not prove a repeatable result.

[Matched trials and token counts](docs/MATCHED.md) · [Sol Light](docs/sol-light/) · [Luna](docs/luna-frozen/) · [Earlier tests](docs/TARGETS.md) · [All source files and renders](docs/BENCHMARKS.md)

The gallery uses new renders of the archived models. The original review pictures and decisions are preserved on the [benchmarks branch](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/tree/benchmarks). The optional draft list also includes unfinished experiments, checks and replays. Where an older study has only one documented critic for the series, that credit applies to the study as a whole.

For a smaller checkout, use `git clone --single-branch --branch main https://github.com/AmirMDEV/Blender-Game-Asset-Kit.git`.
