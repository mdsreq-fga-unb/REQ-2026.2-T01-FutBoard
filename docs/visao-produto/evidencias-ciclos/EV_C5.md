# Evidências — Iteração 11
**Período:** 16/11/2026 a 23/11/2026 <br>
**Histórias trabalhadas:** [US37](../Requisitos-de-Software.md#rf37), [US39](../Requisitos-de-Software.md#rf39), [US40](../Requisitos-de-Software.md#rf40), [US36](../Requisitos-de-Software.md#rf36)

---

## Engenharia de Requisitos { #eng-requisitos }

### Gravações e Atas

| História / Registro | Validação do Protótipo (Representação) | Validação da Funcionalidade (Software) | Descrição |
| :--- | :--- | :--- | :--- |
| **[US37](../Requisitos-de-Software.md#rf37)** | Protótipo elaborado seguindo o padrão aprovado na [D10](EV_C4.md#registro-de-decisoes) ([EXC-05](../dor-dod.md#914-registro-de-excecoes-do-definition-of-ready-dor)) | [Validação Funcional — US37](https://youtu.be/DzKu3H2TZ1o) | Consultar informação de fase do jogo do treino: funcionalidade demonstrada e validada em vídeo com o cliente no software executável. |
| **[US39](../Requisitos-de-Software.md#rf39)** | Protótipo elaborado seguindo o padrão aprovado na [D10](EV_C4.md#registro-de-decisoes) | [Validação Funcional — US39](https://youtu.be/DzKu3H2TZ1o) | Consultar informação de atributo técnico do treino: funcionalidade demonstrada e validada em vídeo com o cliente no software executável. |
| **[US40](../Requisitos-de-Software.md#rf40)** | Protótipo elaborado seguindo o padrão aprovado na [D10](EV_C4.md#registro-de-decisoes) | [Validação Funcional — US40](https://youtu.be/DzKu3H2TZ1o) | Consultar análise comparativa por periodização: funcionalidade demonstrada e validada em vídeo com o cliente no software executável. |
| **[US36](../Requisitos-de-Software.md#rf36)** | Protótipo elaborado seguindo o padrão aprovado na [D10](EV_C4.md#registro-de-decisoes) ([EXC-05](../dor-dod.md#914-registro-de-excecoes-do-definition-of-ready-dor)) | [Validação Funcional — US36](https://youtu.be/DzKu3H2TZ1o) | Consultar informação de momento do jogo do treino: funcionalidade demonstrada e validada em vídeo com o cliente no software executável. |
| **Avaliação Final do MVP** | — | [Validação Geral do MVP](https://youtu.be/TyYJ3blJ03A?si=p143b8_aNr66rT_a) | Vídeo de validação e aceite final do incremento completo do MVP com o cliente Marcus Vinicius. |

### Protótipos

=== "Baixa Fidelidade"

    === "US37"
        ![Gráfico de tempo por fase do jogo](../../assets/evidencias/US38_consulta_fase_jogo.png)
        *Figura 1: Gráfico de tempo por fase do jogo.*

    === "US39"
        ![Gráfico de tempo por atributo técnico](../../assets/evidencias/US40_consulta_atributo_tecnico.png)
        *Figura 1: Gráfico de tempo por atributo técnico.*

    === "US40"
        ![Gráficos comparativos por microciclo, mesociclo, mês e sessão](../../assets/evidencias/US41_analise_comparativa.png)
        *Figura 1: Gráficos comparativos por microciclo, mesociclo, mês e sessão.*

    === "US36"
        ![Gráfico de tempo por momento do jogo](../../assets/evidencias/US37_consulta_momento_jogo.png)
        *Figura 1: Gráfico de tempo por momento do jogo.*

### Registro de Decisões e Matriz de Impacto { #registro-de-decisoes }

Nenhuma decisão registrada nesta iteração até 16/11/2026. A [D10](EV_C4.md#registro-de-decisoes), da Iteração 10, também afeta a US36 e a US37.

---

## Definition of Done { #dod }

### Checklist por História — Iteração 11

=== "US37"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Critérios do RF37](../Requisitos-de-Software.md#rf37) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #89](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/89), integrado na `main` pelo [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) ([`60da765`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/60da76516964389f13aefc4dc389cea26d9956ea)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend validados via [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02`](../evidencias-rnfs/RNF02.md) ([Issue US37](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/112#issue-6710720896)) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/112#issue-6710720896) | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US37](https://youtu.be/DzKu3H2TZ1o) | [x] |

=== "US39"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Critérios do RF39](../Requisitos-de-Software.md#rf39) | [x] |
    | O código foi integrado na branch main e revisado? | Backend ([PR #93](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/93)) e frontend ([PR #102](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/102)), integrados na `main` pelos [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) e [PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103) ([`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend validados via [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02`](../evidencias-rnfs/RNF02.md) ([Issue US39](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/113#issue-6710730892)) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/113#issue-6710730892) | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US39](https://youtu.be/DzKu3H2TZ1o) | [x] |

=== "US40"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Critérios do RF40](../Requisitos-de-Software.md#rf40) | [x] |
    | O código foi integrado na branch main e revisado? | Backend ([PR #93](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/93)) e frontend ([PR #102](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/102)), integrados na `main` pelos [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) e [PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103) ([`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend validados via [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02`](../evidencias-rnfs/RNF02.md) ([Issue US40](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/114#issue-6710741892)) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/114#issue-6710741892) | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US40](https://youtu.be/DzKu3H2TZ1o) | [x] |

=== "US36"

    | Critério do DoD | Evidência | Status |
    | :--- | :--- | :---: |
    | Os critérios de aceitação foram atendidos? | [Critérios do RF36](../Requisitos-de-Software.md#rf36) | [x] |
    | O código foi integrado na branch main e revisado? | [PR #85](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/85), integrado na `main` pelo [PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) ([`60da765`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/60da76516964389f13aefc4dc389cea26d9956ea)). | [x] |
    | Os workflows de CI/CD do projeto foram executados com sucesso? | Workflows de CI executados com sucesso no merge da `staging` para a `main` ([PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103), commit [`b23863c`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/b23863c6f78d82aa3d53ab34c11a097b4d91e246)): [CI Frontend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966145) e [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os testes relacionados foram executados com sucesso? | Testes unitários do backend validados via [CI Backend](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/actions/runs/46351222481/job/141624966363). | [x] |
    | Os Requisitos Não Funcionais (RNFs) vinculados foram verificados? | RNF verificado em [`Evidencia RNF02`](../evidencias-rnfs/RNF02.md) ([Issue US36](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/111#issue-6710711050)) | [x] |
    | A verificação integrada dos fluxos foi realizada com sucesso? | Fluxo integrado verificado em [`Evidencia Fluxo Integrado`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/111#issue-6710711050) | [x] |
    | A documentação e evidências da entrega estão atualizadas? | Esta página de evidências, atualizada em 29/11/2026. | [x] |
    | A funcionalidade da User Story desenvolvida foi validada pelo cliente? | [Validação US36](https://youtu.be/DzKu3H2TZ1o) | [x] |

---

<div class="admonition info">
<p class="admonition-title">US disponíveis ao final da Iteração 11 (16/11/2026 a 23/11/2026) e Pós-Iteração 11 (26/11/2026 a 30/11/2026)</p>
<p><strong>Iteração 11 (16/11/2026 a 23/11/2026)</strong></p>
<ul>
<li><strong>US13</strong> — Cadastrar atividade na sessão</li>
<li><strong>US14</strong> — Editar atividade na sessão</li>
<li><strong>US20</strong> — Editar atividade na biblioteca</li>
<li><strong>US22</strong> — Exibir indicador de treino</li>
<li><strong>US23</strong> — Reutilizar atividade cadastrada</li>
<li><strong>US24</strong> — Consultar informação de atividade do treino</li>
</ul>
<p><strong>Pós-Iteração 11 (26/11/2026 a 30/11/2026)</strong></p>
<ul>
<li><strong>US25</strong> — Gerar relatório de treino</li>
<li><strong>US26</strong> — Alternar unidade de tempo</li>
<li><strong>US27</strong> — Criar conta</li>
<li><strong>US28</strong> — Fazer login</li>
<li><strong>US32</strong> — Registrar atributo técnico da atividade</li>
<li><strong>US35</strong> — Consultar informação de espaço do treino</li>
<li><strong>US36</strong> — Consultar informação de momento do jogo do treino</li>
<li><strong>US37</strong> — Consultar informação de fase do jogo do treino</li>
<li><strong>US38</strong> — Consultar informação de princípio tático do treino</li>
<li><strong>US39</strong> — Consultar informação de atributo técnico do treino</li>
<li><strong>US40</strong> — Consultar análise comparativa por periodização</li>
</ul>
</div>

