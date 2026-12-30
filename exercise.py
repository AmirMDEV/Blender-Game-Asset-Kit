"""Give a fresh artist only the material for one exercise. This copies files, it does not sandbox the artist."""
import argparse
import hashlib
import json
from pathlib import Path
from shutil import copyfile

HOME = Path(__file__).resolve().parent
NEUTRAL = ("studio.py", "surface_audit.py", "prop_record.py", "runtime_probe.js",
           "runtime_probe.py", "web_smoke.py")
VIEWS = ("Hero", "Controls", "Handle", "Front", "Side", "Rear", "Grazing", "Clay")


MODES = ("independent", "guided", "compact", "unfamiliar", "morrow", "vesper", "route")


def prepare(mode, dest):
    if mode not in MODES:
        raise ValueError("Unknown mode")
    original=mode
    drawing = mode in ("morrow","vesper","route")
    if drawing:
        mode = "unfamiliar"
    if dest.exists():
        raise FileExistsError("Use a new folder for each artist")
    paths = ["PROMPT.md", "requirements.txt", "package.json", "package-lock.json"]
    if mode != "unfamiliar":
        paths += ["reference/" + name + ".png" for name in VIEWS]
    if mode == "compact":
        paths += ["make.py", "samples/field.py", "docs/COMPACT.md", "ORDER.md"]
    if mode == "unfamiliar":
        paths = ["PLAYBOOK.md","README.md","playbook.py","kit.py","check_pacing.py",
                 "docs/NEW-PROP.md","docs/INSTRUMENT.md","docs/COMPACT.md","docs/RESULTS.md",
                 "docs/MEASUREMENTS.md","tests/fixture_contract.json",
                 "requirements.txt","package.json","package-lock.json"]
        paths += ["tools/" + name for name in NEUTRAL if name != "studio.py"]
        paths += ["tools/"+name for name in ("budgets.py","inspection.py","relief.py","surface_relief.py","curved.py",
                  "qualify_relief.py","screen_delivery.py","pbr_compare.py","pbr_compare.js")]
        for folder, pattern in ((".agents/skills","*/SKILL.md"),
                                (".agents/skills","*/agents/openai.yaml"),
                                ("portable","*.py"),("portable","*.md")):
            paths += [path.relative_to(HOME).as_posix() for path in (HOME / folder).glob(pattern)]
        # Blind drawing exercises never issue benchmark-specific scripts or
        # artist briefing sheets. Keep the general manufacturing operations.
        paths = [name for name in paths if name not in {
            'portable/LUNA.md','portable/luna.py','portable/PARITY.md','portable/streak.py'}]
    elif mode in {"guided", "compact"}:
        paths += ["kit.py", "inspect_delivery.py", "docs/GUIDED.md", "docs/SCORING.md", "docs/NEW-PROP.md", "samples/budgets.json",
                  "samples/integration.json"]
        paths += [path.relative_to(HOME).as_posix() for path in (HOME / "tools").iterdir()
                  if path.suffix in {".py", ".js", ".html"}]
    else:
        paths += ["docs/INDEPENDENT.md"] + ["tools/" + name for name in NEUTRAL]
    # Every standalone bundle needs the project's reuse terms and third-party notices.
    paths.append("NOTICE.md")
    if (HOME / "LICENSE").exists():
        paths.append("LICENSE")
    if any((HOME / path).is_symlink() or not (HOME / path).is_file() for path in paths):
        raise ValueError("Incomplete kit or a linked input")
    dest.mkdir(parents=True)
    hashes = {}
    for name in sorted(paths):
        output = dest / name
        output.parent.mkdir(parents=True, exist_ok=True)
        if mode == 'unfamiliar' and name=='README.md':
            # The full landing page links to completed work and replay commands.
            guide=HOME/'GUIDE.md'
            install=(guide if guide.exists() else HOME/name).read_text(encoding='utf-8')
            _,marker,install=install.partition('## Install\n')
            if not marker:
                raise ValueError('Missing installation guide')
            setup=install.split('python kit.py doctor',1)[0]
            if setup==install:
                raise ValueError('Missing end of install section')
            output.write_text('# New prop exercise\n\nStart with [the playbook](PLAYBOOK.md). '
                              'Use the separate assignment and inspection card. Only the general '
                              'tools are included. Skip Relay orders and completed examples.\n\n'
                              '## Install\n'+setup+'python playbook.py check\n```\n',encoding='utf8')
        elif mode == 'unfamiliar' and name == 'portable/STREAK.md':
            output.write_text('# Separate production benchmark\n\nThe consecutive comparison '
                              'requires the full kit and is outside this blind exercise. '
                              'Use the supplied drawing and inspection card.\n',encoding='utf8')
        else:
            copyfile(HOME / name, output)
        hashes[name] = hashlib.sha256(output.read_bytes()).hexdigest()
    instructions = (["PLAYBOOK.md",".agents/skills/prop-build/SKILL.md"] if mode == "unfamiliar"
                    else ["ORDER.md" if mode == "compact" else "PROMPT.md", f"docs/{mode.upper()}.md"])
    if drawing:
        for src, target in (("Assignment.md","Brief.md"), ("IssueB.json","Drawing.json")):
            f = HOME / "docs/luna" / src
            if original=="vesper":
                f=HOME / "docs/study" / target
            if original=="route":
                f=HOME / "docs/route" / target
            if f.is_symlink() or not f.is_file():
                raise ValueError("Missing drawing input or linked file")
            copyfile(f,dest/target)
            hashes[target]=hashlib.sha256((dest/target).read_bytes()).hexdigest()
        instructions = ["Brief.md", "Drawing.json"]
    record = {"mode": original, "instructions": instructions,
              "sha256": hashes}
    (dest / "Inputs.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    return record


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=MODES)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    record = prepare(args.mode, args.destination)
    print("Give the artist this folder only. Read", *record["instructions"])
