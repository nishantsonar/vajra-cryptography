# v0.5 integral reproduction — 2026-12-04

Source blobs: phase3 936d77b167e59b3d01cc2f472dc60b66d670297a; phase2 c996fa56101f4c8461d36e8a1375c40758617836.

Run `node research/audits/v05-integral-reproduction.cjs`. Equivalent function executed in V8 before commit; exact committed file not executed via Node.

Results:
```json
{
  "results": [
    {
      "pos": 0,
      "weights": [
        0,
        0,
        128,
        128
      ]
    },
    {
      "pos": 1,
      "weights": [
        0,
        0,
        128,
        128
      ]
    },
    {
      "pos": 63,
      "weights": [
        0,
        0,
        126,
        128
      ]
    },
    {
      "pos": 127,
      "weights": [
        0,
        0,
        128,
        126
      ]
    }
  ],
  "kat": "632a8affd044c81bb3ae2d4d813487be31a1c9fe72c32712be9b8764ec33315938c4e5698483c17c1a1596e30b8c65608fe6e3222477feac8e051519239ca77074068a6b8eb16ae95858e5c8351371b26c2052125364399bab55c6b962cff2f96ce19fea12496f0c07e8165f5889796069d5838fc3e0687d763cc04430282bd2",
  "roundEvaluations": 4128
}
```

Two-round balance follows because after the first round each byte is a bijective function of the varying byte (all matrix coefficients nonzero); the next S-box preserves balance and linear diffusion preserves zero XOR. Four deterministic backgrounds only; no full-round integral claim. KAT generated but historical JSON retrieval returned 404, so not independently matched. Full cipher regression and CI not run. Gate ledger supplement: reduced-round integral reproduction passed (8 balance assertions); full-round integral, algebraic, security reduction and production release remain open/blocked. No primitive changes.

References: https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program ; https://csrc.nist.gov/projects/cryptographic-module-validation-program
