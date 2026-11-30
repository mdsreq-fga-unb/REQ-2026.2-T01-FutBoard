"""Testes unitários e de API da US24 / RF24 (Consultar informação de atividade do treino)."""

from datetime import date

from django.test import SimpleTestCase
from rest_framework import status
from rest_framework.test import APITestCase

from apps.ciclos.models import Macrociclo, Mesociclo, Microciclo
from apps.usuarios.test_utils import UsuarioAprovadoMixin

from .models import (
    MENSAGEM_ATIVIDADES_VAZIO,
    AtividadeBiblioteca,
    AtividadeSessao,
    Sessao,
    calcular_informacoes_atividades_treino,
)
from .serializers import InformacoesAtividadesTreinoSerializer


class InformacoesAtividadesUs24UnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US24 / RF24 (Informações de atividades)."""

    def _sessao_em_memoria(self, sessao_id=1, sequencia=1, nome="Sessão 01", data_sessao=None):
        macro = Macrociclo(
            id=1,
            codigo="MC-01",
            nome="Temporada 2026",
            data_inicio=date(2026, 1, 1),
            data_termino=date(2026, 12, 31),
        )
        meso = Mesociclo(
            id=10,
            macrociclo=macro,
            nome="Preparatório Geral",
            data_inicio=date(2026, 2, 1),
            data_termino=date(2026, 6, 30),
        )
        micro = Microciclo(
            id=100,
            mesociclo=meso,
            nome="Microciclo 01",
            data_inicio=date(2026, 3, 1),
            data_termino=date(2026, 3, 7),
        )
        return Sessao(
            id=sessao_id,
            microciclo=micro,
            sequencia=sequencia,
            nome=nome,
            data=data_sessao or date(2026, 3, 2),
        )

    def _atividade_em_memoria(self, sessao, **overrides):
        dados = {
            "id": 1,
            "sessao": sessao,
            "codigo": "JP1",
            "nome": "Posse 6x6",
            "tipologia": "Jogo de Posse",
            "tipo_ssp": "Especial",
            "orientacao": "Aquisição",
            "ordem": 1,
            "tempo": 20,
            "dimensao_espaco": "Médio",
            "momentos_jogo": ["Ataque"],
            "fases_jogo": ["Criação"],
        }
        dados.update(overrides)
        return AtividadeSessao(**dados)

    def test_us24_unitario_cenario1_consolida_atividades_tipologias_e_tipo_ssp_ordenados(self):
        """Cenário 1: Consolida atividades, tipologias e tipos de SSP ordenados por tempo."""
        s1 = self._sessao_em_memoria(sessao_id=1, sequencia=1, nome="Sessão 1")
        s2 = self._sessao_em_memoria(
            sessao_id=2, sequencia=2, nome="Sessão 2", data_sessao=date(2026, 3, 4)
        )
        atividades = [
            self._atividade_em_memoria(
                s1, id=1, codigo="JP1", nome="Posse 6x6", ordem=1, tempo=25
            ),
            self._atividade_em_memoria(
                s2, id=2, codigo="JP1", nome="Posse 6x6", ordem=1, tempo=25
            ),
            self._atividade_em_memoria(
                s1,
                id=3,
                codigo="RD1",
                nome="Rondo 5x2",
                tipologia="Rondo",
                tipo_ssp="Dirigido",
                ordem=2,
                tempo=30,
            ),
            self._atividade_em_memoria(
                s2,
                id=4,
                codigo="CF1",
                nome="Confronto 2x2",
                tipologia="Confrontos",
                tipo_ssp="Competitivo",
                ordem=2,
                tempo=20,
            ),
        ]

        resultado = calcular_informacoes_atividades_treino(atividades)

        self.assertFalse(resultado["estado_vazio"])
        self.assertIsNone(resultado["mensagem"])
        self.assertEqual(resultado["total_atividades_distintas"], 3)
        self.assertEqual(resultado["total_registros"], 4)
        self.assertEqual(resultado["minutos_totais_atividades"], 100)
        self.assertEqual(resultado["minutos_totais_liquidos"], 100)

        # Ordenado por maior tempo total: JP1 (50), RD1 (30), CF1 (20)
        self.assertEqual([a["codigo"] for a in resultado["atividades"]], ["JP1", "RD1", "CF1"])
        self.assertEqual(resultado["atividades"][0]["minutos"], 50)
        self.assertEqual(resultado["atividades"][0]["execucoes"], 2)
        self.assertEqual(resultado["atividades"][0]["sessoes_distintas"], 2)
        self.assertAlmostEqual(resultado["atividades"][0]["percentual_tempo"], 50.0)

        self.assertEqual(
            [t["tipologia"] for t in resultado["por_tipologia"]],
            ["Jogo de Posse", "Rondo", "Confrontos"],
        )
        self.assertEqual(
            [s["tipo_ssp"] for s in resultado["por_tipo_ssp"]],
            ["Especial", "Dirigido", "Competitivo"],
        )

    def test_us24_unitario_cenario1_rn03_calcula_tempo_bruto_e_liquido_com_simultaneas(self):
        """Cenário 1 / RN03: Separa tempo bruto das atividades e tempo líquido com simultâneas."""
        s1 = self._sessao_em_memoria(sessao_id=1)
        atividades = [
            self._atividade_em_memoria(
                s1, id=1, codigo="DP1", nome="Grupo A", tipologia="Dinâmica de Passe",
                ordem=1, tempo=15
            ),
            self._atividade_em_memoria(
                s1, id=2, codigo="DPD1", nome="Grupo B", tipologia="Dinâmica ProtDef",
                ordem=1, tempo=25
            ),
            self._atividade_em_memoria(
                s1, id=3, codigo="JP1", nome="Posse 6x6", ordem=2, tempo=20
            ),
        ]

        resultado = calcular_informacoes_atividades_treino(atividades)

        # Bruto = 15 + 25 + 20 = 60; Líquido = max(15, 25) + 20 = 45
        self.assertEqual(resultado["minutos_totais_atividades"], 60)
        self.assertEqual(resultado["minutos_totais_liquidos"], 45)
        self.assertAlmostEqual(resultado["atividades"][0]["percentual_tempo"], 41.67)
        self.assertAlmostEqual(resultado["atividades"][0]["percentual_tempo_liquido"], 55.56)

    def test_us24_unitario_cenario1_detalha_execucoes_com_hierarquia_de_periodizacao(self):
        """Cenário 1: Execuções detalhadas incluem hierarquia de periodização e mês em português."""
        s1 = self._sessao_em_memoria(
            sessao_id=5, sequencia=2, nome="Sessão Tática", data_sessao=date(2026, 3, 5)
        )
        atv = self._atividade_em_memoria(s1, id=99, codigo="JP1", nome="Posse 6x6", tempo=20)

        resultado = calcular_informacoes_atividades_treino([atv])
        execucao = resultado["execucoes"][0]

        self.assertEqual(execucao["id"], 99)
        self.assertEqual(execucao["sessao"], 5)
        self.assertEqual(execucao["sessao_nome"], "Sessão Tática")
        self.assertEqual(execucao["sessao_sequencia"], 2)
        self.assertEqual(execucao["data"], "2026-03-05")
        self.assertEqual(execucao["mes"], "Março")
        self.assertEqual(execucao["microciclo_nome"], "Microciclo 01")
        self.assertEqual(execucao["mesociclo_nome"], "Preparatório Geral")
        self.assertEqual(execucao["macrociclo_nome"], "Temporada 2026")
        self.assertEqual(execucao["atividade_ssp"], "JP | Posse 6x6")

    def test_us24_unitario_cenario1_herda_codigo_da_biblioteca_quando_codigo_vazio(self):
        """Cenário 1: Usa código da biblioteca quando o registro na sessão não informa código."""
        s1 = self._sessao_em_memoria(sessao_id=1)
        biblioteca = AtividadeBiblioteca(
            id=50,
            codigo="rd3",
            nome="Rondo Base",
            tipologia="Rondo",
            tipo_ssp="Especial",
        )
        atv = self._atividade_em_memoria(
            s1,
            id=1,
            atividade_biblioteca=biblioteca,
            codigo="",
            nome="Rondo Base",
            tipologia="Rondo",
            tempo=15,
        )

        resultado = calcular_informacoes_atividades_treino([atv])
        self.assertEqual(resultado["atividades"][0]["codigo"], "RD3")
        self.assertEqual(resultado["execucoes"][0]["codigo"], "RD3")

    def test_us24_unitario_cenario2_rn07_lista_vazia_retorna_estado_vazio_padronizado(self):
        """Cenário 2 / RN07: Lista vazia retorna estado vazio amigável sem lançar exceções."""
        resultado = calcular_informacoes_atividades_treino([])

        self.assertTrue(resultado["estado_vazio"])
        self.assertEqual(resultado["mensagem"], MENSAGEM_ATIVIDADES_VAZIO)
        self.assertEqual(resultado["total_atividades_distintas"], 0)
        self.assertEqual(resultado["total_registros"], 0)
        self.assertEqual(resultado["minutos_totais_atividades"], 0)
        self.assertEqual(resultado["minutos_totais_liquidos"], 0)
        self.assertEqual(resultado["atividades"], [])
        self.assertEqual(resultado["por_tipologia"], [])
        self.assertEqual(resultado["por_tipo_ssp"], [])
        self.assertEqual(resultado["execucoes"], [])

    def test_us24_unitario_serializer_valida_contrato_completo_de_saida(self):
        """Serializador expõe todos os campos esperados para gráficos e estado vazio."""
        vazio = InformacoesAtividadesTreinoSerializer(
            calcular_informacoes_atividades_treino([])
        ).data
        self.assertTrue(vazio["estado_vazio"])
        self.assertEqual(vazio["mensagem"], MENSAGEM_ATIVIDADES_VAZIO)
        self.assertEqual(vazio["atividades"], [])

        s1 = self._sessao_em_memoria(sessao_id=1)
        populado = InformacoesAtividadesTreinoSerializer(
            calcular_informacoes_atividades_treino([self._atividade_em_memoria(s1)])
        ).data
        self.assertFalse(populado["estado_vazio"])
        self.assertEqual(populado["total_atividades_distintas"], 1)
        self.assertEqual(len(populado["atividades"]), 1)
        self.assertEqual(len(populado["por_tipologia"]), 1)
        self.assertEqual(len(populado["por_tipo_ssp"]), 1)


class InformacoesAtividadesUs24ApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes de API complementares da US24 / RF24 (Consultar informação de atividade)."""

    url = "/api/treinos/atividades-treino/"
    atividades_url = "/api/treinos/atividades-sessao/"

    def setUp(self):
        super().setUp()
        self.macrociclo = Macrociclo.objects.create(
            nome="Temporada 2026",
            data_inicio="2026-01-01",
            data_termino="2026-12-31",
        )
        self.mesociclo = Mesociclo.objects.create(
            macrociclo=self.macrociclo,
            nome="Preparatório Geral",
            data_inicio="2026-02-01",
            data_termino="2026-06-30",
        )
        self.micro_marco = Microciclo.objects.create(
            mesociclo=self.mesociclo,
            nome="Microciclo 01 - Março",
            data_inicio="2026-03-01",
            data_termino="2026-03-07",
        )
        self.micro_abril = Microciclo.objects.create(
            mesociclo=self.mesociclo,
            nome="Microciclo 02 - Abril",
            data_inicio="2026-04-01",
            data_termino="2026-04-07",
        )

    def test_us24_api_cenario1_retorna_dados_consolidados_para_graficos_de_atividades(self):
        """Cenário 1 (API): Retorna séries consolidadas de atividades, tipologias e SSP."""
        s1 = Sessao.objects.create(
            microciclo=self.micro_marco, nome="Sessão 1", data="2026-03-02"
        )
        s2 = Sessao.objects.create(
            microciclo=self.micro_abril, nome="Sessão 2", data="2026-04-02"
        )
        AtividadeSessao.objects.create(
            sessao=s1,
            codigo="JP1",
            nome="Posse 6x6",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            ordem=1,
            tempo=20,
        )
        AtividadeSessao.objects.create(
            sessao=s2,
            codigo="JP1",
            nome="Posse 6x6",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            ordem=1,
            tempo=25,
        )
        AtividadeSessao.objects.create(
            sessao=s2,
            codigo="RD1",
            nome="Rondo 5x2",
            tipologia="Rondo",
            tipo_ssp="Dirigido",
            orientacao="Aplicação",
            ordem=2,
            tempo=15,
        )

        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()

        self.assertFalse(data["estado_vazio"])
        self.assertEqual(data["total_atividades_distintas"], 2)
        self.assertEqual(data["total_registros"], 3)
        self.assertEqual(data["minutos_totais_atividades"], 60)
        self.assertEqual(data["minutos_totais_liquidos"], 60)
        self.assertEqual([a["codigo"] for a in data["atividades"]], ["JP1", "RD1"])
        self.assertEqual(data["atividades"][0]["minutos"], 45)
        self.assertEqual(data["atividades"][0]["sessoes_distintas"], 2)

    def test_us24_api_cenario1_filtra_por_periodizacao_mes_tipologia_ssp_orientacao_e_busca(self):
        """Cenário 1 (API): Suporta filtros combinados de período, tipologia, SSP e busca."""
        s_marco = Sessao.objects.create(
            microciclo=self.micro_marco, nome="Sessão Março", data="2026-03-03"
        )
        s_abril = Sessao.objects.create(
            microciclo=self.micro_abril, nome="Sessão Abril", data="2026-04-03"
        )
        AtividadeSessao.objects.create(
            sessao=s_marco,
            codigo="JP1",
            nome="Posse Progressiva",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            ordem=1,
            tempo=20,
        )
        AtividadeSessao.objects.create(
            sessao=s_abril,
            codigo="RD1",
            nome="Rondo Pressão",
            tipologia="Rondo",
            tipo_ssp="Dirigido",
            orientacao="Aplicação",
            ordem=1,
            tempo=15,
        )

        filtros_esperados = [
            (f"?microciclo={self.micro_marco.id}", "JP1", 20),
            ("?mes=abril", "RD1", 15),
            ("?mes=3", "JP1", 20),
            ("?tipologia=RD", "RD1", 15),
            ("?tipo_ssp=Especial", "JP1", 20),
            ("?orientacao=Aplicação", "RD1", 15),
            ("?busca=Progressiva", "JP1", 20),
            ("?codigo=RD1", "RD1", 15),
        ]
        for query, codigo_esp, minutos_esp in filtros_esperados:
            with self.subTest(query=query):
                resp = self.client.get(f"{self.url}{query}")
                self.assertEqual(resp.status_code, status.HTTP_200_OK)
                body = resp.json()
                self.assertFalse(body["estado_vazio"])
                self.assertEqual(body["total_registros"], 1)
                self.assertEqual(body["atividades"][0]["codigo"], codigo_esp)
                self.assertEqual(body["minutos_totais_atividades"], minutos_esp)

    def test_us24_api_cenario2_rn07_filtros_sem_match_ou_invalidos_retornam_estado_vazio(self):
        """Cenário 2 / RN07 (API): Filtros sem resultado ou inválidos retornam estado vazio."""
        sessao = Sessao.objects.create(
            microciclo=self.micro_marco, nome="Sessão Março", data="2026-03-02"
        )
        AtividadeSessao.objects.create(
            sessao=sessao,
            codigo="JP1",
            nome="Posse Base",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            ordem=1,
            tempo=20,
        )

        consultas_vazias = [
            "?microciclo=99999",
            "?mes=12",
            "?busca=AtividadeInexistente",
            "?microciclo=abc",
            "?mes=13",
            "?tipologia=TipologiaInvalida",
            "?data_inicio=data-invalida",
        ]
        for query in consultas_vazias:
            with self.subTest(query=query):
                resp = self.client.get(f"{self.url}{query}")
                self.assertEqual(resp.status_code, status.HTTP_200_OK)
                body = resp.json()
                self.assertTrue(body["estado_vazio"])
                self.assertEqual(body["mensagem"], MENSAGEM_ATIVIDADES_VAZIO)
                self.assertEqual(body["total_registros"], 0)
                self.assertEqual(body["atividades"], [])
                self.assertEqual(body["por_tipologia"], [])
                self.assertEqual(body["por_tipo_ssp"], [])

    def test_us24_api_rnf04_reflete_dinamicamente_novo_cadastro_e_edicao_de_atividade(self):
        """RNF04 (API): Consulta reflete imediatamente cadastro e edição de atividades."""
        sessao = Sessao.objects.create(
            microciclo=self.micro_marco, nome="Sessão Dinâmica", data="2026-03-06"
        )

        # Inicialmente vazio para a sessão
        r0 = self.client.get(f"{self.url}?sessao={sessao.id}").json()
        self.assertTrue(r0["estado_vazio"])

        # Cadastra atividade via API -> gráfico já exibe os dados
        r_post = self.client.post(
            self.atividades_url,
            {
                "sessao": sessao.id,
                "codigo": "CF1",
                "nome": "Confronto 1x1",
                "tipologia": "Confrontos",
                "tipo_ssp": "Competitivo",
                "ordem": 1,
                "tempo": 15,
            },
            format="json",
        )
        self.assertEqual(r_post.status_code, status.HTTP_201_CREATED)
        atv_id = r_post.json()["id"]

        r1 = self.client.get(f"{self.url}?sessao={sessao.id}").json()
        self.assertFalse(r1["estado_vazio"])
        self.assertEqual(r1["minutos_totais_atividades"], 15)
        self.assertEqual(r1["atividades"][0]["codigo"], "CF1")

        # Edita tempo via API -> gráfico atualiza imediatamente
        r_patch = self.client.patch(
            f"{self.atividades_url}{atv_id}/",
            {"tempo": 30},
            format="json",
        )
        self.assertEqual(r_patch.status_code, status.HTTP_200_OK)

        r2 = self.client.get(f"{self.url}?sessao={sessao.id}").json()
        self.assertEqual(r2["minutos_totais_atividades"], 30)
        self.assertEqual(r2["atividades"][0]["minutos"], 30)
