# Security review — research release v0.4

## Evidence

- Reproduced S-box DU 4, nonlinearity 110, boomerang uniformity 10, all component degrees 7. This fails previous NL >=112 and BU <=6 targets. Novelty not established. Previous independent S-box trials failed. Keep baseline rather than misrepresent an inversion-equivalent mapping as new.
- Rechecked both matrix inverse products and prior 32-round permutation KAT. Branch 129 by Cauchy theorem; at least 129 active S-boxes over two consecutive rounds. Do not multiply transition probabilities without the required independence model.
- Forward two-round integral distinguisher reproduced at four positions. New inverse-direction distinguisher: choose inputs M(s) for a family s varying one byte. In the first inverse round, M^-1 removes that affine mixing, inverse substitution preserves the one-byte active family. In the second inverse round M^-1 spreads it via nonzero coefficients; each output byte ranges over all values and inverse substitution preserves balance. XOR of all 256 outputs is zero. No full-round key recovery or forgery shown. Three/four-round tests did not retain this specific zero-XOR property, not evidence of general resistance.
- Constant vectors have binary row rank 32. This is not proof against symmetries or invariant subspaces; public xorshift structure remains unanalysed.
- The former XOR cancellation attack under nonce reuse is addressed by making the stream dependent on a message-derived tag rather than just the nonce. 64 tested pairs did not reproduce it; equal tuples intentionally repeat. Tag collisions and PRF failure remain possible. Misuse resistance is a design goal, not proven.
- Tests: 64 random round trips, 6 local KATs, 763 negative checks (568 envelope bit flips, 71 truncations, 64 wrong-key changes, 56 AAD bit flips, 4 other invalid inputs); 128 random malformed/forged envelopes, 16 concurrent cases, 8 validation cases. Java both modes match the six Python vectors and reject six mutations each; arithmetic equivalence checked exhaustively on 256 S-box values and 65,536 GF products. These are not independent cryptanalysis or a fuzzing campaign.
- Java default permutation replaces secret-indexed table operations with fixed-loop arithmetic; no proof of machine-code constant time, no dudect measurements, no fault or power analysis, no secure memory-erasure guarantee. Python and Java unsafeFast use secret-indexed tables. Java GC may leave copies; Python immutable byte objects cannot be securely erased.

## Performance

See raw results for actual medians. Python and Java were tested on small payloads only, no JMH, no production load test, no fair AES comparison. Dense 128x128 matrix requires 524,288 field multiplications per permutation. Two-pass mode has approximately two permutations per 64-byte message block, plus framing/key initialization; throughput is a major blocker. Max lengths are not performance-tested. Do not reduce rounds simply to improve benchmarks.

## Quantum and AI

Idealized Grover search over a 256-bit component key costs order 2^128 oracle iterations, not a measured security level. 64-byte key is not a 512-bit security claim. No quantum circuit/resource estimate or quantum chosen-query security proof. AI-assisted review in this session found structural issues but cannot establish resistance to AI or human adversaries. Full-round differential/linear hulls, integral extensions, algebraic/SAT/MILP, invariant subspaces, rotational and multi-user attacks remain unresolved. Key commitment is not established. No claim of IND-CPA/INT-CTXT security. No Rust compiler was available; no Rust implementation was delivered. No independent cryptographer has reviewed this design.

## Release gate

NOT APPROVED FOR PRODUCTION. Publish as a clearly labelled research candidate only; require independent mathematical review, a defensible concrete security reduction and usage bounds, stronger nonlinear component analysis, cryptanalysis of full-round permutation and mode, independently audited native implementation, timing/fault/leakage testing, reproducible optimized benchmarks and applicable compliance validation. No KMS, networking, password KDF, public-key cryptography or streaming added. No final secure cipher can be certified by this session.

## References

- RFC 5297, synthetic-IV methodology (not an implementation dependency): https://www.rfc-editor.org/rfc/rfc5297.html
- RFC 8452, nonce misuse limitations: https://www.rfc-editor.org/rfc/rfc8452.html
- NIST keyed sponge research: https://csrc.nist.gov/pubs/conference/2012/03/22/a-keyed-sponge-construction-with-pseudorandomness/final
- NIST statistical testing caveat: https://www.nist.gov/publications/statistical-test-suite-random-and-pseudorandom-number-generators-cryptographic
- NIST public cryptographic evaluation: https://csrc.nist.gov/pubs/ir/8454/final
- NIST PQC FAQ: https://csrc.nist.gov/projects/post-quantum-cryptography/faqs
- OWASP cryptographic storage: https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html
- Intel timing guidance: https://www.intel.com/content/www/us/en/developer/articles/technical/software-security-guidance/secure-coding/mitigate-timing-side-channel-crypto-implementation.html