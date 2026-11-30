"""Testes unitários puros (em memória) da US25 / RF25 (Gerar relatório de treino)."""

from datetime import date
from types import SimpleNamespace

from django.test import SimpleTestCase

from .models import gerar_dados_relatorio_sessao
from .serializers import RelatorioSessaoSerializer


class RelatorioSessaoUs25UnitTests(SimpleTestCase):
    """Testes unitários puros (sem banco) da US25 / RF25 (Gerar relatório de treino)."""

    def _sessao_fake(self, atividades=None, sequencia=2, nome="Sessão Tática 02"):
        macro = SimpleNamespace(
            id=1,
            codigo="MC-01",
            nome="Temporada 2026",
            data_inicio=date(2026, 1, 1),
            data_termino=date(2026, 12, 31),
        )
        meso = SimpleNamespace(
            id=10,
            macrociclo=macro,
            nome="Preparatório Geral",
            data_inicio=date(2026, 2, 1),
            data_termino=date(2026, 5, 31),
        )
        micro = SimpleNamespace(
            id=100,
            mesociclo=meso,
            nome="Microciclo 01",
            data_inicio=date(2026, 3, 1),
            data_termino=date(2026, 3, 7),
        )
        return SimpleNamespace(
            id=50,
            sequencia=sequencia,
            nome=nome,
            data=date(2026, 3, 4),
            microciclo=micro,
            atividades=list(atividades or []),
        )

    def _atividade_fake(self, **overrides):
        dados = {
            "id": 1,
            "sessao_id": 50,
            "atividade_biblioteca_id": None,
            "atividade_biblioteca": None,
            "codigo": "JP1",
            "nome": "Posse 6x6",
            "atividade_ssp": "JP | Posse 6x6",
            "tipologia": "Jogo de Posse",
            "sigla_tipologia": "JP",
            "tipo_ssp": "Especial",
            "orientacao": "Aquisição",
            "ordem": 1,
            "tempo": 20,
            "comprimento": 30.0,
            "largura": 30.0,
            "numero_jogadores": 6,
            "area_por_jogador": 150.0,
            "dimensao_espaco": "Médio",
            "momentos_jogo": ["Ataque"],
            "fases_jogo": ["Criação"],
            "comportamentos": ["Amplitude"],
            "atributos_tecnicos": ["Passe Curto"],
            "criado_em": None,
            "atualizado_em": None,
        }
        dados.update(overrides)
        return SimpleNamespace(**dados)

    def test_us25_unitario_cenario1_compila_hierarquia_completa_de_periodizacao(self):
        """Cenário 1: Compila hierarquia Macrociclo -> Mesociclo -> Microciclo -> Sessão."""
        sessao = self._sessao_fake(atividades=[self._atividade_fake()])
        dados = gerar_dados_relatorio_sessao(sessao)

        self.assertEqual(dados["sessao"]["id"], 50)
        self.assertEqual(dados["sessao"]["codigo"], "SES-02")
        self.assertEqual(dados["sessao"]["nome"], "Sessão Tática 02")
        self.assertEqual(dados["sessao"]["mes"], "Março")
        self.assertEqual(dados["sessao"]["data"], date(2026, 3, 4))

        per = dados["periodizacao"]
        self.assertEqual(per["macrociclo"]["codigo"], "MC-01")
        self.assertEqual(per["macrociclo"]["nome"], "Temporada 2026")
        self.assertEqual(per["mesociclo"]["nome"], "Preparatório Geral")
        self.assertEqual(per["microciclo"]["nome"], "Microciclo 01")

    def test_us25_unitario_cenario1_rn03_calcula_tempo_bruto_e_liquido_com_simultaneas(self):
        """Cenário 1 / RN03: Calcula tempo bruto, tempo líquido e execuções com simultâneas."""
        atividades = [
            # Ordem 2 inserida antes para validar ordenação por ordem
            self._atividade_fake(id=3, codigo="CF1", nome="Confronto", ordem=2, tempo=20),
            # Ordem 1 simultâneas (15 e 25 -> maior = 25)
            self._atividade_fake(id=1, codigo="DP1", nome="Grupo A", ordem=1, tempo=15),
            self._atividade_fake(id=2, codigo="DPD1", nome="Grupo B", ordem=1, tempo=25),
        ]
        sessao = self._sessao_fake(atividades=atividades)
        dados = gerar_dados_relatorio_sessao(sessao)

        self.assertEqual(dados["sessao"]["total_atividades"], 3)
        self.assertEqual(dados["sessao"]["tempo_total_bruto"], 60)
        self.assertEqual(dados["sessao"]["tempo_liquido"], 45)
        self.assertEqual(dados["sessao"]["numero_execucoes"], 2)
        self.assertEqual([a["ordem"] for a in dados["sessao"]["atividades"]], [1, 1, 2])

    def test_us25_unitario_cenario1_consolida_os_6_graficos_do_relatorio(self):
        """Cenário 1: Consolida corretamente os 6 blocos gráficos do relatório em PDF."""
        atividades = [
            self._atividade_fake(
                id=1,
                codigo="RD1",
                nome="Rondo",
                atividade_ssp="RD | Rondo",
                ordem=1,
                tempo=15,
                dimensao_espaco="Pequeno",
                momentos_jogo=["Ataque", "Trans Def"],
                fases_jogo=["1ª Construção"],
                atributos_tecnicos=["Passe Curto"],
                comportamentos=["Pressão Pós-Perda"],
            ),
            self._atividade_fake(
                id=2,
                codigo="CF1",
                nome="Confronto",
                atividade_ssp="CF | Confronto",
                ordem=2,
                tempo=25,
                dimensao_espaco="Grande",
                momentos_jogo=["Ataque"],
                fases_jogo=["Finalização"],
                atributos_tecnicos=["Finalização"],
                comportamentos=["Infiltração"],
            ),
        ]
        dados = gerar_dados_relatorio_sessao(self._sessao_fake(atividades=atividades))
        graficos = dados["graficos"]

        self.assertEqual(
            set(graficos.keys()),
            {
                "atividades",
                "momentos_jogo",
                "fases_jogo",
                "atributos_tecnicos",
                "espacos_treino",
                "comportamentos_treino",
            },
        )
        for nome_bloco, bloco in graficos.items():
            with self.subTest(bloco=nome_bloco):
                self.assertFalse(bloco["estado_vazio"])
                self.assertGreater(len(bloco["itens"]), 0)

        self.assertEqual(graficos["atividades"]["total_minutos"], 40)
        mapa_momentos = {i["nome"]: i["minutos"] for i in graficos["momentos_jogo"]["itens"]}
        self.assertEqual(mapa_momentos["Ataque"], 40)
        self.assertEqual(mapa_momentos["Transição Defensiva"], 15)
        self.assertEqual(
            {i["nome"] for i in graficos["espacos_treino"]["itens"]},
            {"Espaço Pequeno", "Espaço Grande"},
        )

    def test_us25_unitario_cenario2_rn25_sessao_sem_atividades_retorna_estado_vazio_seguro(self):
        """Cenário 2 / RN25: Sessão sem atividades retorna todos os 6 gráficos em estado vazio."""
        dados = gerar_dados_relatorio_sessao(self._sessao_fake(atividades=[]))

        self.assertEqual(dados["sessao"]["total_atividades"], 0)
        self.assertEqual(dados["sessao"]["numero_execucoes"], 0)
        self.assertEqual(dados["sessao"]["tempo_total_bruto"], 0)
        self.assertEqual(dados["sessao"]["tempo_liquido"], 0)
        self.assertEqual(dados["sessao"]["atividades"], [])

        for nome_bloco, bloco in dados["graficos"].items():
            with self.subTest(bloco=nome_bloco):
                self.assertTrue(bloco["estado_vazio"])
                self.assertEqual(bloco["itens"], [])
                self.assertEqual(bloco["total_minutos"], 0)
                self.assertTrue(bool(bloco["mensagem_vazio"]))

    def test_us25_unitario_rn05_ignora_espaco_nao_definido_e_campos_contextuais_vazios(self):
        """RN05 / RN07: Ignora dimensão Não Definido e mantém gráficos opcionais em estado vazio."""
        atv_pdi = self._atividade_fake(
            id=1,
            codigo="",
            atividade_biblioteca=SimpleNamespace(codigo="dp2"),
            nome="Passe PDI",
            atividade_ssp="DP | Passe PDI",
            orientacao="PDI",
            dimensao_espaco="Não Definido",
            momentos_jogo=[],
            fases_jogo=[],
            comportamentos=[],
            atributos_tecnicos=[],
        )
        dados = gerar_dados_relatorio_sessao(self._sessao_fake(atividades=[atv_pdi]))
        graficos = dados["graficos"]

        self.assertFalse(graficos["atividades"]["estado_vazio"])
        self.assertEqual(graficos["atividades"]["itens"][0]["codigo"], "DP2")
        for vazio in (
            "momentos_jogo",
            "fases_jogo",
            "atributos_tecnicos",
            "espacos_treino",
            "comportamentos_treino",
        ):
            with self.subTest(bloco=vazio):
                self.assertTrue(graficos[vazio]["estado_vazio"])
                self.assertEqual(graficos[vazio]["itens"], [])

    def test_us25_unitario_serializer_expoe_contrato_e_aliases_para_pdf(self):
        """Serializador expõe estrutura completa de sessão, periodização e 6 gráficos."""
        dados = gerar_dados_relatorio_sessao(self._sessao_fake(atividades=[self._atividade_fake()]))
        serializado = RelatorioSessaoSerializer(dados).data

        self.assertIn("sessao", serializado)
        self.assertIn("periodizacao", serializado)
        self.assertIn("graficos", serializado)
        self.assertEqual(serializado["sessao"]["codigo"], "SES-02")
        self.assertEqual(serializado["periodizacao"]["macrociclo"]["dataInicio"], "2026-01-01")
        self.assertEqual(serializado["periodizacao"]["macrociclo"]["dataTermino"], "2026-12-31")
        for chave in (
            "atividades",
            "momentos_jogo",
            "momentosJogo",
            "fases_jogo",
            "fasesJogo",
            "atributos_tecnicos",
            "atributosTecnicos",
            "espacos_treino",
            "espacosTreino",
            "comportamentos_treino",
            "comportamentosTreino",
        ):
            self.assertIn(chave, serializado["graficos"])
