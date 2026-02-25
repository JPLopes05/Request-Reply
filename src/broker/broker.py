import zmq

def main() -> None:
    context = zmq.Context()
    poller = zmq.Poller()

    client_socket = context.socket(zmq.ROUTER)
    client_socket.bind("tcp://*:5555")
    poller.register(client_socket, zmq.POLLIN)

    server_socket = context.socket(zmq.DEALER)
    server_socket.bind("tcp://*:5556")
    poller.register(server_socket, zmq.POLLIN)

    client_count = 0
    server_count = 0

    print("[BROKER] Rodando...")
    print("[BROKER] FRONTEND tcp://*:5555 (clientes)")
    print("[BROKER] BACKEND  tcp://*:5556 (servidor)\n", flush=True)

    try:
        while True:
            socks = dict(poller.poll())

            # Cliente -> Servidor
            if socks.get(client_socket) == zmq.POLLIN:
                msg = client_socket.recv_multipart()
                server_socket.send_multipart(msg)
                client_count += 1
                print(f"[BROKER] Encaminhou do CLIENTE -> SERVIDOR | total={client_count}", flush=True)

            # Servidor -> Cliente
            if socks.get(server_socket) == zmq.POLLIN:
                msg = server_socket.recv_multipart()
                client_socket.send_multipart(msg)
                server_count += 1
                print(f"[BROKER] Encaminhou do SERVIDOR -> CLIENTE | total={server_count}", flush=True)

    except KeyboardInterrupt:
        print("\n[BROKER] Encerrando...", flush=True)
    finally:
        client_socket.close(0)
        server_socket.close(0)
        context.term()

if __name__ == "__main__":
    main()