"""Artist-authored section curves and wear functions. Imported only for builds."""
import os, runpy
from pathlib import Path

recipe=Path(os.environ['RELAY_AUTHOR']).resolve(strict=True)
callbacks=runpy.run_path(str(recipe))
for name in ('hand','seat','face_outline','grille','pressure','charging_pad','drag_marks'):
    if not callable(callbacks.get(name)):
        raise ValueError(f'Missing {name} in {recipe.name}. See docs/GUIDED.md.')
    globals()[name]=callbacks[name]
