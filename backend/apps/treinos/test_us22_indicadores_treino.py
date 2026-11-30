"""Testes unitários e de API da US22 / RF22 (Exibir indicador de treino)."""

from datetime import date
from types import SimpleNamespace

from django.test import SimpleTestCase
from rest_framework import status
from rest_framework.test import APITestCase

from apps.ciclos.models import Macrociclo, Mesociclo, Microciclo
from apps.usuarios.test_utils import UsuarioAprovadoMixin

from .models import (
    MENSAGEM_INDICADORES_VAZIO,
    AtividadeBiblioteca,
    AtividadeSessao,
    Sessao,
    calcular_indicadores_treino,
    identificador_atividade_distinta,
)
from .serializers import IndicadoresTreinoSerializer


class _ListaAtividadesFake:
    """Simula o manager sessao.atividades para testes unitários puros em memória."""

    def __init__(self, itens):
        self._itens = list(itens)

    def all(self):
        return list(self._itens)


class IndicadoresTreinoUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US22 / RF22 (Indicadores de treino)."""

    def _sessao_fake(self, sessao_id, atividades):
        return SimpleNamespace(
            id=sessao_id,
            atividades=_ListaAtividadesFake(atividades),
        )

    def _atividade_fake(
        self,
        ordem,
        tempo,
        codigo="",
        atividade_biblioteca_id=None,
        tipologia="Jogo de Posse",
        nome="Posse 6x6",
    ):
        return SimpleNamespace(
            ordem=ordem,
            tempo=tempo,
            codigo=codigo,
            atividade_biblioteca_id=atividade_biblioteca_id,
            tipologia=tipologia,
            nome=nome,
        )

    def test_us22_unitario_cenario1_rn03_calcula_tempo_liquido_com_simultaneas(self):
        """Cenário 1 / RN03: Minutos totais consideram o maior tempo por ordem sem duplicar."""
        sessao_1 = self._sessao_fake(
            1,
            [
                # Ordem 1 simultânea com tempos iguais (15 e 15 -> 15 min)
                self._atividade_fake(ordem=1, tempo=15, codigo="DP1", nome="Passe A"),
                self._atividade_fake(ordem=1, tempo=15, codigo="DPD1", nome="Defesa B"),
                # Ordem 2 simultânea com tempos diferentes (10 e 25 -> 25 min)
                self._atividade_fake(ordem=2, tempo=10, codigo="RD1", nome="Rondo"),
                self._atividade_fake(ordem=2, tempo=25, codigo="JP1", nome="Posse"),
            ],
        )
        sessao_2 = self._sessao_fake(
            2,
            [
                self._atividade_fake(ordem=1, tempo=20, codigo="CF1", nome="Confronto"),
            ],
        )

        indicadores = calcular_indicadores_treino([sessao_1, sessao_2])

        self.assertEqual(indicadores["numero_sessoes"], 2)
        self.assertEqual(indicadores["minutos_totais"], 60)
        self.assertEqual(indicadores["numero_execucoes"], 3)
        self.assertEqual(indicadores["atividades_distintas"], 5)
        self.assertAlmostEqual(indicadores["minutos_por_sessao"], 30.0)
        self.assertAlmostEqual(indicadores["minutos_por_execucao"], 20.0)
        self.assertFalse(indicadores["estado_vazio"])
        self.assertIsNone(indicadores["mensagem"])

    def test_us22_unitario_cenario2_rn06_identifica_distintas_por_codigo_biblioteca_e_manual(self):
        """Cenário 2 / RN06: Normaliza identificação por código, biblioteca e atividade manual."""
        atv_cod_1 = self._atividade_fake(ordem=1, tempo=15, codigo=" jp1 ", nome="Posse A")
        atv_cod_2 = self._atividade_fake(ordem=2, tempo=15, codigo="JP1", nome="Posse Renomeada")
        self.assertEqual(
            identificador_atividade_distinta(atv_cod_1),
            identificador_atividade_distinta(atv_cod_2),
        )

        atv_bib_1 = self._atividade_fake(
            ordem=1, tempo=20, atividade_biblioteca_id=7, nome="Rondo Orig"
        )
        atv_bib_2 = self._atividade_fake(
            ordem=2, tempo=20, atividade_biblioteca_id=7, nome="Rondo Ajustado"
        )
        self.assertEqual(
            identificador_atividade_distinta(atv_bib_1),
            identificador_atividade_distinta(atv_bib_2),
        )

        atv_man_1 = self._atividade_fake(
            ordem=1, tempo=10, tipologia="Rondo", nome="  Rondo   5x2 "
        )
        atv_man_2 = self._atividade_fake(
            ordem=2, tempo=10, tipologia="rondo", nome="rondo 5x2"
        )
        self.assertEqual(
            identificador_atividade_distinta(atv_man_1),
            identificador_atividade_distinta(atv_man_2),
        )

        sessao = self._sessao_fake(
            1,
            [atv_cod_1, atv_cod_2, atv_bib_1, atv_bib_2, atv_man_1, atv_man_2],
        )
        # 2 ordens distintas (1 e 2) com 3 atividades distintas -> 3 / 2 * 100 = 150.0%
        indicadores = calcular_indicadores_treino([sessao])
        self.assertEqual(indicadores["atividades_distintas"], 3)
        self.assertEqual(indicadores["numero_execucoes"], 2)
        self.assertAlmostEqual(indicadores["variabilidade"], 150.0)

    def test_us22_unitario_cenario2_rn06_reutilizacao_reduz_variabilidade_com_arredondamento(self):
        """Cenário 2 / RN06: Reutilizar exercícios reduz variabilidade e arredonda em 2 casas."""
        # 1 atividade repetida em 3 execuções distintas -> 1 / 3 * 100 = 33.33%
        sessoes = [
            self._sessao_fake(1, [self._atividade_fake(ordem=1, tempo=20, codigo="CF1")]),
            self._sessao_fake(2, [self._atividade_fake(ordem=1, tempo=20, codigo="CF1")]),
            self._sessao_fake(3, [self._atividade_fake(ordem=1, tempo=20, codigo="CF1")]),
        ]
        indicadores = calcular_indicadores_treino(sessoes)

        self.assertEqual(indicadores["numero_sessoes"], 3)
        self.assertEqual(indicadores["numero_execucoes"], 3)
        self.assertEqual(indicadores["atividades_distintas"], 1)
        self.assertAlmostEqual(indicadores["variabilidade"], 33.33)
        self.assertAlmostEqual(indicadores["minutos_por_sessao"], 20.0)
        self.assertAlmostEqual(indicadores["minutos_por_execucao"], 20.0)

    def test_us22_unitario_cenario3_rn07_estado_vazio_sem_sessoes_retorna_zeros(self):
        """Cenário 3 / RN07: Lista vazia de sessões retorna estado vazio padronizado sem erro."""
        indicadores = calcular_indicadores_treino([])

        self.assertEqual(indicadores["numero_sessoes"], 0)
        self.assertEqual(indicadores["minutos_totais"], 0)
        self.assertEqual(indicadores["numero_execucoes"], 0)
        self.assertEqual(indicadores["atividades_distintas"], 0)
        self.assertEqual(indicadores["variabilidade"], 0.0)
        self.assertEqual(indicadores["minutos_por_sessao"], 0.0)
        self.assertEqual(indicadores["minutos_por_execucao"], 0.0)
        self.assertTrue(indicadores["estado_vazio"])
        self.assertEqual(indicadores["mensagem"], MENSAGEM_INDICADORES_VAZIO)

    def test_us22_unitario_cenario3_rn07_sessoes_sem_atividades_evita_divisao_por_zero(self):
        """Cenário 3 / RN07: Sessões sem atividades retornam 0.0 sem erro de divisão por zero."""
        sessoes = [self._sessao_fake(1, []), self._sessao_fake(2, [])]
        indicadores = calcular_indicadores_treino(sessoes)

        self.assertEqual(indicadores["numero_sessoes"], 2)
        self.assertEqual(indicadores["minutos_totais"], 0)
        self.assertEqual(indicadores["numero_execucoes"], 0)
        self.assertEqual(indicadores["atividades_distintas"], 0)
        self.assertEqual(indicadores["variabilidade"], 0.0)
        self.assertEqual(indicadores["minutos_por_sessao"], 0.0)
        self.assertEqual(indicadores["minutos_por_execucao"], 0.0)
        self.assertFalse(indicadores["estado_vazio"])
        self.assertIsNone(indicadores["mensagem"])

    def test_us22_unitario_serializer_expoe_todos_os_campos_esperados_no_dashboard(self):
        """Serializador expõe todos os indicadores resumidos com tipos consistentes."""
        sessao = self._sessao_fake(
            1,
            [
                self._atividade_fake(ordem=1, tempo=15, codigo="JP1"),
                self._atividade_fake(ordem=2, tempo=25, codigo="RD1"),
            ],
        )
        dados = calcular_indicadores_treino([sessao])
        serializado = IndicadoresTreinoSerializer(dados).data

        self.assertEqual(
            set(serializado.keys()),
            {
                "numero_sessoes",
                "minutos_totais",
                "numero_execucoes",
                "atividades_distintas",
                "variabilidade",
                "minutos_por_sessao",
                "minutos_por_execucao",
                "estado_vazio",
                "mensagem",
            },
        )
        self.assertEqual(serializado["minutos_totais"], 40)
        self.assertAlmostEqual(serializado["variabilidade"], 100.0)
        self.assertFalse(serializado["estado_vazio"])


class IndicadoresTreinoUs22ApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes de API complementares da US22 / RF22 (Indicadores de treino no dashboard)."""

    url = "/api/treinos/indicadores/"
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
        self.microciclo = Microciclo.objects.create(
            mesociclo=self.mesociclo,
            nome="Microciclo 01",
            data_inicio="2026-03-01",
            data_termino="2026-03-07",
        )
        self.biblioteca = AtividadeBiblioteca.objects.create(
            nome="Posse Matriz",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            comprimento=30,
            largura=30,
            numero_jogadores=6,
        )

    def test_us22_api_cenario1_rn03_tempo_liquido_com_simultaneas_de_tempos_diferentes(self):
        """Cenário 1 / RN03 (API): Contabiliza apenas o maior tempo entre simultâneas."""
        sessao = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão Simultânea",
            data="2026-03-02",
        )
        AtividadeSessao.objects.create(
            sessao=sessao,
            codigo="DP1",
            nome="Grupo A",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            ordem=1,
            tempo=15,
        )
        AtividadeSessao.objects.create(
            sessao=sessao,
            codigo="DPD1",
            nome="Grupo B",
            tipologia="Dinâmica ProtDef",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            ordem=1,
            tempo=25,
        )
        AtividadeSessao.objects.create(
            sessao=sessao,
            codigo="RD1",
            nome="Rondo",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=2,
            tempo=20,
        )

        resp = self.client.get(f"{self.url}?sessao={sessao.id}")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(data["numero_sessoes"], 1)
        self.assertEqual(data["minutos_totais"], 45)
        self.assertEqual(data["numero_execucoes"], 2)
        self.assertAlmostEqual(data["minutos_por_sessao"], 45.0)
        self.assertAlmostEqual(data["minutos_por_execucao"], 22.5)

    def test_us22_api_cenario2_rn06_variabilidade_com_reutilizacao_da_biblioteca(self):
        """Cenário 2 / RN06 (API): Reutilizar atividade da biblioteca reduz variabilidade."""
        s1 = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão 1",
            data="2026-03-02",
        )
        s2 = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão 2",
            data="2026-03-04",
        )
        for sessao in (s1, s2):
            AtividadeSessao.objects.create(
                sessao=sessao,
                atividade_biblioteca=self.biblioteca,
                codigo=self.biblioteca.codigo,
                nome=self.biblioteca.nome,
                tipologia=self.biblioteca.tipologia,
                tipo_ssp=self.biblioteca.tipo_ssp,
                ordem=1,
                tempo=20,
            )
        AtividadeSessao.objects.create(
            sessao=s2,
            nome="Rondo Extra",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=2,
            tempo=10,
        )

        resp = self.client.get(f"{self.url}?microciclo={self.microciclo.id}")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        # 2 atividades distintas em 3 execuções -> 66.67%
        self.assertEqual(data["numero_sessoes"], 2)
        self.assertEqual(data["minutos_totais"], 50)
        self.assertEqual(data["numero_execucoes"], 3)
        self.assertEqual(data["atividades_distintas"], 2)
        self.assertAlmostEqual(data["variabilidade"], 66.67)

    def test_us22_api_cenario3_rn07_filtros_vazios_ou_invalidos_retornam_estado_vazio(self):
        """Cenário 3 / RN07 (API): Período sem dados ou filtros inválidos retornam estado vazio."""
        Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão Março",
            data="2026-03-02",
        )
        consultas_vazias = [
            "?mes=12",
            "?mes=dezembro",
            "?data_inicio=2026-05-01&data_termino=2026-05-31",
            "?microciclo=invalido",
            "?mes=13",
            "?mes=mes_inexistente",
            "?data_inicio=data-invalida",
        ]
        for query in consultas_vazias:
            with self.subTest(query=query):
                resp = self.client.get(f"{self.url}{query}")
                self.assertEqual(resp.status_code, status.HTTP_200_OK)
                data = resp.json()
                self.assertEqual(data["numero_sessoes"], 0)
                self.assertEqual(data["minutos_totais"], 0)
                self.assertEqual(data["numero_execucoes"], 0)
                self.assertEqual(data["variabilidade"], 0.0)
                self.assertTrue(data["estado_vazio"])
                self.assertEqual(data["mensagem"], MENSAGEM_INDICADORES_VAZIO)

    def test_us22_api_rnf04_atualiza_indicadores_imediatamente_apos_novo_cadastro_e_edicao(self):
        """RNF04 (API): Dashboard reflete imediatamente cadastro e edição de atividades."""
        sessao = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão Tempo Real",
            data=date(2026, 3, 5),
        )

        # Sem atividades inicialmente
        ind_0 = self.client.get(f"{self.url}?sessao={sessao.id}").json()
        self.assertEqual(ind_0["minutos_totais"], 0)
        self.assertEqual(ind_0["numero_execucoes"], 0)

        # Cadastra atividade via API -> indicadores atualizam imediatamente
        r_create = self.client.post(
            self.atividades_url,
            {
                "sessao": sessao.id,
                "nome": "Posse 5x5",
                "tipologia": "Jogo de Posse",
                "tipo_ssp": "Especial",
                "ordem": 1,
                "tempo": 20,
            },
            format="json",
        )
        self.assertEqual(r_create.status_code, status.HTTP_201_CREATED)
        atv_id = r_create.json()["id"]

        ind_1 = self.client.get(f"{self.url}?sessao={sessao.id}").json()
        self.assertEqual(ind_1["minutos_totais"], 20)
        self.assertEqual(ind_1["numero_execucoes"], 1)
        self.assertAlmostEqual(ind_1["variabilidade"], 100.0)

        # Edita tempo da atividade via API -> indicadores refletem o novo valor
        r_patch = self.client.patch(
            f"{self.atividades_url}{atv_id}/",
            {"tempo": 35},
            format="json",
        )
        self.assertEqual(r_patch.status_code, status.HTTP_200_OK)

        ind_2 = self.client.get(f"{self.url}?sessao={sessao.id}").json()
        self.assertEqual(ind_2["minutos_totais"], 35)
        self.assertAlmostEqual(ind_2["minutos_por_execucao"], 35.0)
