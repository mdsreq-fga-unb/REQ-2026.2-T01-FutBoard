## Cronograma e Entregas

O cronograma está organizado em iterações semanais distribuídas pelas fases do RAD: **Planejamento de Requisitos** (Iterações 1 a 5), **Design do Usuário e Construção** (Iterações 6 a 11) e **Cutover** (Iterações 12 e 13). As iterações de construção seguem a ordem de dependência do domínio: **periodização (CP02)** → **sessão e registro de treinos (CP01)** → **dashboard (CP03)** → **relatório PDF (CP04)**.

> **Legenda de status:** Finalizado · Finalizado (replanejado) · Em andamento · Planejado.
> As USs que aparecem em <span style="color:#c0392b;font-weight:600">vermelho</span> foram replanejadas de iterações anteriores e executadas na iteração atual.

### 6. Cronograma

<div class="tabela-cronograma-html">
<table class="tabela-cronograma-html-table">
<thead>
<tr><th>Iteração</th><th>Fase do RAD</th><th>Datas</th><th>Escopo Realizado</th><th>Técnicas de Requisitos</th><th>Status</th></tr>
</thead>
<tbody>

<tr>
<td>Iteração 1</td>
<td>Planejamento de Requisitos</td>
<td>07/09<br>-<br>14/09</td>
<td><a href="../cenario-atual/">Cenário Atual</a><br><a href="../solucao-proposta/">Solução Proposta</a><br>Priorização MoSCoW inicial</td>
<td><a href="../../atas-reunioes/reunioes-cliente/#reuniao-com-o-cliente-1">Entrevista</a><br><a href="../../atas-reunioes/reunioes-cliente/#reuniao-com-o-cliente-1">Análise de Documentos (Excel/Power BI)</a><br><a href="../../atas-reunioes/reunioes-cliente/#reuniao-com-o-cliente-2">MoSCoW com o Cliente</a></td>
<td>Finalizado</td>
</tr>

<tr>
<td>Iteração 2</td>
<td>Planejamento de Requisitos</td>
<td>14/09<br>-<br>21/09</td>
<td><a href="../Requisitos-de-Software/">Lista de RFs e RNFs (v1)</a><br>Correção das issues da Unidade 1</td>
<td><a href="../../atas-reunioes/reunioes-da-equipe/#reuniao-da-equipe-4">Brainstorming</a><br><a href="../../atas-reunioes/reunioes-da-equipe/#reuniao-da-equipe-5">Granularização (Miro)</a><br><a href="../../atas-reunioes/reunioes-cliente/#reuniao-com-o-cliente-3">Observação (cronometragem)</a></td>
<td>Finalizado</td>
</tr>

<tr>
<td>Iteração 3</td>
<td>Planejamento de Requisitos</td>
<td>21/09<br>-<br>28/09</td>
<td>RFs e RNFs revisados<br>Matriz Valor x Esforço (1ª rodada)</td>
<td><a href="../../atas-reunioes/reunioes-da-equipe/#reuniao-da-equipe-6">Revisão por Pares</a><br><a href="../../atas-reunioes/reunioes-da-equipe/#reuniao-da-equipe-7">Priorização Valor x Esforço</a></td>
<td>Finalizado</td>
</tr>

<tr>
<td>Iteração 4</td>
<td>Planejamento de Requisitos</td>
<td>28/09<br>-<br>05/10</td>
<td>RF35 a RF40 (Dashboard)<br><a href="../Requisitos-de-Software/#82-regras-de-negocio-rns">Regras de Negócio</a></td>
<td><a href="../../atas-reunioes/reunioes-da-equipe/#reuniao-da-equipe-8">Análise de Feedback</a><br><a href="../../atas-reunioes/reunioes-da-equipe/#reuniao-da-equipe-9">Inspeção de Requisitos</a></td>
<td>Finalizado</td>
</tr>

<tr>
<td>Iteração 5</td>
<td>Planejamento de Requisitos</td>
<td>05/10<br>-<br>12/10</td>
<td><a href="../backlog_do_produto/#102-validacao-do-backlog-e-escopo-do-mvp-com-o-cliente">MVP: 27 RFs e 3 RNFs</a><br><a href="../../catalogos-termos/catalogos-termos/">Catálogo de Termos</a><br><a href="../dor-dod/">DoR / DoD</a><br><a href="../Requisitos-de-Software/#84-matriz-sintese-de-rastreabilidade">Rastreabilidade</a></td>
<td><a href="../backlog_do_produto/#4-matriz-valor-x-esforco-e-quadrantes">Valor x Esforço + Frequência de Uso</a><br><a href="../backlog_do_produto/#102-validacao-do-backlog-e-escopo-do-mvp-com-o-cliente">Validação Cliente</a></td>
<td>Finalizado</td>
</tr>

