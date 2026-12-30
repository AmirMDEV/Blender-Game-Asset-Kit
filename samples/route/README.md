# Reproduce the submitted plan

Use the kit Python environment from the repository root. Start with an empty destination. The following commands use Python for portable file copying.

```sh
python -B exercise.py route ../replay
python -c "from pathlib import Path; import shutil; shutil.copytree('samples/route','../replay/artist',ignore=shutil.ignore_patterns('README.md'))"
python -B portable/plan.py ../replay/artist/Plan.json ../replay/Drawing.json
python -B portable/proof.py ../replay/artist/build.py ../replay/Drawing.json ../replay/Issued --paired --front XNEG --width 1512 --aspect 1.35 --ev -0.8 --samples 8 --detail-mm -242 0 127 210
python -B portable/produce.py build ../replay/Issued ../delivery docs/route/Production.json --profile
python -B portable/produce.py review ../replay/Issued ../delivery docs/route/Production.json --baseline docs/route/Block.png --other docs/studio/Hero.png --maker replay
```

After a separate reviewer completes the scorecard, run `python -B portable/produce.py verify ../replay/Issued ../delivery docs/route/Production.json --profile`. A full replay produces new measurements. To check just the plan and geometry run `python -B tests/check_route.py`. See [the original study](../../docs/ROUTE.md) for the limitations.
