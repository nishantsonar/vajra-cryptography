# v0.5 conditional construction bounds — 2026-12-03

Baseline main 86277dc67b0d2bb2fdcf166d97f898570cd7d6ab. Read Python construction, gate ledger, roadmap and prior draft PR #1. No cipher changes.

## Ideal-function game (classical, independent random key halves)
Assume a joint replacement of the keyed sponge interfaces by independent random functions per key, consistent across repeated inputs, with public permutation access included in the replacement advantage epsilon. Distinct domain inputs under Ke give independent binding and stream values in this ideal game. Km and Ke equality must either be excluded by sampling or accounted for (probability 2^-256 for independent uniform halves). This is an assumption, not a proven property of VAJRA.

For qE distinct encryption tuples per key, tag collision probability is at most qE(qE-1)/2^257. Conditioned on no collision, each distinct tag selects fresh independent stream blocks, and repeated identical tuples reveal equality. This gives a privacy argument relative to a deterministic ideal interface leaking lengths and repeated tuple equality, not ordinary randomized IND-CPA under repeated nonce and message. For authenticity use a reject-all verification game for fresh envelopes: a candidate decrypts to a tuple determined by the stream table and received tag; if it equals an already encrypted tuple, acceptance requires the original tag and exact original envelope/AAD. Otherwise its authentication value is uniform in the ideal game before any successful fresh forgery. A union bound over qD attempts gives qD/2^256. This reasoning assumes no side channels, no plaintext release before verification, and excludes replay of an identical envelope/AAD. A full formal game proof remains open. The ideal bounds do not establish chosen-key commitment.

For U independent users, union bound the per-user terms and account for collisions among all 2U key halves, at most (2U)(2U-1)/2^257. The joint replacement advantage epsilon remains unknown; do not infer actual security or operational limits. No quantum claim.

## Exact workload
P calls per encrypt or valid-length decrypt = 3 + floor((117+a+m)/64)+1+ceil(m/64). The 3 counts two key prefixes and one binding. Minimum 5, maximum 33797. Exact arithmetic verified against explicit padding for 16641 length pairs a,m=0..128 in JS tool runtime. No cipher regression executed in this iteration. Reproduce with node research/audits/v05-conditional-cost.cjs (same arithmetic body; console wrapper not executed here).

| qE=qD | collision bound less than | fresh verification bound |
|---|---|---|
| 2^32 | 2^-193 | 2^-224 |
| 2^48 | 2^-161 | 2^-208 |
| 2^64 | 2^-129 | 2^-192 |
| 2^96 | 2^-65 | 2^-160 |
| 2^128 | 2^-1 | 2^-128 |

## Gate ledger supplement
Conditional construction analysis: preliminary argument documented, not a security proof. Joint keyed sponge PRF replacement with public permutation access: OPEN. Full-round cryptanalysis, key commitment, side channels, quantum, independent evaluation and certification: OPEN. No production approval. Prior CI success historical only. Next: prove or falsify the joint replacement assumption, including internal state collisions and key-prefix structure.

References: https://www.rfc-editor.org/rfc/rfc9771.html ; https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program ; https://csrc.nist.gov/projects/cryptographic-module-validation-program .
