
import wave
import numpy as np
import math
import os


def bytes_to_bits(data):
    return ''.join(
        format(byte, "08b")
        for byte in data
    )


def bits_to_bytes(bits):
    result = bytearray()
    for i in range(0, len(bits), 8):
        byte = bits[i:i + 8]
        if len(byte) == 8:
            result.append(int(byte, 2))

    return bytes(result)


def hide_audio_data(input_wav, output_wav, secret_data):
    with wave.open(input_wav, "rb") as wav:
        params = wav.getparams()
        if params.sampwidth != 2:
            raise ValueError("Only 16-bit PCM WAV is supported")
        if params.comptype != "NONE":
            raise ValueError("Compressed WAV is not supported")
        frames = wav.readframes(wav.getnframes())
    samples = np.frombuffer(
        frames,
        dtype="<i2"
    ).copy()

    header = len(secret_data).to_bytes(4, "big")
    full_data = header + secret_data
    bits = bytes_to_bits(full_data)
    if len(bits) > len(samples):
        raise ValueError("Audio file is too small")

    for i, bit in enumerate(bits):
        sample = int(samples[i])
        samples[i] = (sample & ~1) | int(bit)

    with wave.open(output_wav, "wb") as wav:
        wav.setparams(params)
        wav.writeframes(samples.tobytes())

    print("Data hidden successfully!")


def extract_audio_data(input_wav):
    with wave.open(input_wav, "rb") as wav:
        if wav.getsampwidth() != 2:
            raise ValueError("Only 16-bit PCM WAV is supported")
        frames = wav.readframes(wav.getnframes())

    samples = np.frombuffer(
        frames,
        dtype="<i2"
    )
    if len(samples) < 32:
        raise ValueError("Audio is too short")

    header_bits = ''.join(
        str(int(sample) & 1)
        for sample in samples[:32]
    )

    data_length = int(header_bits, 2)
    required_bits = 32 + data_length * 8
    if required_bits > len(samples):
        raise ValueError("Invalid or damaged hidden data")

    message_bits = ''.join(
        str(int(sample) & 1)
        for sample in samples[32:required_bits]
    )
    return bits_to_bytes(message_bits)


def calculate_snr(original_wav, stego_wav):
    with wave.open(original_wav, "rb") as wav:
        original_frames = wav.readframes(
            wav.getnframes()
        )
        original = np.frombuffer(
            original_frames,
            dtype="<i2"
        ).astype(np.float64)

    with wave.open(stego_wav, "rb") as wav:
        modified_frames = wav.readframes(
            wav.getnframes()
        )
        modified = np.frombuffer(
            modified_frames,
            dtype="<i2"
        ).astype(np.float64)
    if len(original) != len(modified):
        raise ValueError("Audio lengths do not match")
    signal_power = np.sum(original ** 2)
    noise_power = np.sum(
        (original - modified) ** 2
    )
    if noise_power == 0:
        return float("inf")
    if signal_power == 0:
        return float("-inf")
    snr = 10 * math.log10(
        signal_power / noise_power
    )
    return snr


def audio_experiment():
    secret_data = os.urandom(1024)
    with open("output/secret.bin", "wb") as f:
        f.write(secret_data)

    hide_audio_data(
        "input/original.wav",
        "output/stego.wav",
        secret_data
    )

    extracted = extract_audio_data(
        "output/stego.wav"
    )
    print("\nAUDIO STEGANOGRAPHY")
    print("Data recovered:", extracted == secret_data)
    snr = calculate_snr(
        "input/original.wav",
        "output/stego.wav"
    )
    print("SNR:", snr, "dB")