<tr>
<td>Iteração 6</td>
<td>Design do Usuário e Construção</td>
<td>12/10<br>-<br>19/10</td>
<td>Replanejamento do cronograma por US<br>Fluxo de navegação geral</td>
<td><a href="../../atas-reunioes/reunioes-cliente/#reuniao-com-o-cliente-4">Validação Cliente</a><br></td>
<td>Finalizado</td>
</tr>

<tr>
<td>Iteração 7</td>
<td>Design do Usuário e Construção</td>
<td>19/10<br>-<br>26/10</td>
<td><a href="../Requisitos-de-Software/#rf01">US01</a><br><a href="../Requisitos-de-Software/#rf02">US02</a><br><a href="../Requisitos-de-Software/#rf04">US04</a><br><a href="../Requisitos-de-Software/#rf05">US05</a><br><a href="../Requisitos-de-Software/#rf07">US07</a><br><a href="../Requisitos-de-Software/#rf08">US08</a></td>
<td><a href="../evidencias-ciclos/EV_C1/#eng-requisitos">Validação Cliente</a><br><a href="../evidencias-ciclos/EV_C1/#eng-requisitos">Protótipo Baixa Fid.</a><br><a href="../evidencias-ciclos/EV_C1/#dod">DoD</a></td>
<td>Pendente integracao na main e testes. Replanejado</td>
</tr>

<tr>
<td>Iteração 8</td>
<td>Design do Usuário e Construção</td>
<td>26/10<br>-<br>02/11</td>
<td><a href="../Requisitos-de-Software/#rf10">US10</a><br><a href="../Requisitos-de-Software/#rf11">US11</a><br><a href="../Requisitos-de-Software/#rf16">US16</a><br><a href="../Requisitos-de-Software/#rf17">US17</a><br><a href="../Requisitos-de-Software/#rf19">US19</a><br><a href="../Requisitos-de-Software/#rf20">US20</a><br><a href="../Requisitos-de-Software/#rf23">US23</a><br><a href="../Requisitos-de-Software/#rf13">US13</a></td>
<td><a href="../evidencias-ciclos/EV_C2/#eng-requisitos">Validação Cliente</a><br><a href="../evidencias-ciclos/EV_C2/#eng-requisitos">Protótipo Baixa Fid.</a><br><a href="../evidencias-ciclos/EV_C2/#dod">DoD</a></td>
<td>Pendente integracao na main e testes. Replanejado</td>
</tr>

<tr>
<td>Iteração 9</td>
<td>Design do Usuário e Construção</td>
<td>02/11<br>-<br>09/11</td>
<td><a href="../Requisitos-de-Software/#rf14">US14</a><br><a href="../Requisitos-de-Software/#rf22">US22</a><br><a href="../Requisitos-de-Software/#rf24">US24</a><br><a href="../Requisitos-de-Software/#rf27">US27</a><br><a href="../Requisitos-de-Software/#rf28">US28</a></td>
<td><a href="../evidencias-ciclos/EV_C3/#eng-requisitos">Validação Cliente</a><br><a href="../evidencias-ciclos/EV_C3/#eng-requisitos">Protótipo Baixa Fid.</a><br><a href="../evidencias-ciclos/EV_C3/#dod">DoD</a></td>
<td>Pendente integracao na main e testes. Replanejado</td>
</tr>

<tr>
<td>Iteração 10</td>
<td>Design do Usuário e Construção</td>
<td>09/11<br>-<br>16/11</td>
<td><a href="../Requisitos-de-Software/#rf25">US25</a><br><a href="../Requisitos-de-Software/#rf26">US26</a><br><a href="../Requisitos-de-Software/#rf32">US32</a><br><a href="../Requisitos-de-Software/#rf35">US35</a><br><a href="../Requisitos-de-Software/#rf38">US38</a></td>
<td><a href="../evidencias-ciclos/EV_C4/#eng-requisitos">Validação Cliente</a><br><a href="../evidencias-ciclos/EV_C4/#eng-requisitos">Protótipo Baixa Fid.</a><br><a href="../evidencias-ciclos/EV_C4/#dod">DoD</a></td>
<td>Pendente integracao na main e testes. Replanejado</td>
</tr>

