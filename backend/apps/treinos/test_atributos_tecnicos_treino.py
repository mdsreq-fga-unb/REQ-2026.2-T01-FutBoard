from types import SimpleNamespace

from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from apps.ciclos.models import Macrociclo, Mesociclo, Microciclo
from apps.usuarios.models import PerfilAcesso
from apps.usuarios.test_utils import UsuarioAprovadoMixin

from .models import (
    MENSAGEM_ATRIBUTOS_TECNICOS_VAZIO,
    AtividadeBiblioteca,
    AtividadeSessao,
    Sessao,
    calcular_informacoes_atributos_tecnicos_treino,
)

RESULTADO_VAZIO = {
    "total_atributos_distintos": 0,
    "minutos_totais_liquidos": 0,
    "atributos": [],
    "estado_vazio": True,
    "mensagem": MENSAGEM_ATRIBUTOS_TECNICOS_VAZIO,
}


class AtributosTecnicosTreinoUnitTests(SimpleTestCase):
    def test_recorte_sem_atividades(self):
        self.assertEqual(calcular_informacoes_atributos_tecnicos_treino(iter(())), RESULTADO_VAZIO)

    def test_sem_correspondencia_preserva_a_simultaneidade_do_periodo(self):
        atividades = [
            SimpleNamespace(sessao_id=1, ordem=1, tempo=12, atributos_tecnicos=["Passe"]),
            SimpleNamespace(sessao_id=1, ordem=1, tempo=20, atributos_tecnicos=[]),
            SimpleNamespace(sessao_id=1, ordem=2, tempo=15, atributos_tecnicos=["Cabeceio"]),
        ]

        dados = calcular_informacoes_atributos_tecnicos_treino(atividades, "Finalização")

        self.assertEqual(dados, RESULTADO_VAZIO | {"minutos_totais_liquidos": 35})

    def test_normaliza_registros_legados_sem_agrupar_atributos_distintos(self):
        atividade = SimpleNamespace(
            sessao_id=1,
            ordem=1,
            tempo=10,
            atributos_tecnicos=[
                "  Domínio  orientado ",
                "DOMINIO ORIENTADO",
                {"nome": "dominio orientado"},
                "Passe Ruptura",
                "Passe-Ruptura",
                {"nome": None},
                None,
                4,
                "   ",
            ],
        )
        invalida = SimpleNamespace(sessao_id=1, ordem=2, tempo=5, atributos_tecnicos="Passe")

        dados = calcular_informacoes_atributos_tecnicos_treino([atividade, invalida])

        self.assertEqual(dados["total_atributos_distintos"], 3)
        self.assertEqual(dados["minutos_totais_liquidos"], 15)
        self.assertEqual(
            dados["atributos"][0],
            {
                "id": "dominio orientado",
                "nome": "Domínio orientado",
                "minutos": 10,
                "percentual_tempo": 66.67,
                "ocorrencias": 1,
            },
        )
        self.assertEqual(
            [item["id"] for item in dados["atributos"]],
            ["dominio orientado", "passe ruptura", "passe-ruptura"],
        )

    def test_percentual_com_tempo_liquido_zero_e_neutro(self):
        atividade = SimpleNamespace(sessao_id=1, ordem=1, tempo=0, atributos_tecnicos=["Passe"])

        dados = calcular_informacoes_atributos_tecnicos_treino([atividade])

        self.assertEqual(dados["minutos_totais_liquidos"], 0)
        self.assertEqual(dados["atributos"][0]["percentual_tempo"], 0.0)


