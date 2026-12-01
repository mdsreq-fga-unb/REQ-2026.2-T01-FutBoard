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

**Situação** · Atendido no escopo avaliado.

A inspeção abrangeu fluxos representativos de autenticação, cadastro, listagem, formulários e visualização de indicadores e gráficos.

## Evidências

### Critério 1 — Adaptação às resoluções { #adaptacao-as-resolucoes }

**Exigência** · Executar os principais fluxos da aplicação nas larguras de 360 px (mobile), 768 px (tablet) e 1366 px (desktop).

**Resultado** · Os fluxos representativos foram inspecionados nas três resoluções, com adaptação visual adequada dos componentes.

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

**Exigência** · Verificar a legibilidade e a acessibilidade de formulários, listagens, tabelas, gráficos e indicadores, sem cortes, sobreposições ou necessidade de rolagem horizontal indevida.

**Resultado** · A inspeção visual não identificou problemas relevantes de legibilidade, cortes ou sobreposições nas áreas examinadas.

A verificação no Console do navegador comparou a largura do documento com a da janela.

```javascript
document.documentElement.scrollWidth > window.innerWidth
```

| Resolução | Rolagem horizontal | Resultado |
| :--- | :---: | :--- |
| 360 px — Mobile | `false` | Conforme |
| 768 px — Tablet | `false` | Conforme |
| 1366 px — Desktop | `false` | Conforme |

O retorno `false` nas três resoluções confirma que a largura total do documento não ultrapassou a largura da janela durante as verificações.

---

**Ambiente** · Aplicação local, utilizando a versão da branch `staging`, com simulação de resoluções pelas ferramentas de desenvolvedor do navegador.

**Versão avaliada** · `staging` — commit [`7dbc7480`](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/commit/7dbc7480568f9c7446c8c6490cbd0900b7dd4ddd).

**Método** · Inspeção visual dos principais fluxos e verificação da largura do documento via Console.

**Data** · 30/11/2026.
