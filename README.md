# 🧠 Assistente Inteligente de Tarefas (StackSpot AI)

Um assistente de terminal em Python que funciona como uma secretária pessoal: você conversa com ele em linguagem natural para criar, listar, atualizar ou excluir tarefas, e ele tira dúvidas quando falta alguma informação antes de salvar tudo automaticamente no seu computador.

## Como usar:

### 🚀 1. Criar o ambiente virtual na sua máquina e instalar as dependências
No terminal, dentro da pasta do projeto, execute:

Windows (PowerShell):
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 🔑 2. Configurar o Agente e pegar suas credenciais na StackSpot AI
1. Acesse o portal da StackSpot AI e faça login na sua conta.
2. **Credenciais da Conta:** No menu do seu perfil (ou na aba *Integração de API* de qualquer agente), gere uma Credencial de Serviço e copie seu `Client ID` e `Client Key`.
3. **Criar o Agente (Agent Slug):** Crie um agente novo copiando exatamente o System Prompt do arquivo `assistente_de_tarefas.md` (dentro da pasta `agentes/`) e copie o Slug dele na aba *Integração de API*.

### ⚙️ 3. Configurar o seu arquivo `.env`
Na raiz do projeto, crie um arquivo chamado `.env` (baseado no `.env.example`) e preencha com os seus dados:
```env
STACKSPOT_REALM=zup
STACKSPOT_CLIENT_ID=cole_seu_client_id_aqui
STACKSPOT_CLIENT_KEY=cole_sua_client_key_aqui
STACKSPOT_AGENT_SLUG=cole_o_slug_do_seu_agente_aqui
```

### ▶️ 4. Executar a aplicação
Com o ambiente virtual ativo, rode:
```bash
python main.py
```

**Como interagir no terminal:**
- **Conversa natural (Ferramentas):** Peça naturalmente para criar, listar, atualizar, excluir, filtrar por categoria ou ver estatísticas das tarefas. Se faltar data, horário ou duração, o assistente pergunta antes de cadastrar.
- **`sair`:** Encerra o programa.

### 💬 Exemplo de interação
```text
Usuário: quero ir pra academia
IA: Com certeza! Para qual dia, horário e quanto tempo você pretende ficar na academia?

Usuário: hoje às 19 horas e treinar uma hora
IA: Vou cadastrar sua tarefa de academia hoje às 19h.
[Executando create_task()]

IA: Tarefa cadastrada com sucesso!
- [d22f706c] Ir para a academia | Categoria: Saúde | Prioridade: Alta | Prazo: 03/12/2026 às 19:00 | Duração estimada: 1h

Usuário: pode excluir essa tarefa
IA: Vou excluir essa tarefa.
[Executando delete_task()]
⚠️  Confirmação necessária: deseja realmente excluir 'Ir para a academia' (ID: d22f706c)? (s/n)
> s
IA: Tarefa excluída com sucesso!
```
