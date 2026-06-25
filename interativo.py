import json
import os
import urllib.error
import urllib.request

from caesar_cipher import caesar_encrypt

INTERCEPTOR_URL = os.getenv("INTERCEPTOR_URL", "http://server_c:8000/intercept")
DESLOCAMENTO = int(os.getenv("CAESAR_SHIFT", "3"))

CIANO = "\033[36m"
AMARELO = "\033[33m"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"


def send_post_json(url, payload):
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    print(f"\n{BOLD}{AMARELO}=== (SERVIDOR A) ==={RESET}")
    print(f"{DIM}Use outro terminal para acompanhar os logs de B e C.{RESET}\n")

    mensagem = input("Digite a mensagem para enviar: ").strip().upper()
    if not mensagem:
        mensagem = "SEGURANCA DA INFORMACAO"
        print(f"{DIM}(mensagem vazia, usando o exemplo padrao: {mensagem}){RESET}")

    shift = DESLOCAMENTO
    print(f"{DIM}Deslocamento usado: {shift}{RESET}")

    cifrada = caesar_encrypt(mensagem, shift)

    print(f"\n{CIANO}{BOLD}[SERVIDOR A]{RESET}{CIANO} Mensagem original: {mensagem}{RESET}")
    print(f"{CIANO}{BOLD}[SERVIDOR A]{RESET}{CIANO} Deslocamento secreto: {shift}{RESET}")
    print(f"{CIANO}{BOLD}[SERVIDOR A]{RESET}{CIANO} Mensagem cifrada: {cifrada}{RESET}")
    print(f"{CIANO}{BOLD}[SERVIDOR A]{RESET}{CIANO} Enviando para o servidor C...{RESET}\n")

    try:
        resposta = send_post_json(INTERCEPTOR_URL, {
            "from": "Servidor A",
            "to": "Servidor B",
            "encrypted_message": cifrada
        })
    except urllib.error.URLError as error:
        print(f"\nFalha ao falar com {INTERCEPTOR_URL}: {error}")
        print("Os containers server_b e server_c estao rodando? "
              "(docker compose up server_b server_c)")
        return

    print(f"{BOLD}{AMARELO}=== RESULTADO ==={RESET}")
    print(json.dumps(resposta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{DIM}Encerrado.{RESET}")
