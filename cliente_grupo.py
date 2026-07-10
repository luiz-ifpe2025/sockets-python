import socket
import threading

HOST = '192.168.88.209'
PORT = 5000


def receber_mensagens(cliente):
    """Roda em thread separada, só ficando escutando o servidor
    e imprimindo tudo que chega, enquanto o usuário digita na thread principal."""
    while True:
        try:
            dados = cliente.recv(1024)
            if not dados:
                print("Conexão com o servidor encerrada.")
                break
            print(dados.decode('utf-8'))
        except:
            break


def main():
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cliente.connect((HOST, PORT))

    # O servidor manda "Digite seu nome: " assim que conecta
    prompt = cliente.recv(1024).decode('utf-8')
    nome = input(prompt)
    cliente.send(nome.encode('utf-8'))

    # Thread dedicada a receber mensagens dos outros clientes,
    # rodando ao mesmo tempo que o input() do usuário
    thread_receber = threading.Thread(target=receber_mensagens, args=(cliente,))
    thread_receber.daemon = True
    thread_receber.start()

    print("Conectado! Digite 'sair' para encerrar.\n")

    while True:
        mensagem = input()
        cliente.send(mensagem.encode('utf-8'))

        if mensagem.lower() == 'sair':
            break

    cliente.close()


if __name__ == '__main__':
    main()
