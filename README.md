# Lightward

A saved-case review desk for a four-detector solar-panel controller. The study asks what bounded detector-gain error changes about stopping. It builds on Jeremy Klotz and Shree K. Nayar, *Minimal Sensing for Orienting a Solar Panel*, Solar Energy300(2025),113833, DOI[10.1016/j.solener.2025.113833](https://doi.org/10.1016/j.solener.2025.113833).

[Open the desk](https://harsh23kashyap.github.io/solar-gain-stop/).

Sixteen real Poly Haven HDR maps were selected by a frozen hash rule: eight outdoor urban and eight indoor. The first CPU collection has2048paired cases. At the primary±5%gain setting, thresholding reduces mean angular travel69.67vs452.50degrees while terminal irradiance falls0.176897percentage points (paired scene-bootstrap95%interval−0.372024..−0.038955pp).207cases improve,305worsen. **The interval rule and an ordinary normalized deadband have identical decisions and trajectories. No incremental improvement over that control.** The raw fixed-budget comparator has no stopping deadband; the paper's prototype already uses one.

This is an external numerical diagnostic, **not an UrbanSky benchmark reproduction**, physical panel experiment, motor-energy estimate or new algorithm. The UrbanSky download page did not load during acquisition. Small differences may depend on downsampling/interpolation. No affiliation or endorsement implied.

The application lets you choose a scene, error bound, mismatch pattern and starting direction; replay both saved paths; inspect detector intervals; read every saved iteration; and export the exact checked case with a local review note. Research details are in [PROTOCOL.md](PROTOCOL.md), [FINDINGS.md](FINDINGS.md), [ANALYSIS.md](ANALYSIS.md) and [REPRODUCTION.md](REPRODUCTION.md).

## Offline saved-result checks

With Python3.14 and numpy2.5.5, run `python scripts/check_saved.py`, then `node research/check_projection.mjs`. These verify saved scientific hashes, all2048case projections, means/bootstrap and browser numerical decisions. They do not reacquire source HDRs or rerun the physical/numerical experiment. The separate first independent checker validates512directintegrationnodes,1310720savedtransitions and10240scalarreplaytransitions; implementation consistency does not establish physical fidelity.

For a fresh collection follow REPRODUCTION.md in a separate directory. Source acquisition verifies original frozen SHA256s in DATA_SOURCES.json. The original16HDRassets are CC0 and reacquirable from their listed URLs. No original paper PDF or unlicensed upstream code is distributed. All first saved cases and16NPZtrajectory files remain sealed. The local fresh repeat matched those17bodies byte for byte.

## Website

Run `python -m http.server 8000 --directory site` and open localhost. The website has no build dependency or live API/model service. Pages publishes an explicit runtime allowlist after the offline checks. The public repo is a fresh curated history; private correspondence and audit material are excluded.

## Attribution and limits

Poly Haven asset authors and URLs are retained in DATA_SOURCES.json/cohort.json; assets are [CC0](https://polyhaven.com/license). New code is MIT; existing source paper and source project remain their authors' work. Field numbers are RGB-sum relative irradiance, not calibrated W/m². Static lighting, ideal cosine response, full-sphere unoccluded motion and constructed gain patterns are assumptions. Native QA covered scene/parameter controls, saved notes/export, editor recovery, fault recovery, keyboard entry, phone/tablet and200%text. Spoken screen-reader use, OS reduced-motion emulation, full editor formatting and every color state remain manual gaps. No complete accessibility certification is claimed.