<tr>
<td>Iteração 11</td>
<td>Design do Usuário e Construção</td>
<td>16/11<br>-<br>23/11</td>
<td><a href="../Requisitos-de-Software/#rf37">US37</a><br><a href="../Requisitos-de-Software/#rf39">US39</a><br><a href="../Requisitos-de-Software/#rf40">US40</a><br><a href="../Requisitos-de-Software/#rf36">US36</a><br>Importacao dos dados atuais do técnico</td>
<td><a href="../evidencias-ciclos/EV_C5/#eng-requisitos">Validação Cliente</a><br><a href="../evidencias-ciclos/EV_C5/#eng-requisitos">Protótipo Baixa Fid.</a><br><a href="../evidencias-ciclos/EV_C5/#dod">DoD</a></td>
<td>Pendente integracao na main e testes. Replanejado</td>
</tr>

<tr>
<td>Iteração 12</td>
<td>Cutover</td>
<td>25/11<br>-<br>28/11</td>
<td>Deploy da aplicacao<br>Implantação</td>
<td>Validação Cliente<br>Teste de Aceitação</td>
<td>Finalizada. https://req-2026-2-t01-futboard-1.onrender.com/</td>
</tr>

<tr>
<td>Iteração 13</td>
<td>Cutover</td>
<td>28/11<br>-<br>30/11</td>
<td>Entrega final do MVP<br><a href="../Requisitos-de-Software/#rf01" style="color:#c0392b;font-weight:600">US01</a>, <a href="../Requisitos-de-Software/#rf02" style="color:#c0392b;font-weight:600">US02</a>, <a href="../Requisitos-de-Software/#rf04" style="color:#c0392b;font-weight:600">US04</a>, <a href="../Requisitos-de-Software/#rf05" style="color:#c0392b;font-weight:600">US05</a>, <a href="../Requisitos-de-Software/#rf07" style="color:#c0392b;font-weight:600">US07</a>, <a href="../Requisitos-de-Software/#rf08" style="color:#c0392b;font-weight:600">US08</a><br><a href="../Requisitos-de-Software/#rf10" style="color:#c0392b;font-weight:600">US10</a>, <a href="../Requisitos-de-Software/#rf11" style="color:#c0392b;font-weight:600">US11</a>, <a href="../Requisitos-de-Software/#rf16" style="color:#c0392b;font-weight:600">US16</a>, <a href="../Requisitos-de-Software/#rf17" style="color:#c0392b;font-weight:600">US17</a>, <a href="../Requisitos-de-Software/#rf19" style="color:#c0392b;font-weight:600">US19</a>, <a href="../Requisitos-de-Software/#rf20" style="color:#c0392b;font-weight:600">US20</a>, <a href="../Requisitos-de-Software/#rf23" style="color:#c0392b;font-weight:600">US23</a>, <a href="../Requisitos-de-Software/#rf13" style="color:#c0392b;font-weight:600">US13</a><br><a href="../Requisitos-de-Software/#rf14" style="color:#c0392b;font-weight:600">US14</a>, <a href="../Requisitos-de-Software/#rf22" style="color:#c0392b;font-weight:600">US22</a>, <a href="../Requisitos-de-Software/#rf24" style="color:#c0392b;font-weight:600">US24</a>, <a href="../Requisitos-de-Software/#rf27" style="color:#c0392b;font-weight:600">US27</a>, <a href="../Requisitos-de-Software/#rf28" style="color:#c0392b;font-weight:600">US28</a><br><a href="../Requisitos-de-Software/#rf25" style="color:#c0392b;font-weight:600">US25</a>, <a href="../Requisitos-de-Software/#rf26" style="color:#c0392b;font-weight:600">US26</a>, <a href="../Requisitos-de-Software/#rf32" style="color:#c0392b;font-weight:600">US32</a>, <a href="../Requisitos-de-Software/#rf35" style="color:#c0392b;font-weight:600">US35</a>, <a href="../Requisitos-de-Software/#rf38" style="color:#c0392b;font-weight:600">US38</a><br><a href="../Requisitos-de-Software/#rf37" style="color:#c0392b;font-weight:600">US37</a>, <a href="../Requisitos-de-Software/#rf39" style="color:#c0392b;font-weight:600">US39</a>, <a href="../Requisitos-de-Software/#rf40" style="color:#c0392b;font-weight:600">US40</a>, <a href="../Requisitos-de-Software/#rf36" style="color:#c0392b;font-weight:600">US36</a></td>
<td><a href="https://youtu.be/TyYJ3blJ03A?si=p143b8_aNr66rT_a">Validação Cliente (aceite final — Avaliação Final do MVP)</a>, resolve pendencias de testes e Integração  com a main de todas as US</td>
<td>Planejada</td>
</tr>

</tbody>
</table>
</div>

> **Observacao:** Todas as US sofreram atraso por dois motivos: a pendência de serem integradas na main e a falta de testes unitários. Todas as US que estavam pendentes foram replanejadas e finalizadas na Iteração 13. Os testes unitários e a integração à main podem ser verificados nos respectivos campos da parte de evidências por iteração.
