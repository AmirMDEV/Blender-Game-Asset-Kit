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


def prepare(mode, dest):
    if mode not in {"independent", "guided", "compact"}:
        raise ValueError("Unknown mode")
    if dest.exists():
        raise FileExistsError("Use a new folder for each artist")
    paths = ["PROMPT.md", "requirements.txt", "package.json", "package-lock.json"]
    paths += ["reference/" + name + ".png" for name in VIEWS]
    if mode == "compact":
        paths += ["make.py", "samples/field.py", "docs/COMPACT.md", "ORDER.md"]
    if mode in {"guided", "compact"}:
        paths += ["kit.py", "inspect_delivery.py", "docs/GUIDED.md", "docs/SCORING.md", "docs/NEW-PROP.md", "samples/budgets.json",
                  "samples/integration.json"]
        paths += [path.relative_to(HOME).as_posix() for path in (HOME / "tools").iterdir()
                  if path.suffix in {".py", ".js", ".html"}]
    else:
        paths += ["docs/INDEPENDENT.md"] + ["tools/" + name for name in NEUTRAL]
    if any((HOME / path).is_symlink() or not (HOME / path).is_file() for path in paths):
        raise ValueError("Incomplete kit or a linked input")
    dest.mkdir(parents=True)
    hashes = {}
    for name in sorted(paths):
        output = dest / name
        output.parent.mkdir(parents=True, exist_ok=True)
        copyfile(HOME / name, output)
        hashes[name] = hashlib.sha256(output.read_bytes()).hexdigest()
    record = {"mode": mode, "instructions": ["ORDER.md" if mode == "compact" else "PROMPT.md",
                                            f"docs/{mode.upper()}.md"],
              "sha256": hashes}
    (dest / "Inputs.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    return record


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["independent", "guided", "compact"])
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    record = prepare(args.mode, args.destination)
    print("Give the artist this folder only. Read", *record["instructions"])
