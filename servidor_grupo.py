import socket
import threading

HOST = '192.168.88.209'
PORT = 5000

# Lista de clientes conectados: cada item é (conexao, nome)
clientes = []
# Lock para evitar problemas de concorrência ao mexer na lista "clientes"
lock = threading.Lock()


def broadcast(mensagem, remetente=None):
    """Envia a mensagem para todos os clientes conectados,
    exceto (opcionalmente) quem enviou a mensagem original."""
    with lock:
        for conexao, nome in clientes:
            if conexao != remetente:
                try:
                    conexao.send(mensagem.encode('utf-8'))
                except:
                    pass  # se der erro, o cliente será removido no seu próprio loop


def remover_cliente(conexao):
    with lock:
        global clientes
        clientes = [(c, n) for c, n in clientes if c != conexao]


def tratar_cliente(conexao, endereco):
    """Cada cliente é atendido em sua própria thread."""
    try:
        # Primeira mensagem do cliente é usada como o "nome" dele
        conexao.send("Digite seu nome: ".encode('utf-8'))
        nome = conexao.recv(1024).decode('utf-8').strip()

        with lock:
            clientes.append((conexao, nome))

        print(f"{nome} conectou de {endereco}")
        broadcast(f"*** {nome} entrou no grupo ***", remetente=conexao)

        while True:
            dados = conexao.recv(1024)
            if not dados:
                break

            mensagem = dados.decode('utf-8')

            if mensagem.lower() == 'sair':
                break

            print(f"{nome}: {mensagem}")
            broadcast(f"{nome}: {mensagem}", remetente=conexao)

    except ConnectionResetError:
        pass
    finally:
        remover_cliente(conexao)
        conexao.close()
        print(f"{nome} desconectou.")
        broadcast(f"*** {nome} saiu do grupo ***")


def main():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORT))

    # Agora aceita várias conexões pendentes na fila (não só 1)
    servidor.listen(10)
    print(f"Servidor escutando em {HOST}:{PORT}...")

    while True:
        # accept() bloqueia até um novo cliente conectar
        conexao, endereco = servidor.accept()

        # Cada cliente ganha sua própria thread, então o servidor
        # continua livre para aceitar novas conexões enquanto isso
        thread = threading.Thread(target=tratar_cliente, args=(conexao, endereco))
        thread.daemon = True
        thread.start()


if __name__ == '__main__':
    main()
