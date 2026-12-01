# RNF01 · Segurança e Proteção de Credenciais de Usuários

<div class="grid cards" markdown>

-   **Proteção das senhas**

    Hashes bcrypt distintos com salt individual.

    [Consultar evidências](#1-protecao-das-senhas)

-   **Controle de acesso**

    Bloqueio sem autenticação válida e acesso permitido a contas aprovadas.

    [Consultar evidências](#2-controle-de-acesso)

-   **Comunicação segura**

    HTTPS validado nos endpoints públicos.

    [Consultar evidências](#3-comunicacao-segura)

-   **Dados dos atletas**

    Fluxos de treino sem cadastro nominal ou biométrico.

    [Consultar evidências](#4-escopo-dos-dados-dos-atletas)

</div>

Verificação em **30/11/2026**. [Requisito RNF01](../Requisitos-de-Software.md#rnf01) · [Definition of Done](../dor-dod.md#92-definition-of-done-dod) · [Issue #72](https://github.com/mdsreq-fga-unb/REQ-2026.2-T01-FutBoard/issues/72)

**Situação** · Atendido no escopo avaliado.

## 1. Proteção das senhas

**Critério** · Cadastrar dois usuários com a mesma senha e verificar no banco hashes bcrypt distintos, com salt individual e sem armazenamento em texto puro.

**Resultado** · Os dois cadastros retornaram HTTP 201. Os registros no PostgreSQL tinham hashes `bcrypt_sha256` e salts distintos, diferentes da senha em texto puro, e ambos validaram a senha original.

**Evidência** · `CadastroTests.test_cadastros_com_mesma_senha_usam_bcrypt_com_salts_distintos` consulta os registros e valida os hashes com `check_password`. `UsuariosInfraTests.test_bcrypt_password_hasher_configured` confirma o `BCryptSHA256PasswordHasher` como padrão. Ambos estão em `backend/apps/usuarios/tests.py`.

**Status** · **Atendido**

## 2. Controle de acesso

**Critério** · As APIs protegidas devem retornar HTTP 401 sem expor dados internos quando a autenticação estiver ausente ou for inválida. Com autenticação válida, devem liberar os recursos permitidos.

**Resultado** · As requisições sem autenticação ou com JWT inválido receberam HTTP 401 com respostas de erro. Contas aprovadas puderam consultar e gravar nos recursos permitidos, e contas pendentes, recusadas ou revogadas tiveram acesso negado.

**Evidência** · Testes de `LoginTests` em `backend/apps/usuarios/tests.py` e de `PerfilAcessoAdminTests` em `backend/apps/usuarios/test_admin.py`.

<details markdown="1">
<summary>Cenários e testes correspondentes</summary>

- **HTTP 401 sem autenticação** · `test_todas_as_rotas_de_negocio_exigem_autorizacao_para_leitura_e_escrita` verifica a resposta genérica em `/api/usuarios/me/` e nas rotas de ciclos e treinos.
- **HTTP 401 com JWT inválido** · `test_apis_protegidas_rejeitam_tokens_invalidos` cobre token expirado, assinatura alterada, formato inválido e uso de token de renovação no lugar do token de acesso.
- **Acesso permitido** · `test_login_emite_jwt_e_me_retorna_os_mesmos_dados` e `test_aprovado_acessa_ciclos_e_treinos_e_pode_escrever` verificam consultas com HTTP 200 e criação de um macrociclo com HTTP 201.
- **Contas bloqueadas** · `test_contas_bloqueadas_so_revelam_situacao_com_senha_correta` e `test_conta_perde_acesso_e_renovacao_quando_deixa_de_estar_aprovada` verificam HTTP 403 no login ou quando um JWT anterior pertence a uma conta ainda ativa que perdeu a aprovação. `test_admin_revoga_conta_e_bloqueia_jwt_ainda_valido` verifica HTTP 401 na API e na renovação após a revogação desativar a conta.

</details>

**Status** · **Atendido**

## 3. Comunicação segura

**Critério** · Verificar se a comunicação em produção usa HTTPS com certificado válido.

**Resultado** · Os dois endpoints públicos consultados responderam HTTP 200 por HTTPS com certificado validado e redirecionaram HTTP para HTTPS com 301. O bundle publicado configurava o acesso do frontend à API por HTTPS.

**Evidência** · Consultas públicas com `curl`, validação TLS habilitada e redirecionamento desabilitado para observar a resposta HTTP original. [Frontend](https://req-2026-2-t01-futboard-1.onrender.com/) · [Endpoint de saúde da API](https://req-2026-2-t01-futboard.onrender.com/api/health/)

<details markdown="1">
<summary>Saída das consultas e configuração inspecionada</summary>

```text
url=https://req-2026-2-t01-futboard-1.onrender.com/ status=200 redirects=0 location= cert_verify=0 proxy=0
url=http://req-2026-2-t01-futboard-1.onrender.com/ status=301 redirects=0 location=https://req-2026-2-t01-futboard-1.onrender.com/ cert_verify=0 proxy=0
url=https://req-2026-2-t01-futboard-1.onrender.com/assets/index-CGZeZqI4.js status=200 redirects=0 location= cert_verify=0 proxy=0
axios.baseURL=https://req-2026-2-t01-futboard.onrender.com/api
url=https://req-2026-2-t01-futboard.onrender.com/api/health/ status=200 redirects=0 location= cert_verify=0 proxy=0
health.status=healthy
url=http://req-2026-2-t01-futboard.onrender.com/api/health/ status=301 redirects=0 location=https://req-2026-2-t01-futboard.onrender.com/api/health/ cert_verify=0 proxy=0
```

Nas consultas HTTPS, `cert_verify=0` confirma a validação. O certificado apresentado pelos dois hosts era da Google Trust Services (WE1), com validade de 19/11/2026 a 17/02/2027.

No código, `backend/futboard_core/settings.py` configura cookies `Secure` em produção e reconhece o HTTPS informado pelo proxy do Render. `frontend/src/services/api.js` lê `VITE_API_BASE_URL`. O valor efetivo acima foi extraído do bundle servido pelo frontend.

</details>

**Status** · **Atendido**

## 4. Escopo dos dados dos atletas

**Critério** · Inspecionar modelos, formulários e APIs para confirmar a ausência de coleta de dados pessoais nominais ou biométricos dos atletas.

**Resultado** · Os fluxos de treino persistem dados de ciclos, sessões e atividades, com `numero_jogadores` como contagem e `area_por_jogador` como medida derivada. A coleta estruturada de dados pessoais se restringe às contas dos operadores.

**Evidência** · Inspeção de `models.py`, `serializers.py`, `urls.py` e `views.py` em `backend/apps/treinos/` e dos formulários `SessaoModal.jsx`, `AtividadeBibliotecaModal.jsx`, `AtividadeSessaoModal.jsx`, `ComportamentoModal.jsx` e `AtributoTecnicoModal.jsx` em `frontend/src/components/`. O cadastro de operadores está em `backend/apps/usuarios/serializers.py`.

**Status** · **Atendido**

## Execução local

**47 testes aprovados em 17,827 s**, com 0 falhas, 0 erros e 0 ignorados. A execução usou Docker Compose e PostgreSQL 16 (`test_futboard`, porta externa 5433 e interna 5432). A branch `docs/issue-72-rnf01` tem base em `b901202198b9d55ef305a5282e28614cd3e24097`, com as alterações locais da suíte de usuários.

<details markdown="1">
<summary>Comando e trecho da saída</summary>

```bash
POSTGRES_PORT=5433 docker compose run --rm -e POSTGRES_PORT=5432 backend \
  python manage.py test apps.usuarios --verbosity 2
```

```text
Ran 47 tests in 17.827s

OK
```

</details>

## Limites da verificação

- **Credenciais** · A evidência de bcrypt cobre novos cadastros sintéticos. A configuração mantém suporte a hashes PBKDF2 legados.
- **Produção** · A verificação cobriu os endpoints públicos e o bundle `index-CGZeZqI4.js`. O SHA do deploy estava indisponível. Sessões autenticadas, configuração interna e registros do banco publicado ficaram fora da amostra.
- **Dados de atletas** · A inspeção cobriu os campos e fluxos previstos. Campos livres de nomes e rótulos aceitam informações pessoais inseridas incidentalmente.
