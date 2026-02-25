import json
import os
import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://broker:5555")

cliente_id = os.getenv("CLIENTE_ID", "cliente-1")

def enviar(req: dict) -> dict:
    socket.send_string(json.dumps(req), encoding="utf-8")
    resp_raw = socket.recv()
    return json.loads(resp_raw.decode("utf-8"))

def print_resp(resp: dict):
    print("\nResposta do servidor:")
    print(json.dumps(resp, ensure_ascii=False, indent=2))
    print()

print(f"[CLIENTE] Conectado no broker em tcp://broker:5555 | cliente_id={cliente_id}\n", flush=True)

while True:
    print("=== GERENCIADOR DE TAREFAS (ZeroMQ Request-Reply) ===")
    print("1) Adicionar tarefa")
    print("2) Remover tarefa (por ID)")
    print("3) Listar tarefas")
    print("0) Sair")
    op = input("> ").strip()

    if op == "0":
        print("Saindo...")
        break

    if op == "1":
        desc = input("Digite a descrição da tarefa: ").strip()
        resp = enviar({"acao": "adicionar", "cliente_id": cliente_id, "descricao": desc})
        print_resp(resp)
        continue

    if op == "2":
        tid = input("Digite o ID da tarefa para remover: ").strip()
        resp = enviar({"acao": "remover", "cliente_id": cliente_id, "id": tid})
        print_resp(resp)
        continue

    if op == "3":
        resp = enviar({"acao": "listar", "cliente_id": cliente_id})
        print_resp(resp)
        continue

    print("Opção inválida.\n")