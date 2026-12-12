# VAJRA-SIV v0.5 research review — 2026-12-12

Baseline main: 7b09de16b976d3862b30bbf774088bd885783f47. All five earlier research PRs are merged. Baseline is the directory research/v0.5 on main, not a separate branch. The historical implementation and wire format are unchanged.

## Construction finding: chosen-key commitment ceiling

Fix N and A to public constants and M to empty. The v0.5 envelope is MAGIC || N || T(K,N,A,empty). Its only variable output is 256-bit T, even though the complete key is 512 bits. Hence the map from all 512-bit keys to envelopes cannot be injective. A collision for distinct chosen keys is a CMT-1 witness, and hence also a CMT-4 witness; see RFC 9771 sections 4.3.2–4.3.3. The binding PRF does not enlarge the externally visible tag.

For independent uniformly sampled keys in the ideal uniform-tag model, q distinct keys have collision probability 1-product(i=0..q-1)(1-i/2^256), approximately 1-exp(-q(q-1)/2^257). About sqrt(2 ln 2)*2^128 evaluations reaches 50% probability. Real nonuniform outputs can only increase the collision probability for iid keys, apart from the negligible chance of drawing the same key twice at this scale. This is a generic birthday ceiling, not an observed full-tag collision, and not a claim of a concrete attack on ordinary secret-key confidentiality or authenticity. Quantum black-box collision finding in the ideal regular-function model scales as approximately 2^(256/3) queries (85.33 bits) with substantial coherent computation/storage assumptions; not a cost estimate for real hardware or proven VAJRA-specific quantum attack.

If the proposed 256-bit classical / 128-bit quantum targets are intended to cover chosen-key commitment, v0.5's tag format cannot support those targets. A generic collision-resistant commitment would need at least 512 output bits for 256-bit classical query work (and at least 384 for 128-bit quantum query work in that model), plus a proven construction. Do not simply lengthen a tag and assume a proof. Separate confidentiality, integrity and commitment targets; if a redesigned wire format is necessary, assign a new version. No primitive or existing cipher changes in this PR.

## New executed tests

Synthetic public key, nonce and deterministic PRNG seed only. CPython 3.12.16, NumPy 2.3.5, OpenJDK 21.0.13.1. Results in v05-dec12-results.txt. Historical regression passed with exact frozen TSV match. New tests extend previous four-round integral samples to 32 rounds and prior two-background 8-round avalanche samples to 32 rounds; also compute exact S-box ANF degree using the Mobius transform. Full-round average Hamming distance and sampled integral observations are not attack bounds; all full-round differential/linear/integral/boomerang/algebraic security gates remain open. Degree 7 per S-box coordinate is exact; a naive composition bound saturates quickly and is not a meaningful full-round security proof. The independent language implementations pass 15 additional boundary vectors, including 4095/4096/4097-byte payloads; maximum allowed message/AAD, exhaustive malformed inputs and constant-time machine code remain untested. Java uses the JDK compiler module because the javac launcher was unavailable (first attempt exited 127; recovered successfully).

Reproduce from repository root using Bash:
```bash
root=$PWD
src=$root/research/v0.5
audit=$root/research/audits
out=$(mktemp -d)
cd "$out"
python "$src/review_tests.py"
cmp vectors.tsv "$audit/v05-aead-vectors.tsv"
java -m jdk.compiler/com.sun.tools.javac.Main -d . "$src/Vajra.java" "$src/VajraReviewTest.java"
java -cp . VajraReviewTest
python "$audit/v05-dec12-regression.py"
sha256sum boundary-vectors.tsv
java -m jdk.compiler/com.sun.tools.javac.Main -d . "$src/Vajra.java" "$audit/VajraBoundaryReview.java"
java -cp . VajraBoundaryReview
```
Expected boundary-vector SHA-256: ae4ecf31adcd97e3f95615b15660a8071576b1ae892c34324d79bbf79abcfbf3. This checksum is an artifact fingerprint only, not part of VAJRA.

## External validation

CAVP tests approved algorithms, not arbitrary unpublished designs; an accredited CST lab is required for production validation testing. CMVP validates specific modules, and its November 20, 2026 management manual and NVLAP accreditation/fee page define a separate process. No applicable public submission window or VAJRA algorithm recognition was verified in this review. No external submission, contact or expenditure. Independent evaluation and recognized algorithm pathway remain release blockers. A December research candidate must be explicitly marked research only; otherwise issue a no-go decision.

References:
- https://www.rfc-editor.org/rfc/rfc9771.html#section-4.3.3
- https://arxiv.org/abs/quant-ph/9705002 (Brassard, Hoyer, Tapp, collision query algorithm)
- https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program
- https://csrc.nist.gov/projects/cryptographic-module-validation-program/cmvp-fips-140-3-management-manual
- https://csrc.nist.gov/projects/cryptographic-module-validation-program/cst-lab-accreditation-and-fees

Next: settle security-target scope and prepare alternative commitment framing analysis; derive a concrete joint keyed-sponge PRF bound or identify a counterexample; expand long-message interop and realistic performance/side-channel characterization. No production approval.
