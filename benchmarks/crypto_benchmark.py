"""Cryptographic performance benchmarks for SecureVault.

Run with:
    PYTHONPATH=src .venv/bin/python benchmarks/crypto_benchmark.py

Results are printed to stdout and saved to reports/benchmark_results.json.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

# Ensure src is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from securevault.crypto.xchacha20.xchacha_service import XChaCha20Service
from securevault.crypto.argon2.argon2_service import Argon2Service
from securevault.crypto.random.csprng import CSPRNG
from securevault.constants import (
    XCHACHA20_KEY_BYTES,
    XCHACHA20_NONCE_BYTES,
    ARGON2_SALT_BYTES,
)


def benchmark_xchacha20(iterations: int = 1000) -> dict:
    """Benchmark XChaCha20-Poly1305 encrypt/decrypt."""
    key = os.urandom(XCHACHA20_KEY_BYTES)
    plaintext = b"A" * 1024  # 1 KB

    # Encrypt benchmark
    encrypt_times = []
    for _ in range(iterations):
        nonce = os.urandom(XCHACHA20_NONCE_BYTES)
        t0 = time.perf_counter()
        ct = XChaCha20Service.encrypt(key, plaintext, nonce)
        encrypt_times.append(time.perf_counter() - t0)

    # Decrypt benchmark (use last ciphertext)
    decrypt_times = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        XChaCha20Service.decrypt(key, ct)
        decrypt_times.append(time.perf_counter() - t0)

    avg_enc = sum(encrypt_times) / len(encrypt_times)
    avg_dec = sum(decrypt_times) / len(decrypt_times)
    throughput_enc = 1024 / avg_enc / 1024 / 1024  # GB/s
    throughput_dec = 1024 / avg_dec / 1024 / 1024

    return {
        "algorithm": "XChaCha20-Poly1305",
        "plaintext_size_bytes": 1024,
        "iterations": iterations,
        "encrypt_avg_ms": round(avg_enc * 1000, 3),
        "decrypt_avg_ms": round(avg_dec * 1000, 3),
        "encrypt_throughput_gbps": round(throughput_enc, 2),
        "decrypt_throughput_gbps": round(throughput_dec, 2),
        "encrypt_p95_ms": round(sorted(encrypt_times)[int(iterations * 0.95)] * 1000, 3),
        "decrypt_p95_ms": round(sorted(decrypt_times)[int(iterations * 0.95)] * 1000, 3),
    }


def benchmark_argon2(iterations: int = 10) -> dict:
    """Benchmark Argon2id key derivation."""
    service = Argon2Service()
    password = "benchmark-master-password-2024"
    salt = os.urandom(ARGON2_SALT_BYTES)

    times = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        service.derive_key(password, salt)
        times.append(time.perf_counter() - t0)

    avg = sum(times) / len(times)
    return {
        "algorithm": "Argon2id",
        "memory_cost_kib": service.params.memory_cost,
        "time_cost": service.params.time_cost,
        "parallelism": service.params.parallelism,
        "key_length_bytes": service.params.key_length,
        "iterations": iterations,
        "avg_ms": round(avg * 1000, 1),
        "min_ms": round(min(times) * 1000, 1),
        "max_ms": round(max(times) * 1000, 1),
    }


def benchmark_csprng(iterations: int = 10000) -> dict:
    """Benchmark CSPRNG token generation."""
    times_32 = []
    times_1024 = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        CSPRNG.token_bytes(32)
        times_32.append(time.perf_counter() - t0)

        t0 = time.perf_counter()
        CSPRNG.token_bytes(1024)
        times_1024.append(time.perf_counter() - t0)

    return {
        "algorithm": "CSPRNG (os.urandom)",
        "iterations": iterations,
        "token_32_bytes_avg_us": round(sum(times_32) / len(times_32) * 1_000_000, 2),
        "token_1024_bytes_avg_us": round(sum(times_1024) / len(times_1024) * 1_000_000, 2),
    }


def main() -> None:
    print("=" * 60)
    print("SecureVault Cryptographic Benchmarks")
    print("=" * 60)

    print("\n[1/3] XChaCha20-Poly1305 (1 KB, 1000 iterations)...")
    xchacha = benchmark_xchacha20()
    print(f"  Encrypt: {xchacha['encrypt_avg_ms']} ms avg, "
          f"{xchacha['encrypt_throughput_gbps']} GB/s")
    print(f"  Decrypt: {xchacha['decrypt_avg_ms']} ms avg, "
          f"{xchacha['decrypt_throughput_gbps']} GB/s")
    print(f"  P95:     enc={xchacha['encrypt_p95_ms']} ms, "
          f"dec={xchacha['decrypt_p95_ms']} ms")

    print("\n[2/3] Argon2id Key Derivation (10 iterations)...")
    argon2 = benchmark_argon2()
    print(f"  Average: {argon2['avg_ms']} ms")
    print(f"  Range:   {argon2['min_ms']} – {argon2['max_ms']} ms")
    print(f"  Params:  {argon2['memory_cost_kib']} KiB mem, "
          f"{argon2['time_cost']} iter, p={argon2['parallelism']}")

    print("\n[3/3] CSPRNG (10,000 iterations)...")
    csprng = benchmark_csprng()
    print(f"  32 bytes:   {csprng['token_32_bytes_avg_us']} µs avg")
    print(f"  1024 bytes: {csprng['token_1024_bytes_avg_us']} µs avg")

    results = {
        "xchacha20_poly1305": xchacha,
        "argon2id": argon2,
        "csprng": csprng,
    }

    # Save results
    reports_dir = Path(__file__).resolve().parent.parent / "reports"
    reports_dir.mkdir(exist_ok=True)
    out = reports_dir / "benchmark_results.json"
    out.write_text(json.dumps(results, indent=2))
    print(f"\nResults saved to {out}")
    print("=" * 60)


if __name__ == "__main__":
    main()
