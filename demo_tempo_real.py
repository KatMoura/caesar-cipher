import sys
import time

from caesar_cipher import caesar_decrypt, caesar_encrypt, gerar_tentativas, normalizar

DESLOCAMENTO = 3

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CIANO = "\033[36m"
MAGENTA = "\033[35m"
AZUL = "\033[34m"
VERMELHO = "\033[31m"
VERDE = "\033[32m"
AMARELO = "\033[33m"


def linha_a(texto):
    print(f"{CIANO}{BOLD}[A]{RESET}{CIANO} {texto}{RESET}")


def linha_b(texto):
    print(f"{AZUL}{BOLD}[B]{RESET}{AZUL} {texto}{RESET}")


def linha_c(texto, cor=MAGENTA):
    print(f"{cor}{BOLD}[C]{RESET}{cor} {texto}{RESET}")


def esperar(segundos=0.4):
    time.sleep(segundos)


def ler_mensagem():
    mensagem = input("Mensagem para enviar: ").strip().upper()
    if not mensagem:
        mensagem = "SEGURANCA DA INFORMACAO"
        print(f"{DIM}(usando mensagem padrao: {mensagem}){RESET}")
    return mensagem


def mostrar_tentativa(shift, texto):
    sys.stdout.write(
        f"\r{MAGENTA}[C]{RESET} testando shift {shift:>2}: \"{texto}\""
    )
    sys.stdout.flush()
    esperar(0.12)
    sys.stdout.write("\r" + " " * 100 + "\r")


def atacar(cifrada):
    linha_c(f"interceptou: {cifrada}")
    linha_c("tentando os deslocamentos...")
    print()

    mensagem_real = caesar_decrypt(cifrada, DESLOCAMENTO)

    for tentativa in gerar_tentativas(cifrada):
        shift = tentativa["shift_testado"]
        texto = tentativa["tentativa"]
        mostrar_tentativa(shift, texto)

        if normalizar(texto) == normalizar(mensagem_real):
            print(
                f"{VERDE}[C] shift {shift:>2}: \"{texto}\" -> confirmado{RESET}"
            )
            return shift, texto

        print(f"{VERMELHO}[C] shift {shift:>2}: \"{texto}\" -> rejeitado{RESET}")

    return None, None


def main():
    print(f"\n{BOLD}{AMARELO}=== DEMO CIFRA DE CESAR ==={RESET}\n")

    mensagem = ler_mensagem()
    cifrada = caesar_encrypt(mensagem, DESLOCAMENTO)

    print()
    linha_a(f"mensagem: {mensagem}")
    linha_a(f"deslocamento: {DESLOCAMENTO}")
    linha_a(f"cifrada: {cifrada}")
    esperar()

    print()
    shift_descoberto, mensagem_descoberta = atacar(cifrada)

    print()
    linha_b(f"recebeu: {cifrada}")
    linha_b(f"decifrou: {caesar_decrypt(cifrada, DESLOCAMENTO)}")

    print()
    print(f"{BOLD}{AMARELO}Resumo{RESET}")
    print(f"Mensagem original: {mensagem}")
    print(f"Shift descoberto: {shift_descoberto}")
    print(f"Mensagem descoberta: {mensagem_descoberta}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{DIM}Encerrado.{RESET}")
