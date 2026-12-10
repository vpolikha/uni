
import hashlib
import math
import secrets
import sympy
import time


def generate_rsa_key(bits):
    p = sympy.randprime(2 ** (bits // 2 - 1), 2 ** (bits // 2))
    q = sympy.randprime(2 ** (bits // 2 - 1), 2 ** (bits // 2))
    while p == q:
        q = sympy.randprime(2 ** (bits // 2 - 1), 2 ** (bits // 2))

    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    while math.gcd(e, phi) != 1:
        q = sympy.randprime(2 ** (bits // 2 - 1), 2 ** (bits // 2))
        n = p * q
        phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)

    return n, e, d


def rsa_benchmark():
    message = b"RSA laboratory assignment"
    sizes = [512, 1024, 2048, 3072]

    print("\nRSA BENCHMARK")
    print("-" * 65)
    print(f"{'Bits':<10} {'Sign (s)':<20} {'Verify (s)':<20}")
    print("-" * 65)

    for bits in sizes:
        n, e, d = generate_rsa_key(bits)
        digest = hashlib.sha256(message).digest()
        h = int.from_bytes(digest)
        h %= n

        start = time.perf_counter()
        signature = pow(h, d, n)
        sign_time = time.perf_counter() - start

        start = time.perf_counter()
        verified = pow(signature, e, n)
        verify_time = time.perf_counter() - start

        print(
            f"{bits:<10} "
            f"{sign_time:<20.8f} "
            f"{verify_time:<20.8f}"
        )
        print("Signature valid:", verified == h)


def rsa_gcd_attack():
    p = sympy.randprime(10000, 100000)

    q1 = sympy.randprime(10000, 100000)
    q2 = sympy.randprime(10000, 100000)

    n1 = p * q1
    n2 = p * q2

    print("\nGCD ATTACK")
    print("N1:", n1)
    print("N2:", n2)

    common = math.gcd(n1, n2)

    print("GCD:", common)

    factor1 = n1 // common
    factor2 = n2 // common

    print("\nFactorization:")
    print("N1 =", common, "*", factor1)
    print("N2 =", common, "*", factor2)
    print("Attack successful:", common == p)


def generate_weak_rsa(bits=512):
    while True:
        p = sympy.randprime(
            2 ** (bits // 2 - 1),
            2 ** (bits // 2)
        )

        q = sympy.randprime(
            2 ** (bits // 2 - 1),
            2 ** (bits // 2)
        )

        if p == q:
            continue

        n = p * q
        phi = (p - 1) * (q - 1)
        fourth_root = math.isqrt(math.isqrt(n))
        limit = fourth_root // 3

        if limit <= 2:
            continue
        d = secrets.randbelow(limit - 2) + 2
        if math.gcd(d, phi) != 1:
            continue
        e = pow(d, -1, phi)
        if e < n:
            return n, e, d, p, q


def continued_fraction(numerator, denominator):
    result = []
    while denominator:
        a = numerator // denominator
        result.append(a)
        numerator, denominator = (
            denominator,
            numerator - a * denominator
        )
    return result


def convergents(cf):
    p_prev2, p_prev1 = 0, 1
    q_prev2, q_prev1 = 1, 0

    for a in cf:
        p = a * p_prev1 + p_prev2
        q = a * q_prev1 + q_prev2

        yield p, q

        p_prev2, p_prev1 = p_prev1, p
        q_prev2, q_prev1 = q_prev1, q


def wiener_attack(e, n):
    cf = continued_fraction(e, n)
    for k, d in convergents(cf):
        if k == 0:
            continue
        numerator = e * d - 1
        if numerator % k != 0:
            continue

        phi = numerator // k
        # p + q
        s = n - phi + 1
        # Discriminant
        discriminant = s * s - 4 * n
        
        if discriminant < 0:
            continue
        root = math.isqrt(discriminant)
        if root * root != discriminant:
            continue
        if (s + root) % 2 != 0:
            continue
        
        p = (s + root) // 2
        q = (s - root) // 2
        if p * q == n:
            print("\nAttack successful!")
            print("Recovered d:", d)
            print("Recovered p:", p)
            print("Recovered q:", q)
            return d
    print("Attack failed")
    return None


def test_wiener():
    n, e, d, p, q = generate_weak_rsa()
    print("\nWIENER ATTACK")
    print("Public modulus:", n)
    print("Public exponent:", e)
    print("Original d:", d)
    recovered_d = wiener_attack(e, n)
    print("Match:", recovered_d == d)
