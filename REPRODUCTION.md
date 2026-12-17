# Running the research

Python3.14, numpy2.5.5 and opencv-python-headless5.1.0.95 were used for the first local collection. No GPU, training or source-code copy. Run from this directory with those dependencies:

```
python research/acquire.py
python research/preflight.py
python research/collect.py
python research/check.py
python research/analyze.py
python research/project_site.py
node research/check_projection.mjs
```

`collect.py` refuses to overwrite `results/`. For a fresh experiment use a new directory containing the frozen research scripts, cohort.json and hash-matched source assets; preserve the first results. Acquisition needs the saved16sceneAPI endpoints and actual1KHDRsources, not webpage previews. Source assets total about25MB, CC0; catalog/manifest/sourcehash receipts are retained privately. The public saved-result checks do not make a network request or repeat a simulation. All17 scientific result bodies (cases.json and16NPZfiles) matched a separately staged fresh collection byte for byte. execution.json elapsed timing deliberately excluded from byte equality. Independent checker validates512nodes/all1310720transitions/10240scalarreplays; browsermath checks2621440detectorreadings.

No claim of UrbanSky benchmark reproduction. Its download site failed to load. No source actuator-energy/hardware reproduction. Public README distinguishes frozen saved-result CI from optional source-data collection.
