# Caesar Containers

Projeto simples para demonstrar a Cifra de Cesar usando três servidores em
containers.

- `server_a.py`: envia uma mensagem cifrada.
- `server_b.py`: recebe a mensagem e confirma se uma tentativa está correta.
- `server_c.py`: fica no meio do caminho e tenta descobrir a mensagem por
  força bruta.

A chave de deslocamento está definida no `docker-compose.yml` como `3`.

## Como rodar

```bash
docker compose up --build
```

Depois acesse:

```txt
http://localhost:8001/start
```

Ou pelo terminal:

```bash
curl http://localhost:8001/start
```

## Modo interativo

Também dá para deixar B e C rodando e enviar uma mensagem manualmente por A:

```bash
docker compose up --build server_b server_c
```

Em outro terminal:

```bash
docker compose run --rm server_a python interativo.py
```

Nesse modo você digita apenas a mensagem. O deslocamento já fica definido no
compose.

## Portas

| Servidor | Porta |
|---|---|
| A | `8001` |
| B | `8002` |
| C | `8003` |

## Exemplo

Mensagem original:

```txt
SEGURANCA DA INFORMACAO
```

Com deslocamento `3`, fica:

```txt
VHJXUDQFD GD LQIRUPDFDR
```

O servidor C testa os deslocamentos até B confirmar qual tentativa está certa.

## Observação

Esse projeto é apenas para estudo. A Cifra de César é fraca e não deve ser
usada para proteger informações reais.
