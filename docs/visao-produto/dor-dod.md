# DoR e DoD

Para alinhar o desenvolvimento do FutBoard com uma abordagem híbrida (RAD e Iterativo Incremental), as definições de Preparado (DoR) e Pronto (DoD) focam em prototipação rápida, ciclos curtos de feedback e validação rigorosa dos critérios de qualidade estabelecidos na documentação pelo cliente Marcus Vinicius.


## 9.1 Definition of Ready (DoR)

Para que uma User Story (US) seja escolhida para uma iteração, ela deve estar madura e sem bloqueios.

- **A estrutura da User Story está bem definida?**

A US deve seguir o formato padrão ("Eu como [Treinador/Auxiliar], quero [ação] para [valor]") e possuir um título claro.

- **A User Story está rastreavél?**

A US deve estar explicitamente vinculada a um Requisito Funcional, esse requisito está vinculado a uma característica de produto (CP) e a um objetivo específico (OE).

- **A User Story está mensurável?**

Devem contemplar tanto o caminho feliz quanto os fluxos de exceção, especificamente as regras de resultado vazio. Devem ter os critérios de aceitação e regras de negócio e requisitos não funcionais.

- **A User Story foi prototipada?**

Protótipos de interface (wireframes ou protótipos de baixa fidelidade) devem estar prontos e validados.

- **A User Story foi validada com o cliente?**

A User Story deve ter sido validada pelo cliente.


### 9.1.1 Histórico de Aplicação do DoR e Estado na Entrada da Iteração 7

O checklist do DoR foi aplicado antes do início da construção de cada ciclo para verificar se a história possuía definição, rastreabilidade, critérios/regras e representação suficientes para orientar a implementação.

Na **Iteração 7** (`US01, US02, US04, US05, US07, US08`), a avaliação de prontidão antes da construção considerou:

