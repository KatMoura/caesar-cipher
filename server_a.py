import json
import os
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

from caesar_cipher import caesar_encrypt

PORT = int(os.getenv("SERVER_PORT", "8000"))
MESSAGE = os.getenv("MESSAGE", "SEGURANCA DA INFORMACAO")
SHIFT = int(os.getenv("CAESAR_SHIFT", "3"))
INTERCEPTOR_URL = os.getenv("INTERCEPTOR_URL", "http://server_c:8000/intercept")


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
        return {"erro": f"Falha ao enviar para {url}: {error}"}


class ServerAHandler(BaseHTTPRequestHandler):
    def send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"))

    def do_GET(self):
        if self.path == "/":
            self.send_json(200, {
                "servidor": "A (Ana)",
                "como_testar": "Acesse /start para enviar a mensagem."
            })
            return

        if self.path == "/start":
            self.process_message(MESSAGE, SHIFT)
            return

        self.send_json(404, {"erro": "Rota nao encontrada"})

    def do_POST(self):
        if self.path != "/send":
            self.send_json(404, {"erro": "Rota nao encontrada"})
            return

        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length).decode("utf-8") if content_length else "{}"
        body = json.loads(raw_body)

        message = body.get("message", MESSAGE)
        self.process_message(message, SHIFT)

    def process_message(self, message, shift):
        encrypted_message = caesar_encrypt(message, shift)

        dados = {
            "from": "Servidor A",
            "to": "Servidor B",
            "encrypted_message": encrypted_message
        }

        resposta_c = send_post_json(INTERCEPTOR_URL, dados)

        print("\n=== SERVIDOR A ===", flush=True)
        print(f"Mensagem original: {message}", flush=True)
        print(f"Shift usado: {shift}", flush=True)
        print(f"Mensagem cifrada: {encrypted_message}", flush=True)

        self.send_json(200, {
            "servidor": "A",
            "mensagem_original": message,
            "mensagem_cifrada": encrypted_message,
            "resultado": resposta_c
        })


if __name__ == "__main__":
    print(f"Servidor A rodando na porta {PORT}", flush=True)
    HTTPServer(("0.0.0.0", PORT), ServerAHandler).serve_forever()
