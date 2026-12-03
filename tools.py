import json
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
from pydantic import ValidationError
from models import Task, TaskUpdate
from storage import TaskStorage


class TaskTools:
    def __init__(self, storage: TaskStorage, arquivo_log: str = "tools_log.jsonl"):
        self.storage = storage
        self.arquivo_log = Path(arquivo_log)

    def _registrar_log(self, ferramenta: str, parametros: dict, resultado: dict):
        entrada = {
            "timestamp": datetime.now().isoformat(),
            "ferramenta": ferramenta,
            "parametros": parametros,
            "resultado": resultado,
        }
        with open(self.arquivo_log, "a", encoding="utf-8") as f:
            f.write(json.dumps(entrada, ensure_ascii=False) + "\n")

    def create_task(self, **kwargs) -> dict[str, Any]:
        try:
            tarefa = Task(**kwargs)
            salva = self.storage.salvar_tarefa(tarefa)
            res = {"sucesso": True, "mensagem": "Tarefa cadastrada com sucesso.", "tarefa": salva}
        except ValidationError as erro:
            res = {"sucesso": False, "erro": f"Parâmetros inválidos: {erro}"}
        self._registrar_log("create_task", kwargs, res)
        return res

    def list_tasks(self, status: Optional[str] = None, prioridade: Optional[str] = None) -> dict[str, Any]:
        tarefas = self.storage.listar_tarefas()
        if status:
            tarefas = [t for t in tarefas if t["status"].lower() == status.lower()]
        if prioridade:
            tarefas = [t for t in tarefas if t["prioridade"].lower() == prioridade.lower()]
        res = {"sucesso": True, "total": len(tarefas), "tarefas": tarefas}
        self._registrar_log("list_tasks", {"status": status, "prioridade": prioridade}, res)
        return res

    def update_task(self, task_id: str, **kwargs) -> dict[str, Any]:
        try:
            validacao = TaskUpdate(**kwargs)
            campos = validacao.model_dump(exclude_none=True)
            atualizada = self.storage.atualizar_tarefa(task_id, campos)
            if not atualizada:
                res = {"sucesso": False, "erro": f"Tarefa com ID '{task_id}' não encontrada."}
            else:
                res = {"sucesso": True, "mensagem": "Tarefa atualizada com sucesso.", "tarefa": atualizada}
        except ValidationError as erro:
            res = {"sucesso": False, "erro": f"Parâmetros inválidos: {erro}"}
        self._registrar_log("update_task", {"task_id": task_id, **kwargs}, res)
        return res

    def delete_task(self, task_id: str) -> dict[str, Any]:
        excluida = self.storage.excluir_tarefa(task_id)
        if not excluida:
            res = {"sucesso": False, "erro": f"Tarefa com ID '{task_id}' não encontrada."}
        else:
            res = {"sucesso": True, "mensagem": f"Tarefa '{task_id}' excluída com sucesso."}
        self._registrar_log("delete_task", {"task_id": task_id}, res)
        return res

    def search_by_category(self, categoria: str) -> dict[str, Any]:
        tarefas = [
            t for t in self.storage.listar_tarefas()
            if categoria.lower() in t["categoria"].lower()
        ]
        res = {"sucesso": True, "categoria": categoria, "total": len(tarefas), "tarefas": tarefas}
        self._registrar_log("search_by_category", {"categoria": categoria}, res)
        return res

    def get_stats(self) -> dict[str, Any]:
        tarefas = self.storage.listar_tarefas()
        por_status: dict[str, int] = {}
        por_prioridade: dict[str, int] = {}
        for t in tarefas:
            por_status[t["status"]] = por_status.get(t["status"], 0) + 1
            por_prioridade[t["prioridade"]] = por_prioridade.get(t["prioridade"], 0) + 1
        res = {
            "sucesso": True,
            "total_tarefas": len(tarefas),
            "por_status": por_status,
            "por_prioridade": por_prioridade,
        }
        self._registrar_log("get_stats", {}, res)
        return res

    def executar(self, nome_ferramenta: str, parametros: dict[str, Any]) -> dict[str, Any]:
        mapa = {
            "create_task": self.create_task,
            "list_tasks": self.list_tasks,
            "update_task": self.update_task,
            "delete_task": self.delete_task,
            "search_by_category": self.search_by_category,
            "get_stats": self.get_stats,
        }
        funcao = mapa.get(nome_ferramenta)
        if not funcao:
            return {"sucesso": False, "erro": f"Ferramenta '{nome_ferramenta}' não existe."}
        try:
            return funcao(**parametros)
        except TypeError as erro:
            return {"sucesso": False, "erro": f"Parâmetros incorretos para '{nome_ferramenta}': {erro}"}