def caesar_encrypt(text: str, shift: int) -> str:
    result = []

    for char in text:
        if char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            encrypted = chr((ord(char) - base + shift) % 26 + base)
            result.append(encrypted)
        else:
            result.append(char)

    return ''.join(result)


def caesar_decrypt(text: str, shift: int) -> str:
    return caesar_encrypt(text, -shift)


def gerar_tentativas(cipher_text: str):
    return [
        {"shift_testado": shift, "tentativa": caesar_decrypt(cipher_text, shift)}
        for shift in range(26)
    ]


def normalizar(texto: str) -> str:
    return texto.strip().upper()
