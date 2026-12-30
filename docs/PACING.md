# Diagnose desktop browser frame pacing

A 60 FPS target leaves about 16.67 ms per frame. A browser animation callback measures how often the page gets an opportunity to draw. A GPU timer measures the commands inside a scene draw. The browser, driver and display run on different schedules. Do not subtract one timer from another or add the CPU and GPU percentiles together.

## The same mesh at two different cadences

**All twelve diagnostic windows averaged 60.00 browser callbacks per second, rounded to two decimals.** In the [saved controls](pacing/controls.json), 5,764 intervals came from two fresh browser launches per case, eight seconds per measurement. The original Morrow trial 10 near mesh was unchanged. One copy draws 27,392 base triangles and forty copies draw 1,095,680. The display adapter reported 60 Hz on an RTX 3070 Laptop GPU, Windows driver 32.0.16.1088. Brave and Chrome both reported Chromium 159.0.8154.113.

| Browser | Copies | Frame interval p95, pass 1 / 2 (ms) | GPU p95, pass 1 / 2 (ms) |
| --- | ---: | ---: | ---: |
| Brave | Empty | 16.8 / 17.0 | — |
| Brave | 1 | 16.8 / 16.8 | 0.913 / 2.696 |
| Brave | 40 | 16.8 / 16.8 | 6.378 / 5.925 |
| Chrome | Empty | 17.0 / 16.9 | — |
| Chrome | 1 | 17.0 / 17.0 | 2.632 / 16.962 |
| Chrome | 40 | 16.8 / 16.8 | 5.685 / 6.084 |

The [earlier empty Brave page](trials/Pacing.json) averaged 56.79 callbacks per second. In [prior 30-second captures](pacing/prior.json) the same Morrow file averaged 57.05 with one copy and 56.92 with forty. Their GPU p95 times were 5.872 and 7.375 ms. The matched change in blank and loaded pacing points to a host or browser scheduling contribution. The mesh alone cannot explain the earlier ceiling. The precise cause remains unresolved. Both browsers share a rendering engine, the time windows differ and background load was uncontrolled, including possible concurrent Blender work.

The second Chrome single-copy GPU p95 exceeded the frame budget even while callbacks continued at 60. A callback can arrive before the GPU finishes the prior draw. These tests do not establish displayed smoothness or overturn [the original delivery failure](luna/IssueDelivery.json).

## Reproduce the control

Use the same GLB before changing geometry. Install the [kit dependencies](../README.md#install). Use two distinct GPU-capable Chromium browser executables. Each window below runs in a fresh headless browser with temporary user data. No user profile, sign-in, browser settings edits or refresh overrides are required.

```powershell
$env:RELAY_BROWSER = 'C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe'
$chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
python -B portable/pacing.py Final/Game/LOD0.glb --alternate $chrome --seconds 8 --out controls
```

Use a fresh output folder. The [Morrow archive](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.2.0) contains the tested file in the Final folder. For additional repeats, record power mode, display rate, concurrent render jobs and driver versions before each invocation. Set `--seconds 30` for longer comparisons. Keep diagnostic captures separate from production receipts.

The script invokes the existing [empty-page clock](../check_pacing.py) and [Babylon probe](../tools/runtime_probe.py) unchanged. It measures an empty page, one near prop and forty instanced near props, then reverses the browser and load order. Empty pages skip five initial callbacks. Rendered scenes warm up for 2.5 seconds. All runs use a 1280 × 720 viewport at DPR 1. Each scene uses the same embedded GLB, analytic lighting and 1024 shadow map. The camera reframes the forty copies to fit. A failed active count, changed source hash or short capture stops the test.

The combined JSON includes the browser and script hashes, version, frame statistics, CPU submission times, GPU timer availability and statistics. Full per-frame arrays and diagnostic screenshots are transient. CPU submission samples exclude zeros below the browser timer resolution. Inspect `gpuScope` before interpreting a missing GPU value. If timing queries are unsupported or disjoint, report the GPU cost as unknown.

## Interpret a failure

1. Compare the blank control with the scene on the same browser. When both fall behind in step, inspect browser scheduling, power policy, display mode and other host load before changing the asset.
2. If the blank page keeps pace and the rendered case slows, compare one and forty copies. A rising GPU p95 near 16.67 ms calls for a controlled test of shadows, resolution, draw count and fill rate. A high CPU submission time calls for a scene traversal and draw submission check.
3. Verify both browser paths and retain every repetition. A faster alternate browser cannot certify the target browser. The kit still requires the five real delivery captures. Neither a GPU estimate nor a narrow viewport establishes phone performance.
