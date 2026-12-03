# VAJRA-SIV-1024 v0.4 — normative research specification

## Primitive P

State = 128 bytes, indices 0..127. Field GF(2^8) defined by irreducible polynomial 0x11D. Addition = XOR. S-box V(x) = inverse(T(x)) XOR 3, with inverse(0)=0 and T swapping 6 and 7. Generate the public permutation of 0..255 using Fisher-Yates, descending i from 255 to 1; j = unsigned next() modulo (i+1), starting seed 0x56414A52. next uses xorshift32 (left 13, right 17 unsigned, left 5, truncating at 32 bits). Let resulting array p; M[i,j] = inverse(p[i] XOR p[128+j]). C_r: generate 32 successive next() words per round from independent public seed 0x434F4E53, serialize each word little-endian. Generate 32 rounds without reseeding. R_r(s) = M V(s XOR C_r), column-vector convention. P = R_31 composed through R_0. Inversion reverses round order and applies V^-1(M^-1 s) XOR C_r. All constants are public. Xorshift is not used for keys or nonces.

## Parameters

Rate = 64 bytes, capacity = 64 bytes; key = 64 bytes composed of independently uniform 32-byte K_m and K_e; nonce and tag = 32 bytes each. Version/magic = bytes 56 4A 52 04. Inputs bytes only; message <= 2^20 bytes, associated data <= 2^16 bytes. These are resource caps, not cryptographic usage limits. Key generation and default nonces use system cryptographic randomness. Explicit nonce permitted for experiments; generate fresh random nonces ordinarily. Two independent keys are used to avoid an unreviewed KDF. Combined key length does not imply 512-bit security.

## Keyed sponge F(K,D,l)

1. State = P(K || 96 zero bytes).
2. Pad D by appending 0x80 then the minimum number of zero bytes required for a multiple of 64 bytes. Always append marker, including at exact block boundaries.
3. For each padded block B in order, XOR B into bytes 0..63 of state, then apply P.
4. Output first l bytes (l <= 64). No extra permutation.

## Encrypt

u64(x) is unsigned 64-bit big-endian. Concatenation is ||.
T = F(K_m, 01 || magic || N || u64(len(A)) || A || u64(len(Msg)) || Msg, 32).
For each zero-based block i of Msg, Z_i = F(K_e, 02 || magic || T || u64(i), 64).
Ciphertext C = Msg XOR concatenated Z_i, truncated to message length. Empty message has no stream blocks. Envelope = magic || N || T || C. Overhead = 68 bytes. AAD is supplied separately, not serialized in the envelope. Plaintext length is visible. The same exact (key, nonce, AAD, message) produces the same envelope.

## Decrypt

Reject invalid length/version. Parse N, T, C. Recover tentative Msg with the same stream procedure. Recompute T over N, AAD and tentative Msg. Compare all tag bytes using the provided comparison function. Return Msg only on success; otherwise reject. No authenticated streaming; buffer the complete message. Callers must not mutate Java input buffers during a call. Replay protection and tenant/key policy are outside this construction.

## Conditional arguments

Every Cauchy square minor is nonsingular because generating sets are disjoint. Thus M is invertible and the byte branch number is 129. V is a bijection, so each R and P are bijective. XORing a keystream twice recovers the message; recomputed tag agrees for unchanged inputs. Length encoding and 0x80 padding make framing injective. This proves correctness, not secrecy.

If F with independent keys behaves as independent ideal random functions, differing authentication frames have independent uniform tags, and distinct tag/counter pairs have independent stream outputs. The chance of a tag collision among q distinct frames is bounded by q(q-1)/2^257 in that ideal model; blind forgery guesses have a 2^-256 per-attempt baseline. Identical frames intentionally repeat. These are conditional ideal-function calculations, not a concrete reduction or an established bound for VAJRA. F is not proved to be a PRF; the fixed public permutation is not proved to behave randomly. Generic capacity terms cannot substitute for a proof.