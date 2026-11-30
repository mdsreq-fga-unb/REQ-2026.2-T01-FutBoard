# FutBoard ⚽📋

> **Repositório da disciplina de Requisitos de Software — 2026.2 — Turma 01**  
> **Universidade de Brasília (UnB) — Faculdade de Ciências e Tecnologias em Engenharia (FCTE)**

---

## 📖 Sobre o Projeto

O **FutBoard** é uma aplicação web desenvolvida para otimizar o planejamento, gerenciamento e análise dos treinamentos de futebol de base, tendo como público-alvo inicial a comissão técnica da categoria Sub-17 do **Canaã Esporte Clube**. O projeto surgiu da necessidade de substituir o acompanhamento esportivo fragmentado, anteriormente realizado por meio de planilhas e dashboards estáticos, por uma solução centralizada e estruturada.

A plataforma permite organizar o planejamento esportivo em **macrociclos, mesociclos, microciclos e sessões de treinamento**, além de registrar atividades, acompanhar indicadores em dashboards analíticos e gerar relatórios em PDF. Desenvolvido no contexto da disciplina de **Requisitos de Software da UnB**, o FutBoard teve seu MVP implementado e disponibilizado online, a partir de um processo iterativo de desenvolvimento e validação com o cliente.

---

## 🌐 Acesse o FutBoard

O FutBoard está disponível online para demonstração de suas funcionalidades, sem necessidade de instalação.

### 🚀 Aplicação Web

