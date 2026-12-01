# RNF03 · Eficiência no Cadastro de Treinos

<div class="grid cards" markdown>

-   **Preparação dos dados**

    Periodização, biblioteca de atividades e catálogos necessários ao cadastro.

    [Consultar critérios](#dados-previos)

-   **Sessão de referência**

    Cadastro de três atividades sequenciais, conforme o treino de referência.

    [Consultar cenário](#sessao-de-referencia)

-   **Avaliação do tempo**

    Medição do intervalo entre o início do cadastro e a confirmação do registro.

    [Consultar procedimento](#cronometragem)

-   **Consistência dos dados**

    Conferência das informações cadastradas e da duração total da sessão.

    [Consultar critérios](#tempo-e-dados)

</div>

[Requisito RNF03](../Requisitos-de-Software.md#rnf03) · [Todas as evidências](index.md)

---

## Avaliação do requisito

**Situação** · Aguardando execução cronometrada.

## Critérios de verificação

### Critério 1 — Dados prévios { #dados-previos }

**Exigência** · Usar macrociclo, mesociclo e microciclo já cadastrados, além das atividades da biblioteca e dos catálogos de classificação disponíveis antes da cronometragem.

### Critério 2 — Sessão de referência { #sessao-de-referencia }

**Exigência** · Cadastrar uma sessão baseada no treinamento de 21/09/2026, contendo três atividades em ordens distintas, sem simultaneidade.

| Ordem | Orientação | Duração | Dimensões | Jogadores |
|---|---|---|---|---|
| 1 | PDI | 20 min | Não se aplica | Não se aplica |
| 2 | Aquisição | 25 min | 50 × 60 m | 18 |
| 3 | Aplicação | 30 min | 105 × 68 m | 22 |

A sessão deve preservar a sequência das atividades e as classificações táticas e técnicas correspondentes ao treinamento de referência.

**Duração total esperada** · 75 minutos.

### Critério 3 — Cronometragem { #cronometragem }

**Exigência** · Medir o tempo desde o acionamento do cadastro pelo treinador ou auxiliar técnico até a confirmação do registro da sessão com as três atividades e suas classificações táticas e técnicas.

### Critério 4 — Tempo e dados registrados { #tempo-e-dados }

**Exigência** · Concluir o cadastro em menos de 120 segundos e conferir a sessão registrada com o cenário de referência. Verificar a ordem e a duração das atividades, as dimensões, o número de jogadores, a duração total e a classificação automática da dimensão do espaço.

---

## Registro da execução { #consideracoes-finais }

A execução está prevista na aplicação FutBoard. O registro deve incluir o participante, o ambiente, o tempo medido, o resultado da conferência dos dados e eventuais dificuldades.
