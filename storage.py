import json
import sqlite3
import uuid
from pathlib import Path
from models import Task


class TaskStorage:
    def __init__(self, pasta_json: str = "persistencia", caminho_db: str = "tarefas_v3.db"):
        self.pasta_json = Path(pasta_json)
        self.pasta_json.mkdir(exist_ok=True)
        self.caminho_db = caminho_db
        self._inicializar_banco()

    def _inicializar_banco(self):
        with sqlite3.connect(self.caminho_db) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tarefas (
                    id TEXT PRIMARY KEY,
                    titulo TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    prioridade TEXT NOT NULL,
                    prazo TEXT,
                    horario TEXT,
                    duracao_estimada_horas REAL,
                    status TEXT NOT NULL,
                    arquivo_json TEXT NOT NULL
                )
            """)

    def salvar_tarefa(self, tarefa: Task) -> dict:
        tarefa_id = str(uuid.uuid4())[:8]
        caminho_arquivo = self.pasta_json / f"tarefa_{tarefa_id}.json"

        dados_dict = json.loads(tarefa.model_dump_json())
        dados_dict["id"] = tarefa_id

        with open(caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(dados_dict, f, ensure_ascii=False, indent=2)

        with sqlite3.connect(self.caminho_db) as conn:
            conn.execute(
                """
                INSERT INTO tarefas (id, titulo, categoria, prioridade, prazo, horario, duracao_estimada_horas, status, arquivo_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tarefa_id,
                    tarefa.titulo,
                    tarefa.categoria,
                    tarefa.prioridade,
                    tarefa.prazo.isoformat() if tarefa.prazo else None,
                    tarefa.horario,
                    tarefa.duracao_estimada_horas,
                    tarefa.status,
                    str(caminho_arquivo),
                ),
            )
        return dados_dict

    def listar_tarefas(self) -> list[dict]:
        self._sincronizar_com_arquivos()
        with sqlite3.connect(self.caminho_db) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM tarefas")
            return [dict(linha) for linha in cursor.fetchall()]

    def buscar_por_id(self, task_id: str) -> dict | None:
        self._sincronizar_com_arquivos()
        with sqlite3.connect(self.caminho_db) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM tarefas WHERE id = ?", (task_id,))
            linha = cursor.fetchone()
            return dict(linha) if linha else None

    def atualizar_tarefa(self, task_id: str, campos_atualizados: dict) -> dict | None:
        caminho_arquivo = self.pasta_json / f"tarefa_{task_id}.json"
        if not caminho_arquivo.exists():
            return None

        with open(caminho_arquivo, "r", encoding="utf-8") as f:
            dados = json.load(f)

        for chave, valor in campos_atualizados.items():
            if valor is not None:
                dados[chave] = valor.isoformat() if hasattr(valor, "isoformat") else valor

        with open(caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)

        with sqlite3.connect(self.caminho_db) as conn:
            conn.execute(
                """
                UPDATE tarefas
                SET titulo = ?, categoria = ?, prioridade = ?, prazo = ?, horario = ?, duracao_estimada_horas = ?, status = ?
                WHERE id = ?
                """,
                (
                    dados["titulo"],
                    dados["categoria"],
                    dados["prioridade"],
                    dados["prazo"],
                    dados.get("horario"),
                    dados["duracao_estimada_horas"],
                    dados["status"],
                    task_id,
                ),
            )
        return dados

    def excluir_tarefa(self, task_id: str) -> bool:
        caminho_arquivo = self.pasta_json / f"tarefa_{task_id}.json"
        if not caminho_arquivo.exists():
            return False

        caminho_arquivo.unlink()
        with sqlite3.connect(self.caminho_db) as conn:
            conn.execute("DELETE FROM tarefas WHERE id = ?", (task_id,))
        return True

    def _sincronizar_com_arquivos(self):
        arquivos_existentes = {str(p) for p in self.pasta_json.glob("*.json")}
        with sqlite3.connect(self.caminho_db) as conn:
            cursor = conn.execute("SELECT id, arquivo_json FROM tarefas")
            for tarefa_id, caminho in cursor.fetchall():
                if caminho not in arquivos_existentes:
                    conn.execute("DELETE FROM tarefas WHERE id = ?", (tarefa_id,))