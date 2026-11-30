"""Testes unitários puros (em memória) da US26 / RF26 (Alternar unidade de tempo)."""

from datetime import date

from django.test import SimpleTestCase

from apps.ciclos.models import Macrociclo, Mesociclo, Microciclo

from .models import (
    AtividadeSessao,
    Sessao,
    calcular_informacoes_atividades_treino,
    calcular_informacoes_atributos_tecnicos_treino,
    calcular_informacoes_espaco_treino,
)
from .serializers import (
    InformacoesAtividadesTreinoSerializer,
    InformacoesAtributosTecnicosTreinoSerializer,
    InformacoesEspacoTreinoSerializer,
)


class AlternarUnidadeTempoUs26UnitTests(SimpleTestCase):
    """Testes unitários puros (sem banco) da US26 / RF26 (Unidade de tempo: min vs %)."""

    def _sessao_em_memoria(self, sessao_id=1):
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
            data_termino=date(2026, 5, 31),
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
            sequencia=1,
            nome="Sessão 01",
            data=date(2026, 3, 2),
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
            "area_por_jogador": 150.0,
            "dimensao_espaco": "Médio",
            "momentos_jogo": ["Ataque"],
            "fases_jogo": ["Criação"],
            "atributos_tecnicos": ["Passe Curto"],
        }
        dados.update(overrides)
        return AtividadeSessao(**dados)

    def test_us26_unitario_cenarios1_e_2_atividades_expoe_minutos_e_percentual_liquido_rn03(self):
        """Cenários 1 e 2 / RN03: Exposição simultânea de minutos e % sobre o tempo líquido."""
        sessao = self._sessao_em_memoria()
        atividades = [
            # Ordem 1 simultâneas: 15 min e 25 min -> tempo líquido da ordem = 25 min
            self._atividade_em_memoria(
                sessao, id=1, codigo="DP1", nome="Passe A", ordem=1, tempo=15
            ),
            self._atividade_em_memoria(
                sessao, id=2, codigo="DPD1", nome="Defesa B", ordem=1, tempo=25
            ),
            # Ordem 2: 25 min -> tempo líquido total = 50 min (bruto = 65 min)
            self._atividade_em_memoria(
                sessao, id=3, codigo="JP1", nome="Posse 6x6", ordem=2, tempo=25
            ),
        ]

        resultado = calcular_informacoes_atividades_treino(atividades)

        self.assertEqual(resultado["minutos_totais_atividades"], 65)
        self.assertEqual(resultado["minutos_totais_liquidos"], 50)

        por_codigo = {item["codigo"]: item for item in resultado["atividades"]}
        # Tempo absoluto (Cenário 1) e relativo sobre tempo líquido (Cenário 2 / RN03)
        self.assertEqual(por_codigo["JP1"]["minutos"], 25)
        self.assertAlmostEqual(por_codigo["JP1"]["percentual_tempo_liquido"], 50.0)
        self.assertEqual(por_codigo["DPD1"]["minutos"], 25)
        self.assertAlmostEqual(por_codigo["DPD1"]["percentual_tempo_liquido"], 50.0)
        self.assertEqual(por_codigo["DP1"]["minutos"], 15)
        self.assertAlmostEqual(por_codigo["DP1"]["percentual_tempo_liquido"], 30.0)

    def test_us26_unitario_cenarios1_e_2_espacos_calcula_percentual_sobre_tempo_liquido_rn03(self):
        """Cenários 1 e 2 / RN03: Espaços de treino expõem minutos e % sobre tempo líquido."""
        sessao = self._sessao_em_memoria()
        atividades = [
            # Ordem 1 simultâneas em Pequeno (10 e 20 -> 20 min líquidos)
            self._atividade_em_memoria(
                sessao, id=1, codigo="RD1", nome="Rondo A", ordem=1, tempo=10,
                area_por_jogador=80.0, dimensao_espaco="Pequeno",
            ),
            self._atividade_em_memoria(
                sessao, id=2, codigo="RD2", nome="Rondo B", ordem=1, tempo=20,
                area_por_jogador=90.0, dimensao_espaco="Pequeno",
            ),
            # Ordem 2 em Grande (30 min) -> total líquido = 50 min
            self._atividade_em_memoria(
                sessao, id=3, codigo="CF1", nome="Confronto", ordem=2, tempo=30,
                area_por_jogador=240.0, dimensao_espaco="Grande",
            ),
        ]

        resultado = calcular_informacoes_espaco_treino(atividades)

        self.assertEqual(resultado["minutos_totais_liquidos"], 50)
        self.assertEqual(resultado["minutos_totais_brutos"], 60)

        mapa = {item["dimensao_espaco"]: item for item in resultado["espacos"]}
        self.assertEqual(mapa["Grande"]["minutos"], 30)
        self.assertAlmostEqual(mapa["Grande"]["percentual_tempo"], 60.0)
        self.assertEqual(mapa["Pequeno"]["minutos"], 20)
        self.assertAlmostEqual(mapa["Pequeno"]["percentual_tempo"], 40.0)

    def test_us26_unitario_cenarios1_e_2_atributos_tecnicos_calcula_percentual_rn03(self):
        """Cenários 1 e 2 / RN03: Atributos técnicos usam tempo líquido como base do percentual."""
        sessao = self._sessao_em_memoria()
        atividades = [
            # Ordem 1 simultâneas (20 e 20 -> 20 min líquidos)
            self._atividade_em_memoria(
                sessao, id=1, codigo="DP1", ordem=1, tempo=20,
                atributos_tecnicos=["Passe Curto"],
            ),
            self._atividade_em_memoria(
                sessao, id=2, codigo="DF1", ordem=1, tempo=20,
                atributos_tecnicos=["Finalização"],
            ),
            # Ordem 2 (20 min) -> total líquido = 40 min
            self._atividade_em_memoria(
                sessao, id=3, codigo="JP1", ordem=2, tempo=20,
                atributos_tecnicos=["Passe Curto"],
            ),
        ]

        resultado = calcular_informacoes_atributos_tecnicos_treino(atividades)

        self.assertEqual(resultado["minutos_totais_liquidos"], 40)
        mapa = {item["nome"]: item for item in resultado["atributos"]}
        # Passe Curto = 40 min / 40 líquido = 100.0%; Finalização = 20 / 40 = 50.0%
        self.assertEqual(mapa["Passe Curto"]["minutos"], 40)
        self.assertAlmostEqual(mapa["Passe Curto"]["percentual_tempo"], 100.0)
        self.assertEqual(mapa["Finalização"]["minutos"], 20)
        self.assertAlmostEqual(mapa["Finalização"]["percentual_tempo"], 50.0)

    def test_us26_unitario_cenario2_sequenciais_somam_100_por_cento_em_todos_os_graficos(self):
        """Cenário 2: Sem simultaneidade, soma dos percentuais fecha exatamente 100%."""
        sessao = self._sessao_em_memoria()
        atividades = [
            self._atividade_em_memoria(
                sessao, id=1, codigo="JP1", nome="Posse", ordem=1, tempo=30,
                tipologia="Jogo de Posse", tipo_ssp="Especial", dimensao_espaco="Médio",
            ),
            self._atividade_em_memoria(
                sessao, id=2, codigo="RD1", nome="Rondo", ordem=2, tempo=20,
                tipologia="Rondo", tipo_ssp="Dirigido", dimensao_espaco="Pequeno",
            ),
        ]

        info_atv = calcular_informacoes_atividades_treino(atividades)
        info_esp = calcular_informacoes_espaco_treino(atividades)

        self.assertEqual(info_atv["minutos_totais_atividades"], 50)
        self.assertEqual(info_atv["minutos_totais_liquidos"], 50)
        self.assertAlmostEqual(
            sum(i["percentual_tempo_liquido"] for i in info_atv["atividades"]), 100.0
        )
        self.assertAlmostEqual(
            sum(i["percentual_tempo"] for i in info_atv["por_tipologia"]), 100.0
        )
        self.assertAlmostEqual(
            sum(i["percentual_tempo"] for i in info_atv["por_tipo_ssp"]), 100.0
        )
        self.assertAlmostEqual(
            sum(i["percentual_tempo"] for i in info_esp["espacos"]), 100.0
        )

    def test_us26_unitario_cenario3_rnf04_payloads_sustentam_alternancia_sem_nova_consulta(self):
        """Cenário 3 / RNF04: Serializadores entregam min e % juntos preservando filtros."""
        sessao = self._sessao_em_memoria()
        atividades = [self._atividade_em_memoria(sessao, tempo=25)]

        dados_atv = InformacoesAtividadesTreinoSerializer(
            calcular_informacoes_atividades_treino(atividades)
        ).data
        dados_esp = InformacoesEspacoTreinoSerializer(
            calcular_informacoes_espaco_treino(atividades)
        ).data
        dados_atr = InformacoesAtributosTecnicosTreinoSerializer(
            calcular_informacoes_atributos_tecnicos_treino(atividades)
        ).data

        # Cada resposta já contém tempo absoluto (min) e relativo (%) para troca instantânea
        self.assertEqual(dados_atv["atividades"][0]["minutos"], 25)
        self.assertAlmostEqual(dados_atv["atividades"][0]["percentual_tempo_liquido"], 100.0)
        self.assertEqual(dados_esp["espacos"][0]["minutos"], 25)
        self.assertAlmostEqual(dados_esp["espacos"][0]["percentual_tempo"], 100.0)
        self.assertEqual(dados_atr["atributos"][0]["minutos"], 25)
        self.assertAlmostEqual(dados_atr["atributos"][0]["percentual_tempo"], 100.0)

    def test_us26_unitario_estado_vazio_retorna_zeros_sem_divisao_por_zero(self):
        """RN07: Ausência de atividades não causa divisão por zero no cálculo de porcentagem."""
        info_atv = calcular_informacoes_atividades_treino([])
        info_esp = calcular_informacoes_espaco_treino([])
        info_atr = calcular_informacoes_atributos_tecnicos_treino([])

        for resultado in (info_atv, info_esp, info_atr):
            self.assertTrue(resultado["estado_vazio"])
            self.assertEqual(resultado["minutos_totais_liquidos"], 0)
