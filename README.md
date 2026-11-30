## 🌐 Acesse o FutBoard

O **FutBoard** está disponível online. Acesse a aplicação para explorar suas funcionalidades de planejamento, gerenciamento e análise de treinamentos de futebol.

### 🚀 Aplicação Web

**🔗 [Clique aqui para acessar o FutBoard](https://req-2026-2-t01-futboard-1.onrender.com/)**

### 🔐 Credenciais de Demonstração

Para conhecer o sistema, utilize as seguintes credenciais:

| Campo | Credencial |
|---|---|
| **E-mail** | `demo@futboard.com` |
| **Senha** | `Requisitos123` |

### 📋 Como utilizar

1. Acesse o site pelo link disponibilizado acima.
2. Entre utilizando as credenciais de demonstração.
3. Explore o planejamento esportivo por macrociclos, mesociclos e microciclos.
4. Consulte as sessões de treinamento e a biblioteca de atividades.
5. Visualize os indicadores e gráficos no dashboard.

> **Nota:** As credenciais são destinadas à demonstração das funcionalidades do FutBoard.

## Sobre o Projeto

O **FutBoard** é uma aplicação web desenvolvida para otimizar o planejamento, o gerenciamento e a análise dos treinamentos de equipes de futebol de base, tendo como público-alvo inicial a comissão técnica da categoria Sub-17 do **Canaã Esporte Clube**.

O projeto surgiu da necessidade de substituir processos fragmentados de acompanhamento esportivo, anteriormente realizados por meio de planilhas e dashboards estáticos, por uma solução centralizada e estruturada que facilite a organização das informações e apoie a tomada de decisão da comissão técnica.

A aplicação permite organizar o planejamento esportivo em **macrociclos, mesociclos, microciclos e sessões de treinamento**, além de cadastrar atividades, comportamentos táticos e atributos técnicos. O sistema também disponibiliza um **dashboard analítico**, com indicadores e visualizações gráficas dos treinamentos registrados, e permite a **geração de relatórios individuais em PDF**.

Desenvolvido no contexto da disciplina de **Requisitos de Software da Universidade de Brasília (UnB/FCTE)**, no semestre 2026.2, o FutBoard foi construído a partir de práticas de Engenharia de Requisitos, incluindo elicitação, análise, modelagem, priorização, validação com o cliente e desenvolvimento iterativo.

O **MVP (Produto Mínimo Viável)** encontra-se implementado e disponibilizado em ambiente web, permitindo que suas funcionalidades sejam acessadas e demonstradas sem necessidade de instalação local.

## Funcionalidades

O **FutBoard** reúne funcionalidades voltadas ao planejamento, gerenciamento e análise de treinamentos de futebol, permitindo à comissão técnica organizar suas atividades e acompanhar indicadores esportivos em uma única plataforma.

### 🔐 Autenticação e Controle de Acesso
- Cadastro e autenticação de usuários por e-mail e senha.
- Controle de acesso mediante aprovação de contas.
- Gerenciamento de solicitações de acesso, incluindo aprovação, recusa e revogação.

### 📅 Planejamento e Periodização Esportiva
- Criação, edição e consulta de macrociclos, mesociclos e microciclos.
- Organização hierárquica dos ciclos de treinamento.
- Planejamento de sessões vinculadas aos respectivos microciclos.

### ⚽ Gerenciamento de Treinamentos
- Cadastro, edição e consulta de sessões de treinamento.
- Registro de atividades realizadas em cada sessão.
- Associação de informações técnicas e táticas às atividades.
- Organização das sessões conforme o planejamento esportivo.

### 📚 Biblioteca de Atividades
- Cadastro, edição e consulta de atividades de treinamento.
- Reutilização de atividades previamente cadastradas.
- Gerenciamento de comportamentos táticos e atributos técnicos.

### 📊 Dashboard Analítico
- Visualização de indicadores gerais dos treinamentos.
- Gráficos relacionados às atividades, comportamentos táticos e atributos técnicos.
- Análise da distribuição dos treinamentos por diferentes dimensões esportivas.
- Filtros por período e ciclos de treinamento.
- Análises comparativas para apoiar a avaliação do planejamento esportivo.

### 📄 Relatórios de Treinamento
- Consulta de informações consolidadas de sessões de treinamento.
- Geração de relatórios individuais em PDF.
- Apresentação de indicadores e gráficos relacionados às atividades realizadas.

> **Nota:** As funcionalidades descritas correspondem aos recursos implementados no projeto. A disponibilidade no ambiente publicado depende da versão implantada.

## Implantação da Aplicação

O FutBoard está hospedado na plataforma **Render**, permitindo o acesso à aplicação web sem necessidade de instalação local.

**Ambiente publicado:** [FutBoard — Render](https://req-2026-2-t01-futboard-1.onrender.com/)

Atualmente, o processo de implantação utiliza a branch `staging` como referência para a versão disponibilizada no ambiente hospedado.

O repositório adota duas branches principais no fluxo de integração:

- **`staging`:** ambiente de integração e validação das funcionalidades desenvolvidas.
- **`main`:** branch principal do repositório, destinada à consolidação das entregas do projeto.

O fluxo de implantação poderá ser atualizado conforme a evolução das práticas de integração e entrega contínua adotadas pela equipe.

A documentação de Engenharia de Requisitos é publicada separadamente no GitHub Pages, por meio do GitHub Actions.

## 🔄 CI/CD

O FutBoard utiliza práticas de **Integração Contínua (CI)** e **Entrega Contínua (CD)** para verificar a qualidade do código, integrar funcionalidades e disponibilizar a documentação e a aplicação web.

### Integração Contínua (CI)

O projeto utiliza o **GitHub Actions** para executar verificações automatizadas por meio do workflow [`ci.yml`](.github/workflows/ci.yml).

A pipeline é acionada automaticamente na abertura ou atualização de Pull Requests e em pushes realizados na branch `main`.

As verificações incluem:

**Backend (Django + Django REST Framework):**
- Verificação das configurações do Django (`manage.py check`).
- Execução dos testes automatizados do backend.
- Análise estática e verificação de formatação com Ruff, atualmente configuradas no workflow para o módulo `apps/ciclos`.

**Frontend (React + Vite):**
- Instalação das dependências com `npm ci`.
- Análise estática do código utilizando ESLint.
- Execução dos testes automatizados do frontend.
- Geração do build de produção com Vite.

Essas verificações auxiliam na identificação de erros e regressões durante o desenvolvimento e a integração das funcionalidades.

### Entrega Contínua (CD)

O projeto possui dois processos de publicação: a documentação de Engenharia de Requisitos e a aplicação web.

**📚 Documentação — GitHub Pages**

A documentação é publicada automaticamente pelo GitHub Actions, utilizando o workflow [`deploy.yml`](.github/workflows/deploy.yml).

O processo utiliza **MkDocs Material** e **Mike** para gerar e gerenciar as versões da documentação.

A publicação ocorre após pushes nas branches configuradas no workflow, incluindo `main`, `Entrega-Unidade-01` e `Entrega-Unidade-02`.

🔗 [Acessar documentação do FutBoard](https://mdsreq-fga-unb.github.io/REQ-2026.2-T01-FutBoard/latest/)

**🌐 Aplicação Web — Render**

O FutBoard está implantado na plataforma **Render**, permitindo o acesso à aplicação pela internet, sem necessidade de instalação local.

🔗 [Acessar aplicação FutBoard](https://req-2026-2-t01-futboard-1.onrender.com/)

Atualmente, a implantação utiliza a branch `staging` como referência, conforme a configuração informada pela equipe.

O processo poderá ser ajustado para utilizar a branch `main` como referência de publicação, após a definição do fluxo definitivo de entrega.

A publicação da aplicação é realizada separadamente do workflow de documentação do GitHub Pages.

### Fluxo de Desenvolvimento

O desenvolvimento do FutBoard utiliza branches de funcionalidade, Pull Requests e revisões de código para organizar a integração das entregas.

O fluxo adotado pela equipe é representado a seguir:

```text
Branch de funcionalidade
          ↓
Desenvolvimento e testes
          ↓
Pull Request para staging
          ↓
CI: testes, lint e build
          ↓
Revisão e aprovação
          ↓
Merge na staging
          ↓
Integração e validação
          ↓
Pull Request para main
          ↓
CI e revisão
          ↓
Merge na main
          ↓
Publicação da documentação
no GitHub Pages
```

A implantação da aplicação no Render utiliza atualmente a `staging` como referência, enquanto a `main` concentra as entregas consolidadas do projeto.

A separação entre integração, validação e consolidação permite organizar o desenvolvimento e reduzir o risco de incorporar alterações não verificadas à versão principal.