
import hashlib
import hmac
import os
import secrets
import time


def hash_benchmark():

    filename = "input/test.bin"
    size = 1024 * 1024

    with open(filename, "wb") as f:
        f.write(os.urandom(size))

    with open(filename, "rb") as f:
        data = f.read()

    algorithms = [
        "md5",
        "sha256",
        "sha384",
        "sha512",
        "sha3_256",
        "sha3_512"
    ]

    print("\nHASH BENCHMARK")
    print("-" * 75)
    print(f"{'Algorithm':<15} {'Time (s)':<15} {'MB/s':<15}")
    print("-" * 75)

    for algorithm in algorithms:
        start = time.perf_counter()
        digest = hashlib.new(algorithm, data).hexdigest()
        elapsed = time.perf_counter() - start
        speed = 1 / elapsed
        print(f"{algorithm:<15} {elapsed:<15.6f} {speed:<15.2f}")
        print("Digest:", digest)


def find_sha256_collision():
    seen = {}
    attempts = 0
    start = time.perf_counter()

    while True:
        message = secrets.token_bytes(16)
        digest = hashlib.sha256(message).digest()
        short_hash = digest[:5]
        attempts += 1
        if short_hash in seen:
            previous_message = seen[short_hash]
            elapsed = time.perf_counter() - start
            print("\nCOLLISION FOUND")
            print("Message 1:", previous_message.hex())
            print("Message 2:", message.hex())
            print("Hash:", short_hash.hex())
            print("Attempts:", attempts)
            print("Expected:", 2 ** 20)
            print("Time:", elapsed, "seconds")
            speed = attempts / elapsed
            estimated_attempts = 2 ** 32
            estimated_time = estimated_attempts / speed
            print("\n64-bit collision estimate:")
            print("Attempts:", estimated_attempts)
            print("Hash rate:", speed, "hashes/s")
            print("Time:", estimated_time, "seconds")
            print("Time in hours:", estimated_time / 3600)
            return
        seen[short_hash] = message


def my_hmac_sha256(key, message):
    block_size = 64
    if len(key) > block_size:
        key = hashlib.sha256(key).digest()
    key = key.ljust(block_size, b"\x00")

    ipad = bytes([0x36] * block_size)
    opad = bytes([0x5c] * block_size)

    inner_key = bytes(
        a ^ b for a, b in zip(key, ipad)
    )

    inner_hash = hashlib.sha256(
        inner_key + message
    ).digest()

    outer_key = bytes(
        a ^ b for a, b in zip(key, opad)
    )

    result = hashlib.sha256(
        outer_key + inner_hash
    ).hexdigest()

    return result


def test_hmac():
    key = b"secret_key"
    message = b"Hello World"
    custom = my_hmac_sha256(key, message)
    standard = hmac.new(
        key,
        message,
        hashlib.sha256
    ).hexdigest()

    print("\nHMAC-SHA256")
    print("Custom:  ", custom)
    print("Standard:", standard)
    print("Match:", custom == standard)
