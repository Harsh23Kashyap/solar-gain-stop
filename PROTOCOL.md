# Solar gain / a bounded external diagnostic

Frozen before downloading/scoring the selected HDR maps. This is an independent equation-based reimplementation and extension of Klotz and Nayar, Minimal Sensing for Orienting a Solar Panel (Solar Energy 2025; arXiv2504.10765v2). It is NOT a reproduction of the inaccessible 1067-scene UrbanSky benchmark, city rendering experiment or hardware trials. No source code is copied from the unlicensed upstream repository.

## Question
When four tilted detectors have bounded multiplicative gain mismatch, how much terminal irradiance and motion are exchanged by an uncertainty-aware stopping rule? Does that rule add anything beyond an ordinary normalized deadband?

## Cohort and resource limits
Sixteen real Poly Haven HDR environments: eight outdoor urban and eight indoor, selected by the immutable cohort.json hash rule from one saved API catalog. No performance-based scene replacement. Acquire each selected 1K HDR through its API file manifest, preserving URLs, hashes, authors and license; if acquisition fails retain failure and report incomplete, not a substitute scene. CC0 assets; source maps are not pyranometer-calibrated, so all irradiance metrics are scene-relative, not watts or battery life. CPU only, <=512MB input download, one first scored collection. Preflight only analytic fixtures; never inspect selected-scene method outcomes before runner/cohort/protocol commit.

## Numerical model
Paper Eq2: sum radiance * max(n dot s,0) * solid angle, RGB channels summed as in the source simulation. Downsample 1024x512 HDR to64x32 using nonoverlapping area averages, retain full sphere. Pixel-center directions with sin(theta) quadrature. Tabulate panel irradiance at2degree polar/azimuth spacing, periodic bilinear interpolation for queries. Four detector normals at45degrees from panel along +/-two tangent axes. Panel orientations are unconstrained on sphere as in source optimization; initial orientations only upper hemisphere. No occlusion by own hardware, spectrum, time-varying scene, motor or measured noise model. Step2degrees sequentially about current tangent axes, max160iterations. Stop an axis independently when its criterion fails. A zero-motion iteration terminates. Raw zero differential does not move (intentional improvement over upstream np.sign(0) taking a positive rotation); not exact source-run equivalence.

Eight equal-area deterministic hemisphere starts: z=(j+.5)/8, azimuth=j*goldenangle. Gain halfwidth g in{0,.02,.05,.10}; four fixed mismatch sign patterns(++--,+-+-,+--+,-++-), each actual gain1+sign*g. These are constructed stress cases, not sampled device tolerances. 16*8*4*4=2048 paired cases. Primary g=.05,512cases. Secondary all other g; no selective primary switching.

## Arms
1 Raw45: sign of measured opposing difference, zero threshold.
2 Normalized45: sign only if abs(p_plus-p_minus)>g*(p_plus+p_minus), with1e-12 scene-normalized numerical boundary margin.
3 Interval45: infer true detector reading interval[p/(1+g),p/(1-g)]; move only if opposing intervals are strictly ordered by the same1e-12 algebraic margin. The predicates are proven equivalent after multiplying positive denominators; implement independently. Any disagreement is a validation failure, not a scientific gain.
4 Corrected45: divide by exact constructed gains then use raw rule; privileged calibration control, not deployable without those gains.
Also fixed-up no-motion and best2degree-grid orientation references.

## Metrics / analysis
Primary paired scene-average terminal irradiance fraction of grid maximum, interval minus raw. Report sign counts and95% paired scene bootstrap percentile interval (10000resamples seed20261217). Equal scene weighting, not treating starts/patterns as independent sampled environments. Report per-scene/stratum and motion steps and exhaustion for all arms; terminal irradiance is not integrated energy. Total angular path is summed great-circle angular distance, not motor joules. Show worst losses and gain-free case costs. Interval/normalized equality is a registered strong-control result and expected identity; no novelty claim. No population guarantee from16 selected maps. Gains-in-bounds imply correct ordering of the two true detector readings, NOT guaranteed panel energy improvement: detector blur can shift maxima, finite steps overshoot, and no universal unimodality proof is supplied here.

## Validation / application
Before science: exact single-direction and uniform-radiance fixtures, periodic interpolation and sign-bound tests. After collection: independent scalar integration against saved field at32 hash-selected nodes per scene; independently replay at least one hash-selected primary case per scene using scalar interpolation/rotations, verify every saved trajectory transition and decisions; independently derive paired metrics/bootstrap. Fresh repeat only after preserving first outputs, never to tune. Record all tolerances/failures. Application: scene/initial/gain/pattern review, paired path plot, gain-interval sensor explanation, cost/result charts, exact saved-case JSON export and notes. No fabricated live hardware control.