**🔗 [Acessar o FutBoard](https://req-2026-2-t01-futboard-1.onrender.com/)**

### 🔐 Credenciais de Demonstração

Utilize as seguintes credenciais para explorar o sistema:

| Campo | Credencial |
|---|---|
| **E-mail** | `demo@futboard.com` |
| **Senha** | `Requisitos123` |

> **Nota:** As credenciais são destinadas à demonstração do sistema. Por estar hospedada no Render, a aplicação pode apresentar um tempo de carregamento inicial maior após períodos de inatividade, dependendo da configuração do serviço.

---

## ✨ Funcionalidades

O **FutBoard** centraliza o planejamento, gerenciamento e análise dos treinamentos de futebol, oferecendo à comissão técnica as seguintes funcionalidades:

- 🔐 **Autenticação e Controle de Acesso:** Cadastro, login e gerenciamento de permissões de usuários.
- 📅 **Periodização Esportiva:** Organização do planejamento em macrociclos, mesociclos e microciclos.
- ⚽ **Sessões de Treinamento:** Registro e gerenciamento de sessões e suas atividades.
- 📚 **Biblioteca de Atividades:** Cadastro e reutilização de atividades, comportamentos táticos e atributos técnicos.
- 📊 **Dashboard Analítico:** Visualização de indicadores, gráficos e análises comparativas dos treinamentos.
- 📄 **Relatórios:** Geração de relatórios individuais de sessões de treinamento em PDF.

---

## 📚 Documentação

A documentação de Engenharia de Requisitos do FutBoard está disponível no **GitHub Pages**, utilizando **MkDocs Material** para organização e publicação dos artefatos produzidos ao longo do projeto.

| Versão | Acesso |
|---|---|
| 📖 Documentação Atual (`main`) | [Acessar documentação](https://mdsreq-fga-unb.github.io/REQ-2026.2-T01-FutBoard/latest/) |
| 📦 Entrega — Unidade 03 | [Acessar entrega](https://mdsreq-fga-unb.github.io/REQ-2026.2-T01-FutBoard/Entrega-Unidade-03/) |
| 📦 Entrega — Unidade 02 | [Acessar entrega](https://mdsreq-fga-unb.github.io/REQ-2026.2-T01-FutBoard/Entrega-Unidade-02/) |
| 📦 Entrega — Unidade 01 | [Acessar entrega](https://mdsreq-fga-unb.github.io/REQ-2026.2-T01-FutBoard/Entrega-Unidade-01/) |

A documentação contempla a visão do produto, elicitação e análise de requisitos, backlog, protótipos, critérios de aceitação, rastreabilidade, planejamento e evidências de validação com o cliente.

---

## 🛠️ Arquitetura e Stack Tecnológica

O FutBoard utiliza uma **arquitetura cliente-servidor**, com frontend e backend desacoplados, comunicação por API REST e persistência em banco de dados relacional.

| Camada | Tecnologias | Responsabilidade |
|---|---|---|
| **Frontend** | React 19, Vite 6, Tailwind CSS 3, Sass e Axios | Interface, navegação e visualização dos dados. |
| **Backend** | Python 3.12, Django 5.2 e Django REST Framework | API REST, autenticação e regras de negócio. |
| **Banco de Dados** | PostgreSQL 16 | Armazenamento dos usuários, ciclos e treinamentos. |
| **Infraestrutura** | Docker, Docker Compose e Render | Ambiente de desenvolvimento e hospedagem. |
| **Documentação** | MkDocs Material e GitHub Pages | Publicação dos artefatos de Engenharia de Requisitos. |
| **CI/CD** | GitHub Actions | Testes automatizados e publicação da documentação. |

A comunicação entre frontend e backend é realizada por requisições HTTP à API REST, com autenticação baseada em **JSON Web Tokens (JWT)**.

---

## 📂 Estrutura do Projeto

O repositório está organizado em módulos para separar as responsabilidades da aplicação.

```text
REQ-2026.2-T01-FutBoard/
│
├── .github/
│   └── workflows/
│       ├── ci.yml                 # Integração contínua
│       └── deploy.yml             # Publicação da documentação
│
├── backend/                        # API Django + DRF
│   ├── apps/
│   │   ├── ciclos/                # Macrociclos, mesociclos e microciclos
│   │   ├── treinos/               # Sessões, atividades, dashboard e relatórios
│   │   └── usuarios/              # Autenticação e controle de acesso
│   ├── futboard_core/             # Configurações do Django
│   ├── manage.py
│   └── requirements.txt
│
├── frontend/                       # Aplicação React + Vite
│   ├── src/
│   │   ├── components/            # Componentes reutilizáveis
│   │   ├── pages/                 # Páginas da aplicação
│   │   └── services/              # Integração com a API
│   └── package.json
│
├── docs/                           # Documentação de Requisitos
├── .env.example                    # Modelo de variáveis de ambiente
├── docker-compose.yml              # Orquestração dos serviços
├── mkdocs.yml                      # Configuração do MkDocs
└── README.md                       # Documentação principal
```

---

## 🚀 Como Executar o Projeto Localmente

O FutBoard utiliza **Docker Compose** para facilitar a configuração e execução do frontend, backend e banco de dados.

### 1. Pré-requisitos

Certifique-se de ter instalado:

- [Git](https://git-scm.com/)
- [Docker](https://www.docker.com/)
- Docker Compose v2

### 2. Clonar o repositório

```bash
git clone https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard.git

cd REQ-2026.2-T01-FutBoard
```

### 3. Configurar as variáveis de ambiente

Na raiz do projeto, crie o arquivo `.env` a partir do modelo disponível:

**Linux/macOS:**

```bash
cp .env.example .env
```

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

O arquivo `.env.example` contém as configurações padrão para desenvolvimento local.

> **Importante:** Nunca versione o arquivo `.env` contendo credenciais ou informações sensíveis.

### 4. Iniciar a aplicação

Execute:

```bash
docker compose up -d --build
```

O Docker Compose inicializará automaticamente:

1. **PostgreSQL:** banco de dados da aplicação.
2. **Backend Django:** API REST e aplicação das migrações pendentes.
3. **Frontend React:** interface web do FutBoard.

### 5. Acessar os serviços

Após a inicialização, os serviços estarão disponíveis nos seguintes endereços:

| Serviço | Endereço |
|---|---|
| 🌐 Frontend | http://localhost:5173 |
| ⚙️ API REST | http://localhost:8000/api/ |
| 💚 Healthcheck | http://localhost:8000/api/health/ |
| 🔐 Django Admin | http://localhost:8000/admin/ |
| 🗄️ PostgreSQL | localhost:5432 |

### 6. Criar um usuário administrador

Para administrar contas no ambiente local, crie um superusuário:

```bash
docker compose exec backend python manage.py createsuperuser
```

Siga as instruções do terminal e utilize as credenciais criadas para acessar o Django Admin.

O administrador poderá gerenciar as solicitações de acesso, incluindo aprovação, recusa e revogação de contas.

> **Nota:** As credenciais da demonstração online não são criadas automaticamente no ambiente local.

---

## 🔄 CI/CD

O FutBoard utiliza **GitHub Actions** para integração contínua e publicação da documentação, além do **Render** para hospedagem da aplicação.

### Integração Contínua (CI)

O workflow [`ci.yml`](.github/workflows/ci.yml) é executado em Pull Requests e pushes na `main`, realizando:

- **Backend:** verificações do Django, testes automatizados e análise com Ruff (atualmente configurada para `apps/ciclos`).
- **Frontend:** lint com ESLint, testes automatizados e build de produção com Vite.

### Entrega Contínua (CD)

- **Documentação:** publicada automaticamente no GitHub Pages pelo workflow [`deploy.yml`](.github/workflows/deploy.yml).
- **Aplicação:** hospedada no Render, utilizando atualmente a branch `staging` como referência de implantação.

O fluxo de desenvolvimento adotado pela equipe é:

```text
Branch de funcionalidade
          ↓
Pull Request + CI
          ↓
Revisão e integração na staging
          ↓
Validação das funcionalidades
          ↓
Pull Request para main
          ↓
Consolidação da entrega
```

A configuração de implantação da aplicação poderá ser ajustada para utilizar a `main` como referência, conforme a definição do fluxo definitivo de entrega.

---

## 💻 Comandos Úteis

Os principais comandos para desenvolvimento e manutenção local são:

| Comando | Descrição |
|---|---|
| `docker compose up -d` | Inicia os serviços. |
| `docker compose down` | Encerra os serviços. |
| `docker compose ps` | Exibe o estado dos contêineres. |
| `docker compose logs -f` | Acompanha os logs da aplicação. |
| `docker compose exec backend python manage.py migrate` | Aplica as migrações do banco. |
| `docker compose exec backend python manage.py test` | Executa os testes do backend. |
| `docker compose exec backend python manage.py check` | Verifica as configurações do Django. |
| `docker compose exec frontend npm test` | Executa os testes do frontend. |
| `docker compose exec frontend npm run lint` | Executa a análise estática do frontend. |
| `docker compose exec frontend npm run build` | Gera o build do frontend. |

Para reconstruir as imagens após alterações nas dependências:

```bash
docker compose up -d --build
```

Para executar as verificações de qualidade do backend com Ruff:

```bash
docker compose exec backend ruff check .
docker compose exec backend ruff format --check .
```

> **Atenção:** O comando `docker compose down -v` também remove os volumes associados ao projeto, podendo apagar os dados do banco de desenvolvimento.

---

## 👥 Equipe e Cliente

O FutBoard foi desenvolvido por estudantes da **Universidade de Brasília (UnB/FCTE)**, no contexto da disciplina de Requisitos de Software — 2026.2, Turma 01.

**Cliente:** Canaã Esporte Clube — Comissão Técnica Sub-17.

As informações sobre a equipe de desenvolvimento, reuniões, entregas e validações estão disponíveis na [documentação oficial do projeto](https://mdsreq-fga-unb.github.io/REQ-2026.2-T01-FutBoard/latest/).

---

**FutBoard ⚽ — Planejamento, organização e análise de treinamentos em uma única plataforma.**