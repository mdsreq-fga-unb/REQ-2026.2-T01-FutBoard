# Evidências — Iteração 10
**Período:** 09/11/2026 a 16/11/2026 <br>
**Histórias trabalhadas:** [US25](../Requisitos-de-Software.md#rf25), [US26](../Requisitos-de-Software.md#rf26), [US32](../Requisitos-de-Software.md#rf32), [US35](../Requisitos-de-Software.md#rf35), [US38](../Requisitos-de-Software.md#rf38)

---

## Engenharia de Requisitos { #eng-requisitos }

### Gravações e Atas

| História / Registro | Validação do Protótipo (Representação) | Validação da Funcionalidade (Software) | Descrição |
| :--- | :--- | :--- | :--- |
| **[US25](../Requisitos-de-Software.md#rf25)** | [Print WhatsApp 12/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-1211-prototipos-iteracao-10.png) | [Validação Funcional — US25](https://youtu.be/C3y7f0vbFWE) | Gerar relatório de treino: protótipo enviado em 12/11 ([EXC-04](../dor-dod.md#914-registro-de-excecoes-do-definition-of-ready-dor)) e funcionalidade validada em vídeo no software executável. |
| **[US26](../Requisitos-de-Software.md#rf26)** | [Print WhatsApp 12/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-1211-prototipos-iteracao-10.png)<br>[Print WhatsApp 12/11 — Validação D10](../../assets/evidencias/whatsapp/whatsapp-1211-filtro-tempo.png) | [Validação Funcional — US26](https://youtu.be/DzKu3H2TZ1o) | Alternar unidade de tempo: cliente define filtro para alternar tempo absoluto e relativo sobre o total (D10) e valida a funcionalidade em vídeo. |
| **[US32](../Requisitos-de-Software.md#rf32)** | [Print WhatsApp 12/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-1211-prototipos-iteracao-10.png) | [Validação Funcional — US32](https://youtu.be/C3y7f0vbFWE) | Registrar atributo técnico da atividade: protótipo enviado em 12/11 ([EXC-04](../dor-dod.md#914-registro-de-excecoes-do-definition-of-ready-dor)) e funcionalidade validada em vídeo no software executável. |
| **[US35](../Requisitos-de-Software.md#rf35)** | [Print WhatsApp 12/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-1211-prototipos-iteracao-10.png) | [Validação Funcional — US35](https://youtu.be/DzKu3H2TZ1o) | Consultar informação de espaço do treino: protótipo enviado em 12/11 ([EXC-04](../dor-dod.md#914-registro-de-excecoes-do-definition-of-ready-dor)) e funcionalidade validada em vídeo no software executável. |
| **[US38](../Requisitos-de-Software.md#rf38)** | [Print WhatsApp 12/11 — Envio](../../assets/evidencias/whatsapp/whatsapp-1211-prototipos-iteracao-10.png) | [Validação Funcional — US38](https://youtu.be/DzKu3H2TZ1o) | Consultar informação de princípio tático do treino: protótipo enviado em 12/11 ([EXC-04](../dor-dod.md#914-registro-de-excecoes-do-definition-of-ready-dor)) e funcionalidade validada em vídeo no software executável. |
| **Atas da Equipe** | [Ata 09/11 (Reunião Equipe 17)](../../atas-reunioes/reunioes-da-equipe.md#reuniao-da-equipe-17)<br>[Ata 12/11 (Reunião Equipe 18)](../../atas-reunioes/reunioes-da-equipe.md#reuniao-da-equipe-18) | — | Divisão dos protótipos e acompanhamento do desenvolvimento das histórias da Iteração 10. |

### Protótipos

=== "Baixa Fidelidade"

    === "US25"
        ![Listagem de sessões com a opção de gerar o relatório em PDF](../../assets/evidencias/US25_lista_sessoes.png)
        *Figura 1: Listagem de sessões com a opção de gerar o relatório em PDF.*

        ![Relatório da sessão de treino](../../assets/evidencias/US25_relatorio_pdf.png)
        *Figura 2: Relatório da sessão de treino.*

    === "US26"
        ![Indicadores exibidos em tempo relativo (%)](../../assets/evidencias/US26_tempo_relativo.png)
        *Figura 1: Indicadores exibidos em tempo relativo (%).*

    === "US32"
        ![Formulário de cadastro de atributos técnicos](../../assets/evidencias/US32_novo_atributo_tecnico.png)
        *Figura 1: Formulário de cadastro de atributos técnicos.*

        ![Listagem de atributos técnicos atualizada](../../assets/evidencias/US32_lista_atualizada.png)
        *Figura 2: Listagem de atributos técnicos atualizada.*

    === "US35"
        ![Gráfico de tempo por dimensão do espaço](../../assets/evidencias/US35_consulta_espaco.png)
        *Figura 1: Gráfico de tempo por dimensão do espaço.*

    === "US38"
        ![Gráfico de tempo por princípio tático](../../assets/evidencias/US39_consulta_principio_tatico.png)
        *Figura 1: Gráfico de tempo por princípio tático.*

### Registro de Decisões e Matriz de Impacto { #registro-de-decisoes }

| ID | Decisão | Evidência | Impacto nos artefatos | Status |
| :---: | :--- | :--- | :--- | :---: |
| D10 | **12/11** — Um gráfico com filtro de tempo absoluto e relativo, em vez de dois gráficos; o relativo é calculado sobre o tempo total. | [Print WhatsApp 12/11](../../assets/evidencias/whatsapp/whatsapp-1211-filtro-tempo.png) | Atualizados: RF26, RF36, RF37, RF38, US, RN03, critérios de aceitação, protótipos de dashboards e código frontend do dashboard ([PR #85](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/85), [PR #89](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/89)). | [x] |

---

## Definition of Done { #dod }

### Checklist por História — Iteração 10

=== "US25"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US25](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/56) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #86](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/86), integrado na `main` pelo [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) ([`60da765`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/60da76516964389f13aefc4dc389cea26d9956ea)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/56#issuecomment-7280979706). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02 E r=RNF04`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/56#issuecomment-7297187197) | [X] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/56#issuecomment-7297187197) | [X] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 30/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US25](https://youtu.be/C3y7f0vbFWE) | [x] |

=== "US26"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US26](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/57) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #87](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/87), integrado na `main` pelo [PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103) ([`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/57#issuecomment-7281153691). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia e RNF04 RNF02`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/57#issuecomment-7297255748) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/57#issuecomment-7297255748) | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US26](https://youtu.be/DzKu3H2TZ1o) | [x] |

=== "US32"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US32](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/58) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #84](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/84) e [PR #101](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/101), integrados na `main` pelo [PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103) ([`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/58#issuecomment-7281308145). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/58#issuecomment-7297461982) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/58#issuecomment-7297461982) | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US32](https://youtu.be/C3y7f0vbFWE) | [x] |

=== "US35"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US35](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/59) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #90](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/90), integrado na `main` pelo [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) ([`60da765`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/60da76516964389f13aefc4dc389cea26d9956ea)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/59#issuecomment-7281385626). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02`](../evidencias-rnfs/RNF02.md) ([Issue US35](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/59#issue-6496498788)) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/59#issue-6496498788) | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US35](https://youtu.be/DzKu3H2TZ1o) | [x] |

=== "US38"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Issue US38](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/60) | [x] |
    | O código foi integrado na branch main e revisado? | Integrado na `main` pelo commit [`8c5ecdc`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/8c5ecdc) e [PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103) ([`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend em [`Resultados Testes Unitários`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/60#issuecomment-7282119277). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02`](../evidencias-rnfs/RNF02.md) ([Issue US38](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/60#issue-6496529041)) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/60#issue-6496529041) | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US38](https://youtu.be/DzKu3H2TZ1o) | [x] |

---

<div class="admonition info">
<p class="admonition-title">Consolidado até a Iteração 10 (09/11/2026 a 16/11/2026) por Característica de Produto</p>
<p><strong>Entregue na Iteração 10 (09/11/2026 a 16/11/2026)</strong></p>
<ul>
<li><strong>US04</strong> — Cadastrar mesociclo</li>
<li><strong>US05</strong> — Editar mesociclo</li>
<li><strong>US10</strong> — Cadastrar princípio tático</li>
<li><strong>US11</strong> — Editar princípio tático</li>
<li><strong>US19</strong> — Cadastrar atividade na biblioteca</li>
</ul>
<p><strong>Entregas na Unidade 3</strong></p>
<ul>
<li><strong>CP01 — Registro Categorizado dos Treinos:</strong> <strong>US10</strong> (Cadastrar princípio tático), <strong>US11</strong> (Editar princípio tático), <strong>US16</strong> (Cadastrar sessão), <strong>US17</strong> (Editar sessão) e <strong>US19</strong> (Cadastrar atividade na biblioteca).</li>
<li><strong>CP02 — Estruturador de Periodização Esportiva:</strong> <strong>US01</strong> (Cadastrar macrociclo), <strong>US02</strong> (Editar macrociclo), <strong>US04</strong> (Cadastrar mesociclo), <strong>US05</strong> (Editar mesociclo), <strong>US07</strong> (Cadastrar microciclo) e <strong>US08</strong> (Editar microciclo) — <em>escopo MVP da CP02 concluído</em>.</li>
<li><strong>CP03 — Dashboard Analítico:</strong> nenhuma US desenvolvida na entrega da unidade 3.</li>
<li><strong>CP04 — Geração Automática de Relatórios:</strong> nenhuma US desenvolvida na entrega da unidade 3.</li>
<li><strong>CP05 — Controle de Perfis de Acesso:</strong> nenhuma US desenvolvida na entrega da unidade 3.</li>
</ul>
<p><strong>O que será entregue posteriormente (Iteração 11 e Pós-Iteração 11)</strong></p>
<ul>
<li><strong>CP01 — Registro Categorizado dos Treinos:</strong> <strong>US13</strong> (Cadastrar atividade na sessão), <strong>US14</strong> (Editar atividade na sessão), <strong>US20</strong> (Editar atividade na biblioteca), <strong>US23</strong> (Reutilizar atividade cadastrada) e <strong>US32</strong> (Registrar atributo técnico da atividade).</li>
<li><strong>CP03 — Dashboard Analítico:</strong> <strong>US22</strong> (Exibir indicador de treino), <strong>US24</strong> (Consultar informação de atividade do treino), <strong>US26</strong> (Alternar unidade de tempo), <strong>US35</strong> (Consultar informação de espaço do treino), <strong>US36</strong> (Consultar informação de momento do jogo do treino), <strong>US37</strong> (Consultar informação de fase do jogo do treino), <strong>US38</strong> (Consultar informação de comportamento do treino), <strong>US39</strong> (Consultar informação de atributo técnico do treino) e <strong>US40</strong> (Consultar análise comparativa por periodização).</li>
<li><strong>CP04 — Geração Automática de Relatórios:</strong> <strong>US25</strong> (Gerar relatório de treino).</li>
<li><strong>CP05 — Controle de Perfis de Acesso:</strong> <strong>US27</strong> (Criar conta) e <strong>US28</strong> (Fazer login).</li>
</ul>
</div>

