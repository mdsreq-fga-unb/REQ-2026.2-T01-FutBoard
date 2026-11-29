from types import SimpleNamespace

from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from apps.ciclos.models import Macrociclo, Mesociclo, Microciclo
from apps.usuarios.models import PerfilAcesso
from apps.usuarios.test_utils import UsuarioAprovadoMixin

from .analise_comparativa import TempoPeriodo, _normalizar_filtros, _tempos_por_sessao
from .models import AtividadeSessao, Sessao


class AnaliseComparativaTreinoUnitTests(SimpleTestCase):
    def test_normalizacao_direta_aceita_sigla_com_espacos(self):
        esperado = {"tipologia": "jogo condicionante"}
        for tipologia in ("JC", "jc", " JC ", "Jogo Condicionante"):
            with self.subTest(tipologia=tipologia):
                self.assertEqual(_normalizar_filtros({"tipologia": tipologia}), esperado)

    def test_sem_denominador_percentual_e_neutro(self):
        self.assertEqual(
            TempoPeriodo().para_grafico(),
            {
                "minutos_totais_liquidos": 0,
                "minutos_filtrados": 0,
                "percentual_tempo": 0.0,
                "sem_dados": True,
            },
        )

    def test_mesma_ordem_em_sessoes_diferentes_nao_e_simultanea(self):
        registros = [
            SimpleNamespace(sessao_id=1, ordem=1, tempo=12, codigo="JC1"),
            SimpleNamespace(sessao_id=1, ordem=1, tempo=20, codigo="JC1"),
            SimpleNamespace(sessao_id=2, ordem=1, tempo=15, codigo="JC1"),
        ]

        tempos, execucoes, distintas = _tempos_por_sessao(registros, {})

        self.assertEqual((tempos[1].liquido, tempos[2].liquido), (20, 15))
        self.assertEqual((execucoes, distintas), (2, 1))


