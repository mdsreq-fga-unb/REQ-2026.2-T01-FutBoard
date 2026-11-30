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