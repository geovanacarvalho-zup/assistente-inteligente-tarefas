import json
import os
from datetime import date
import requests
from dotenv import load_dotenv
from pydantic import ValidationError
from models import AgentDecision

load_dotenv()


def _extrair_json_limpo(texto_bruto: str) -> str:
    texto = texto_bruto.strip()
    if texto.startswith("```json"):
        texto = texto[7:]
    elif texto.startswith("```"):
        texto = texto[3:]
    if texto.endswith("```"):
        texto = texto[:-3]
    return texto.strip()


class StackSpotAssistantClient:
    def __init__(self):
        self.realm = os.getenv("STACKSPOT_REALM")
        self.client_id = os.getenv("STACKSPOT_CLIENT_ID")
        self.client_key = os.getenv("STACKSPOT_CLIENT_KEY")
        self.agent_slug = os.getenv("STACKSPOT_AGENT_SLUG")
        self.historico: list[dict[str, str]] = []

        if not all([self.realm, self.client_id, self.client_key, self.agent_slug]):
            raise ValueError("Credenciais da StackSpot não encontradas no arquivo .env.")

    def _obter_token(self) -> str:
        protocolo = "https://"
        dominio_idm = "idm.stackspot.com"
        url = f"{protocolo}{dominio_idm}/{self.realm}/oidc/oauth/token"
        payload = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_key,
        }
        resposta = requests.post(url, data=payload, timeout=30)
        resposta.raise_for_status()
        return resposta.json()["access_token"]

    def registrar_turno(self, autor: str, conteudo: str):
        self.historico.append({"autor": autor, "conteudo": conteudo})
        if len(self.historico) > 12:
            self.historico = self.historico[-12:]

    def consultar_agente(self, mensagem_atual: str) -> AgentDecision:
        token = self._obter_token()
        protocolo = "https://"
        dominio_genai = "genai-inference-app.stackspot.com"
        url = f"{protocolo}{dominio_genai}/v1/agent/{self.agent_slug}/chat"
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

        hoje = date.today().isoformat()
        historico_formatado = "\n".join(
            f"- {item['autor']}: {item['conteudo']}" for item in self.historico
        ) or "Nenhum histórico anterior."

        user_prompt = (
            f"Data atual: {hoje}\n\n"
            f"Histórico da conversa:\n{historico_formatado}\n\n"
            f"Entrada atual:\n{mensagem_atual}"
        )

        body = {"streaming": False, "user_prompt": user_prompt, "stackspot_knowledge": False}
        resposta = requests.post(url, json=body, headers=headers, timeout=60)
        resposta.raise_for_status()

        conteudo_bruto = resposta.json().get("message", "")
        conteudo_limpo = _extrair_json_limpo(conteudo_bruto)

        try:
            dados = json.loads(conteudo_limpo)
            return AgentDecision(**dados)
        except (json.JSONDecodeError, ValidationError) as erro:
            raise ValueError(f"Resposta da IA fora do contrato JSON: {erro}\nBruto: {conteudo_bruto}")