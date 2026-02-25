import json
import zmq

context = zmq.Context()
socket = context.socket(zmq.REP)
socket.connect("tcp://broker:5556")

# Armazenamento em memória:
# { "cliente-1": [ {"id":1,"descricao":"..."}, ... ], ... }
tarefas_por_cliente = {}
proximo_id_por_cliente = {}

def resp_ok(**kwargs):
    base = {"status": "ok"}
    base.update(kwargs)
    return base

def resp_erro(msg: str):
    return {"status": "erro", "mensagem": msg}

print("[SERVIDOR] Conectado no broker em tcp://broker:5556", flush=True)
print("[SERVIDOR] Aguardando requisições...\n", flush=True)

while True:
    raw = socket.recv()

    # Parse do JSON
    try:
        req = json.loads(raw.decode("utf-8"))
    except Exception:
        socket.send_string(json.dumps(resp_erro("Requisição inválida: JSON malformado")), encoding="utf-8")
        continue

    acao = (req.get("acao") or "").lower().strip()
    cliente_id = (req.get("cliente_id") or "").strip()

    if not cliente_id:
        socket.send_string(json.dumps(resp_erro("Campo obrigatório: cliente_id")), encoding="utf-8")
        continue

    # Normaliza ações aceitas
    # (você pode manter só adicionar/listar/remover se quiser)
    if acao in ("add", "adicionar", "create", "criar"):
        acao = "adicionar"
    elif acao in ("list", "listar"):
        acao = "listar"
    elif acao in ("remove", "remover", "delete", "deletar"):
        acao = "remover"

    tarefas_por_cliente.setdefault(cliente_id, [])
    proximo_id_por_cliente.setdefault(cliente_id, 1)

    # --- ADICIONAR ---
    if acao == "adicionar":
        descricao = (req.get("descricao") or "").strip()
        if not descricao:
            socket.send_string(json.dumps(resp_erro("Campo obrigatório: descricao")), encoding="utf-8")
            continue

        tid = proximo_id_por_cliente[cliente_id]
        proximo_id_por_cliente[cliente_id] += 1

        tarefa = {"id": tid, "descricao": descricao}
        tarefas_por_cliente[cliente_id].append(tarefa)

        socket.send_string(json.dumps(resp_ok(tarefa=tarefa)), encoding="utf-8")
        continue

    # --- LISTAR ---
    if acao == "listar":
        socket.send_string(json.dumps(resp_ok(tarefas=tarefas_por_cliente[cliente_id])), encoding="utf-8")
        continue

    # --- REMOVER ---
    if acao == "remover":
        tid = req.get("id", None)
        try:
            tid = int(tid)
        except Exception:
            socket.send_string(json.dumps(resp_erro("Para remover, envie um 'id' numérico")), encoding="utf-8")
            continue

        lista = tarefas_por_cliente[cliente_id]
        antes = len(lista)
        lista = [t for t in lista if t.get("id") != tid]
        depois = len(lista)
        tarefas_por_cliente[cliente_id] = lista

        if antes == depois:
            socket.send_string(json.dumps(resp_erro(f"Não encontrei tarefa com id={tid}")), encoding="utf-8")
            continue

        socket.send_string(json.dumps(resp_ok(removida_id=tid)), encoding="utf-8")
        continue

    socket.send_string(json.dumps(resp_erro("Ação inválida. Use: adicionar, listar, remover")), encoding="utf-8")