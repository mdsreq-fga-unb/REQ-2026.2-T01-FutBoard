# Evidências — Iteração 9
**Período:** 02/11/2026 a 09/11/2026 <br>
**Histórias trabalhadas:** [US14](../Requisitos-de-Software.md#rf14), [US22](../Requisitos-de-Software.md#rf22), [US24](../Requisitos-de-Software.md#rf24), [US27](../Requisitos-de-Software.md#rf27), [US28](../Requisitos-de-Software.md#rf28)

---

## Engenharia de Requisitos { #eng-requisitos }

### Gravações e Atas

| História / Registro | Validação do Protótipo (Representação) | Validação da Funcionalidade (Software) | Descrição |
| :--- | :--- | :--- | :--- |
| **[US14](../Requisitos-de-Software.md#rf14)** | [Print WhatsApp 05/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-0511-prototipos-us14-us22-us27-us28.png)<br>[Print WhatsApp 06/11 — Validação](../../assets/evidencias/whatsapp/whatsapp-0611-validacao.png) | [Validação Funcional — US14](https://youtu.be/oLt5PNrJ0cU?si=QVZwtGtM8krkfU13) | Editar atividade na sessão: protótipo validado via WhatsApp e funcionalidade validada em vídeo no software executável. |
| **[US22](../Requisitos-de-Software.md#rf22)** | [Print WhatsApp 05/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-0511-prototipos-us14-us22-us27-us28.png)<br>[Print WhatsApp 06/11 — Validação](../../assets/evidencias/whatsapp/whatsapp-0611-validacao.png) | [Validação Funcional — US22](https://youtu.be/C3y7f0vbFWE) | Exibir indicador de treino: protótipo validado via WhatsApp e funcionalidade validada em vídeo no software executável. |
| **[US24](../Requisitos-de-Software.md#rf24)** | [Print WhatsApp 12/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-1211-prototipo-us24.png) | [Validação Funcional — US24](https://youtu.be/DzKu3H2TZ1o) | Consultar informação de atividade do treino: protótipo enviado em 12/11 ([EXC-03](../dor-dod.md#914-registro-de-excecoes-do-definition-of-ready-dor)) e funcionalidade validada em vídeo no software executável. |
| **[US27](../Requisitos-de-Software.md#rf27)** | [Print WhatsApp 05/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-0511-prototipos-us14-us22-us27-us28.png)<br>[Print WhatsApp 06/11 — Validação](../../assets/evidencias/whatsapp/whatsapp-0611-validacao.png) | [Validação Funcional — US27](https://youtu.be/FJ2CHatFoSA) | Criar conta: protótipo validado via WhatsApp e funcionalidade validada em vídeo no software executável. |
| **[US28](../Requisitos-de-Software.md#rf28)** | [Print WhatsApp 05/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-0511-prototipos-us14-us22-us27-us28.png)<br>[Print WhatsApp 06/11 — Validação](../../assets/evidencias/whatsapp/whatsapp-0611-validacao.png) | [Validação Funcional — US28](https://youtu.be/FJ2CHatFoSA) | Fazer login: protótipo validado via WhatsApp e funcionalidade validada em vídeo no software executável. |
| **Atas da Equipe** | [Ata 02/11 (Reunião Equipe 16)](../../atas-reunioes/reunioes-da-equipe.md#reuniao-da-equipe-16) | — | Abertura da Iteração 9, inclusão das histórias de controle de acesso (US27 e US28) e divisão das tarefas entre a equipe. |

### Protótipos

=== "Baixa Fidelidade"

    === "US14"
        ![Editar atividade na sessão](../../assets/evidencias/US14_editar_atividade_sessao_formulario.jpeg)
        *Figura 1: Formulário de edição de atividade na sessão.*

        ![Lista de atividades atualizada](../../assets/evidencias/US14_lista_atualizada.jpeg)
        *Figura 2: Listagem de atividades da sessão atualizada após edição.*

    === "US22"
        ![Indicadores de treino](../../assets/evidencias/US22_indicadores_treino.jpeg)
        *Figura 1: Visualização dos indicadores do treino.*

    === "US24"
        ![Consultar informação da atividade](../../assets/evidencias/US24_consultar_informacao_atividade_treino.jpeg)
        *Figura 1: Consulta de informações detalhadas da atividade do treino.*

    === "US27"
        ![Criar conta](../../assets/evidencias/US27_criar_conta.jpeg)
        *Figura 1: Formulário de cadastro de nova conta.*

        ![Confirmação de conta criada](../../assets/evidencias/US27_confirmacao_conta_criada.jpeg)
        *Figura 2: Confirmação de criação de conta com sucesso.*

    === "US28"
        ![Login](../../assets/evidencias/US28_login.jpeg)
        *Figura 1: Tela de login e autenticação de usuário.*

### Registro de Decisões e Matriz de Impacto { #registro-de-decisoes }

| ID | Decisão | Evidência | Impacto nos artefatos | Status |
| :---: | :--- | :--- | :--- | :---: |
| D09 | **16/11** — RF27 e RF28 reclassificados de Q4 para Q1 e incluídos no MVP. | [Backlog do Produto](../backlog_do_produto.md) | Atualizados: backlog, RF27, RF28, US, critérios, protótipo e código implementado na branch principal ([PR #57](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/57)). | [x] |

---

## Definition of Done { #dod }

### Checklist por História — Iteração 9

=== "US14"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US14](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/35) | [x] |
    | O código foi integrado na branch main e revisado? | Backend ([PR #54](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/54)) e frontend ([`18d654f`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/18d654fe553090e17a2bbdebeeea194b7fef195c) via [PR #55](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/55)), integrados na `main` pelo [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) ([`60da765`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/60da76516964389f13aefc4dc389cea26d9956ea)); testes unitários integrados na `main` no commit [`6d0a203`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/6d0a203618f0d835b78727c86fd1c90e0fa73bfc). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/35#issuecomment-7264644866). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/35#issuecomment-7294409786) | [X] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Sim, ao alterar uma atividade ela é refletida diretamente na biblioteca | [X] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US14](https://youtu.be/oLt5PNrJ0cU?si=QVZwtGtM8krkfU13) | [x] |

=== "US22"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US22](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/40) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #62](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/62), integrado na `main` pelo [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) ([`60da765`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/60da76516964389f13aefc4dc389cea26d9956ea)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/40#issuecomment-7279916746). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02 e RNF04`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/40#issuecomment-7297077476) | [X] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/40#issuecomment-7297077476) | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US22](https://youtu.be/C3y7f0vbFWE) | [x] |

=== "US24"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US24](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/42) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #66](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/66), integrado na `main` pelo [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) ([`60da765`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/60da76516964389f13aefc4dc389cea26d9956ea)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/42#issuecomment-7116059284). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/42#issuecomment-7296962423) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Nao se aplica, pois ao selecionar um filtro nada dependente é alterado. Apenas há a alteracao nas informacoes exibidas | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US24](https://youtu.be/DzKu3H2TZ1o) | [x] |

=== "US27"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US27](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/43) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #91](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/91) e [PR #92](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/92), integrados na `main` pelo [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) ([`60da765`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/60da76516964389f13aefc4dc389cea26d9956ea)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/43#issuecomment-7280499970). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | Cadastro com bcrypt e salt individual. [Evidências do RNF01](../evidencias-rnfs/RNF01.md). Evidência do RNF02 pendente neste checklist. | [] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](insira o link aqui) | [] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US27](https://youtu.be/FJ2CHatFoSA) | [x] |

=== "US28"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US28](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/44#issue-6273864673) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #91](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/91) e [PR #92](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/92), integrados na `main` pelo [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) ([`60da765`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/60da76516964389f13aefc4dc389cea26d9956ea)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/44#issuecomment-7280634595). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? |RNF verificado em [`Evidencia RNF01`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/44#issuecomment-7296894712) e [`Evidencia RNF02`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/44#issuecomment-7296915718) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Nao se aplica pois trata de login | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US28](https://youtu.be/FJ2CHatFoSA) | [x] |

---

<div class="admonition info">
<p class="admonition-title">US disponíveis ao final da Iteração 9 (02/11/2026 a 09/11/2026)</p>
<ul>
<li><strong>US07</strong> — Cadastrar microciclo</li>
<li><strong>US08</strong> — Editar microciclo</li>
<li><strong>US16</strong> — Cadastrar sessão</li>
<li><strong>US17</strong> — Editar sessão</li>
</ul>
</div>

