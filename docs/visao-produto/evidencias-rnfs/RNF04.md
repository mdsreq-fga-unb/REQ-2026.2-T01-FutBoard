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

**Situação** · Parcialmente atendido.

## Evidências

### Critério 1 — Ambiente e base { #ambiente-e-base }

**Exigência** · Realizar a verificação no ambiente implantado, com conexão estável e base representativa de uma temporada completa.

**Resultado** · Parcialmente verificado.

A verificação ocorreu no Render, sem validação integral da base de referência nem medição formal da estabilidade da conexão.

| Elemento | Quantidade exigida |
|---|---:|
| Macrociclos | 1 |
| Mesociclos | 10 |
| Microciclos | 40 |
| Sessões | 200 |
| Execuções de atividades | 600 |

### Critério 2 — Operações separadas { #operacoes-separadas }

**Exigência** · Realizar separadamente operações de cadastro, edição e exclusão de um treino.

**Resultado** · Verificado.

Cadastro e edição foram verificados, com persistência dos dados. O cadastro retornou HTTP `201 Created`, e a sessão permaneceu disponível após recarregar a página. A exclusão de sessões (RF18) está fora do MVP.

### Critério 3 — Medição do intervalo { #medicao-do-intervalo }

**Exigência** · Medir o intervalo entre a confirmação das operações e a atualização completa dos gráficos e indicadores afetados.

**Resultado** · Não atendido.

A atualização automática não ocorreu durante a verificação, portanto não houve intervalo a medir.

### Critério 4 — Atualização automática { #atualizacao-automatica }

**Exigência** · Atualizar automaticamente os gráficos e indicadores em até cinco segundos após a confirmação das operações, sem recarregamento manual da página.

**Resultado** · Não atendido.

O dashboard oferece atualização manual. A atualização automática após o cadastro ou a edição de sessões ainda não está implementada na versão avaliada.

### Critério 5 — Consulta por outro usuário { #consulta-por-outro-usuario }

**Exigência** · Permitir que outro usuário conectado visualize os dados atualizados após recarregar manualmente a página.

**Resultado** · Verificado.

Outro usuário autenticado visualizou os dados atualizados do dashboard após recarregar manualmente a página.

---

## Ambiente e método { #conclusao }

**Ambiente** · Aplicação implantada no Render.

**Método** · Verificação manual das operações, da resposta HTTP da API, da persistência após recarregamento e da consulta do dashboard por outro usuário.

**Data** · 30/11/2026.
