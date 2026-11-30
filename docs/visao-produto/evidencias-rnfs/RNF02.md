# RNF02 · Interface Responsiva e Adaptável

<div class="grid cards" markdown>

-   **Adaptação às resoluções**

    Principais fluxos verificados nas larguras de 360 px, 768 px e 1366 px.

    [Consultar evidências](#adaptacao-as-resolucoes)

-   **Legibilidade e usabilidade**

    Componentes inspecionados nas três resoluções, sem problemas relevantes de layout ou rolagem horizontal da página.

    [Consultar resultados](#legibilidade-e-usabilidade)

</div>

[Requisito RNF02](../Requisitos-de-Software.md#rnf02) · [Todas as evidências](index.md)

---

## Resultado da verificação

**Situação: Atendido no escopo avaliado.**

A interface do FutBoard foi verificada em três larguras de tela, contemplando dispositivos móveis, tablets e desktops.

Foram examinados fluxos representativos de autenticação, cadastro, listagem, formulários e visualização de indicadores e gráficos.

A inspeção visual demonstrou a adaptação dos componentes às diferentes larguras, sem cortes ou sobreposições relevantes nas áreas avaliadas. A ausência de rolagem horizontal da página foi confirmada nas três resoluções.

## Evidências

### Critério 1 — Adaptação às resoluções { #adaptacao-as-resolucoes }

**Exigência:** executar os principais fluxos da aplicação nas larguras de 360 px (mobile), 768 px (tablet) e 1366 px (desktop).

**Resultado:** os fluxos representativos foram inspecionados nas três resoluções, com adaptação visual adequada dos componentes.

#### Mobile — 360 px

![Interface do FutBoard em 360 px](../../assets/evidencias/rnfs/RNF02_360_montagem.png)

*Figura 1 — Evidências da interface em resolução mobile.*

#### Tablet — 768 px

![Interface do FutBoard em 768 px](../../assets/evidencias/rnfs/RNF02_768_montagem.png)

*Figura 2 — Evidências da interface em resolução tablet.*

#### Desktop — 1366 px

![Interface do FutBoard em 1366 px](../../assets/evidencias/rnfs/RNF02_1366_montagem.png)

*Figura 3 — Evidências da interface em resolução desktop.*

### Critério 2 — Legibilidade e usabilidade { #legibilidade-e-usabilidade }

**Exigência:** verificar a legibilidade e a acessibilidade de formulários, listagens, tabelas, gráficos e indicadores, sem cortes, sobreposições ou necessidade de rolagem horizontal indevida.

**Resultado:** a inspeção visual não identificou problemas relevantes de legibilidade, cortes ou sobreposições nas áreas examinadas.

A verificação de rolagem horizontal foi realizada por meio do Console do navegador, utilizando a expressão:

```javascript
document.documentElement.scrollWidth > window.innerWidth
```

Os resultados obtidos foram:

| Resolução | Rolagem horizontal | Resultado |
| :--- | :---: | :--- |
| 360 px — Mobile | `false` | Conforme |
| 768 px — Tablet | `false` | Conforme |
| 1366 px — Desktop | `false` | Conforme |

O retorno `false` nas três resoluções confirma que a largura total do documento não ultrapassou a largura da janela durante as verificações.

As capturas apresentadas no Critério 1 complementam essa verificação, demonstrando a disposição dos componentes nas diferentes larguras.

---

## Conclusão

**O RNF02 foi atendido no escopo verificado.**

As evidências demonstram que os principais fluxos avaliados apresentam adaptação adequada às larguras de 360 px, 768 px e 1366 px, preservando a legibilidade e a utilização dos componentes inspecionados.

Não foram identificados problemas relevantes de layout nas áreas examinadas, e a ausência de rolagem horizontal da página foi confirmada nas três resoluções.

**Ambiente:** aplicação local, com simulação de resoluções pelas ferramentas de desenvolvedor do navegador.

**Método:** inspeção visual dos principais fluxos e verificação da largura do documento via Console.

**Data:** 30/11/2026.