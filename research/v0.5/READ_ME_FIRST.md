# VAJRA-SIV-1024 v0.5 — certification readiness research addendum

**NOT APPROVED FOR PRODUCTION. No certification or application for certification has been obtained or filed.**

## Design delta (normative for this experiment)
Retain the v0.4 permutation, key sizes, rate, capacity, tag size, framing, bounds on input lengths and XOR stream procedure. Set magic/version to hex 56 4A 52 05. For each nonce N, compute internal binding B = F(Ke, 03 || magic || N, 64) with the v0.4 keyed sponge and its usual padding. The tag becomes F(Km, 01 || magic || N || B || u64(len(A)) || A || u64(len(M)) || M, 32). Encryption stream inputs remain 02 || magic || tag || u64(i), with the new magic. Do not publish B. Encryption and decryption must both compute B. The wire overhead remains 68 bytes; v0.4 ciphertexts are incompatible. The v0.4 specification is included as BASELINE_SPECIFICATION.md; this delta supersedes its version and tag calculation only. Java no longer supports the unsafeFast property; magic is private. Python remains table-based and not constant time.

## Finding and evidence
The empty message of v0.4 produces no encryption stream and authenticates independently of Ke. Hence arbitrary encryption-half keys under the same Km decrypt an empty envelope. The baseline test reproduced all 32 one-byte modifications. v0.5 tests rejected all 64 single-byte key changes in each language, 544 bit flips of one empty envelope in Python, 16 nonce reuse pairs did not reproduce XOR cancellation, and six shared local vectors matched. Java 21 arithmetic equivalence checks passed for 256 S-box values and 65536 multiplication pairs. The actual v0.4 envelope was rejected. These are regression tests, not general cryptanalysis, certification evidence accepted by an authority, or proofs. The new mode adds two permutation evaluations for key binding and the additional 64 bytes of MAC input. No new benchmark was run. All other v0.4 limitations remain.

## Security limitations
The new key-binding function is an experimental design choice. Full key commitment, multi-user security, PRF security, tag unforgeability, quantum resistance and related-key security are unproven. In an ideal independent-function model the 256-bit tag allows a generic birthday search across attacker-chosen keys/frames on the order of 2^128 evaluations for collisions; a 512-bit internal binding does not make commitment 512-bit strong. The prior two-round integral distinguisher, nonlinear-layer limitations and high cost remain. No constant-time machine-code verification, independent review, full regression suite for v0.5, native Rust implementation, secure lifecycle implementation, fuzzing campaign or regulatory assessment has been completed. The Java change is source-level only. Keep synthetic data only.

## Reproduce
Python 3 + NumPy: `python review_tests.py`. Java 21: `javac Vajra.java VajraReviewTest.java && java VajraReviewTest`. Run from this directory. Raw outputs and locally generated test vectors are included. For the original baseline reproduction use the separate v0.4 research archive with the same key bytes 0..63, nonce bytes 0..31, AAD ASCII audit, and empty plaintext; change one byte at a time in indices 32..63 by XOR 1. The current package does not contain the original runnable v0.4 mode.

## External approval gates
1. Complete security definitions and independent mathematical evaluation; quantify query limits and full-round security margin. Address nonlinear-layer shortcomings and evaluate key binding and quantum models.
2. Reproducible implementation security and performance evaluation; define module boundary, supported platforms and key lifecycle. Full regression and independent review.
3. Publish a stable public research specification and seek academic feedback (e.g. IACR ePrint, conferences); publication is not validation.
4. Seek applicable recognized standardization route. NIST CAVP generally cannot validate custom/non-approved algorithms; NIST selects new algorithms through public competitions. Do not assume a suitable call is open or acceptance is assured.
5. Once eligible, contract an accredited CST lab for formal algorithm testing and module testing; authority review and validation listing are external gates. No lab engaged and no contract or application submitted. FIPS validation is not universal banking or global deployment permission.

## Sources
- https://csrc.nist.gov/faq (CAVP Q3, CMVP Q4)
- https://csrc.nist.gov/pubs/sp/800/140/c/r2/final
- https://csrc.nist.gov/projects/cryptographic-module-validation-program/faqs
- https://csrc.nist.gov/projects/testing-laboratories
- https://www.rfc-editor.org/rfc/rfc9771.html#section-4.3.3
- https://csrc.nist.gov/projects/lightweight-cryptography