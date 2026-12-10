
from PIL import Image


def text_to_bits(data):
    return ''.join(
        format(byte, "08b")
        for byte in data
    )


def bits_to_text(bits):
    data = bytearray()
    for i in range(0, len(bits), 8):
        byte = bits[i:i + 8]
        if len(byte) == 8:
            data.append(int(byte, 2))

    return bytes(data).decode("utf-8",errors="replace")


def hide_message(image_path, output_path, message):
    image = Image.open(image_path).convert("RGB")
    pixels = list(image.getdata())
    message_bytes = message.encode("utf-8")
    header = len(message_bytes).to_bytes(4, "big")
    bits = text_to_bits(header + message_bytes)
    if len(bits) > len(pixels) * 3:
        raise ValueError("Image capacity is too small")
    
    new_pixels = []
    bit_index = 0
    for pixel in pixels:
        new_pixel = []
        for channel in pixel:
            if bit_index < len(bits):
                bit = int(bits[bit_index])
                channel = (channel & 254) | bit
                bit_index += 1
            new_pixel.append(channel)
        new_pixels.append(tuple(new_pixel))
    image.putdata(new_pixels)
    image.save(output_path, "PNG")
    print("Message hidden in:", output_path)


def extract_message(image_path):
    image = Image.open(image_path).convert("RGB")
    pixels = list(image.getdata())
    bits = ''.join(
        str(channel & 1)
        for pixel in pixels
        for channel in pixel
    )
    if len(bits) < 32:
        raise ValueError("Image is too small")

    message_length = int(bits[:32], 2)
    required_bits = 32 + message_length * 8
    if required_bits > len(bits):
        raise ValueError("Invalid or damaged message")
    message_bits = bits[32:required_bits]
    return bits_to_text(message_bits)


def image_experiment():
    message = "Hello! This is a secret message."
    hide_message(
        "input/image.png",
        "output/stego.png",
        message
    )

    png_message = extract_message("output/stego.png")
    print("\nPNG extraction:")
    print(png_message)
    image = Image.open("output/stego.png")
    image.save(
        "output/stego.jpg",
        "JPEG",
        quality=90
    )

    print("\nJPEG extraction:")
    try:
        jpeg_message = extract_message("output/stego.jpg")
        print(jpeg_message)
    except Exception as error:
        print("Extraction failed:", error)
