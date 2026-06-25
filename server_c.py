import json
import os
import time
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

from caesar_cipher import gerar_tentativas

PORT = int(os.getenv("SERVER_PORT", "8000"))
DESTINATION_URL = os.getenv("DESTINATION_URL", "http://server_b:8000/receive")
CONFIRM_URL = os.getenv("CONFIRM_URL", "http://server_b:8000/confirmar")
ATTACK_DELAY_SECONDS = float(os.getenv("ATTACK_DELAY_SECONDS", "0.3"))

VERMELHO = "\033[31m"
VERDE = "\033[32m"
AMARELO = "\033[33m"
RESET = "\033[0m"
BOLD = "\033[1m"


def send_post_json(url, payload):
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as error:
        return {"erro": f"Falha ao falar com {url}: {error}"}


class ServerCHandler(BaseHTTPRequestHandler):
    def send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"))

    def do_GET(self):
        self.send_json(200, {
            "servidor": "C (atacante)",
            "status": "aguardando mensagem cifrada"
        })

    def do_POST(self):
        if self.path != "/intercept":
            self.send_json(404, {"erro": "Rota nao encontrada"})
            return

        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length).decode("utf-8") if content_length else "{}"
        body = json.loads(raw_body)

        mensagem_cifrada = body.get("encrypted_message", "")
        self.atacar(mensagem_cifrada)

    def atacar(self, mensagem_cifrada):
        print(f"\n{BOLD}=== SERVIDOR C - INTERCEPTADOR ==={RESET}", flush=True)
        print(f"Mensagem cifrada interceptada: {mensagem_cifrada}", flush=True)
        print("Testando os deslocamentos...\n", flush=True)

        tentativas = gerar_tentativas(mensagem_cifrada)
        tentativas_feitas = 0
        shift_descoberto = None
        mensagem_decifrada_pelo_atacante = None

        for tentativa in tentativas:
            payload_confirmacao = {
                "mensagem_cifrada": mensagem_cifrada,
                "shift_testado": tentativa["shift_testado"],
                "tentativa": tentativa["tentativa"]
            }
            resposta_b = send_post_json(CONFIRM_URL, payload_confirmacao)
            correto = resposta_b.get("correto", False)
            resposta_joao = resposta_b.get("mensagem", resposta_b.get("resposta", "???"))
            cor = VERDE if correto else VERMELHO
            tentativas_feitas += 1

            print(
                f"{cor}shift {tentativa['shift_testado']:>2}: "
                f"\"{tentativa['tentativa']}\" -> "
                f"Joao disse: {resposta_joao}"
                f"{(' CONFIRMADO' if correto else '')}{RESET}",
                flush=True
            )

            if correto and shift_descoberto is None:
                shift_descoberto = tentativa["shift_testado"]
                mensagem_decifrada_pelo_atacante = tentativa["tentativa"]
                print(
                    f"{AMARELO}{BOLD}>>> Joao confirmou! Deslocamento descoberto: "
                    f"{shift_descoberto}{RESET}",
                    flush=True
                )
                break

            time.sleep(ATTACK_DELAY_SECONDS)

        if shift_descoberto is None:
            print(f"{VERMELHO}Nenhuma tentativa foi confirmada por Joao.{RESET}", flush=True)

        payload_para_b = {
            "from": "Servidor A via Servidor C",
            "encrypted_message": mensagem_cifrada
        }
        resposta_final_de_b = send_post_json(DESTINATION_URL, payload_para_b)

        self.send_json(200, {
            "servidor": "C",
            "mensagem_cifrada_interceptada": mensagem_cifrada,
            "tentativas": tentativas_feitas,
            "shift_descoberto": shift_descoberto,
            "mensagem_descoberta": mensagem_decifrada_pelo_atacante,
            "entrega_final": resposta_final_de_b
        })


if __name__ == "__main__":
    print(f"Servidor C rodando na porta {PORT}", flush=True)
    HTTPServer(("0.0.0.0", PORT), ServerCHandler).serve_forever()
