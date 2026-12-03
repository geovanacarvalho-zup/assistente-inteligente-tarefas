import json
from client import StackSpotAssistantClient
from storage import TaskStorage
from tools import TaskTools


def confirmar_exclusao(storage: TaskStorage, task_id: str) -> bool:
    tarefa = storage.buscar_por_id(task_id)
    if not tarefa:
        return True
    print(f"\n⚠️  Confirmação necessária: deseja realmente excluir '{tarefa['titulo']}' (ID: {task_id})? (s/n)")
    resposta = input("> ").strip().lower()
    return resposta == "s"


def main():
    client = StackSpotAssistantClient()
    storage = TaskStorage()
    tools = TaskTools(storage)

    print("========================================")
    print("   ASSISTENTE INTELIGENTE DE TAREFAS    ")
    print("========================================")
    print("Converse naturalmente para criar, listar, atualizar ou excluir tarefas.")
    print("Digite 'sair' para encerrar.\n")

    while True:
        entrada = input("Usuário: ").strip()
        if not entrada:
            continue
        if entrada.lower() == "sair":
            print("Até logo!")
            break

        client.registrar_turno("Usuário", entrada)
        proxima_mensagem = entrada

        try:
            for _ in range(4):
                decisao = client.consultar_agente(proxima_mensagem)

                if decisao.status in ("responder", "esclarecer"):
                    texto_final = decisao.mensagem or "Operação concluída."
                    print(f"\nIA: {texto_final}\n")
                    client.registrar_turno("IA", texto_final)
                    break

                if decisao.mensagem:
                    print(f"\nIA: {decisao.mensagem}")

                resultados_execucao = []
                for chamada in decisao.chamadas:
                    print(f"[Executando {chamada.ferramenta}()]")

                    if chamada.ferramenta == "delete_task":
                        task_id = chamada.parametros.get("task_id", "")
                        if not confirmar_exclusao(storage, task_id):
                            res = {"sucesso": False, "mensagem": "Exclusão cancelada pelo usuário."}
                            resultados_execucao.append({"ferramenta": "delete_task", "resultado": res})
                            continue

                    res = tools.executar(chamada.ferramenta, chamada.parametros)
                    resultados_execucao.append({
                        "ferramenta": chamada.ferramenta,
                        "parametros": chamada.parametros,
                        "resultado": res,
                    })

                resumo_ferramentas = json.dumps(resultados_execucao, ensure_ascii=False)
                client.registrar_turno("Sistema (Ferramentas)", resumo_ferramentas)
                proxima_mensagem = f"Resultado da execução das ferramentas solicitadas:\n{resumo_ferramentas}"

        except Exception as erro:
            print(f"\nErro no processamento: {erro}\n")


if __name__ == "__main__":
    main()