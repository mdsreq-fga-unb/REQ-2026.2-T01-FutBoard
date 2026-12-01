# RNF04 · Atualização Automática do Dashboard

<div class="grid cards" markdown>

-   **Ambiente e base**

    Ambiente implantado verificado. Base de referência completa não avaliada.

    [Consultar resultados](#ambiente-e-base)

-   **Operações de treino**

    Operações de cadastro e edição verificadas, com persistência dos dados.

    [Consultar resultados](#operacoes-separadas)

-   **Medição do intervalo**

    Critério não atendido devido à ausência de atualização automática.

    [Consultar resultados](#medicao-do-intervalo)

-   **Atualização automática**

    Atualização automática em até 5 segundos não implementada.

    [Consultar resultados](#atualizacao-automatica)

-   **Consulta por outro usuário**

    Consulta dos dados atualizados após recarregamento verificada.

    [Consultar resultados](#consulta-por-outro-usuario)

</div>

[Requisito RNF04](../Requisitos-de-Software.md#rnf04) · [Todas as evidências](index.md)

---

## Resultado da verificação

**Situação: Parcialmente atendido.**

O dashboard do FutBoard permite consultar indicadores dos treinamentos cadastrados e atualizar os dados manualmente.

As operações de cadastro e edição foram verificadas, assim como a persistência dos registros e a consulta das informações atualizadas por outro usuário.

Entretanto, a aplicação ainda não possui atualização automática dos gráficos e indicadores após essas operações, impedindo o atendimento ao limite de cinco segundos estabelecido pelo RNF04.

## Evidências

### Critério 1 — Ambiente e base { #ambiente-e-base }

**Exigência:** realizar a verificação no ambiente implantado, com conexão estável e base representativa de uma temporada completa.

**Resultado:** Parcialmente verificado.

Os testes foram realizados na aplicação implantada no Render.

A base de referência prevista no requisito não foi validada integralmente.

| Elemento | Quantidade exigida |
|---|---:|
| Macrociclos | 1 |
| Mesociclos | 10 |
| Microciclos | 40 |
| Sessões | 200 |
| Execuções de atividades | 600 |

A estabilidade da conexão também não foi medida formalmente.

### Critério 2 — Operações separadas { #operacoes-separadas }

**Exigência:** realizar separadamente operações de cadastro, edição e exclusão de um treino.

**Resultado:** Verificado.

As operações de cadastro e edição foram verificadas na aplicação implantada, com persistência dos dados confirmada.

| Operação | Resultado |
|---|---|
| Cadastro | Verificado |
| Edição | Verificado |
| Exclusão | Fora do MVP (RF18) |

Durante a verificação, o cadastro de uma sessão retornou HTTP `201 Created`. O registro permaneceu disponível após o recarregamento da página.

A exclusão de sessões não foi executada, pois corresponde ao RF18, classificado como escopo adicional.

### Critério 3 — Medição do intervalo { #medicao-do-intervalo }

**Exigência:** medir o intervalo entre a confirmação das operações e a atualização completa dos gráficos e indicadores afetados.

**Resultado:** Não atendido.

A ausência de atualização automática impede a medição do intervalo previsto no requisito.

Não foram obtidos resultados quantitativos que demonstrassem a atualização dos indicadores em até cinco segundos após as operações realizadas.

### Critério 4 — Atualização automática { #atualizacao-automatica }

**Exigência:** atualizar automaticamente os gráficos e indicadores em até cinco segundos após a confirmação das operações, sem recarregamento manual da página.

**Resultado:** Não atendido.

O dashboard disponibiliza indicadores e gráficos baseados nos dados cadastrados, além de um mecanismo de atualização manual.

Entretanto, a atualização automática após o cadastro ou a edição de sessões ainda não está implementada.

Consequentemente, o comportamento exigido pelo RNF04 não é atendido na versão avaliada.

### Critério 5 — Consulta por outro usuário { #consulta-por-outro-usuario }

**Exigência:** permitir que outro usuário conectado visualize os dados atualizados após recarregar manualmente a página.

**Resultado:** Verificado.

A verificação confirmou que outro usuário autenticado consegue visualizar os dados atualizados do dashboard após recarregar manualmente a página.

Esse comportamento atende ao critério estabelecido para usuários diferentes daquele que realizou a operação.

---

## Conclusão

**O RNF04 foi parcialmente atendido.**

As verificações confirmaram o funcionamento das operações de cadastro e edição, a persistência dos dados e a consulta das informações atualizadas por outro usuário.

Entretanto, os critérios de medição do intervalo e atualização automática em até cinco segundos não foram atendidos, pois a funcionalidade ainda não está implementada.

A validação integral também depende da execução dos testes com a base de referência estabelecida no requisito.

**Ambiente:** aplicação implantada no Render.

**Método:** verificação manual das operações, resposta HTTP da API, persistência após recarregamento e consulta do dashboard por outro usuário.

**Data:** 30/11/2026.