class AtributosTecnicosTreinoApiTests(UsuarioAprovadoMixin, APITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.macro = Macrociclo.objects.create(
            nome="Temporada 2026", data_inicio="2026-01-01", data_termino="2026-12-31"
        )
        cls.meso = Mesociclo.objects.create(
            macrociclo=cls.macro, nome="Março", data_inicio="2026-03-01", data_termino="2026-03-31"
        )
        cls.micro = Microciclo.objects.create(
            mesociclo=cls.meso, nome="Semana 1", data_inicio="2026-03-01", data_termino="2026-03-07"
        )
        cls.sessao = Sessao.objects.create(microciclo=cls.micro, nome="Sessão 1", data="2026-03-02")
        cls.criar_atividade(cls.sessao, 1, 20, ["Domínio orientado", "Passe Ruptura"])
        cls.criar_atividade(cls.sessao, 1, 12, ["DOMINIO ORIENTADO", "Cabeceio"])
        cls.criar_atividade(cls.sessao, 2, 10, [], comportamentos=["Reação pós-perda"])
        cls.criar_atividade(cls.sessao, 3, 5, ["Passe Ruptura"])

        outra_sessao = Sessao.objects.create(
            microciclo=cls.micro, nome="Sessão 2", data="2026-03-03"
        )
        cls.criar_atividade(outra_sessao, 1, 9, ["Domínio orientado"])
        cls.sessao_vazia = Sessao.objects.create(
            microciclo=cls.micro, nome="Sem atividades", data="2026-03-04"
        )
        cls.sessao_sem_atributos = Sessao.objects.create(
            microciclo=cls.micro, nome="Sem atributos", data="2026-03-05"
        )
        cls.criar_atividade(cls.sessao_sem_atributos, 1, 8, [])

        outro_micro = Microciclo.objects.create(
            mesociclo=cls.meso, nome="Semana 2", data_inicio="2026-03-08", data_termino="2026-03-14"
        )
        cls.criar_atividade(
            Sessao.objects.create(microciclo=outro_micro, nome="Sessão 3", data="2026-03-09"),
            1,
            11,
            ["Finalização"],
        )
        outro_meso = Mesociclo.objects.create(
            macrociclo=cls.macro, nome="Abril", data_inicio="2026-04-01", data_termino="2026-04-30"
        )
        cls.criar_atividade(cls.criar_sessao(outro_meso, "2026-04-02"), 1, 17, ["Cruzamento"])

        outra_temporada = Macrociclo.objects.create(
            nome="Temporada 2027", data_inicio="2027-01-01", data_termino="2027-12-31"
        )
        meso_outra_temporada = Mesociclo.objects.create(
            macrociclo=outra_temporada,
            nome="Maio",
            data_inicio="2027-05-01",
            data_termino="2027-05-31",
        )
        cls.criar_atividade(
            cls.criar_sessao(meso_outra_temporada, "2027-05-02"), 1, 19, ["Condução"]
        )

    @staticmethod
    def criar_sessao(mesociclo, data):
        microciclo = Microciclo.objects.create(
            mesociclo=mesociclo, nome="Semana 1", data_inicio=data, data_termino=data
        )
        return Sessao.objects.create(microciclo=microciclo, nome="Sessão", data=data)

    @staticmethod
    def criar_atividade(sessao, ordem, tempo, atributos, **campos):
        return AtividadeSessao.objects.create(
            sessao=sessao,
            nome="Passe e finalização",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            ordem=ordem,
            tempo=tempo,
            atributos_tecnicos=atributos,
            **campos,
        )

    def setUp(self):
        super().setUp()
        self.url = reverse("treinos:informacoes-atributos-tecnicos-treino")

    def consultar(self, **filtros):
        resposta = self.client.get(self.url, filtros)
        self.assertEqual(resposta.status_code, 200)
        return resposta.json()

    def test_sessao_soma_por_atributo_e_conta_tempo_liquido_por_ordem(self):
        dados = self.consultar(sessao=self.sessao.pk)

        self.assertEqual(dados["total_atributos_distintos"], 3)
        self.assertEqual(dados["minutos_totais_liquidos"], 35)
        self.assertFalse(dados["estado_vazio"])
        self.assertIsNone(dados["mensagem"])
        self.assertEqual(
            [
                (a["nome"], a["minutos"], a["percentual_tempo"], a["ocorrencias"])
                for a in dados["atributos"]
            ],
            [
                ("Domínio orientado", 32, 91.43, 2),
                ("Passe Ruptura", 25, 71.43, 2),
                ("Cabeceio", 12, 34.29, 1),
            ],
        )

    def test_filtros_de_periodizacao_respeitam_a_hierarquia(self):
        casos = {
            "macrociclo": (self.macro.pk, 80, 5),
            "mesociclo": (self.meso.pk, 63, 4),
            "microciclo": (self.micro.pk, 52, 3),
        }
        for filtro, (pk, minutos, quantidade) in casos.items():
            with self.subTest(filtro=filtro):
                dados = self.consultar(**{filtro: pk})
                self.assertEqual(dados["minutos_totais_liquidos"], minutos)
                self.assertEqual(dados["total_atributos_distintos"], quantidade)
        self.assertEqual(self.consultar()["minutos_totais_liquidos"], 99)

    def test_filtro_mes_aceita_numero_nome_e_abreviacao(self):
        for mes in ("3", "03", "Março", " MAR "):
            with self.subTest(mes=mes):
                dados = self.consultar(mes=mes)
                self.assertEqual(dados["minutos_totais_liquidos"], 63)
                self.assertEqual(dados["total_atributos_distintos"], 4)

    def test_datas_delimitam_recorte_inclusivo(self):
        dados = self.consultar(data_inicio="2026-03-03", data_termino="2026-03-03")
        self.assertEqual(dados["minutos_totais_liquidos"], 9)
        self.assertEqual([a["nome"] for a in dados["atributos"]], ["Domínio orientado"])

    def test_filtro_atributo_exato_mantem_denominador_do_periodo(self):
        dados = self.consultar(
            mesociclo=self.meso.pk, mes="mar", atributo_tecnico=" DOMINIO orientado "
        )

        periodo = self.consultar(mesociclo=self.meso.pk, mes="mar")
        self.assertEqual(periodo["minutos_totais_liquidos"], 63)
        self.assertEqual(dados["minutos_totais_liquidos"], periodo["minutos_totais_liquidos"])
        self.assertEqual(dados["total_atributos_distintos"], 1)
        (atributo,) = dados["atributos"]
        self.assertEqual(
            (atributo["id"], atributo["minutos"], atributo["ocorrencias"]),
            (
                "dominio orientado",
                41,
                3,
            ),
        )
        self.assertEqual(atributo["percentual_tempo"], 65.08)

    def test_atributo_sem_correspondencia_preserva_tempo_liquido_do_periodo(self):
        self.assertEqual(
            self.consultar(atributo_tecnico="Passe"),
            RESULTADO_VAZIO | {"minutos_totais_liquidos": 99},
        )
        self.assertEqual(
            self.consultar(mes="abril", atributo_tecnico="passe ruptura"),
            RESULTADO_VAZIO | {"minutos_totais_liquidos": 17},
        )

    def test_sessao_com_atividades_sem_atributos_preserva_tempo_liquido(self):
        self.assertEqual(
            self.consultar(sessao=self.sessao_sem_atributos.pk),
            RESULTADO_VAZIO | {"minutos_totais_liquidos": 8},
        )

    def test_recortes_sem_dados_e_filtros_invalidos_retornam_totais_neutros(self):
        filtros = (
            {"mes": "janeiro"},
            {"sessao": self.sessao_vazia.pk},
            {"sessao": 999999},
            {"microciclo": "²"},
            {"mes": "²"},
            {"data_inicio": "2026-02-30"},
        )
        for params in filtros:
            with self.subTest(params=params):
                self.assertEqual(self.consultar(**params), RESULTADO_VAZIO)

    def test_endpoint_exige_jwt_e_aprovacao(self):
        self.assertEqual(APIClient().get(self.url).status_code, 401)
        for situacao in (PerfilAcesso.Situacao.PENDENTE, PerfilAcesso.Situacao.REVOGADA):
            with self.subTest(situacao=situacao):
                PerfilAcesso.objects.filter(usuario=self.usuario_aprovado).update(situacao=situacao)
                self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_consulta_reflete_edicao_da_atividade_da_sessao_e_preserva_biblioteca(self):
        biblioteca = AtividadeBiblioteca.objects.create(
            nome="Atividade da biblioteca",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            atributos_tecnicos=["Fundamento da biblioteca"],
        )
        cadastro = self.client.post(
            reverse("treinos:atividade-sessao-list-create"),
            {
                "sessao": self.sessao_vazia.pk,
                "atividade_biblioteca": biblioteca.pk,
                "ordem": 1,
                "tempo": 12,
            },
            format="json",
        )
        self.assertEqual(cadastro.status_code, 201)
        self.assertEqual(self.consultar(sessao=self.sessao_vazia.pk)["atributos"][0]["minutos"], 12)

        edicao = self.client.patch(
            reverse("treinos:atividade-sessao-detail", args=[cadastro.json()["id"]]),
            {"atributos_tecnicos": ["Fundamento da sessão"], "tempo": 15},
            format="json",
        )
        self.assertEqual(edicao.status_code, 200)
        dados = self.consultar(sessao=self.sessao_vazia.pk)
        self.assertEqual([a["nome"] for a in dados["atributos"]], ["Fundamento da sessão"])
        self.assertEqual(dados["minutos_totais_liquidos"], 15)
        biblioteca.refresh_from_db()
        self.assertEqual(biblioteca.atributos_tecnicos, ["Fundamento da biblioteca"])

    def test_consultas_analiticas_existentes_continuam_acessiveis(self):
        for rota in (
            "indicadores-treino",
            "informacoes-atividades-treino",
            "informacoes-espaco-treino",
        ):
            with self.subTest(rota=rota):
                self.assertEqual(
                    self.client.get(
                        reverse(f"treinos:{rota}"), {"sessao": self.sessao.pk}
                    ).status_code,
                    200,
                )
        relatorio = self.client.get(reverse("treinos:sessao-relatorio", args=[self.sessao.pk]))
        self.assertEqual(relatorio.status_code, 200)
