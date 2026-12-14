# Certification gate ledger

As of 2026-12-03: v0.5 historical research baseline. No production approval. Prior experiments are historical, not an independent audit. This ledger is not a security score.

| Gate | Status |
|---|---|
| Reversible permutation and diffusion bounds | Prior research established |
| Python/Java functional correctness | Prior regression tests passed |
| Empty-message key-binding regression | Prior tests passed; full commitment unproven |
| Differential, linear, integral, boomerang, algebraic analysis | Incomplete |
| Keyed sponge and SIV security reduction | Open |
| Multi-user, misuse, and quantum bounds | Open |
| Machine-level timing, leakage, fault testing | Open |
| Enterprise throughput | Insufficient |
| Independent audit/public evaluation | Not obtained |
| Algorithm recognition and applicable validation | Not obtained |
| Production release | BLOCKED |

References: [NIST CAVP](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program), [NIST CMVP](https://csrc.nist.gov/projects/cryptographic-module-validation-program), [RFC 9771](https://www.rfc-editor.org/rfc/rfc9771.html).

## December candidate evidence · 6 December 2026

Reproduced the historical AEAD suites at 8f401ef in a clean output directory using CPython 3.12.16, NumPy 2.3.5 and OpenJDK 21.0.13.1. The implementation lives in the research/v0.5 directory on main.

| Check | Observed result |
|---|---|
| Python empty-message wrong-key and single-bit envelope mutations | 64 and 544 rejected, respectively |
| Python authenticated round trips, nonce-reuse pairs and obsolete marker | 6 round trips and 16 pairs passed, obsolete marker rejected |
| Java local arithmetic equivalence | 256 S-box inputs and 65,536 field products passed |
| Java AEAD interoperability | All 6 Python envelopes reproduced byte for byte and decrypted correctly, 64 wrong-key mutations rejected |

[Six synthetic reference vectors](research/audits/v05-aead-vectors.tsv) freeze the observed v0.5 wire output for future regression. Columns are key, nonce, associated data, plaintext and envelope, all hex. The test uses public sequential bytes as a fixture key. SHA-256 of the TSV is 54dc915d902bbe8e551850e0bb3ad75aa5df9fb96d1019f4328c3846da2615a8.

Reproduce from the repository root in Bash with NumPy and a JDK installed.

```bash
root=$PWD
src=$root/research/v0.5
out=$(mktemp -d)
cd "$out"
python "$src/review_tests.py" &&
cmp vectors.tsv "$root/research/audits/v05-aead-vectors.tsv" &&
java -m jdk.compiler/com.sun.tools.javac.Main -d . "$src/Vajra.java" "$src/VajraReviewTest.java" &&
java -cp . VajraReviewTest
```

The December 31 milestone is a versioned research delivery and a written release decision. These checks cover functional behavior for short synthetic inputs. Full-round and construction security, machine-level leakage, independent evaluation and validation eligibility remain open. The 256-bit classical and 128-bit quantum targets remain aspirational. Production release is blocked.

## December 12 supplementary evidence

[Review and exact reproduction commands](research/audits/V05_DEC12_REVIEW.md) · [Executed results](research/audits/v05-dec12-results.txt).

| Gate | New evidence / status |
|---|---|
| Functional regression | Historical six frozen vectors reproduced; 15 additional Python/Java boundary vectors matched; targeted negative checks passed. Not exhaustive. |
| Full-round permutation | 2050 inversions passed; 2048 differential samples and four integral samples recorded. Full cryptanalysis remains open. |
| Algebraic analysis | Exact S-box coordinate degrees all 7; full-round algebraic analysis open. |
| Chosen-key commitment | Structural 256-bit output collision ceiling: generic classical birthday work about 2^128, ideal quantum collision query scale about 2^85.33. Incompatible with 256/128-bit commitment targets; ordinary AEAD security distinct and unproven. No full-tag collision observed. |
| Keyed sponge/SIV reduction and quantum | Open; targets aspirational. |
| Machine leakage, performance, independent evaluation and validation | Open; no production release. |

Historical source unchanged. Research-only no-go for production, regardless of December milestone.

## December 14 supplementary evidence

[Stream framing and boomerang review](research/audits/V05_DEC14_STREAM_REVIEW.md): 96 cached/generic stream checks passed on reconstructed permutation; exact S-box BCT histogram recorded. No full AEAD regression or full-round boomerang bound established. All production gates remain blocked.
