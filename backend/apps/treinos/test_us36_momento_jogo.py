"""Testes unitários e de API da US36 (Filtrar informação por momento do jogo)."""

from datetime import date

from django.test import SimpleTestCase
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.ciclos.models import Macrociclo, Mesociclo, Microciclo
from apps.usuarios.models import PerfilAcesso
from apps.usuarios.test_utils import UsuarioAprovadoMixin

from .models import (
    MENSAGEM_ATIVIDADES_VAZIO,
    AtividadeSessao,
    Sessao,
    calcular_informacoes_atividades_treino,
)
from .serializers import InformacoesAtividadesTreinoSerializer


class InformacoesMomentosJogoUs36UnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da consolidação por momento de jogo (US36 / RF36)."""

    def _sessao_em_memoria(
        self,
        sessao_id=1,
        sequencia=1,
        nome="Sessão 01",
        data_sessao=None,
    ):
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
            "ordem": 1,
            "tempo": 20,
            "momentos_jogo": ["Ataque"],
        }
        dados.update(overrides)
        return AtividadeSessao(**dados)

    def test_us36_agrega_minutos_execucoes_e_atividades_por_momento(self):
        sessao = self._sessao_em_memoria()
        atividades = [
            self._atividade_em_memoria(
                sessao,
                id=1,
                codigo="JP1",
                ordem=1,
                tempo=20,
                momentos_jogo=["Ataque", "Defesa"],
            ),
            self._atividade_em_memoria(
                sessao,
                id=2,
                codigo="RD1",
                nome="Rondo 5x2",
                tipologia="Rondo",
                ordem=2,
                tempo=30,
                momentos_jogo=["Ataque"],
            ),
            self._atividade_em_memoria(
                sessao,
                id=3,
                codigo="CF1",
                nome="Confronto 1x1",
                tipologia="Confrontos",
                ordem=3,
                tempo=10,
                momentos_jogo=[],
            ),
        ]

        resultado = calcular_informacoes_atividades_treino(atividades)

        self.assertFalse(resultado["estado_vazio"])
        self.assertEqual(resultado["minutos_totais_atividades"], 60)
        self.assertEqual(resultado["minutos_totais_liquidos"], 60)
        self.assertEqual(
            [item["nome"] for item in resultado["por_momento_jogo"]],
            ["Ataque", "Defesa"],
        )

        por_nome = {item["nome"]: item for item in resultado["por_momento_jogo"]}
        self.assertEqual(por_nome["Ataque"]["id"], "momento-ataque")
        self.assertEqual(por_nome["Ataque"]["codigo"], "Ataque")
        self.assertEqual(por_nome["Ataque"]["momento_jogo"], "Ataque")
        self.assertEqual(por_nome["Ataque"]["minutos"], 50)
        self.assertEqual(por_nome["Ataque"]["execucoes"], 2)
        self.assertEqual(por_nome["Ataque"]["atividades_distintas"], 2)
        self.assertEqual(por_nome["Ataque"]["percentual_tempo"], 83.33)
        self.assertEqual(por_nome["Defesa"]["minutos"], 20)
        self.assertEqual(por_nome["Defesa"]["execucoes"], 1)
        self.assertEqual(por_nome["Defesa"]["atividades_distintas"], 1)
        self.assertEqual(por_nome["Defesa"]["percentual_tempo"], 33.33)

    def test_us36_normaliza_espacos_e_ignora_momentos_invalidos(self):
        sessao = self._sessao_em_memoria()
        atividades = [
            self._atividade_em_memoria(
                sessao,
                id=1,
                tempo=15,
                momentos_jogo=["  Ataque  ", "", "   "],
            ),
            self._atividade_em_memoria(
                sessao,
                id=2,
                ordem=2,
                tempo=25,
                momentos_jogo="Ataque",
            ),
            self._atividade_em_memoria(
                sessao,
                id=3,
                ordem=3,
                tempo=10,
                momentos_jogo=None,
            ),
        ]

        resultado = calcular_informacoes_atividades_treino(atividades)

        self.assertEqual(resultado["minutos_totais_atividades"], 50)
        self.assertEqual(len(resultado["por_momento_jogo"]), 1)
        item = resultado["por_momento_jogo"][0]
        self.assertEqual(item["nome"], "Ataque")
        self.assertEqual(item["minutos"], 15)
        self.assertEqual(item["percentual_tempo"], 30.0)
        self.assertEqual(item["execucoes"], 1)

    def test_us36_atividades_simultaneas_somam_em_cada_momento_sem_inflar_tempo_liquido(self):
        sessao = self._sessao_em_memoria()
        atividades = [
            self._atividade_em_memoria(
                sessao,
                id=1,
                codigo="DF1",
                ordem=1,
                tempo=25,
                momentos_jogo=["Ataque"],
            ),
            self._atividade_em_memoria(
                sessao,
                id=2,
                codigo="DPD1",
                nome="Defesa Grupo B",
                ordem=1,
                tempo=20,
                momentos_jogo=["Defesa"],
            ),
        ]

        resultado = calcular_informacoes_atividades_treino(atividades)

        self.assertEqual(resultado["minutos_totais_atividades"], 45)
        self.assertEqual(resultado["minutos_totais_liquidos"], 25)

        por_nome = {item["nome"]: item for item in resultado["por_momento_jogo"]}
        self.assertEqual(por_nome["Ataque"]["minutos"], 25)
        self.assertEqual(por_nome["Ataque"]["percentual_tempo"], 55.56)
        self.assertEqual(por_nome["Defesa"]["minutos"], 20)
        self.assertEqual(por_nome["Defesa"]["percentual_tempo"], 44.44)

    def test_us36_consulta_vazia_retorna_estado_vazio_padronizado(self):
        resultado = calcular_informacoes_atividades_treino([])

        self.assertTrue(resultado["estado_vazio"])
        self.assertEqual(resultado["mensagem"], MENSAGEM_ATIVIDADES_VAZIO)
        self.assertEqual(resultado["total_registros"], 0)
        self.assertEqual(resultado["por_momento_jogo"], [])

    def test_us36_serializador_mantem_contrato_do_grafico(self):
        sessao = self._sessao_em_memoria()
        atividade = self._atividade_em_memoria(
            sessao,
            tempo=20,
            momentos_jogo=["Ataque"],
        )

        dados = calcular_informacoes_atividades_treino([atividade])
        payload = InformacoesAtividadesTreinoSerializer(dados).data

        (item,) = payload["por_momento_jogo"]
        self.assertEqual(
            set(item.keys()),
            {
                "id",
                "codigo",
                "nome",
                "momento_jogo",
                "minutos",
                "percentual_tempo",
                "execucoes",
                "atividades_distintas",
            },
        )
        self.assertEqual(item["id"], "momento-ataque")
        self.assertEqual(item["momento_jogo"], "Ataque")
        self.assertEqual(item["minutos"], 20)
        self.assertEqual(item["percentual_tempo"], 100.0)
        self.assertEqual(item["execucoes"], 1)
        self.assertEqual(item["atividades_distintas"], 1)


class MomentosJogoUs36ApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes de API da US36 / RF36 (filtro por momento do jogo)."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.macro = Macrociclo.objects.create(
            nome="Temporada 2026",
            data_inicio="2026-01-01",
            data_termino="2026-12-31",
        )
        cls.meso = Mesociclo.objects.create(
            macrociclo=cls.macro,
            nome="Preparatório Geral",
            data_inicio="2026-02-01",
            data_termino="2026-06-30",
        )
        cls.micro_marco = Microciclo.objects.create(
            mesociclo=cls.meso,
            nome="Microciclo 01 - Março",
            data_inicio="2026-03-01",
            data_termino="2026-03-07",
        )
        cls.micro_abril = Microciclo.objects.create(
            mesociclo=cls.meso,
            nome="Microciclo 02 - Abril",
            data_inicio="2026-04-01",
            data_termino="2026-04-07",
        )

        cls.sessao_marco = Sessao.objects.create(
            microciclo=cls.micro_marco,
            nome="Sessão Março",
            data="2026-03-02",
        )
        cls.sessao_abril = Sessao.objects.create(
            microciclo=cls.micro_abril,
            nome="Sessão Abril",
            data="2026-04-02",
        )

        cls.atividade_jp1 = AtividadeSessao.objects.create(
            sessao=cls.sessao_marco,
            codigo="JP1",
            nome="Posse 6x6",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            ordem=1,
            tempo=20,
            momentos_jogo=["Ataque", "Defesa"],
        )
        cls.atividade_rd1 = AtividadeSessao.objects.create(
            sessao=cls.sessao_marco,
            codigo="RD1",
            nome="Rondo 5x2",
            tipologia="Rondo",
            tipo_ssp="Dirigido",
            ordem=2,
            tempo=15,
            momentos_jogo=["Ataque"],
        )
        cls.atividade_cf1 = AtividadeSessao.objects.create(
            sessao=cls.sessao_abril,
            codigo="CF1",
            nome="Confronto 1x1",
            tipologia="Confrontos",
            tipo_ssp="Competitivo",
            ordem=1,
            tempo=25,
            momentos_jogo=["Defesa"],
        )
        cls.atividade_dp1 = AtividadeSessao.objects.create(
            sessao=cls.sessao_abril,
            codigo="DP1",
            nome="Dinâmica de passe",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            ordem=2,
            tempo=10,
            momentos_jogo=[],
        )

    def setUp(self):
        super().setUp()
        self.atividades_sessao_url = "/api/treinos/atividades-sessao/"
        self.atividades_treino_url = "/api/treinos/atividades-treino/"

    def _codigos(self, resposta):
        return {item["codigo"] for item in resposta.json()}

    def test_us36_consolida_momentos_da_sessao_para_o_grafico(self):
        resposta = self.client.get(self.atividades_treino_url, {"sessao": self.sessao_marco.pk})

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        dados = resposta.json()
        self.assertFalse(dados["estado_vazio"])
        self.assertEqual(dados["total_registros"], 2)
        self.assertEqual(dados["minutos_totais_atividades"], 35)
        self.assertEqual(
            [
                (item["nome"], item["minutos"], item["execucoes"])
                for item in dados["por_momento_jogo"]
            ],
            [("Ataque", 35, 2), ("Defesa", 20, 1)],
        )
        self.assertEqual(dados["por_momento_jogo"][0]["percentual_tempo"], 100.0)
        self.assertEqual(dados["por_momento_jogo"][1]["percentual_tempo"], 57.14)

    def test_us36_filtro_por_momento_e_alias_momento_no_catalogo_de_atividades(self):
        for parametro in ("momento_jogo", "momento"):
            with self.subTest(parametro=parametro):
                resposta = self.client.get(self.atividades_sessao_url, {parametro: "Ataque"})
                self.assertEqual(resposta.status_code, status.HTTP_200_OK)
                self.assertEqual(self._codigos(resposta), {"JP1", "RD1"})

        resposta_defesa = self.client.get(self.atividades_sessao_url, {"momento_jogo": "Defesa"})
        self.assertEqual(self._codigos(resposta_defesa), {"JP1", "CF1"})

        resposta_parcial = self.client.get(self.atividades_sessao_url, {"momento_jogo": "ata"})
        self.assertEqual(self._codigos(resposta_parcial), {"JP1", "RD1"})

    def test_us36_filtro_por_momento_recalcula_os_graficos_de_atividades(self):
        resposta = self.client.get(self.atividades_treino_url, {"momento_jogo": "Ataque"})

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        dados = resposta.json()
        self.assertFalse(dados["estado_vazio"])
        self.assertEqual(dados["total_registros"], 2)
        self.assertEqual(dados["minutos_totais_atividades"], 35)
        self.assertEqual(
            [(item["nome"], item["minutos"]) for item in dados["por_momento_jogo"]],
            [("Ataque", 35), ("Defesa", 20)],
        )

        dados_defesa = self.client.get(
            self.atividades_treino_url, {"momento_jogo": "Defesa"}
        ).json()
        self.assertEqual(dados_defesa["total_registros"], 2)
        self.assertEqual(dados_defesa["minutos_totais_atividades"], 45)
        self.assertEqual(
            [(item["nome"], item["minutos"]) for item in dados_defesa["por_momento_jogo"]],
            [("Defesa", 45), ("Ataque", 20)],
        )

    def test_us36_filtro_respeita_a_hierarquia_de_periodizacao(self):
        por_mesociclo = self.client.get(
            self.atividades_treino_url, {"mesociclo": self.meso.pk}
        ).json()
        self.assertEqual(por_mesociclo["total_registros"], 4)
        self.assertEqual(por_mesociclo["minutos_totais_atividades"], 70)

        por_microciclo = self.client.get(
            self.atividades_treino_url, {"microciclo": self.micro_marco.pk}
        ).json()
        self.assertEqual(por_microciclo["total_registros"], 2)
        self.assertEqual(por_microciclo["minutos_totais_atividades"], 35)

        por_mes = self.client.get(self.atividades_treino_url, {"mes": "abril"}).json()
        self.assertEqual(por_mes["total_registros"], 2)
        self.assertEqual(por_mes["minutos_totais_atividades"], 35)
        self.assertEqual(
            [(item["nome"], item["minutos"]) for item in por_mes["por_momento_jogo"]],
            [("Defesa", 25)],
        )

    def test_us36_filtro_sem_correspondencia_retorna_estado_vazio_seguro(self):
        resposta = self.client.get(self.atividades_treino_url, {"momento_jogo": "Bola Parada"})

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        dados = resposta.json()
        self.assertTrue(dados["estado_vazio"])
        self.assertEqual(dados["mensagem"], MENSAGEM_ATIVIDADES_VAZIO)
        self.assertEqual(dados["total_registros"], 0)
        self.assertEqual(dados["por_momento_jogo"], [])

        catalogo = self.client.get(self.atividades_sessao_url, {"momento_jogo": "Bola Parada"})
        self.assertEqual(catalogo.status_code, status.HTTP_200_OK)
        self.assertEqual(catalogo.json(), [])

    def test_us36_endpoint_exige_jwt_e_aprovacao(self):
        self.assertEqual(
            APIClient().get(self.atividades_treino_url).status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(
            APIClient().get(self.atividades_sessao_url).status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

        PerfilAcesso.objects.filter(usuario=self.usuario_aprovado).update(
            situacao=PerfilAcesso.Situacao.REVOGADA
        )
        self.assertEqual(
            self.client.get(self.atividades_treino_url).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.get(self.atividades_sessao_url).status_code,
            status.HTTP_403_FORBIDDEN,
        )
