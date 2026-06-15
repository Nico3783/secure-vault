"""XChaCha20-Poly1305 authenticated encryption service.

Primary encryption algorithm for SecureVault.  Provides authenticated
encryption with associated data (AEAD) with a 24-byte nonce.

Implements the XChaCha20-Poly1305 construction from
draft-irtf-cfrg-xchacha20-poly1305:
  1. HChaCha20(key, nonce[0:16]) → 32-byte subkey
  2. ChaCha20-Poly1305(subkey, 0x00000000 ‖ nonce[16:24]) → encrypt/decrypt
"""

from __future__ import annotations

import logging
import struct

from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

from securevault.constants import XCHACHA20_KEY_BYTES, XCHACHA20_NONCE_BYTES

logger = logging.getLogger(__name__)

# ChaCha20 constants
_CHACHA_CONSTANTS = (0x61707865, 0x3320646e, 0x79622d32, 0x6b206574)

_MASK32 = 0xFFFFFFFF


def _rotl32(v: int, n: int) -> int:
    """32-bit left rotation."""
    return ((v << n) | (v >> (32 - n))) & _MASK32


def _quarter_round(state: list[int], a: int, b: int, c: int, d: int) -> None:
    """ChaCha20 quarter-round operating on four 32-bit words in *state*."""
    state[a] = (state[a] + state[b]) & _MASK32
    state[d] ^= state[a]
    state[d] = _rotl32(state[d], 16)

    state[c] = (state[c] + state[d]) & _MASK32
    state[b] ^= state[c]
    state[b] = _rotl32(state[b], 12)

    state[a] = (state[a] + state[b]) & _MASK32
    state[d] ^= state[a]
    state[d] = _rotl32(state[d], 8)

    state[c] = (state[c] + state[d]) & _MASK32
    state[b] ^= state[c]
    state[b] = _rotl32(state[b], 7)


def _hchacha20_block(key: bytes, nonce: bytes) -> bytes:
    """Derive a 32-byte subkey via HChaCha20.

    Args:
        key: 32-byte key.
        nonce: 16-byte input (first 16 bytes of the XChaCha20 nonce).

    Returns:
        32-byte derived subkey.
    """
    # Unpack key as eight little-endian 32-bit words
    k = list(struct.unpack("<8I", key))
    # Unpack nonce as four little-endian 32-bit words
    n = list(struct.unpack("<4I", nonce))

    state = list(_CHACHA_CONSTANTS) + k + [0, 0] + n

    # 20 rounds = 10 double-rounds
    for _ in range(10):
        # Column rounds
        _quarter_round(state, 0, 4, 8, 12)
        _quarter_round(state, 1, 5, 9, 13)
        _quarter_round(state, 2, 6, 10, 14)
        _quarter_round(state, 3, 7, 11, 15)
        # Diagonal rounds
        _quarter_round(state, 0, 5, 10, 15)
        _quarter_round(state, 1, 6, 11, 12)
        _quarter_round(state, 2, 7, 8, 13)
        _quarter_round(state, 3, 4, 9, 14)

    # HChaCha20 output: words 0,1,2,3,5,6,7,8
    output_words = [state[0], state[1], state[2], state[3],
                    state[5], state[6], state[7], state[8]]
    return struct.pack("<8I", *output_words)


class XChaCha20Service:
    """Encrypt and decrypt using XChaCha20-Poly1305."""

    @staticmethod
    def encrypt(key: bytes, plaintext: bytes, nonce: bytes, aad: bytes | None = None) -> bytes:
        """Encrypt *plaintext* and return ``nonce || ciphertext || tag``.

        Args:
            key: 32-byte encryption key.
            plaintext: Data to encrypt.
            nonce: 24-byte nonce (must be unique per key).
            aad: Optional additional authenticated data.

        Returns:
            Concatenated ``nonce + ciphertext + tag``.
        """
        if len(key) != XCHACHA20_KEY_BYTES:
            raise ValueError(f"Key must be {XCHACHA20_KEY_BYTES} bytes")
        if len(nonce) != XCHACHA20_NONCE_BYTES:
            raise ValueError(f"Nonce must be {XCHACHA20_NONCE_BYTES} bytes")

        subkey = _hchacha20_block(key, nonce[:16])
        # Pad remaining 8 bytes of nonce into 12-byte ChaCha20-Poly1305 nonce
        chacha_nonce = b"\x00\x00\x00\x00" + nonce[16:]

        cipher = ChaCha20Poly1305(subkey)
        ciphertext = cipher.encrypt(chacha_nonce, plaintext, aad)
        logger.debug("XChaCha20-Poly1305 encrypted %d bytes", len(plaintext))
        return nonce + ciphertext

    @staticmethod
    def decrypt(key: bytes, data: bytes, aad: bytes | None = None) -> bytes:
        """Decrypt ``nonce || ciphertext || tag`` and return plaintext.

        Raises ``cryptography.exceptions.InvalidTag`` on tampered data.
        """
        if len(key) != XCHACHA20_KEY_BYTES:
            raise ValueError(f"Key must be {XCHACHA20_KEY_BYTES} bytes")
        if len(data) < XCHACHA20_NONCE_BYTES + 16:
            raise ValueError("Data too short — must contain nonce + tag + ciphertext")

        nonce = data[:XCHACHA20_NONCE_BYTES]
        ciphertext = data[XCHACHA20_NONCE_BYTES:]

        subkey = _hchacha20_block(key, nonce[:16])
        chacha_nonce = b"\x00\x00\x00\x00" + nonce[16:]

        cipher = ChaCha20Poly1305(subkey)
        plaintext = cipher.decrypt(chacha_nonce, ciphertext, aad)
        logger.debug("XChaCha20-Poly1305 decrypted %d bytes", len(plaintext))
        return plaintext
