"""VAJRA-SIV research candidate v0.5. NOT for real secrets or production.
Uses only the original VAJRA permutation for cryptographic transformations.
Python/NumPy implementation is NOT constant time. No security claim.
"""
import hmac # compare_digest only, NOT HMAC
import secrets
import struct
import numpy as np
from vajra_phase3 import permute

MAGIC = b'VJR\x05'
RATE = 64
KEY_SIZE = 64 # two independent 32-byte keys; not 512-bit security
NONCE_SIZE = 32
TAG_SIZE = 32
MAX_MESSAGE = 1 << 20
MAX_AAD = 1 << 16
OVERHEAD = len(MAGIC) + NONCE_SIZE + TAG_SIZE

class AuthenticationError(ValueError):
    pass

def generate_key():
    return secrets.token_bytes(KEY_SIZE)

def _bytes(x, name, limit):
    if not isinstance(x, bytes):
        raise TypeError(name + ' must be bytes')
    if len(x) > limit:
        raise ValueError(name + ' exceeds research limit')
    return x

def _key(key):
    _bytes(key, 'key', KEY_SIZE)
    if len(key) != KEY_SIZE:
        raise ValueError('expected two independent 32-byte keys')
    return key[:32], key[32:]

def _u64(n):
    return struct.pack('>Q', n)

def _prefix(key):
    # Fixed full rate block containing the 32-byte key, zero remainder.
    s = np.zeros(128, dtype=np.uint8)
    s[:32] = np.frombuffer(key, dtype=np.uint8)
    return permute(s)

def _prf(prefix, data, out_len):
    # Byte-oriented injective 0x80 + zero padding (always a new marker).
    if not 0 <= out_len <= RATE:
        raise ValueError('invalid output length')
    s = prefix.copy()
    padded = data + b'\x80' + b'\x00' * ((-len(data)-1) % RATE)
    for off in range(0, len(padded), RATE):
        s[:RATE] ^= np.frombuffer(padded[off:off+RATE], dtype=np.uint8)
        s = permute(s)
    return bytes(s[:out_len])

def _tag(prefix, enc_prefix, nonce, aad, message):
    binding = _prf(enc_prefix, b'\x03' + MAGIC + nonce, RATE)
    return _prf(prefix, b'\x01' + MAGIC + nonce + binding + _u64(len(aad)) + aad + _u64(len(message)) + message, TAG_SIZE)

def _xor_stream(prefix, tag, data):
    # Each counter input fits exactly one padded rate block. Batch for speed.
    out = bytearray(len(data))
    blocks = (len(data) + RATE - 1) // RATE
    for start in range(0, blocks, 64):
        n = min(64, blocks-start)
        z = np.tile(prefix, (n, 1))
        for j in range(n):
            frame = b'\x02' + MAGIC + tag + _u64(start+j) + b'\x80'
            z[j, :len(frame)] ^= np.frombuffer(frame, dtype=np.uint8)
        stream = permute(z)[:, :RATE].tobytes()
        off = start*RATE
        chunk = data[off:off+n*RATE]
        out[off:off+len(chunk)] = np.bitwise_xor(np.frombuffer(chunk, dtype=np.uint8), np.frombuffer(stream[:len(chunk)], dtype=np.uint8)).tobytes()
    return bytes(out)

def encrypt(key, plaintext, aad=b'', nonce=None):
    km, ke = _key(key)
    _bytes(plaintext, 'plaintext', MAX_MESSAGE)
    _bytes(aad, 'aad', MAX_AAD)
    if nonce is None:
        nonce = secrets.token_bytes(NONCE_SIZE)
    _bytes(nonce, 'nonce', NONCE_SIZE)
    if len(nonce) != NONCE_SIZE:
        raise ValueError('invalid nonce length')
    ep = _prefix(ke)
    t = _tag(_prefix(km), ep, nonce, aad, plaintext)
    return MAGIC + nonce + t + _xor_stream(ep, t, plaintext)

def decrypt(key, envelope, aad=b''):
    km, ke = _key(key)
    _bytes(aad, 'aad', MAX_AAD)
    _bytes(envelope, 'envelope', MAX_MESSAGE+OVERHEAD)
    if len(envelope) < OVERHEAD or envelope[:4] != MAGIC:
        raise AuthenticationError('invalid envelope')
    nonce, tag = envelope[4:36], envelope[36:68]
    ep = _prefix(ke)
    message = _xor_stream(ep, tag, envelope[68:])
    expected = _tag(_prefix(km), ep, nonce, aad, message)
    if not hmac.compare_digest(tag, expected):
        raise AuthenticationError('invalid envelope')
    return message