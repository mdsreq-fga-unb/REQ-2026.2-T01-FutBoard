# RNF04 · Atualização Automática do Dashboard

<div class="grid cards" markdown>

-   **🟡 Ambiente e base**

    Implantação e temporada de referência.

    [Ver evidência →](#ambiente-e-base)

-   **🟡 Operações separadas**

    Cadastro, edição e exclusão.

    [Ver evidência →](#operacoes-separadas)

-   **🟡 Medição do intervalo**

    Confirmação até atualização completa.

    [Ver evidência →](#medicao-do-intervalo)

-   **🟡 Atualização automática**

    Até 5 s na interface do responsável.

    [Ver evidência →](#atualizacao-automatica)

-   **🟡 Consulta por outro usuário**

    Consulta após recarga manual.

    [Ver evidência →](#consulta-por-outro-usuario)

</div>

[Requisito RNF04](../Requisitos-de-Software.md#rnf04) · [Todos os RNFs](index.md)

## Evidências de verificação

### Critério 1 — Ambiente e base { #ambiente-e-base }

**Exigência** · Verificar no ambiente implantado, com conexão estável e uma base de referência de 1 macrociclo, 10 mesociclos, 40 microciclos, 200 sessões e 600 execuções de atividades.

**Resultado** · 🟡 Pendente de verificação.

**Evidência**

> 📷 **[INSERIR REGISTRO DO AMBIENTE IMPLANTADO, DA VERSÃO, DA CONDIÇÃO DA CONEXÃO E DA CONTAGEM DE CADA ITEM DA BASE DE TESTES]**

- **Ambiente e versão avaliados** · [PREENCHER]
- **Condição da conexão e composição da base** · [PREENCHER]

### Critério 2 — Operações separadas { #operacoes-separadas }

**Exigência** · Executar separadamente o cadastro, a edição e a exclusão de um treino.

**Resultado** · 🟡 Pendente de verificação.

**Evidência**

> 📷 **[INSERIR VÍDEO OU REGISTRO SEPARADO DE CADA OPERAÇÃO, COM O TREINO AFETADO E A CONFIRMAÇÃO DO RESULTADO]**

- **Cadastro** · Resultado [PREENCHER]
- **Edição** · Resultado [PREENCHER]
- **Exclusão** · Resultado [PREENCHER QUANDO DISPONÍVEL]

**Limitação de escopo** · A exclusão de sessões está fora do MVP atual.

### Critério 3 — Medição do intervalo { #medicao-do-intervalo }

**Exigência** · Medir, para cada operação, o intervalo entre a confirmação de sucesso e a atualização completa dos gráficos e indicadores afetados.

**Resultado** · 🟡 Pendente de verificação.

**Evidência**

> 📷 **[INSERIR VÍDEO OU REGISTRO COM OS DOIS INSTANTES E O INTERVALO MEDIDO PARA CADA OPERAÇÃO]**

- **Cadastro** · Confirmação [PREENCHER] · Atualização [PREENCHER] · Intervalo [PREENCHER]
- **Edição** · Confirmação [PREENCHER] · Atualização [PREENCHER] · Intervalo [PREENCHER]
- **Exclusão** · Preencher quando a operação estiver disponível.

### Critério 4 — Atualização automática { #atualizacao-automatica }

**Exigência** · Confirmar que os gráficos e indicadores refletem os dados persistidos em até 5 s, sem recarregamento manual pelo usuário responsável pela operação.

**Resultado** · 🟡 Pendente de verificação.

**Evidência**

> 📷 **[INSERIR VÍDEO DA INTERFACE DO RESPONSÁVEL MOSTRANDO A ATUALIZAÇÃO SEM RECARGA E REGISTRO DA COMPARAÇÃO COM OS DADOS PERSISTIDOS]**

### Critério 5 — Consulta por outro usuário { #consulta-por-outro-usuario }

**Exigência** · Confirmar que outro usuário conectado consegue visualizar os dados atualizados após recarregar a página manualmente.

**Resultado** · 🟡 Pendente de verificação.

**Evidência**

> 📷 **[INSERIR CAPTURAS OU VÍDEO DO DASHBOARD DO SEGUNDO USUÁRIO ANTES E DEPOIS DA RECARGA, MOSTRANDO OS INDICADORES ATUALIZADOS]**
