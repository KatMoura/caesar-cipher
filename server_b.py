import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from caesar_cipher import caesar_decrypt, normalizar

PORT = int(os.getenv("SERVER_PORT", "8000"))

VERMELHO = "\033[31m"
VERDE = "\033[32m"
AZUL = "\033[34m"
RESET = "\033[0m"
BOLD = "\033[1m"

SHIFT = int(os.getenv("CAESAR_SHIFT", "3"))


class ServerBHandler(BaseHTTPRequestHandler):
    def send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"))

    def do_GET(self):
        self.send_json(200, {
            "servidor": "B (Joao)",
            "status": "aguardando mensagens"
        })

    def do_POST(self):
        if self.path == "/confirmar":
            self.handle_confirmar()
            return

        if self.path == "/receive":
            self.handle_receive()
            return

        self.send_json(404, {"erro": "Rota nao encontrada"})

    def _read_body(self):
        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length).decode("utf-8") if content_length else "{}"
        return json.loads(raw_body)

    def handle_confirmar(self):
        body = self._read_body()
        mensagem_cifrada = body.get("mensagem_cifrada", "")
        tentativa = body.get("tentativa", "")
        shift_testado = body.get("shift_testado")

        mensagem_real = caesar_decrypt(mensagem_cifrada, SHIFT)
        correto = normalizar(tentativa) == normalizar(mensagem_real)

        resposta = (
            "Mensagem recebida e compreendida."
            if correto
            else "Nao reconheci essa mensagem, deve haver algum erro."
        )

        print(
            f"{VERDE if correto else VERMELHO}[B] tentativa shift={shift_testado} -> "
            f"{'CONFIRMADO' if correto else 'rejeitado'}{RESET}",
            flush=True
        )

        self.send_json(200, {
            "servidor": "B",
            "shift_testado": shift_testado,
            "correto": correto,
            "mensagem": resposta
        })

    def handle_receive(self):
        body = self._read_body()
        mensagem_cifrada = body.get("encrypted_message", "")
        mensagem_decifrada = caesar_decrypt(mensagem_cifrada, SHIFT)

        print(f"\n{BOLD}{AZUL}=== SERVIDOR B (JOAO) - ENTREGA FINAL ==={RESET}", flush=True)
        print(f"{AZUL}Mensagem cifrada recebida: {mensagem_cifrada}{RESET}", flush=True)
        print(f"{AZUL}{BOLD}Mensagem decifrada: {mensagem_decifrada}{RESET}", flush=True)

        self.send_json(200, {
            "servidor": "B",
            "status": "recebida",
            "mensagem_decifrada": mensagem_decifrada,
            "resposta": f"Joao recebeu: {mensagem_decifrada}"
        })


if __name__ == "__main__":
    print(f"Servidor B (Joao) rodando na porta {PORT}", flush=True)
    HTTPServer(("0.0.0.0", PORT), ServerBHandler).serve_forever()
