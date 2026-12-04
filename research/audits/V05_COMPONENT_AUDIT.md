# v0.5 component audit — 2026-12-03

Source: research/v0.5/vajra_phase3.py blob 936d77b167e59b3d01cc2f472dc60b66d670297a and vajra_phase2.py on main. Independent JavaScript reconstruction executed in a JS runtime; equivalent script preserved as v05-component-audit.cjs (reproduce with node research/audits/v05-component-audit.cjs). Exact committed file and full cipher suite not executed in this iteration.

Measured: 256 distinct S-box outputs; differential uniformity 4; maximum absolute Walsh coefficient 36; nonlinearity 110; boomerang uniformity 10; 256 distinct partition entries; 66,064,384 nonzero 2x2 minors (all). DDT covers 255*256 input pairs; Walsh and BCT each cover 255*255 nontrivial mask pairs.

Cauchy theorem: entries 1/(x_i+y_j) over GF(256), disjoint distinct partitions, imply every square minor is nonzero by the Cauchy determinant identity. Therefore byte branch number 129 (upper bound attained by a single active input byte). This is a mathematical argument, not exhaustive enumeration of higher minors. Across 32 rounds, 16 disjoint adjacent pairs imply at least 2064 active S-boxes for a nonzero characteristic. Fixed public constants do not justify multiplying transition probabilities as if rounds were independently keyed. Nonlinearity 110 differs from the ideal inverse S-box value 112; do not assume the latter. Boomerang uniformity 10 is local only.

## Gate ledger supplement
- Component DDT/LAT/BCT: independently reconstructed and enumerated, pending review.
- Diffusion: all 2x2 minors tested, higher minors justified by Cauchy identity.
- Full-round differential/linear/boomerang security: open.
- Keyed sponge/SIV reduction, side channels, independent audit, standardization: open.
- Production release: blocked. No algorithm changes.

References: https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program ; https://csrc.nist.gov/projects/cryptographic-module-validation-program ; https://www.rfc-editor.org/rfc/rfc9771.html