1. **Versão avaliada do protótipo:** a versão **v1 dos protótipos de baixa fidelidade** elaborada no Figma a partir de 19/10/2026 ([Ata da Reunião da Equipe 14](../atas-reunioes/reunioes-da-equipe.md#reuniao-da-equipe-14)) e validada com o cliente Marcus Vinicius na [Reunião com o cliente 5](../atas-reunioes/reunioes-cliente.md#reuniao-com-o-cliente-5) (22/10/2026) e pelo envio do fluxo em árvore via WhatsApp em 27–28/10/2026 ([Evidências da Iteração 7](evidencias-ciclos/EV_C1.md#eng-requisitos)).
2. **Versão avaliada da história e coerência da Decisão D02 (`US01 / RF01`):** na Reunião com o cliente 5 (22/10/2026), foi tomada a decisão **[D02](evidencias-ciclos/EV_C1.md#registro-de-decisoes)**, estabelecendo `data de início` e `data de fim` obrigatórias para macrociclo, mesociclo e microciclo. No momento em que a **US01** entrou em desenvolvimento:
   - O **[RF01](Requisitos-de-Software.md#rf01)**, os **Critérios de Aceitação** e o **protótipo de baixa fidelidade** (`US01_novo_macrociclo.jpeg`) já exigiam explicitamente `nome, data de início e data de fim`, não havendo dúvida impeditiva para a construção ([PR #22](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/22)).
   - Contudo, a frase resumida da **Declaração da US01** no catálogo havia permanecido com a redação anterior à D02 (*"com nome e data de início"*) e os wireframes de baixa fidelidade representavam apenas as telas de formulário e estado vazio, sem frames estáticos separados para cada alerta de validação. Essa divergência documental foi apontada na inspeção retroativa de 16/11/2026, registrada como exceção de DoR (**EXC-01** e **EXC-02**) e sanada com o alinhamento da declaração da US01 ao RF01, aos critérios e ao protótipo.


### 9.1.2 Prontidão das Iterações 8 e 9 e Relação com o Retorno do Cliente

Para evitar que o simples envio de uma representação seja confundido com validação, a prontidão das histórias das **Iterações 8 e 9** relaciona-se diretamente aos retornos efetivos do técnico Marcus Vinicius e às decisões de alinhamento decorrentes dos confrontos:

| Iteração | Histórias | Evidência do Retorno Efetivo do Cliente | Decisões e Ajustes Aplicados antes/durante a Construção | Situação do DoR na Entrada |
| :---: | :--- | :--- | :--- | :--- |
| **Iteração 8** | `US10, US11` | Retorno via WhatsApp em **03/10** sobre o cadastro/seleção e a terminologia; protótipos enviados em **31/10** ([EV_C2](evidencias-ciclos/EV_C2.md#eng-requisitos)). | **D04** (adoção do termo *"princípio tático"* no lugar de *"comportamento tático"*) e **D05** (itens digitados passam a ficar disponíveis para seleção). Divergência residual de rótulo no wireframe (`"Criar Comportamentos"`) registrada em **EXC-02**. | **Atendido com ressalva de rótulo no protótipo (`EXC-02`)** |
| **Iteração 8** | `US16, US17, US19, US20` | Protótipos enviados em **31/10** e retorno efetivo do cliente em **03/11** (`whatsapp-0311-validacao-iteracao-8.png` em [EV_C2](evidencias-ciclos/EV_C2.md#eng-requisitos)). | **D06** (tempo da sessão passa a ser calculado pela soma líquida das atividades, sem campo manual na sessão) e **D07** (tempo da atividade informado ao adicioná-la à sessão, e não na biblioteca). Divergência residual de campos no wireframe inicial da `US16` (campo manual de duração e vínculo de ciclo) esclarecida em **EXC-02** e alinhada à **[RN04](Requisitos-de-Software.md#rn04)**. | **Atendido com ressalva de representação (`EXC-02`)** |
| **Iteração 8** | `US13, US23` | Retorno do cliente em **03/11** (`whatsapp-0311-ordem-atividade.png`), reenvio dos protótipos ajustados em **05/11** e aprovação em **06/11** (`whatsapp-0611-validacao.png` em [EV_C2](evidencias-ciclos/EV_C2.md#eng-requisitos)). | **D08** (substituição do campo Objetivo pelo campo **Ordem** para controle de atividades simultâneas da **[RN03](Requisitos-de-Software.md#rn03)**). | **Atendido após retorno de 06/11** |
| **Iteração 9** | `US14, US22, US27, US28` | Vídeos dos protótipos enviados em **05/11** e aprovados pelo cliente em **06/11** (`whatsapp-0611-validacao.png` em [EV_C3](evidencias-ciclos/EV_C3.md#eng-requisitos)). | Reclassificação de `RF27` e `RF28` para o MVP (**D09**) e consolidação das fórmulas de tempo líquido (**[RN03](Requisitos-de-Software.md#rn03)**), variabilidade (**[RN06](Requisitos-de-Software.md#rn06)**) e estado vazio (**[RN07](Requisitos-de-Software.md#rn07)**). | **Atendido (5/5)** |
| **Iteração 9** | `US24` | Protótipo enviado em **12/11** (`whatsapp-1211-prototipo-us24.png` em [EV_C3](evidencias-ciclos/EV_C3.md#eng-requisitos)), sem retorno específico registrado antes do início da codificação. | Estrutura de filtros por periodização e estado vazio já definida pela **[RN04](Requisitos-de-Software.md#rn04)** e **[RN07](Requisitos-de-Software.md#rn07)**; entrada em desenvolvimento registrada como exceção (**EXC-03**). | **Exceção registrada (`EXC-03` — 4/5 no DoR)** |


### 9.1.3 Suficiência de Critérios e Regras nas Iterações 10 e 11

Para orientar a construção das histórias das **Iterações 10** (`US25, US26, US32, US35, US38`) e **11** (`US36, US37, US39, US40`), o catálogo de [Requisitos de Software](Requisitos-de-Software.md#81-requisitos-funcionais-rfs) foi revisado para garantir que todas possuam:

- **Critérios de aceitação verificáveis:** contemplando tanto a consolidação dos dados e aplicação combinada de filtros de periodização quanto o comportamento determinístico em consultas sem registros (mensagens orientadoras e estado visual neutro `0 min` e `0%`).
- **Regras de negócio sem ambiguidade:**
  - **[RN02](Requisitos-de-Software.md#rn02):** intervalos decimais contínuos em `m²/jogador` ($\le 100{,}0$; $> 100{,}0\text{ e } \le 200{,}0$; $> 200{,}0$) para a `US25` e `US35`.
  - **[RN03](Requisitos-de-Software.md#rn03):** apuração do tempo líquido considerando o maior tempo (`max(tempo)`) entre atividades simultâneas de mesma `ordem` com durações distintas, afetando a `US25` e a `US26`.
  - **[RN05](Requisitos-de-Software.md#rn05):** opcionalidade dos campos táticos e técnicos orientada ao técnico por decisão do usuário, garantindo que atividades sem categoria atribuída não gerem categorias inválidas nos gráficos das `US32, US36, US37, US38 e US39`.
  - **Decisão [D10](evidencias-ciclos/EV_C4.md#registro-de-decisoes):** retorno efetivo do cliente em **12/11/2026** (`whatsapp-1211-filtro-tempo.png`) definindo um único gráfico por dimensão com alternância entre tempo absoluto (`min`) e relativo (`%` sobre o tempo total), orientando diretamente a `US26` e os gráficos das Iterações 10 e 11.


### 9.1.4 Registro de Exceções do Definition of Ready (DoR)

Quando uma história entra em construção com algum item do checklist do DoR pendente ou com ressalva identificada em confronto, a exceção é registrada abaixo com sua justificativa e forma de acompanhamento (e o checkbox correspondente no card do requisito permanece desmarcado até a efetiva comprovação):

| ID | Iteração / Histórias | Critério do DoR Não Atendido na Entrada | Justificativa da Equipe | Acompanhamento e Situação Atual |
| :---: | :--- | :--- | :--- | :--- |
| **EXC-01** | **Iteração 7**<br>[US01](Requisitos-de-Software.md#rf01) | Coerência textual da frase da `US01` (que omitia `data de fim`, embora o campo já constasse do `RF01`, dos critérios e do protótipo após a decisão `D02`). | A decisão `D02` já havia sido acordada com o cliente em 22/10 e representada no protótipo de baixa fidelidade, não existindo dúvida técnica para a construção do formulário e da API. | Implementação concluída com `data_fim` obrigatória ([PR #22](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/22)), funcionalidade validada em vídeo pelo cliente e texto da `US01` alinhado no catálogo. (**Sanada**) |
| **EXC-02** | **Iterações 7 e 8**<br>[US01](Requisitos-de-Software.md#rf01), [US02](Requisitos-de-Software.md#rf02), [US04](Requisitos-de-Software.md#rf04), [US07](Requisitos-de-Software.md#rf07), [US10](Requisitos-de-Software.md#rf10), [US16](Requisitos-de-Software.md#rf16) | Divergências pontuais nos wireframes de baixa fidelidade apontadas nos confrontos de 16/11 (`D03`, `D04`, `D06`: ausência de frames estáticos para alertas de erro, rótulo `"Selecione um macrociclo"` na `US07`, título `"Criar Comportamentos"` na `US10`, e presença de campo manual de tempo e ambiguidade no microciclo na `US16`). | Os critérios de aceitação, as regras estruturais (**[RN03](Requisitos-de-Software.md#rn03)**, **[RN04](Requisitos-de-Software.md#rn04)**) e as decisões **D04** e **D06** já especificavam o vínculo correto (`mesociclo` na `US07`, `microciclo` obrigatório na `US16`), o cálculo dinâmico da duração da sessão (sem input manual), os alertas obrigatórios e o termo *"princípio tático"*, permitindo a construção sem reproduzir os desvios visuais do wireframe inicial. | Código implementado seguindo estritamente as regras declaradas e as decisões D04/D06 ([PR #22](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/22), [PR #25](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/25), [PR #49](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/49), [PR #51](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/51), [PR #54](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/54), [PR #82](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/82)), com validação direta no software executável. (**Acompanhada no DoD**) |
| **EXC-03** | **Iteração 9**<br>[US24](Requisitos-de-Software.md#rf24) | Validação prévia do protótipo com o cliente (`protótipo enviado em 12/11`, aguardando resposta do técnico no momento da codificação). | Os filtros de periodização e o tratamento de estado vazio seguiam a estrutura já validada com o cliente na Reunião 4 e na `US22`. | Implementada ([PR #66](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/66)), integrada na `main` ([PR #99](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/99) / [PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103)) com testes automatizados e validada pelo cliente em vídeo ([EV_C3](evidencias-ciclos/EV_C3.md#dod)). (**Sanada no DoD**) |
| **EXC-04** | **Iteração 10**<br>[US25](Requisitos-de-Software.md#rf25), [US32](Requisitos-de-Software.md#rf32), [US35](Requisitos-de-Software.md#rf35), [US38](Requisitos-de-Software.md#rf38) | Validação prévia individual dos protótipos com o cliente (enviados em **12/11**, com retorno específico do cliente registrado naquela data apenas para o filtro de tempo da `US26` — decisão `D10`). | Para não comprometer o cronograma de construção da Unidade 3, a codificação iniciou após o envio dos protótipos, respaldada pelo retorno da `D10` (12/11) e da `D05` (03/10, aplicável à `US32`). | Todas implementadas, testadas, integradas na branch `main` ([PR #84](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/84), [PR #86](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/86), [PR #90](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/90), [PR #101](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/101), [PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103)) e validadas pelo cliente em vídeo ([EV_C4](evidencias-ciclos/EV_C4.md#dod)). (**Sanada no DoD**) |
| **EXC-05** | **Iteração 11**<br>[US36](Requisitos-de-Software.md#rf36), [US37](Requisitos-de-Software.md#rf37), [US39](Requisitos-de-Software.md#rf39), [US40](Requisitos-de-Software.md#rf40) | Validação prévia do protótipo com o cliente (protótipos de baixa fidelidade elaborados em [EV_C5](evidencias-ciclos/EV_C5.md), ainda não validados pelo técnico antes da codificação). | Os gráficos analíticos e comparativos da Iteração 11 seguem exatamente o mesmo padrão visual, filtros de periodização e regra `D10` dos demais gráficos do dashboard (`US26` e `US35`). | Construção integrada na `main` ([PR #85](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/85), [PR #89](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/89), [PR #102](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/102), [PR #103](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/103)) com testes automatizados e validação funcional em vídeo pelo cliente ([EV_C5](evidencias-ciclos/EV_C5.md#dod)). (**Sanada no DoD**) |


### 9.1.5 Matriz de Resolução de Divergências de Representação (Protótipo × Requisitos)

A tabela abaixo sintetiza o tratamento das divergências de representação levantadas nos confrontos entre os wireframes iniciais de baixa fidelidade e os requisitos de software, explicitando qual versão orientou a construção e validação do sistema:

| História | Divergência Identificada no Protótipo Inicial | Decisão / Regra Vigente que Prevaleceu | Comportamento Implementado e Validado | Versão de Referência |
| :--- | :--- | :--- | :--- | :--- |
| **[US07](Requisitos-de-Software.md#rf07)** | O wireframe inicial (`US07_novo_microciclo.jpeg`) exibia o rótulo incorreto `"Selecione um macrociclo"` no campo de vínculo superior. | **[RN04](Requisitos-de-Software.md#rn04)** (Hierarquia estrita: Macrociclo $\rightarrow$ Mesociclo $\rightarrow$ Microciclo $\rightarrow$ Sessão). | O formulário e a API exigem estritamente a seleção de um **mesociclo** pertencente ao macrociclo ativo ([PR #25](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/25)). | Regra RN04 e software executável (modal `MicrocicloModal.jsx`). |
| **[US10](Requisitos-de-Software.md#rf10)** | O wireframe inicial (`US10_cadastrar_comportamento.jpeg`) exibia o título antigo `"Criar Comportamentos"`. | **Decisão D04** (03/10/2026) e **[RF10](Requisitos-de-Software.md#rf10)**: padronização técnica do termo para *"princípio tático"*. | O título da modal, os critérios de aceitação, o catálogo e a interface adotam uniformemente *"princípio tático"* ([PR #49](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/49)). | Decisão D04 e software executável (modal `ComportamentoModal.jsx`). |
| **[US16](Requisitos-de-Software.md#rf16)** | Versões preliminares do wireframe continham campo de entrada manual de duração da sessão (*"Tempo de treino"*) e representação ambígua de ciclos. | **Decisões D06 e D07** (03/11/2026), **[RN03](Requisitos-de-Software.md#rn03)** e **[RN04](Requisitos-de-Software.md#rn04)**: duração calculada dinamicamente pelo somatório das ordens de atividades; microciclo obrigatório. | O formulário de sessão solicita apenas número sequencial/identificador, data e seleção obrigatória do microciclo; o tempo total da sessão é calculado e exibido em tempo real com base nas atividades adicionadas ([PR #54](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/pull/54)). | Decisão D06, RN03/RN04 e software executável (modal `SessaoModal.jsx`). |
| **Alertas e Estados Vazios** | Protótipos estáticos representavam formulários preenchidos, sem telas dedicadas para cada mensagem de erro/validação ou lista sem itens. | **[RN07](Requisitos-de-Software.md#rn07)**, **Decisão D03** e Critérios de Aceitação de cada história. | Estados vazios foram padronizados com mensagens orientadoras (ex.: *"Nenhum ciclo cadastrado"* / `0 min`) e validações exibidas inline via *toast notifications* ou *feedback* visual no formulário, dispensando frames estáticos adicionais no Figma. | Critérios de aceitação e software executável. |


## 9.2 Definition of Done (DoD)


Para que a User Story seja considerada concluída e pronta para integração ao FutBoard, ela deve passar por verificações de código, testes e validação com o cliente.


- **Os critérios de aceitação foram atendidos?**

100% dos critérios da US foram implementados, incluindo o tratamento adequado de estados vazios (sem quebra de interface ou erros de cálculo).

- **O código foi integrado na branch main e revisado?**

O código foi versionado, passou por Code Review (Pull Request aprovado), aprovado por outro membro, e foi integrado à branch principal sem conflitos.

- **Os workflows de CI/CD do projeto foram executados com sucesso?**

Os workflows de integração e entrega contínua (CI/CD) devem executar automaticamente as etapas de verificação, testes e build da aplicação web.

- **Os testes relacionados foram executados com sucesso?**

Cada User Story relacionada a um Requisito Funcional deve ter passado em 100% dos testes unitários.

- **Os Requisitos Não Funcionais (RNFs) vinculados foram verificados?**

As histórias que possuem RNFs associados no backlog devem comprovar seu atendimento por meio de verificações específicas, com capturas de tela, vídeos ou métricas anexadas:

  ▸ **RNF02 (Interface Responsiva):** A tela deve ser verificada nas resoluções de **360px (mobile)**, **768px (tablet)** e **1366px (desktop)** via ferramentas de desenvolvedor (DevTools) ou dispositivo real, comprovando que elementos e gráficos não ficam cortados, sobrepostos ou com barra de rolagem horizontal.  
  ▸ **RNF03 (Eficiência no Cadastro de Treinos):** Para as histórias diretamente ligadas à montagem de treino (US13, US16, US23 e US30), o fluxo de preenchimento deve ser cronometrado, comprovando conclusão em **menos de 2 minutos** em um cenário de complexidade média com atividades da biblioteca.  
  ▸ **RNF04 (Atualização em Tempo Real do Dashboard):** Para as histórias que alteram dados refletidos nos indicadores e gráficos, deve ser medido o tempo entre a confirmação do salvamento/edição e a re-renderização na tela, comprovando atualização em **no máximo 5 segundos**.  
  ▸ **RNF01 (Proteção de Dados):** Aplicável às histórias de autenticação (US27 e US28), verificando o armazenamento de senhas com hash seguro (`bcrypt`) e o bloqueio de acessos não autorizados com código HTTP 401.



- **A verificação integrada dos fluxos foi realizada com sucesso?**

Quando a User Story fizer parte de fluxos encadeados do sistema (ex.: `Periodização → Sessão/Atividades → Dashboard Analítico → Relatório PDF`), deve ser comprovada a coerência dos dados de ponta a ponta:

  ▸ Cadastrar ou editar uma sessão com atividades ou ciclos que dependem de outro, funcionam de forma encadeada, devem produzir resultados consistentes e idênticos entre a visualizaçoes, os indicadores/gráficos do Dashboard e o relatório gerado em PDF.
  
  ▸ Alterações ou exclusões na hierarquia de ciclos (Macro, Meso e Microciclos — **RN04**) deve refletir de forma íntegra nas opções de seleção e listagens dependentes.
  
  ▸ **Como comprovar:** A verificação deve ser comprovada por **teste manual**, registrando em capturas de tela que o mesmo valor cadastrado na sessão reflete perfeitamente no Dashboard e no PDF baixado. Também vale para a exclusao

- **A documentação e evidências da entrega estão atualizadas?**

A User Story deve possuir um checklist no card do backlog contendo todos os DODs e suas respectivas evidencias (fotos, prints, PRS) para garantir que todos foram seguidos e concluídos para que possa ser possível verificar quais ainda estao pendentes.

- **A funcionalidade da User Story desenvolvida foi validada pelo cliente?**

O cliente deve ter testado a funcionalidade implementada em seu próprio dispositivo e validado a entrega por meio de mensagens ou de vídeos. Os vídeos estarao no carrossel de evidencias.