class AnaliseComparativaTreinoApiTests(UsuarioAprovadoMixin, APITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.macro = Macrociclo.objects.create(
            nome="Temporada 2026/27", data_inicio="2026-11-20", data_termino="2027-02-05"
        )
        cls.meso1 = cls.criar_meso(cls.macro, "Transição", "2026-12-01", "2027-01-15")
        cls.meso2 = cls.criar_meso(cls.macro, "Desenvolvimento", "2027-01-16", "2027-02-01")
        cls.meso_vazio = cls.criar_meso(cls.macro, "Encerramento", "2027-02-02", "2027-02-05")
        cls.micro1 = cls.criar_micro(cls.meso1, "Dezembro", "2026-12-12", "2026-12-18")
        cls.micro2 = cls.criar_micro(cls.meso1, "Janeiro", "2027-01-02", "2027-01-08")
        cls.micro3 = cls.criar_micro(cls.meso2, "Semana 3", "2027-01-16", "2027-01-22")
        cls.micro_vazio = cls.criar_micro(
            cls.meso_vazio, "Semana final", "2027-02-02", "2027-02-05"
        )

        cls.sessao1 = cls.criar_sessao(cls.micro1, "Treino de dezembro", "2026-12-14")
        cls.sessao2 = cls.criar_sessao(cls.micro2, "Treino de janeiro", "2027-01-03")
        cls.sessao_vazia = cls.criar_sessao(cls.micro2, "Sessão sem atividades", "2027-01-04")
        cls.sessao3 = cls.criar_sessao(cls.micro3, "Treino de desenvolvimento", "2027-01-20")
        cls.criar_atividade(
            cls.sessao1,
            1,
            12,
            "JC1",
            10,
            ["Ataque", "Defesa"],
            ["1ª Construção", "Criação"],
            ["Passe Ruptura", "Pressão Alta"],
        )
        cls.criar_atividade(
            cls.sessao1, 1, 20, "JC1", 30, ["Ataque"], ["Finalização"], ["Passe Ruptura"]
        )
        cls.criar_atividade(
            cls.sessao1, 2, 15, "RD1", 50, ["Defesa"], ["Bola Parada"], ["Contenção"]
        )
        cls.criar_atividade(
            cls.sessao2, 1, 20, "JC1", 30, ["Ataque"], ["Criação"], ["Pressão Alta"]
        )
        cls.criar_atividade(cls.sessao3, 1, 40, "RD1", 10, ["Ataque"])

        cls.outra_macro = Macrociclo.objects.create(
            nome="Outra temporada", data_inicio="2026-12-01", data_termino="2026-12-31"
        )
        meso = cls.criar_meso(cls.outra_macro, "Outro meso", "2026-12-01", "2026-12-31")
        micro = cls.criar_micro(meso, "Outro micro", "2026-12-12", "2026-12-18")
        sessao = cls.criar_sessao(micro, "Outro treino", "2026-12-14")
        cls.criar_atividade(sessao, 1, 60, "RD1", 10, ["Ataque"])

    @staticmethod
    def criar_meso(macro, nome, inicio, fim):
        return Mesociclo.objects.create(
            macrociclo=macro, nome=nome, data_inicio=inicio, data_termino=fim
        )

    @staticmethod
    def criar_micro(meso, nome, inicio, fim):
        return Microciclo.objects.create(
            mesociclo=meso, nome=nome, data_inicio=inicio, data_termino=fim
        )

    @staticmethod
    def criar_sessao(micro, nome, data):
        return Sessao.objects.create(microciclo=micro, nome=nome, data=data)

    @staticmethod
    def criar_atividade(
        sessao, ordem, tempo, codigo, comprimento, momentos=(), fases=(), principios=()
    ):
        return AtividadeSessao.objects.create(
            sessao=sessao,
            ordem=ordem,
            tempo=tempo,
            codigo=codigo,
            nome="Exercício de treino",
            tipologia="JC" if codigo.startswith("JC") else "RD",
            tipo_ssp="Dirigido",
            orientacao="Aplicação",
            comprimento=comprimento,
            largura=50,
            numero_jogadores=10,
            momentos_jogo=list(momentos),
            fases_jogo=list(fases),
            comportamentos=list(principios),
        )

    def setUp(self):
        super().setUp()
        self.url = reverse("treinos:analise-comparativa-treino")

    def consultar(self, **filtros):
        resposta = self.client.get(self.url, {"macrociclo": self.macro.pk} | filtros)
        self.assertEqual(resposta.status_code, 200)
        return resposta.json()

    def test_agrupa_mesociclos_e_microciclos_com_periodos_vazios(self):
        comparativos = self.consultar()["comparativos"]

        for grupo, periodos in (
            ("mesociclos", [(self.meso1, 55), (self.meso2, 40), (self.meso_vazio, 0)]),
            (
                "microciclos",
                [(self.micro1, 35), (self.micro2, 20), (self.micro3, 40), (self.micro_vazio, 0)],
            ),
        ):
            with self.subTest(grupo=grupo):
                self.assertEqual(
                    [(item["id"], item["minutos_totais_liquidos"]) for item in comparativos[grupo]],
                    [(periodo.pk, minutos) for periodo, minutos in periodos],
                )
                self.assertTrue(comparativos[grupo][-1]["sem_dados"])

    def test_meses_seguem_data_da_sessao_e_ano_mes_no_intervalo_da_temporada(self):
        meses = self.consultar()["comparativos"]["meses"]

        self.assertEqual(
            [(mes["id"], mes["minutos_filtrados"], mes["sem_dados"]) for mes in meses],
            [
                ("2026-11", 0, True),
                ("2026-12", 35, False),
                ("2027-01", 60, False),
                ("2027-02", 0, True),
            ],
        )
        self.assertEqual(
            (meses[2]["nome"], meses[2]["ano"], meses[2]["mes"]), ("Janeiro/2027", 2027, 1)
        )

    def test_sessoes_preservam_identidade_hierarquia_e_sequencias_repetidas(self):
        sessoes = self.consultar()["comparativos"]["sessoes"]

        self.assertEqual(
            [sessao["id"] for sessao in sessoes],
            [self.sessao1.pk, self.sessao2.pk, self.sessao_vazia.pk, self.sessao3.pk],
        )
        self.assertEqual((sessoes[0]["sequencia"], sessoes[1]["sequencia"]), (1, 1))
        self.assertEqual(sessoes[1]["data"], "2027-01-03")
        self.assertEqual(sessoes[1]["microciclo_id"], self.micro2.pk)
        self.assertEqual(sessoes[1]["mesociclo_id"], self.meso1.pk)
        self.assertTrue(sessoes[2]["sem_dados"])

    def test_minutos_e_percentual_usam_liquido_sem_filtro_e_referencia_individual_com_filtro(self):
        completos = self.consultar()["comparativos"]["sessoes"]
        filtrados = self.consultar(tipologia="jc")["comparativos"]["sessoes"]

        self.assertEqual(completos[0]["minutos_filtrados"], 35)
        self.assertEqual(completos[0]["percentual_tempo"], 100.0)
        self.assertEqual(
            (filtrados[0]["minutos_filtrados"], filtrados[0]["percentual_tempo"]), (32, 91.43)
        )
        self.assertEqual(
            (filtrados[1]["minutos_filtrados"], filtrados[1]["percentual_tempo"]), (20, 100.0)
        )
        self.assertEqual(
            (filtrados[3]["minutos_totais_liquidos"], filtrados[3]["minutos_filtrados"]), (40, 0)
        )
        self.assertTrue(filtrados[3]["sem_dados"])

    def test_atividades_simultaneas_podem_ultrapassar_cem_por_cento_com_filtro(self):
        for minutos in (12, 20):
            self.criar_atividade(self.sessao_vazia, 1, minutos, "JC1", 30)

        sessao = self.consultar(tipologia="JC")["comparativos"]["sessoes"][2]

        self.assertEqual(sessao["id"], self.sessao_vazia.pk)
        self.assertEqual(sessao["minutos_totais_liquidos"], 20)
        self.assertEqual(sessao["minutos_filtrados"], 32)
        self.assertEqual(sessao["percentual_tempo"], 160.0)

    def test_filtros_unitarios_e_normalizacao_por_item_completo(self):
        for filtros, minutos in (
            ({"tipologia": " JÓGO condicionante "}, 52),
            ({"dimensao_espaco": "medio"}, 40),
            ({"dimensao_espaco": "Grande"}, 15),
            ({"momento_jogo": "Defesa"}, 27),
            ({"fase_jogo": "CRIAÇÃO"}, 32),
            ({"principio_tatico": " pressao   alta "}, 32),
            ({"comportamento": "Passe Ruptura"}, 32),
            ({"momento_jogo": "Ata"}, 0),
            ({"fase_jogo": "Cria"}, 0),
            ({"principio_tatico": "Passe"}, 0),
        ):
            with self.subTest(filtros=filtros):
                self.assertEqual(
                    self.consultar(**filtros)["indicadores"]["minutos_filtrados"], minutos
                )

    def test_alias_de_principio_e_o_mesmo_filtro(self):
        self.assertEqual(
            self.consultar(principio_tatico="Pressão Alta"),
            self.consultar(principio_tatico="Pressão Alta", comportamento="pressao alta"),
        )
        resposta = self.client.get(
            self.url,
            {
                "macrociclo": self.macro.pk,
                "principio_tatico": "Pressão Alta",
                "comportamento": "Contenção",
            },
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("principio_tatico", resposta.json())

    def test_filtros_combinados_e_limpeza_atualizam_os_quatro_grupos_e_indicadores(self):
        dados = self.consultar(tipologia="JC", dimensao_espaco="medio", momento_jogo="Ataque")
        self.assertEqual(
            dados["indicadores"],
            {
                "numero_sessoes": 2,
                "minutos_totais_liquidos": 95,
                "minutos_filtrados": 40,
                "numero_execucoes": 2,
                "atividades_distintas": 1,
                "variabilidade": 50.0,
            },
        )
        for itens in dados["comparativos"].values():
            self.assertEqual(sum(item["minutos_filtrados"] for item in itens), 40)

        completos = self.consultar(tipologia="", dimensao_espaco="", momento_jogo="")
        self.assertEqual(completos, self.consultar())
        self.assertEqual(
            completos["indicadores"],
            {
                "numero_sessoes": 3,
                "minutos_totais_liquidos": 95,
                "minutos_filtrados": 95,
                "numero_execucoes": 4,
                "atividades_distintas": 2,
                "variabilidade": 50.0,
            },
        )

    def test_sem_correspondencia_preserva_periodos_e_tempo_de_referencia(self):
        dados = self.consultar(tipologia="JC", dimensao_espaco="Grande")

        self.assertTrue(dados["estado_vazio"])
        self.assertTrue(dados["mensagem"])
        self.assertEqual(
            dados["indicadores"],
            {
                "numero_sessoes": 0,
                "minutos_totais_liquidos": 95,
                "minutos_filtrados": 0,
                "numero_execucoes": 0,
                "atividades_distintas": 0,
                "variabilidade": 0.0,
            },
        )
        for itens in dados["comparativos"].values():
            self.assertTrue(itens)
            self.assertEqual(sum(item["minutos_totais_liquidos"] for item in itens), 95)
            for item in itens:
                self.assertEqual(
                    (item["minutos_filtrados"], item["percentual_tempo"], item["sem_dados"]),
                    (0, 0.0, True),
                )

    def test_temporada_sem_treino_tem_apenas_meses_reais_no_intervalo(self):
        macro = Macrociclo.objects.create(
            nome="Sem treinos", data_inicio="2027-07-31", data_termino="2027-08-01"
        )
        dados = self.consultar(macrociclo=macro.pk)

        self.assertTrue(dados["estado_vazio"])
        self.assertEqual(dados["indicadores"]["minutos_totais_liquidos"], 0)
        self.assertEqual(dados["comparativos"]["sessoes"], [])
        self.assertEqual(
            [item["id"] for item in dados["comparativos"]["meses"]], ["2027-07", "2027-08"]
        )

    def test_temporadas_nao_sao_misturadas_mesmo_com_datas_iguais(self):
        dados = self.consultar(macrociclo=self.outra_macro.pk)

        self.assertEqual(dados["macrociclo"]["id"], self.outra_macro.pk)
        self.assertEqual(dados["indicadores"]["minutos_totais_liquidos"], 60)
        self.assertEqual(len(dados["comparativos"]["sessoes"]), 1)
        self.assertEqual(dados["comparativos"]["meses"][0]["id"], "2026-12")

    def test_ajuste_das_datas_da_temporada_mantem_os_quatro_totais_coerentes(self):
        Macrociclo.objects.filter(pk=self.macro.pk).update(data_inicio="2027-01-03")

        dados = self.consultar()

        self.assertEqual(dados["indicadores"]["minutos_totais_liquidos"], 60)
        for itens in dados["comparativos"].values():
            self.assertEqual(sum(item["minutos_totais_liquidos"] for item in itens), 60)

    def test_macrociclo_obrigatorio_e_validado(self):
        for params in ({}, {"macrociclo": "1.0"}, {"macrociclo": "0"}, {"macrociclo": "9" * 100}):
            with self.subTest(params=params):
                resposta = self.client.get(self.url, params)
                self.assertEqual(resposta.status_code, 400)
                self.assertIn("macrociclo", resposta.json())
        self.assertEqual(self.client.get(self.url, {"macrociclo": 999999}).status_code, 404)

    def test_endpoint_exige_jwt_e_aprovacao(self):
        params = {"macrociclo": self.macro.pk}
        self.assertEqual(APIClient().get(self.url, params).status_code, 401)
        PerfilAcesso.objects.filter(usuario=self.usuario_aprovado).update(
            situacao=PerfilAcesso.Situacao.PENDENTE
        )
        self.assertEqual(self.client.get(self.url, params).status_code, 403)

    def test_consulta_completa_sem_buscas_por_sessao_ou_atividade(self):
        with self.assertNumQueries(7):
            self.consultar(tipologia="JC", principio_tatico="Passe Ruptura")

    def test_formatos_de_tipologia_produzem_a_mesma_resposta(self):
        esperado = self.consultar(tipologia="JC")
        self.assertEqual(esperado["indicadores"]["minutos_filtrados"], 52)
        for tipologia in ("jc", " JC ", "Jogo Condicionante"):
            with self.subTest(tipologia=tipologia):
                self.assertEqual(self.consultar(tipologia=tipologia), esperado)
