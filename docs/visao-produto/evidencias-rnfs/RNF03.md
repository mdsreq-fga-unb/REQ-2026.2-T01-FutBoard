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

O RNF03 estabelece um limite de **120 segundos** para o cadastro completo de uma sessão de treino com três atividades, considerando a periodização, a biblioteca e os catálogos previamente disponíveis.

A avaliação utiliza como referência um treinamento de 21/09/2026, contemplando diferentes orientações, dimensões de espaço e quantidades de jogadores.

**Situação:** cenário de avaliação definido, com execução cronometrada ainda não registrada.

## Critérios de verificação

### Critério 1 — Dados prévios { #dados-previos }

**Exigência:** utilizar a periodização, a biblioteca de atividades e os catálogos previamente cadastrados.

A preparação considera a existência de macrociclo, mesociclo e microciclo disponíveis para vinculação da sessão, além das atividades e classificações necessárias ao treinamento.

Esses registros devem estar disponíveis antes do início da cronometragem, conforme previsto no requisito.

### Critério 2 — Sessão de referência { #sessao-de-referencia }

**Exigência:** cadastrar uma sessão baseada no treinamento de 21/09/2026, contendo três atividades em ordens distintas, sem simultaneidade.

| Ordem | Orientação | Duração | Dimensões | Jogadores |
|---|---|---|---|---|
| 1 | PDI | 20 min | Não se aplica | Não se aplica |
| 2 | Aquisição | 25 min | 50 × 60 m | 18 |
| 3 | Aplicação | 30 min | 105 × 68 m | 22 |

A sessão deve preservar a sequência das atividades e as classificações táticas e técnicas correspondentes ao treinamento de referência.

**Duração total esperada:** 75 minutos.

### Critério 3 — Cronometragem { #cronometragem }

**Exigência:** medir o tempo necessário para que um treinador ou auxiliar técnico conclua o cadastro da sessão.

A contagem deve começar no acionamento da opção de cadastro e terminar após a confirmação do registro completo das três atividades.

A avaliação contempla o preenchimento dos dados da sessão, a associação das atividades e a seleção das classificações táticas e técnicas.

O registro da execução deverá identificar o participante, o ambiente utilizado, o tempo observado e eventuais dificuldades encontradas.

**Situação da medição:** execução cronometrada não realizada nesta etapa.

### Critério 4 — Tempo e dados registrados { #tempo-e-dados }

**Exigência:** concluir o cadastro em menos de 120 segundos, preservando a consistência das informações registradas.

A conferência deve considerar:

- Persistência das três atividades nas respectivas ordens.
- Durações de 20, 25 e 30 minutos.
- Dimensões e quantidades de jogadores previstas para cada orientação.
- Cálculo automático da classificação da dimensão do espaço.
- Duração total de 75 minutos.
- Tempo de execução inferior a 120 segundos.

A conformidade com esses critérios depende do resultado da execução cronometrada e da conferência da sessão persistida.

---

## Considerações finais

O cenário de avaliação do RNF03 está definido com base no treinamento de referência e nos critérios estabelecidos para o cadastro de sessões.

A comprovação integral do requisito permanece condicionada à execução cronometrada do fluxo completo, com registro do participante, do tempo obtido e da consistência dos dados cadastrados.

**Ambiente previsto:** aplicação FutBoard.

**Método:** execução orientada do cenário de referência, cronometragem e conferência dos registros.

**Referência:** treinamento de 21/09/2026.