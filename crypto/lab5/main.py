import os
from hash_lab import (
    hash_benchmark,
    find_sha256_collision,
    test_hmac
)
from rsa_lab import (
    rsa_benchmark,
    rsa_gcd_attack,
    test_wiener
)
from image_steg import image_experiment
from audio_steg import audio_experiment


def main():

    os.makedirs("input", exist_ok=True)
    os.makedirs("output", exist_ok=True)

    while True:

        print("\n========== CRYPTO LAB ==========")

        print("1. Hash benchmark")
        print("2. SHA-256 collision")
        print("3. HMAC-SHA256")
        print("4. RSA benchmark")
        print("5. RSA GCD attack")
        print("6. RSA Wiener's attack")
        print("7. Image steganography")
        print("8. Audio steganography")
        print("0. Exit")

        choice = input("\nSelect experiment: ")

        if choice == "1":
            hash_benchmark()
        elif choice == "2":
            find_sha256_collision()
        elif choice == "3":
            test_hmac()
        elif choice == "4":
            rsa_benchmark()
        elif choice == "5":
            rsa_gcd_attack()
        elif choice == "6":
            test_wiener()
        elif choice == "7":
            image_experiment()
        elif choice == "8":
            audio_experiment()

        elif choice == "0":
            print("Exiting...")
            break
        else:
            print("Invalid option")


if __name__ == "__main__":
    main()
