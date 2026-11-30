"""Testes da API de sessões e biblioteca de treinos."""

from datetime import date
from unittest.mock import patch

from django.apps import apps
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from apps.ciclos.models import Macrociclo, Mesociclo, Microciclo
from apps.usuarios.test_utils import UsuarioAprovadoMixin

from .models import (
    MENSAGEM_ATIVIDADES_VAZIO,
    MENSAGEM_COMPORTAMENTO_VAZIO,
    MENSAGEM_ESPACO_VAZIO,
    AtividadeBiblioteca,
    AtividadeSessao,
    ComportamentoTatico,
    Sessao,
    calcular_area_e_dimensao,
    calcular_informacoes_atividades_treino,
    calcular_informacoes_comportamentos_treino,
    calcular_informacoes_espaco_treino,
    identificador_atividade_distinta,
    normalizar_dimensao_espaco,
    normalizar_nome_comportamento,
)
from .serializers import (
    AtividadeBibliotecaSerializer,
    ComportamentoTaticoSerializer,
    InformacoesAtividadesTreinoSerializer,
    InformacoesComportamentosTreinoSerializer,
    InformacoesEspacoTreinoSerializer,
)


class TreinosInfraTests(SimpleTestCase):
    """Valida o registro da aplicação treinos na configuração do Django."""

    def test_app_treinos_registered(self):
        app_config = apps.get_app_config("treinos")
        self.assertEqual(app_config.name, "apps.treinos")


class SessaoApiTests(UsuarioAprovadoMixin, TestCase):
    list_url = "/api/treinos/sessoes/"

    def setUp(self):
        super().setUp()
        self.macrociclo = Macrociclo.objects.create(
            nome="Temporada 2026",
            data_inicio="2026-01-01",
            data_termino="2026-12-31",
        )
        self.mesociclo = Mesociclo.objects.create(
            macrociclo=self.macrociclo,
            nome="Preparação física",
            data_inicio="2026-02-01",
            data_termino="2026-06-30",
        )
        self.microciclo = Microciclo.objects.create(
            mesociclo=self.mesociclo,
            nome="Microciclo 1",
            data_inicio="2026-03-01",
            data_termino="2026-03-07",
        )

    def dados_validos(self):
        return {
            "microciclo": self.microciclo.id,
            "nome": "Sessão de preparação",
            "data": "2026-03-03",
        }

    def test_cadastra_sessao_com_sequencia_automatica(self):
        response = self.client.post(
            self.list_url,
            self.dados_validos(),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.json()["sequencia"], 1)
        self.assertEqual(response.json()["mes"], "Março")
        self.assertEqual(Sessao.objects.count(), 1)

    def test_incrementa_sequencia_no_mesmo_microciclo(self):
        primeira = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão 1",
            data="2026-03-02",
        )
        segunda = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão 2",
            data="2026-03-04",
        )

        self.assertEqual(primeira.sequencia, 1)
        self.assertEqual(segunda.sequencia, 2)

    def test_edita_nome_e_data_mantendo_sequencia(self):
        sessao = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão inicial",
            data="2026-03-03",
        )

        response = self.client.patch(
            f"{self.list_url}{sessao.id}/",
            {"nome": "Sessão atualizada", "data": "2026-03-05"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        sessao.refresh_from_db()
        self.assertEqual(sessao.nome, "Sessão atualizada")
        self.assertEqual(sessao.data.isoformat(), "2026-03-05")
        self.assertEqual(sessao.sequencia, 1)

    def test_rejeita_sessao_sem_microciclo(self):
        dados = self.dados_validos()
        del dados["microciclo"]

        response = self.client.post(
            self.list_url,
            dados,
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("microciclo", response.json())

    def test_rejeita_data_fora_do_microciclo(self):
        dados = self.dados_validos()
        dados["data"] = "2026-03-10"

        response = self.client.post(
            self.list_url,
            dados,
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data", response.json())


class ComportamentoTaticoCadastroUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US10 / RF10 (Cadastrar comportamento tático)."""

    def test_us10_unitario_cenario1_clean_normaliza_nome_e_gera_chave_canonica(self):
        """Cenário 1: clean() remove espaços extras, gera nome_normalizado e define __str__."""
        comportamento = ComportamentoTatico(nome="  Transição   Ofensiva  ")
        comportamento.clean()

        self.assertEqual(comportamento.nome, "Transição Ofensiva")
        self.assertEqual(comportamento.nome_normalizado, "transicao ofensiva")
        self.assertEqual(str(comportamento), "Transição Ofensiva")

    def test_us10_unitario_cenario1_serializer_valida_cadastro_de_comportamento_novo(self):
        """Cenário 1: Serializer aceita novo comportamento e formata item para listas táticas."""
        with patch.object(ComportamentoTatico.objects, "filter") as mock_filter:
            mock_filter.return_value.exists.return_value = False
            serializer = ComportamentoTaticoSerializer(
                data={"nome": "  Pressão   Pós-Perda  "}
            )
            self.assertTrue(serializer.is_valid(), serializer.errors)
            self.assertEqual(serializer.validated_data["nome"], "Pressão Pós-Perda")
            mock_filter.assert_called_once_with(nome_normalizado="pressao pos-perda")

        item = ComportamentoTatico(id=7, nome="Pressão Pós-Perda")
        self.assertEqual(
            ComportamentoTaticoSerializer(item).data,
            {"id": 7, "nome": "Pressão Pós-Perda"},
        )

    def test_us10_unitario_cenario2_normalizacao_identifica_nomes_duplicados_equivalentes(self):
        """Cenário 2 (Erro): Normalização gera mesma chave para duplicidades exatas ou variantes."""
        chave_ofensivo = normalizar_nome_comportamento("Ofensivo")
        for variante in ("Ofensivo", "ofensivo", "OFENSIVO", "  Ofensivo  "):
            with self.subTest(variante=variante):
                self.assertEqual(normalizar_nome_comportamento(variante), chave_ofensivo)

        self.assertEqual(
            normalizar_nome_comportamento("Reação Pós-Perda"),
            normalizar_nome_comportamento("  REACAO   POS-PERDA  "),
        )
        self.assertNotEqual(
            normalizar_nome_comportamento("Ofensivo"),
            normalizar_nome_comportamento("Defensivo"),
        )

    def test_us10_unitario_cenario2_serializer_rejeita_comportamento_duplicado(self):
        """Cenário 2 (Erro): Serializer impede cadastrar comportamento com nome já existente."""
        with patch.object(ComportamentoTatico.objects, "filter") as mock_filter:
            mock_filter.return_value.exists.return_value = True
            for nome_duplicado in ("Ofensivo", "  ofensivo  ", "REACAO POS-PERDA"):
                with self.subTest(nome=nome_duplicado):
                    serializer = ComportamentoTaticoSerializer(
                        data={"nome": nome_duplicado}
                    )
                    self.assertFalse(serializer.is_valid())
                    self.assertIn("nome", serializer.errors)
                    self.assertIn(
                        "Já existe um comportamento tático com esse nome.",
                        str(serializer.errors["nome"]),
                    )

    def test_us10_unitario_rejeita_nome_vazio_em_branco_ou_ausente(self):
        """Valida rejeição de cadastro sem nome ou apenas com espaços em branco."""
        for nome_invalido in ("", "   ", None):
            with self.subTest(clean_nome=nome_invalido):
                comportamento = ComportamentoTatico(nome=nome_invalido)
                with self.assertRaises(ValidationError) as ctx:
                    comportamento.clean()
                self.assertIn("nome", ctx.exception.message_dict)

        for payload in ({}, {"nome": ""}, {"nome": "   "}):
            with self.subTest(serializer_payload=payload):
                serializer = ComportamentoTaticoSerializer(data=payload)
                self.assertFalse(serializer.is_valid())
                self.assertIn("nome", serializer.errors)

    def test_us10_unitario_catalogo_base_comportamento_opcional_em_atividades(self):
        """Catálogo Base: Comportamento pode ser vinculado ou omitido em qualquer atividade."""
        comportamento = ComportamentoTatico(nome="Ofensivo")
        comportamento.clean()

        s_sem_comportamento = AtividadeBibliotecaSerializer(
            data={
                "nome": "Rondo 4x2",
                "tipologia": "Rondo",
                "tipo_ssp": "Especial",
            }
        )
        self.assertTrue(s_sem_comportamento.is_valid(), s_sem_comportamento.errors)
        self.assertEqual(s_sem_comportamento.validated_data.get("comportamentos", []), [])

        s_com_comportamento = AtividadeBibliotecaSerializer(
            data={
                "nome": "Rondo 4x2 Ofensivo",
                "tipologia": "Rondo",
                "tipo_ssp": "Especial",
                "comportamentos": [comportamento.nome, "Defensivo"],
            }
        )
        self.assertTrue(s_com_comportamento.is_valid(), s_com_comportamento.errors)
        self.assertEqual(
            s_com_comportamento.validated_data["comportamentos"],
            ["Ofensivo", "Defensivo"],
        )

        atividade_sessao = AtividadeSessao(
            nome="Posse 5x5",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            ordem=1,
            tempo=15,
            comportamentos=[comportamento.nome],
        )
        atividade_sessao.clean()
        self.assertEqual(atividade_sessao.comportamentos, ["Ofensivo"])


class ComportamentoTaticoAPITest(UsuarioAprovadoMixin, APITestCase):

    url = "/api/treinos/comportamentos/"

    def test_listar_catalogo_vazio(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])

    def test_cadastrar_comportamento(self):
        response = self.client.post(
            self.url,
            {"nome": "Amplitude"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(ComportamentoTatico.objects.count(), 1)

    def test_impedir_nome_vazio(self):
        response = self.client.post(
            self.url,
            {"nome": "   "},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_impedir_nome_duplicado(self):
        ComportamentoTatico.objects.create(nome="Amplitude")

        response = self.client.post(
            self.url,
            {"nome": "Amplitude"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_impedir_duplicidade_com_acentos(self):
        ComportamentoTatico.objects.create(nome="Reação Pós-Perda")

        response = self.client.post(
            self.url,
            {"nome": "  REACAO   POS-PERDA  "},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_editar_comportamento(self):
        comportamento = ComportamentoTatico.objects.create(
            nome="Amplitude"
        )

        response = self.client.patch(
            f"{self.url}{comportamento.id}/",
            {"nome": "Amplitude Ofensiva"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        comportamento.refresh_from_db()

        self.assertEqual(comportamento.nome, "Amplitude Ofensiva")

    def test_impedir_duplicidade_na_edicao(self):
        ComportamentoTatico.objects.create(nome="Cobertura")

        comportamento = ComportamentoTatico.objects.create(
            nome="Amplitude"
        )

        response = self.client.patch(
            f"{self.url}{comportamento.id}/",
            {"nome": "cobertura"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_us10_api_cenario1_salva_disponibiliza_no_catalogo_e_vincula_opcionalmente(self):
        """Cenário 1 / Catálogo Base (API): Salva, lista no catálogo e vincula opcionalmente."""
        r1 = self.client.post(
            self.url,
            {"nome": "  Transição   Ofensiva  "},
            format="json",
        )
        r2 = self.client.post(
            self.url,
            {"nome": "Compactação Defensiva"},
            format="json",
        )
        self.assertEqual(r1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r1.json()["nome"], "Transição Ofensiva")

        catalogo = self.client.get(self.url)
        self.assertEqual(catalogo.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [item["nome"] for item in catalogo.json()],
            ["Compactação Defensiva", "Transição Ofensiva"],
        )

        atv_com = self.client.post(
            "/api/treinos/biblioteca/",
            {
                "nome": "Posse Transição",
                "tipologia": "Jogo de Posse",
                "tipo_ssp": "Especial",
                "comportamentos": ["Transição Ofensiva"],
            },
            format="json",
        )
        atv_sem = self.client.post(
            "/api/treinos/biblioteca/",
            {
                "nome": "Rondo Livre",
                "tipologia": "Rondo",
                "tipo_ssp": "Especial",
            },
            format="json",
        )
        self.assertEqual(atv_com.status_code, status.HTTP_201_CREATED)
        self.assertEqual(atv_com.json()["comportamentos"], ["Transição Ofensiva"])
        self.assertEqual(atv_sem.status_code, status.HTTP_201_CREATED)
        self.assertEqual(atv_sem.json()["comportamentos"], [])

    def test_us10_api_cenario2_impede_duplicidade_retornando_erro_no_campo_nome(self):
        """Cenário 2 (API): Impede cadastro duplicado com mensagem no campo nome."""
        criacao = self.client.post(
            self.url,
            {"nome": "Pressão Alta"},
            format="json",
        )
        self.assertEqual(criacao.status_code, status.HTTP_201_CREATED)

        for nome_duplicado in ("Pressão Alta", "pressão alta", "  PRESSAO   ALTA  "):
            with self.subTest(nome=nome_duplicado):
                resp = self.client.post(
                    self.url,
                    {"nome": nome_duplicado},
                    format="json",
                )
                self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("nome", resp.json())
                self.assertIn(
                    "Já existe um comportamento tático com esse nome.",
                    str(resp.json()["nome"]),
                )

        self.assertEqual(ComportamentoTatico.objects.count(), 1)


class AtividadeBibliotecaApiTests(UsuarioAprovadoMixin, TestCase):
    """Testes automatizados da US19 (Cadastrar atividades na biblioteca de treinos)."""

    list_url = "/api/treinos/biblioteca/"

    def test_cadastra_atividade_apenas_dados_invariaveis_planilha(self):
        """Permite cadastrar apenas com dados invariáveis da aba 02_Biblioteca."""
        payload = {
            "nome": "G2XG",
            "tipologia": "Confrontos",
            "tipo_ssp": "Especial",
        }
        response = self.client.post(
            self.list_url,
            payload,
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        body = response.json()
        self.assertEqual(body["codigo"], "CF1")
        self.assertEqual(body["atividade_ssp"], "CF | G2XG")
        self.assertEqual(body["tipologia"], "Confrontos")
        self.assertEqual(body["sigla_tipologia"], "CF")
        self.assertEqual(body["tipo_ssp"], "Especial")
        self.assertIsNone(body["area_por_jogador"])
        self.assertEqual(body["dimensao_espaco"], "Não Definido")
        self.assertEqual(AtividadeBiblioteca.objects.count(), 1)

    def test_gera_codigo_sequencial_por_tipologia_e_aceita_sigla(self):
        """Incrementa o código por tipologia (JC1, JC2) e aceita sigla na entrada."""
        r1 = self.client.post(
            self.list_url,
            {
                "nome": "RecPosPerd",
                "tipologia": "JC",
                "tipo_ssp": "Especial",
            },
            content_type="application/json",
        )
        r2 = self.client.post(
            self.list_url,
            {
                "nome": "JC | AlemRecPosPerd",
                "tipologia": "Jogo Condicionante",
                "tipo_ssp": "Especial",
            },
            content_type="application/json",
        )

        self.assertEqual(r1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r1.json()["codigo"], "JC1")
        self.assertEqual(r1.json()["atividade_ssp"], "JC | RecPosPerd")
        self.assertEqual(r2.json()["codigo"], "JC2")
        self.assertEqual(r2.json()["atividade_ssp"], "JC | AlemRecPosPerd")

    def test_permite_codigo_customizado_como_ec1_da_planilha(self):
        """Suporta o caso EC1 (Jogo Condicionante Competitivo com ID EC1 na planilha)."""
        response = self.client.post(
            self.list_url,
            {
                "codigo": "EC1",
                "nome": "JC | 2Eq MeioCampo",
                "tipologia": "Jogo Condicionante",
                "tipo_ssp": "Competitivo",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.json()["codigo"], "EC1")
        self.assertEqual(response.json()["atividade_ssp"], "JC | 2Eq MeioCampo")

    def test_calcula_area_e_classifica_espaco_pequeno_medio_grande(self):
        """Valida RN01 e RN02 com os valores exatos da planilha (CF1, JC1, JS1)."""
        # CF1: 24 x 25 / 6 = 100 -> Pequeno
        r_pequeno = self.client.post(
            self.list_url,
            {
                "nome": "G2XG",
                "tipologia": "Confrontos",
                "tipo_ssp": "Especial",
                "orientacao": "Aquisição",
                "comprimento": 24,
                "largura": 25,
                "numero_jogadores": 6,
            },
            content_type="application/json",
        )
        self.assertEqual(r_pequeno.status_code, status.HTTP_201_CREATED)
        self.assertAlmostEqual(r_pequeno.json()["area_por_jogador"], 100.0)
        self.assertEqual(r_pequeno.json()["dimensao_espaco"], "Pequeno")

        # JC1: 50 x 50 / 18 = 138.888... -> Médio
        r_medio = self.client.post(
            self.list_url,
            {
                "nome": "RecPosPerd",
                "tipologia": "Jogo Condicionante",
                "tipo_ssp": "Especial",
                "orientacao": "Aquisição",
                "comprimento": 50,
                "largura": 50,
                "numero_jogadores": 18,
            },
            content_type="application/json",
        )
        self.assertEqual(r_medio.status_code, status.HTTP_201_CREATED)
        self.assertAlmostEqual(r_medio.json()["area_por_jogador"], 50 * 50 / 18)
        self.assertEqual(r_medio.json()["dimensao_espaco"], "Médio")

        # JS1: 52 x 60 / 12 = 260 -> Grande
        r_grande = self.client.post(
            self.list_url,
            {
                "nome": "1ª/2ªConst",
                "tipologia": "Jogo Setorial",
                "tipo_ssp": "Especial",
                "orientacao": "Aquisição",
                "comprimento": 52,
                "largura": 60,
                "numero_jogadores": 12,
            },
            content_type="application/json",
        )
        self.assertEqual(r_grande.status_code, status.HTTP_201_CREATED)
        self.assertAlmostEqual(r_grande.json()["area_por_jogador"], 260.0)
        self.assertEqual(r_grande.json()["dimensao_espaco"], "Grande")

    def test_orientacao_pdi_dispensa_dimensoes_e_define_nao_definido(self):
        """Valida RN01/RN02 para PDI (ex.: DP1, DF1, DPD1 na planilha)."""
        response = self.client.post(
            self.list_url,
            {
                "nome": "DomOrien | Var1",
                "tipologia": "Dinâmica de Passe",
                "tipo_ssp": "Dirigido",
                "orientacao": "PDI",
                "momentos_jogo": ["Ataque"],
                "atributos_tecnicos": ["DomOrient"],
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        body = response.json()
        self.assertEqual(body["codigo"], "DP1")
        self.assertIsNone(body["area_por_jogador"])
        self.assertEqual(body["dimensao_espaco"], "Não Definido")
        self.assertEqual(body["atributos_tecnicos"], ["DomOrient"])

    def test_suporta_multiplos_momentos_fases_comportamentos_e_atributos(self):
        """Garante suporte às listas N:N das abas 03 a 06 da planilha (ex.: RD1 e DPD1)."""
        response = self.client.post(
            self.list_url,
            {
                "nome": "Circ+CabRebFrontLat",
                "tipologia": "Dinâmica ProtDef",
                "tipo_ssp": "Dirigido",
                "orientacao": "PDI",
                "momentos_jogo": ["Defesa"],
                "fases_jogo": ["1ª Construção", "2ª Construção"],
                "comportamentos": ["CoordLinDef", "DefCruz"],
                "atributos_tecnicos": [
                    "Cab/Reb Frontal",
                    "Cab/Reb Lateral",
                    "Cruz | Zon2",
                ],
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        body = response.json()
        self.assertEqual(body["codigo"], "DPD1")
        self.assertEqual(body["fases_jogo"], ["1ª Construção", "2ª Construção"])
        self.assertEqual(body["comportamentos"], ["CoordLinDef", "DefCruz"])
        self.assertEqual(len(body["atributos_tecnicos"]), 3)

    def test_rejeita_medidas_parciais_ou_invalidas(self):
        """Rejeita cadastro quando apenas parte das medidas de espaço é enviada."""
        response = self.client.post(
            self.list_url,
            {
                "nome": "RecPosPerd",
                "tipologia": "Jogo de Posse",
                "tipo_ssp": "Especial",
                "orientacao": "Aquisição",
                "comprimento": 20,
                "largura": 20,
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("dimensao_espaco", response.json())

    def test_edita_nome_e_dados_base_mantendo_codigo(self):
        """US20: Edita nome, tipologia e tipo_ssp de uma atividade mantendo seu código."""
        atividade = AtividadeBiblioteca.objects.create(
            nome="G2XG",
            tipologia="Confrontos",
            tipo_ssp="Especial",
        )

        response = self.client.patch(
            f"{self.list_url}{atividade.id}/",
            {
                "nome": "G2XG | Rodízio 30s",
                "tipo_ssp": "Competitivo",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertEqual(body["codigo"], "CF1")
        self.assertEqual(body["nome"], "G2XG | Rodízio 30s")
        self.assertEqual(body["atividade_ssp"], "CF | G2XG | Rodízio 30s")
        self.assertEqual(body["tipo_ssp"], "Competitivo")

    def test_edita_medidas_recalculando_area_e_dimensao_espaco(self):
        """US20: Recalcula área (RN01) e atualiza dimensão (RN02) ao editar medidas."""
        atividade = AtividadeBiblioteca.objects.create(
            nome="RecPosPerd",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            comprimento=20,
            largura=20,
            numero_jogadores=7,
        )
        self.assertEqual(atividade.dimensao_espaco, "Pequeno")

        response = self.client.patch(
            f"{self.list_url}{atividade.id}/",
            {
                "comprimento": 52,
                "largura": 60,
                "numero_jogadores": 12,
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertAlmostEqual(body["area_por_jogador"], 260.0)
        self.assertEqual(body["dimensao_espaco"], "Grande")

    def test_edita_orientacao_para_pdi_limpando_medidas(self):
        """US20: Ao mudar orientação para PDI, limpa medidas e define Não Definido."""
        atividade = AtividadeBiblioteca.objects.create(
            nome="DomOrien | Var1",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            orientacao="Aquisição",
            comprimento=24,
            largura=25,
            numero_jogadores=6,
        )
        self.assertEqual(atividade.dimensao_espaco, "Pequeno")

        response = self.client.patch(
            f"{self.list_url}{atividade.id}/",
            {"orientacao": "PDI"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertIsNone(body["comprimento"])
        self.assertIsNone(body["largura"])
        self.assertIsNone(body["numero_jogadores"])
        self.assertIsNone(body["area_por_jogador"])
        self.assertEqual(body["dimensao_espaco"], "Não Definido")

    def test_edita_listas_momentos_fases_comportamentos_e_atributos(self):
        """US20: Permite atualizar listas de momentos, fases, comportamentos e atributos."""
        atividade = AtividadeBiblioteca.objects.create(
            nome="Cont/Cob",
            tipologia="Rondo",
            tipo_ssp="Especial",
            momentos_jogo=["Ataque"],
            comportamentos=["Cobertura"],
        )

        response = self.client.patch(
            f"{self.list_url}{atividade.id}/",
            {
                "momentos_jogo": ["Ataque", "Defesa"],
                "fases_jogo": ["1ª Construção"],
                "comportamentos": ["Cobertura", "Contenção", "MantPoss"],
                "atributos_tecnicos": ["Passe Ruptura"],
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertEqual(body["momentos_jogo"], ["Ataque", "Defesa"])
        self.assertEqual(body["fases_jogo"], ["1ª Construção"])
        self.assertEqual(body["comportamentos"], ["Cobertura", "Contenção", "MantPoss"])
        self.assertEqual(body["atributos_tecnicos"], ["Passe Ruptura"])

    def test_impede_edicao_com_codigo_duplicado(self):
        """US20: Rejeita edição caso tente usar o código de outra atividade existente."""
        AtividadeBiblioteca.objects.create(
            codigo="CF1",
            nome="G2XG",
            tipologia="Confrontos",
            tipo_ssp="Especial",
        )
        segunda = AtividadeBiblioteca.objects.create(
            codigo="JC1",
            nome="RecPosPerd",
            tipologia="Jogo Condicionante",
            tipo_ssp="Especial",
        )

        response = self.client.patch(
            f"{self.list_url}{segunda.id}/",
            {"codigo": "cf1"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("codigo", response.json())


class AtividadeSessaoApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes automatizados das US13, US14 e US23 baseados na planilha oficial."""

    list_url = "/api/treinos/atividades-sessao/"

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
        self.sessao = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão 1 - Aquisição",
            data="2026-03-02",
        )

        self.bib_cf1 = AtividadeBiblioteca.objects.create(
            nome="G2XG",
            tipologia="Confrontos",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            comprimento=24,
            largura=25,
            numero_jogadores=6,
            momentos_jogo=["Ataque", "Defesa"],
            fases_jogo=["Finalização"],
            comportamentos=["Finalização", "Proteção Baliza"],
        )
        self.bib_jc1 = AtividadeBiblioteca.objects.create(
            nome="RecPosPerd",
            tipologia="Jogo Condicionante",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            comprimento=50,
            largura=50,
            numero_jogadores=18,
            momentos_jogo=["Trans Of", "Trans Def"],
            fases_jogo=["1ª Construção", "Criação"],
            comportamentos=["Reação Pós-Perda", "Amplitude"],
        )
        self.bib_dp1 = AtividadeBiblioteca.objects.create(
            nome="DomOrien | Var1",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            momentos_jogo=["Ataque"],
            fases_jogo=["1ª Construção"],
            atributos_tecnicos=["DomOrient", "Passe Curto"],
        )

    def test_us13_cadastra_atividade_manual_grande_js1(self):
        payload = {
            "sessao": self.sessao.id,
            "codigo": "JS1",
            "nome": "1ª/2ªConst",
            "tipologia": "JS",
            "tipo_ssp": "Especial",
            "orientacao": "Aquisição",
            "ordem": 1,
            "tempo": 25,
            "comprimento": 52,
            "largura": 60,
            "numero_jogadores": 12,
            "momentos_jogo": ["Ataque"],
            "fases_jogo": ["1ª Construção", "2ª Construção"],
            "comportamentos": ["Saída Sustentada"],
        }
        response = self.client.post(self.list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = response.json()
        self.assertEqual(data["tipologia"], "Jogo Setorial")
        self.assertAlmostEqual(data["area_por_jogador"], 260.0)
        self.assertEqual(data["dimensao_espaco"], "Grande")

    def test_us13_permite_atividades_simultaneas_na_mesma_ordem_rn03(self):
        r1 = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "nome": "DomOrien | Var1",
                "tipologia": "Dinâmica de Passe",
                "tipo_ssp": "Dirigido",
                "orientacao": "PDI",
                "ordem": 1,
                "tempo": 15,
                "atributos_tecnicos": ["DomOrient"],
            },
            format="json",
        )
        r2 = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "nome": "Circ+CabRebFrontLat",
                "tipologia": "Dinâmica ProtDef",
                "tipo_ssp": "Dirigido",
                "orientacao": "PDI",
                "ordem": 1,
                "tempo": 15,
                "atributos_tecnicos": ["Cab/Reb Frontal", "Cab/Reb Lateral"],
            },
            format="json",
        )

        self.assertEqual(r1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            AtividadeSessao.objects.filter(sessao=self.sessao, ordem=1).count(), 2
        )

    def test_us13_rejeita_tempo_zero(self):
        response = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "nome": "Atividade Tempo Zero",
                "tipologia": "Rondo",
                "tipo_ssp": "Especial",
                "ordem": 1,
                "tempo": 0,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("tempo", response.json())

    def test_us13_rejeita_medidas_incompletas(self):
        response = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "nome": "Atividade Medidas Incompletas",
                "tipologia": "Rondo",
                "tipo_ssp": "Especial",
                "ordem": 1,
                "tempo": 15,
                "comprimento": 20,
                "largura": 20,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("dimensao_espaco", response.json())

    def test_us23_reutiliza_jc1_da_biblioteca_calculando_espaco_medio(self):
        payload = {
            "sessao": self.sessao.id,
            "atividade_biblioteca": self.bib_jc1.id,
            "ordem": 2,
            "tempo": 20,
        }
        response = self.client.post(self.list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = response.json()
        self.assertEqual(data["codigo"], "JC1")
        self.assertEqual(data["nome"], "RecPosPerd")
        self.assertEqual(data["tipologia"], "Jogo Condicionante")
        self.assertAlmostEqual(data["area_por_jogador"], 50 * 50 / 18)
        self.assertEqual(data["dimensao_espaco"], "Médio")
        self.assertEqual(data["comportamentos"], ["Reação Pós-Perda", "Amplitude"])

    def test_us23_reutiliza_dp1_pdi_da_biblioteca(self):
        payload = {
            "sessao": self.sessao.id,
            "atividade_biblioteca": self.bib_dp1.id,
            "ordem": 1,
            "tempo": 12,
        }
        response = self.client.post(self.list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = response.json()
        self.assertEqual(data["codigo"], "DP1")
        self.assertEqual(data["orientacao"], "PDI")
        self.assertIsNone(data["area_por_jogador"])
        self.assertEqual(data["dimensao_espaco"], "Não Definido")
        self.assertEqual(data["atributos_tecnicos"], ["DomOrient", "Passe Curto"])

    def test_us14_edita_copia_na_sessao_sem_alterar_cf1_na_biblioteca(self):
        post_resp = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "atividade_biblioteca": self.bib_cf1.id,
                "ordem": 3,
                "tempo": 18,
            },
            format="json",
        )
        atividade_id = post_resp.json()["id"]

        patch_resp = self.client.patch(
            f"{self.list_url}{atividade_id}/",
            {
                "nome": "G2XG (Espaço Ampliado)",
                "tempo": 22,
                "comprimento": 30,
                "largura": 30,
                "numero_jogadores": 6,
            },
            format="json",
        )

        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.json()["dimensao_espaco"], "Médio")
        self.assertAlmostEqual(patch_resp.json()["area_por_jogador"], 150.0)

        self.bib_cf1.refresh_from_db()
        self.assertEqual(self.bib_cf1.nome, "G2XG")
        self.assertEqual(self.bib_cf1.comprimento, 24)
        self.assertEqual(self.bib_cf1.dimensao_espaco, "Pequeno")


class IndicadoresTreinoApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes automatizados da US22 / RF22 (Exibir indicador de treino — RN03, RN06 e RN07)."""

    url = "/api/treinos/indicadores/"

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
        self.microciclo_marco = Microciclo.objects.create(
            mesociclo=self.mesociclo,
            nome="Microciclo 01 - Março",
            data_inicio="2026-03-01",
            data_termino="2026-03-07",
        )
        self.microciclo_abril = Microciclo.objects.create(
            mesociclo=self.mesociclo,
            nome="Microciclo 02 - Abril",
            data_inicio="2026-04-01",
            data_termino="2026-04-07",
        )

        self.bib_cf1 = AtividadeBiblioteca.objects.create(
            nome="G2XG",
            tipologia="Confrontos",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            comprimento=24,
            largura=25,
            numero_jogadores=6,
        )
        self.bib_jc1 = AtividadeBiblioteca.objects.create(
            nome="RecPosPerd",
            tipologia="Jogo Condicionante",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            comprimento=50,
            largura=50,
            numero_jogadores=18,
        )
        self.bib_dp1 = AtividadeBiblioteca.objects.create(
            nome="DomOrien | Var1",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            orientacao="PDI",
        )

    def test_us22_retorna_estado_vazio_neutro_sem_sessoes_rn07(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data["numero_sessoes"], 0)
        self.assertEqual(data["minutos_totais"], 0)
        self.assertEqual(data["numero_execucoes"], 0)
        self.assertEqual(data["atividades_distintas"], 0)
        self.assertEqual(data["variabilidade"], 0.0)
        self.assertEqual(data["minutos_por_sessao"], 0.0)
        self.assertEqual(data["minutos_por_execucao"], 0.0)
        self.assertTrue(data["estado_vazio"])
        self.assertEqual(data["mensagem"], "Nenhum treino registrado neste período.")

    def test_us22_calcula_tempo_liquido_desconsiderando_simultaneas_rn03(self):
        sessao = Sessao.objects.create(
            microciclo=self.microciclo_marco,
            nome="Sessão 1",
            data="2026-03-02",
        )
        # Duas atividades simultâneas na Ordem 1 (15 min cada -> conta 15 min e 1 execução)
        AtividadeSessao.objects.create(
            sessao=sessao,
            atividade_biblioteca=self.bib_dp1,
            codigo=self.bib_dp1.codigo,
            nome=self.bib_dp1.nome,
            tipologia=self.bib_dp1.tipologia,
            tipo_ssp=self.bib_dp1.tipo_ssp,
            orientacao="PDI",
            ordem=1,
            tempo=15,
        )
        AtividadeSessao.objects.create(
            sessao=sessao,
            codigo="DPD1",
            nome="Circ+CabRebFrontLat",
            tipologia="Dinâmica ProtDef",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            ordem=1,
            tempo=15,
        )
        # Ordem 2 (20 min) e Ordem 3 (25 min)
        AtividadeSessao.objects.create(
            sessao=sessao,
            atividade_biblioteca=self.bib_jc1,
            codigo=self.bib_jc1.codigo,
            nome=self.bib_jc1.nome,
            tipologia=self.bib_jc1.tipologia,
            tipo_ssp=self.bib_jc1.tipo_ssp,
            orientacao="Aquisição",
            ordem=2,
            tempo=20,
        )
        AtividadeSessao.objects.create(
            sessao=sessao,
            atividade_biblioteca=self.bib_cf1,
            codigo=self.bib_cf1.codigo,
            nome=self.bib_cf1.nome,
            tipologia=self.bib_cf1.tipologia,
            tipo_ssp=self.bib_cf1.tipo_ssp,
            orientacao="Aquisição",
            ordem=3,
            tempo=25,
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data["numero_sessoes"], 1)
        self.assertEqual(data["minutos_totais"], 60)
        self.assertEqual(data["numero_execucoes"], 3)
        self.assertEqual(data["atividades_distintas"], 4)
        self.assertAlmostEqual(data["minutos_por_sessao"], 60.0)
        self.assertAlmostEqual(data["minutos_por_execucao"], 20.0)
        self.assertFalse(data["estado_vazio"])
        self.assertIsNone(data["mensagem"])

    def test_us22_calcula_variabilidade_exercicios_distintos_por_execucoes_rn06(self):
        s1 = Sessao.objects.create(
            microciclo=self.microciclo_marco,
            nome="Sessão 1",
            data="2026-03-02",
        )
        s2 = Sessao.objects.create(
            microciclo=self.microciclo_marco,
            nome="Sessão 2",
            data="2026-03-04",
        )
        for sessao in (s1, s2):
            AtividadeSessao.objects.create(
                sessao=sessao,
                atividade_biblioteca=self.bib_cf1,
                codigo=self.bib_cf1.codigo,
                nome=self.bib_cf1.nome,
                tipologia=self.bib_cf1.tipologia,
                tipo_ssp=self.bib_cf1.tipo_ssp,
                ordem=1,
                tempo=20,
            )
            AtividadeSessao.objects.create(
                sessao=sessao,
                atividade_biblioteca=self.bib_jc1,
                codigo=self.bib_jc1.codigo,
                nome=self.bib_jc1.nome,
                tipologia=self.bib_jc1.tipologia,
                tipo_ssp=self.bib_jc1.tipo_ssp,
                ordem=2,
                tempo=20,
            )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data["numero_sessoes"], 2)
        self.assertEqual(data["minutos_totais"], 80)
        self.assertEqual(data["numero_execucoes"], 4)
        self.assertEqual(data["atividades_distintas"], 2)
        self.assertAlmostEqual(data["variabilidade"], 50.0)

    def test_us22_filtra_indicadores_por_periodizacao_mes_e_sessao(self):
        s_marco = Sessao.objects.create(
            microciclo=self.microciclo_marco,
            nome="Sessão Março",
            data="2026-03-03",
        )
        AtividadeSessao.objects.create(
            sessao=s_marco,
            codigo="CF1",
            nome="G2XG",
            tipologia="Confrontos",
            tipo_ssp="Especial",
            ordem=1,
            tempo=40,
        )

        s_abril = Sessao.objects.create(
            microciclo=self.microciclo_abril,
            nome="Sessão Abril",
            data="2026-04-02",
        )
        AtividadeSessao.objects.create(
            sessao=s_abril,
            codigo="JC1",
            nome="RecPosPerd",
            tipologia="Jogo Condicionante",
            tipo_ssp="Especial",
            ordem=1,
            tempo=30,
        )

        # Filtro por microciclo de março
        r_micro = self.client.get(f"{self.url}?microciclo={self.microciclo_marco.id}")
        self.assertEqual(r_micro.json()["numero_sessoes"], 1)
        self.assertEqual(r_micro.json()["minutos_totais"], 40)

        # Filtro por nome do mês (com acento) e número do mês
        r_mes_nome = self.client.get(f"{self.url}?mes=Março")
        self.assertEqual(r_mes_nome.json()["minutos_totais"], 40)
        r_mes_num = self.client.get(f"{self.url}?mes=4")
        self.assertEqual(r_mes_num.json()["minutos_totais"], 30)

        # Filtro por sessão específica
        r_sessao = self.client.get(f"{self.url}?sessao={s_abril.id}")
        self.assertEqual(r_sessao.json()["numero_sessoes"], 1)
        self.assertEqual(r_sessao.json()["minutos_totais"], 30)

        # Filtro por mesociclo e macrociclo (soma ambas as sessões)
        r_meso = self.client.get(f"{self.url}?mesociclo={self.mesociclo.id}")
        self.assertEqual(r_meso.json()["numero_sessoes"], 2)
        self.assertEqual(r_meso.json()["minutos_totais"], 70)

        # Filtro sem correspondência -> estado vazio neutro (RN07)
        r_vazio = self.client.get(f"{self.url}?microciclo=99999")
        self.assertEqual(r_vazio.status_code, status.HTTP_200_OK)
        self.assertTrue(r_vazio.json()["estado_vazio"])
        self.assertEqual(r_vazio.json()["minutos_totais"], 0)

    def test_us22_sessao_sem_atividades_nao_causa_divisao_por_zero_rn07(self):
        Sessao.objects.create(
            microciclo=self.microciclo_marco,
            nome="Sessão Planejada Sem Atividades",
            data="2026-03-05",
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data["numero_sessoes"], 1)
        self.assertEqual(data["minutos_totais"], 0)
        self.assertEqual(data["numero_execucoes"], 0)
        self.assertEqual(data["atividades_distintas"], 0)
        self.assertEqual(data["variabilidade"], 0.0)
        self.assertEqual(data["minutos_por_execucao"], 0.0)
        self.assertFalse(data["estado_vazio"])


class InformacoesAtividadesTreinoUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória, sem banco de dados) da US24 / RF24."""

    def _criar_sessao_em_memoria(self, sessao_id, nome, sequencia, data_iso):
        macro = Macrociclo(
            id=1,
            codigo="MC-01",
            nome="2026",
            data_inicio=date(2026, 1, 1),
            data_termino=date(2026, 12, 31),
        )
        meso = Mesociclo(
            id=1,
            macrociclo=macro,
            nome="ME1",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 8, 15),
        )
        micro = Microciclo(
            id=1,
            mesociclo=meso,
            nome="MC1",
            data_inicio=date(2026, 8, 3),
            data_termino=date(2026, 8, 9),
        )
        return Sessao(
            id=sessao_id,
            microciclo=micro,
            sequencia=sequencia,
            nome=nome,
            data=date.fromisoformat(data_iso),
        )

    def test_us24_unitario_propriedades_sigla_tipologia_e_atividade_ssp(self):
        """Valida unitariamente a formatação de sigla_tipologia e atividade_ssp sem duplicar prefixo."""
        atv_sem_prefixo = AtividadeSessao(
            codigo="CF1",
            nome="G2XG",
            tipologia="Confrontos",
            tipo_ssp="Especial",
            ordem=1,
            tempo=29,
        )
        self.assertEqual(atv_sem_prefixo.sigla_tipologia, "CF")
        self.assertEqual(atv_sem_prefixo.atividade_ssp, "CF | G2XG")

        atv_com_prefixo = AtividadeSessao(
            codigo="EC1",
            nome="JC | 2Eq MeioCampo",
            tipologia="Jogo Condicionante",
            tipo_ssp="Competitivo",
            ordem=2,
            tempo=16,
        )
        self.assertEqual(atv_com_prefixo.sigla_tipologia, "JC")
        self.assertEqual(atv_com_prefixo.atividade_ssp, "JC | 2Eq MeioCampo")

    def test_us24_unitario_identificador_atividade_distinta(self):
        """Valida unitariamente a chave de identificação de atividade por código, biblioteca ou nome manual."""
        atv_por_codigo = AtividadeSessao(
            codigo="  rd1 ",
            nome="Cont/Cob",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=1,
            tempo=16,
        )
        self.assertEqual(identificador_atividade_distinta(atv_por_codigo), ("codigo", "RD1"))

        atv_por_biblioteca = AtividadeSessao(
            atividade_biblioteca_id=42,
            codigo="",
            nome="Cont/Cob",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=1,
            tempo=16,
        )
        self.assertEqual(
            identificador_atividade_distinta(atv_por_biblioteca),
            ("biblioteca", 42),
        )

        atv_manual = AtividadeSessao(
            codigo="",
            nome="  Posse   Rápida ",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            ordem=1,
            tempo=20,
        )
        self.assertEqual(
            identificador_atividade_distinta(atv_manual),
            ("manual", "jogo de posse", "posse rápida"),
        )

    def test_us24_unitario_calcular_informacoes_lista_vazia_rn07(self):
        """Valida unitariamente o retorno neutro e a mensagem padrão da RN07 quando a lista está vazia."""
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

    def test_us24_unitario_calcular_informacoes_agrega_tempo_bruto_e_liquido_rn03(self):
        """Valida unitariamente a agregação por atividade, tipologia, SSP e tempo líquido de simultâneas (RN03)."""
        s03 = self._criar_sessao_em_memoria(1, "S03", 3, "2026-08-05")
        s04 = self._criar_sessao_em_memoria(2, "S04", 4, "2026-08-06")

        atividades_em_memoria = [
            AtividadeSessao(
                id=1,
                sessao=s03,
                codigo="CD1",
                nome="5Corredores",
                tipologia="Coletivo Direcionado",
                tipo_ssp="Competitivo",
                orientacao="Aplicação",
                ordem=1,
                tempo=28,
            ),
            # Duas atividades simultâneas na S04 (Ordem 1, 18 min cada -> 36 brutos / 18 líquidos pela RN03)
            AtividadeSessao(
                id=2,
                sessao=s04,
                codigo="DF1",
                nome="FinCruz/Chap",
                tipologia="Dinâmica de Finalização",
                tipo_ssp="Dirigido",
                orientacao="PDI",
                ordem=1,
                tempo=18,
            ),
            AtividadeSessao(
                id=3,
                sessao=s04,
                codigo="DPD1",
                nome="Circ+CabRebFrontLat",
                tipologia="Dinâmica ProtDef",
                tipo_ssp="Dirigido",
                orientacao="PDI",
                ordem=1,
                tempo=18,
            ),
            # Repetição de CD1 na S04 (Ordem 2, 33 min) -> CD1 soma 28 + 33 = 61 min
            AtividadeSessao(
                id=4,
                sessao=s04,
                codigo="CD1",
                nome="5Corredores",
                tipologia="Coletivo Direcionado",
                tipo_ssp="Competitivo",
                orientacao="Aplicação",
                ordem=2,
                tempo=33,
            ),
        ]

        resultado = calcular_informacoes_atividades_treino(atividades_em_memoria)

        self.assertFalse(resultado["estado_vazio"])
        self.assertIsNone(resultado["mensagem"])
        self.assertEqual(resultado["total_atividades_distintas"], 3)
        self.assertEqual(resultado["total_registros"], 4)
        self.assertEqual(resultado["minutos_totais_atividades"], 97)  # 28 + 18 + 18 + 33
        self.assertEqual(resultado["minutos_totais_liquidos"], 79)  # 28 + 18 (simultânea) + 33

        # Ranking de atividades: CD1 em 1º lugar com 61 min e 2 execuções em 2 sessões
        lider = resultado["atividades"][0]
        self.assertEqual(lider["codigo"], "CD1")
        self.assertEqual(lider["atividade_ssp"], "CD | 5Corredores")
        self.assertEqual(lider["minutos"], 61)
        self.assertEqual(lider["execucoes"], 2)
        self.assertEqual(lider["sessoes_distintas"], 2)
        self.assertAlmostEqual(lider["percentual_tempo"], round((61 / 97) * 100, 2))
        self.assertAlmostEqual(lider["percentual_tempo_liquido"], round((61 / 79) * 100, 2))

        # Agrupamento por Tipo de SSP: Competitivo (61 min) e Dirigido (36 min)
        ssp_map = {item["tipo_ssp"]: item for item in resultado["por_tipo_ssp"]}
        self.assertEqual(ssp_map["Competitivo"]["minutos"], 61)
        self.assertEqual(ssp_map["Competitivo"]["atividades_distintas"], 1)
        self.assertEqual(ssp_map["Dirigido"]["minutos"], 36)
        self.assertEqual(ssp_map["Dirigido"]["atividades_distintas"], 2)

    def test_us24_unitario_serializador_saida_formata_campos_corretamente(self):
        """Valida unitariamente o InformacoesAtividadesTreinoSerializer sem acesso ao banco."""
        dados_dominio = calcular_informacoes_atividades_treino([])
        serializer = InformacoesAtividadesTreinoSerializer(dados_dominio)

        self.assertEqual(
            set(serializer.data.keys()),
            {
                "total_atividades_distintas",
                "total_registros",
                "minutos_totais_atividades",
                "minutos_totais_liquidos",
                "atividades",
                "por_tipologia",
                "por_tipo_ssp",
                "por_momento_jogo",
                "por_fase_jogo",
                "execucoes",
                "estado_vazio",
                "mensagem",
            },
        )
        self.assertTrue(serializer.data["estado_vazio"])
        self.assertEqual(serializer.data["mensagem"], MENSAGEM_ATIVIDADES_VAZIO)

    def test_us36_unitario_agrupamento_por_momento_jogo_rn05_rn07(self):
        """Valida agregação de momentos_jogo (US36) com lista vazia, opcionalidade (RN05) e resultado vazio (RN07)."""
        s01 = self._criar_sessao_em_memoria(1, "S01", 1, "2026-08-01")

        atividades = [
            AtividadeSessao(
                id=1,
                sessao=s01,
                codigo="ATV1",
                nome="Treino Ataque",
                tipologia="Rondo",
                tipo_ssp="Especial",
                ordem=1,
                tempo=20,
                momentos_jogo=["Ataque", "Trans Of"],
            ),
            AtividadeSessao(
                id=2,
                sessao=s01,
                codigo="ATV2",
                nome="Treino Defesa",
                tipologia="Confrontos",
                tipo_ssp="Dirigido",
                ordem=2,
                tempo=15,
                momentos_jogo=["Defesa", "Ataque"],
            ),
            AtividadeSessao(
                id=3,
                sessao=s01,
                codigo="ATV3",
                nome="Treino Sem Momento",
                tipologia="Físico-Técnico",
                tipo_ssp="Geral",
                ordem=3,
                tempo=10,
                momentos_jogo=[],  # RN05 opcional/vazio
            ),
        ]

        resultado = calcular_informacoes_atividades_treino(atividades)

        self.assertFalse(resultado["estado_vazio"])
        # Ataque deve ter 35 minutos (20 + 15) e 2 execuções
        # Trans Of deve ter 20 minutos e 1 execução
        # Defesa deve ter 15 minutos e 1 execução
        momentos_map = {item["nome"]: item for item in resultado["por_momento_jogo"]}
        self.assertIn("Ataque", momentos_map)
        self.assertEqual(momentos_map["Ataque"]["minutos"], 35)
        self.assertEqual(momentos_map["Ataque"]["execucoes"], 2)
        self.assertEqual(momentos_map["Ataque"]["codigo"], "Ataque")
        self.assertEqual(momentos_map["Ataque"]["id"], "momento-ataque")

        self.assertIn("Trans Of", momentos_map)
        self.assertEqual(momentos_map["Trans Of"]["minutos"], 20)
        self.assertEqual(momentos_map["Trans Of"]["execucoes"], 1)

        self.assertIn("Defesa", momentos_map)
        self.assertEqual(momentos_map["Defesa"]["minutos"], 15)
        self.assertEqual(momentos_map["Defesa"]["execucoes"], 1)

        # O retorno vazio também inclui a chave
        resultado_vazio = calcular_informacoes_atividades_treino([])
        self.assertEqual(resultado_vazio["por_momento_jogo"], [])

    def test_us37_unitario_agrupamento_por_fase_jogo_rn05_rn07(self):
        """Valida agregação de fases_jogo (US37) com lista vazia, opcionalidade (RN05) e resultado vazio (RN07)."""
        s01 = self._criar_sessao_em_memoria(1, "S01", 1, "2026-08-01")

        atividades = [
            AtividadeSessao(
                id=1,
                sessao=s01,
                codigo="ATV1",
                nome="Treino Construção",
                tipologia="Rondo",
                tipo_ssp="Especial",
                ordem=1,
                tempo=20,
                fases_jogo=["1ª Construção", "Criação"],
            ),
            AtividadeSessao(
                id=2,
                sessao=s01,
                codigo="ATV2",
                nome="Treino Finalização",
                tipologia="Confrontos",
                tipo_ssp="Dirigido",
                ordem=2,
                tempo=15,
                fases_jogo=["Finalização", "1ª Construção"],
            ),
            AtividadeSessao(
                id=3,
                sessao=s01,
                codigo="ATV3",
                nome="Treino Sem Fase",
                tipologia="Físico-Técnico",
                tipo_ssp="Geral",
                ordem=3,
                tempo=10,
                fases_jogo=[],  # RN05 opcional/vazio
            ),
        ]

        resultado = calcular_informacoes_atividades_treino(atividades)

        self.assertFalse(resultado["estado_vazio"])
        # 1ª Construção deve ter 35 minutos (20 + 15) e 2 execuções
        # Criação deve ter 20 minutos e 1 execução
        # Finalização deve ter 15 minutos e 1 execução
        fases_map = {item["nome"]: item for item in resultado["por_fase_jogo"]}
        self.assertIn("1ª Construção", fases_map)
        self.assertEqual(fases_map["1ª Construção"]["minutos"], 35)
        self.assertEqual(fases_map["1ª Construção"]["execucoes"], 2)
        self.assertEqual(fases_map["1ª Construção"]["codigo"], "1ª Construção")
        self.assertEqual(fases_map["1ª Construção"]["fase_jogo"], "1ª Construção")
        self.assertEqual(fases_map["1ª Construção"]["id"], "fase-1ª-construção")

        self.assertIn("Criação", fases_map)
        self.assertEqual(fases_map["Criação"]["minutos"], 20)
        self.assertEqual(fases_map["Criação"]["execucoes"], 1)

        self.assertIn("Finalização", fases_map)
        self.assertEqual(fases_map["Finalização"]["minutos"], 15)
        self.assertEqual(fases_map["Finalização"]["execucoes"], 1)

        # O retorno vazio também inclui a chave
        resultado_vazio = calcular_informacoes_atividades_treino([])
        self.assertEqual(resultado_vazio["por_fase_jogo"], [])


class InformacoesAtividadesTreinoApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes automatizados da US24 / RF24 (Consultar informação de atividade do treino — RN03 e RN07)."""

    url = "/api/treinos/atividades-treino/"

    def setUp(self):
        super().setUp()
        self.macrociclo = Macrociclo.objects.create(
            nome="2026",
            data_inicio="2026-01-01",
            data_termino="2026-12-31",
        )
        self.me1 = Mesociclo.objects.create(
            macrociclo=self.macrociclo,
            nome="ME1",
            data_inicio="2026-08-01",
            data_termino="2026-08-15",
        )
        self.me2 = Mesociclo.objects.create(
            macrociclo=self.macrociclo,
            nome="ME2",
            data_inicio="2026-08-16",
            data_termino="2026-08-31",
        )
        self.mc1 = Microciclo.objects.create(
            mesociclo=self.me1,
            nome="MC1",
            data_inicio="2026-08-03",
            data_termino="2026-08-09",
        )
        self.mc2 = Microciclo.objects.create(
            mesociclo=self.me1,
            nome="MC2",
            data_inicio="2026-08-10",
            data_termino="2026-08-15",
        )
        self.mc3 = Microciclo.objects.create(
            mesociclo=self.me2,
            nome="MC3",
            data_inicio="2026-08-16",
            data_termino="2026-08-23",
        )

    def _popular_planilha_oficial(self):
        catalogo_biblioteca = {
            "CF1": ("G2XG", "Confrontos", "Especial"),
            "JC1": ("RecPosPerd", "Jogo Condicionante", "Especial"),
            "DP1": ("DomOrien | Var1", "Dinâmica de Passe", "Dirigido"),
            "JP1": ("RecPosPerd", "Jogo de Posse", "Especial"),
            "JC2": ("AlemRecPosPerd", "Jogo Condicionante", "Especial"),
            "RD1": ("Cont/Cob", "Rondo", "Especial"),
            "JS1": ("1ª/2ªConst", "Jogo Setorial", "Especial"),
            "CD1": ("5Corredores", "Coletivo Direcionado", "Competitivo"),
            "DF1": ("FinCruz/Chap", "Dinâmica de Finalização", "Dirigido"),
            "DPD1": ("Circ+CabRebFrontLat", "Dinâmica ProtDef", "Dirigido"),
            "JBP1": ("ColetivoBP", "Jogo de Bola Parada", "Competitivo"),
            "SIT1": ("JgAer/CaAtqRap", "Situacional", "Especial"),
            "JS2": ("Cri/Fin", "Jogo Setorial", "Especial"),
            "JBP2": ("Meio Campo", "Jogo de Bola Parada", "Competitivo"),
            "DP2": ("DomOrien | Var2", "Dinâmica de Passe", "Dirigido"),
            "EC1": ("JC | 2Eq MeioCampo", "Jogo Condicionante", "Competitivo"),
            "DF2": ("CruzZon1/Fin1ª", "Dinâmica de Finalização", "Dirigido"),
            "DPD2": ("BolDesc+ CabRebFrontLat", "Dinâmica ProtDef", "Dirigido"),
        }

        sessoes_planilha = [
            ("S01", self.mc1, "2026-08-03", [(1, "CF1", 29, "Aquisição"), (2, "JC1", 20, "Aquisição")]),
            (
                "S02",
                self.mc1,
                "2026-08-04",
                [(1, "DP1", 23, "PDI"), (2, "JP1", 23, "Aquisição"), (3, "JC2", 27, "Aquisição")],
            ),
            (
                "S03",
                self.mc1,
                "2026-08-05",
                [(1, "RD1", 16, "Aplicação"), (2, "JS1", 22, "Aquisição"), (3, "CD1", 28, "Aplicação")],
            ),
            (
                "S04",
                self.mc1,
                "2026-08-06",
                [(1, "DF1", 18, "PDI"), (1, "DPD1", 18, "PDI"), (2, "JBP1", 29, "Aplicação")],
            ),
            ("S05", self.mc1, "2026-08-07", [(1, "SIT1", 20, "Aquisição"), (2, "JS2", 45, "Aplicação")]),
            ("S08", self.mc2, "2026-08-11", [(1, "RD1", 14, "Aquisição"), (2, "JP1", 29, "Aquisição")]),
            (
                "S09",
                self.mc2,
                "2026-08-12",
                [(1, "DP2", 14, "PDI"), (2, "JS1", 28, "Aplicação"), (3, "CD1", 33, "Aplicação")],
            ),
            (
                "S10",
                self.mc2,
                "2026-08-13",
                [(1, "DF1", 21, "PDI"), (1, "DPD1", 21, "PDI"), (2, "SIT1", 24, "Aquisição")],
            ),
            ("S11", self.mc2, "2026-08-14", [(1, "JBP2", 39, "Aplicação"), (2, "EC1", 16, "Eq Carga")]),
            (
                "S12",
                self.mc3,
                "2026-08-17",
                [
                    (1, "DP1", 20, "PDI"),
                    (1, "DPD2", 20, "PDI"),
                    (1, "DF2", 20, "PDI"),
                    (2, "EC1", 20, "Eq Carga"),
                ],
            ),
        ]

        for nome_sessao, micro, data_str, itens in sessoes_planilha:
            sessao = Sessao.objects.create(microciclo=micro, nome=nome_sessao, data=data_str)
            for ordem, codigo, tempo, orientacao in itens:
                nome_atv, tipologia, tipo_ssp = catalogo_biblioteca[codigo]
                AtividadeSessao.objects.create(
                    sessao=sessao,
                    codigo=codigo,
                    nome=nome_atv,
                    tipologia=tipologia,
                    tipo_ssp=tipo_ssp,
                    orientacao=orientacao,
                    ordem=ordem,
                    tempo=tempo,
                )

    def test_us24_retorna_estado_vazio_neutro_sem_atividades_rn07(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data["total_atividades_distintas"], 0)
        self.assertEqual(data["total_registros"], 0)
        self.assertEqual(data["minutos_totais_atividades"], 0)
        self.assertEqual(data["minutos_totais_liquidos"], 0)
        self.assertEqual(data["atividades"], [])
        self.assertEqual(data["por_tipologia"], [])
        self.assertEqual(data["por_tipo_ssp"], [])
        self.assertEqual(data["execucoes"], [])
        self.assertTrue(data["estado_vazio"])
        self.assertEqual(
            data["mensagem"],
            "Nenhuma atividade encontrada para os filtros aplicados.",
        )

    def test_us24_consolida_atividades_tipologias_e_ssp_conforme_planilha_oficial(self):
        self._popular_planilha_oficial()

        response = self.client.get(f"{self.url}?mes=Ago")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertFalse(data["estado_vazio"])
        self.assertIsNone(data["mensagem"])
        self.assertEqual(data["total_atividades_distintas"], 18)
        self.assertEqual(data["total_registros"], 27)
        self.assertEqual(data["minutos_totais_atividades"], 637)
        self.assertEqual(data["minutos_totais_liquidos"], 558)

        # Atividade com maior minutagem na planilha: CD1 (28 + 33 = 61 min)
        primeira_atv = data["atividades"][0]
        self.assertEqual(primeira_atv["codigo"], "CD1")
        self.assertEqual(primeira_atv["atividade_ssp"], "CD | 5Corredores")
        self.assertEqual(primeira_atv["minutos"], 61)
        self.assertEqual(primeira_atv["execucoes"], 2)
        self.assertEqual(primeira_atv["sessoes_distintas"], 2)

        # Distribuição por Tipo SSP (Especial = 297 min, Dirigido = 175 min, Competitivo = 165 min)
        ssp_por_nome = {item["tipo_ssp"]: item for item in data["por_tipo_ssp"]}
        self.assertEqual(ssp_por_nome["Especial"]["minutos"], 297)
        self.assertEqual(ssp_por_nome["Especial"]["execucoes"], 12)
        self.assertEqual(ssp_por_nome["Especial"]["atividades_distintas"], 8)

        self.assertEqual(ssp_por_nome["Dirigido"]["minutos"], 175)
        self.assertEqual(ssp_por_nome["Dirigido"]["execucoes"], 9)
        self.assertEqual(ssp_por_nome["Dirigido"]["atividades_distintas"], 6)

        self.assertEqual(ssp_por_nome["Competitivo"]["minutos"], 165)
        self.assertEqual(ssp_por_nome["Competitivo"]["execucoes"], 6)
        self.assertEqual(ssp_por_nome["Competitivo"]["atividades_distintas"], 4)

    def test_us24_filtra_por_periodizacao_tipologia_tipo_ssp_codigo_e_busca(self):
        self._popular_planilha_oficial()

        # Filtro por sigla de tipologia: JC -> JC1 (20), JC2 (27) e EC1 (16 + 20 = 36) = 83 min
        r_jc = self.client.get(f"{self.url}?tipologia=JC")
        self.assertEqual(r_jc.status_code, status.HTTP_200_OK)
        self.assertEqual(r_jc.json()["total_atividades_distintas"], 3)
        self.assertEqual(r_jc.json()["total_registros"], 4)
        self.assertEqual(r_jc.json()["minutos_totais_atividades"], 83)

        # Filtro por tipo_ssp=Competitivo
        r_comp = self.client.get(f"{self.url}?tipo_ssp=Competitivo")
        self.assertEqual(r_comp.json()["total_atividades_distintas"], 4)
        self.assertEqual(r_comp.json()["minutos_totais_atividades"], 165)

        # Filtro por código específico: RD1 (16 + 14 = 30 min)
        r_rd1 = self.client.get(f"{self.url}?codigo=RD1")
        self.assertEqual(r_rd1.json()["total_atividades_distintas"], 1)
        self.assertEqual(r_rd1.json()["minutos_totais_atividades"], 30)

        # Filtro por mesociclo ME2 (apenas S12: 3 simultâneas de 20 min + 1 de 20 min -> 80 brutos / 40 líquidos)
        r_me2 = self.client.get(f"{self.url}?mesociclo={self.me2.id}")
        self.assertEqual(r_me2.json()["total_atividades_distintas"], 4)
        self.assertEqual(r_me2.json()["minutos_totais_atividades"], 80)
        self.assertEqual(r_me2.json()["minutos_totais_liquidos"], 40)

        # Filtro por busca textual: "RecPosPerd" -> JC1, JP1 e JC2
        r_busca = self.client.get(f"{self.url}?busca=RecPosPerd")
        self.assertEqual(r_busca.json()["total_atividades_distintas"], 3)

        # Filtro sem correspondência -> estado vazio padronizado (RN07)
        r_vazio = self.client.get(f"{self.url}?codigo=INEXISTENTE")
        self.assertEqual(r_vazio.status_code, status.HTTP_200_OK)
        self.assertTrue(r_vazio.json()["estado_vazio"])
        self.assertEqual(
            r_vazio.json()["mensagem"],
            "Nenhuma atividade encontrada para os filtros aplicados.",
        )

    def test_us37_api_retorna_por_fase_jogo_e_suporta_filtro(self):
        """US37: Valida que a API retorna por_fase_jogo consolidado e suporta filtro por fase_jogo."""
        sessao = Sessao.objects.create(microciclo=self.mc1, nome="Sessão Fases", data="2026-08-03")
        AtividadeSessao.objects.create(
            sessao=sessao,
            codigo="ATV1",
            nome="Treino Construção",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=1,
            tempo=25,
            fases_jogo=["1ª Construção", "Criação"],
        )
        AtividadeSessao.objects.create(
            sessao=sessao,
            codigo="ATV2",
            nome="Treino Finalização",
            tipologia="Confrontos",
            tipo_ssp="Competitivo",
            ordem=2,
            tempo=15,
            fases_jogo=["Finalização"],
        )

        # Chamada geral sem filtro específico de fase
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        dados = response.json()
        self.assertIn("por_fase_jogo", dados)
        self.assertTrue(len(dados["por_fase_jogo"]) > 0)

        mapa_fases = {f["nome"]: f for f in dados["por_fase_jogo"]}
        self.assertIn("1ª Construção", mapa_fases)
        self.assertEqual(mapa_fases["1ª Construção"]["minutos"], 25)
        self.assertEqual(mapa_fases["1ª Construção"]["execucoes"], 1)
        self.assertEqual(mapa_fases["1ª Construção"]["fase_jogo"], "1ª Construção")

        self.assertIn("Criação", mapa_fases)
        self.assertEqual(mapa_fases["Criação"]["minutos"], 25)

        self.assertIn("Finalização", mapa_fases)
        self.assertEqual(mapa_fases["Finalização"]["minutos"], 15)

        # Filtro por fase_jogo="1ª Construção"
        resp_filtro = self.client.get(f"{self.url}?fase_jogo=1ª Construção")
        self.assertEqual(resp_filtro.status_code, status.HTTP_200_OK)
        dados_filtro = resp_filtro.json()
        self.assertFalse(dados_filtro["estado_vazio"])
        self.assertEqual(dados_filtro["total_registros"], 1)
        fases_nomes = [f["nome"] for f in dados_filtro["por_fase_jogo"]]
        self.assertIn("1ª Construção", fases_nomes)

        # Filtro sem correspondência -> estado vazio padronizado (RN07)
        resp_vazio = self.client.get(f"{self.url}?fase_jogo=FASE_INEXISTENTE")
        self.assertEqual(resp_vazio.status_code, status.HTTP_200_OK)
        self.assertTrue(resp_vazio.json()["estado_vazio"])
        self.assertEqual(resp_vazio.json()["por_fase_jogo"], [])


class RelatorioSessaoAPITests(UsuarioAprovadoMixin, APITestCase):
    """Testes automatizados da US25 / RF25 (Gerar relatório de treino individual por sessão)."""

    def setUp(self):
        super().setUp()
        self.macrociclo = Macrociclo.objects.create(
            nome="Macrociclo Temporada 2026",
            data_inicio="2026-01-01",
            data_termino="2026-12-31",
        )
        self.mesociclo = Mesociclo.objects.create(
            macrociclo=self.macrociclo,
            nome="Mesociclo 1 - Preparatório",
            data_inicio="2026-02-01",
            data_termino="2026-05-31",
        )
        self.microciclo = Microciclo.objects.create(
            mesociclo=self.mesociclo,
            nome="Microciclo 1",
            data_inicio="2026-03-01",
            data_termino="2026-03-07",
        )
        self.sessao1 = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão Tática 01",
            data="2026-03-02",
        )
        self.sessao2 = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão Física 02",
            data="2026-03-04",
        )

    def test_01_hierarquia_periodizacao_completa(self):
        """1. Retorno exato da hierarquia Macrociclo -> Mesociclo -> Microciclo -> Sessão."""
        url = f"/api/treinos/sessoes/{self.sessao1.id}/relatorio/"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        dados = resp.json()

        # Sessão
        self.assertEqual(dados["sessao"]["id"], self.sessao1.id)
        self.assertEqual(dados["sessao"]["nome"], "Sessão Tática 01")
        self.assertEqual(dados["sessao"]["data"], "2026-03-02")
        self.assertEqual(dados["sessao"]["mes"], "Março")
        self.assertEqual(dados["sessao"]["codigo"], f"SES-{self.sessao1.sequencia:02d}")

        # Periodização
        periodizacao = dados["periodizacao"]
        self.assertEqual(periodizacao["microciclo"]["id"], self.microciclo.id)
        self.assertEqual(periodizacao["microciclo"]["nome"], "Microciclo 1")
        self.assertEqual(periodizacao["microciclo"]["data_inicio"], "2026-03-01")
        self.assertEqual(periodizacao["microciclo"]["data_termino"], "2026-03-07")

        self.assertEqual(periodizacao["mesociclo"]["id"], self.mesociclo.id)
        self.assertEqual(periodizacao["mesociclo"]["nome"], "Mesociclo 1 - Preparatório")
        self.assertEqual(periodizacao["mesociclo"]["data_inicio"], "2026-02-01")
        self.assertEqual(periodizacao["mesociclo"]["data_termino"], "2026-05-31")

        self.assertEqual(periodizacao["macrociclo"]["id"], self.macrociclo.id)
        self.assertEqual(periodizacao["macrociclo"]["codigo"], self.macrociclo.codigo)
        self.assertEqual(periodizacao["macrociclo"]["nome"], "Macrociclo Temporada 2026")
        self.assertEqual(periodizacao["macrociclo"]["data_inicio"], "2026-01-01")
        self.assertEqual(periodizacao["macrociclo"]["data_termino"], "2026-12-31")

    def test_02_isolamento_estrito_entre_sessoes(self):
        """2. Isolamento estrito entre sessões: atividades de outra sessão nunca interferem nos gráficos."""
        AtividadeSessao.objects.create(
            sessao=self.sessao1,
            codigo="RD1",
            nome="Rondo",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=1,
            tempo=15,
            momentos_jogo=["Ataque"],
        )
        AtividadeSessao.objects.create(
            sessao=self.sessao2,
            codigo="CF1",
            nome="Confronto",
            tipologia="Confrontos",
            tipo_ssp="Competitivo",
            ordem=1,
            tempo=50,
            momentos_jogo=["Defesa"],
        )

        resp1 = self.client.get(f"/api/treinos/sessoes/{self.sessao1.id}/relatorio/")
        self.assertEqual(resp1.status_code, status.HTTP_200_OK)
        dados1 = resp1.json()

        # Deve conter apenas a atividade da sessão 1
        self.assertEqual(dados1["sessao"]["total_atividades"], 1)
        self.assertEqual(dados1["sessao"]["tempo_total_bruto"], 15)
        self.assertEqual(dados1["sessao"]["tempo_liquido"], 15)
        self.assertEqual(len(dados1["sessao"]["atividades"]), 1)
        self.assertEqual(dados1["sessao"]["atividades"][0]["codigo"], "RD1")

        # Gráfico de momentos da sessão 1 deve ter apenas Ataque, sem Defesa
        nomes_momentos_1 = [item["nome"] for item in dados1["graficos"]["momentos_jogo"]["itens"]]
        self.assertIn("Ataque", nomes_momentos_1)
        self.assertNotIn("Defesa", nomes_momentos_1)

    def test_03_consolidacao_matematica_dos_6_graficos_e_tempo_liquido_rn03(self):
        """3. Consolidação matemática dos 6 gráficos e cálculo do tempo_liquido (RN03)."""
        # Atividade 1 (ordem 1, 15 min)
        AtividadeSessao.objects.create(
            sessao=self.sessao1,
            codigo="RD1",
            nome="Rondo de Pressão",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=1,
            tempo=15,
            comprimento=20,
            largura=20,
            numero_jogadores=8,  # Área = 50 -> Pequeno
            momentos_jogo=["Ataque", "Trans Def"],
            fases_jogo=["1ª Construção"],
            atributos_tecnicos=["Passe Curto"],
            comportamentos=["Pressão Pós-Perda"],
        )
        # Atividade 2 (simultânea: ordem 1, 25 min)
        AtividadeSessao.objects.create(
            sessao=self.sessao1,
            codigo="JS1",
            nome="Jogo Setorial",
            tipologia="Jogo Setorial",
            tipo_ssp="Dirigido",
            ordem=1,
            tempo=25,
            comprimento=45,
            largura=35,
            numero_jogadores=10,  # Área = 157.5 -> Médio
            momentos_jogo=["Ataque"],
            fases_jogo=["Criação", "Finalização"],
            atributos_tecnicos=["Finalização"],
            comportamentos=["Infiltração"],
        )
        # Atividade 3 (ordem 2, 20 min)
        AtividadeSessao.objects.create(
            sessao=self.sessao1,
            codigo="CF1",
            nome="Confronto Coletivo",
            tipologia="Confrontos",
            tipo_ssp="Competitivo",
            ordem=2,
            tempo=20,
            comprimento=70,
            largura=50,
            numero_jogadores=14,  # Área = 250 -> Grande
            momentos_jogo=["Defesa"],
            fases_jogo=["Bola Parada"],
            atributos_tecnicos=["Cabeceio"],
            comportamentos=["Compactação Defensiva"],
        )

        resp = self.client.get(f"/api/treinos/sessoes/{self.sessao1.id}/relatorio/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        dados = resp.json()

        # RN03: tempo líquido = max(15, 25) + 20 = 45 min
        self.assertEqual(dados["sessao"]["tempo_total_bruto"], 60)
        self.assertEqual(dados["sessao"]["tempo_liquido"], 45)
        self.assertEqual(dados["sessao"]["numero_execucoes"], 2)
        self.assertEqual(dados["sessao"]["total_atividades"], 3)

        graficos = dados["graficos"]

        # 1. Atividades
        self.assertEqual(graficos["atividades"]["total_minutos"], 60)
        self.assertEqual(graficos["atividades"]["total_execucoes"], 3)
        self.assertFalse(graficos["atividades"]["estado_vazio"])
        self.assertEqual(len(graficos["atividades"]["itens"]), 3)

        # 2. Momentos de Jogo: Ataque (15+25=40), Defesa (20), Transição Defensiva (15) = 75
        self.assertEqual(graficos["momentos_jogo"]["total_minutos"], 75)
        self.assertEqual(graficos["momentos_jogo"]["total_execucoes"], 4)
        mapa_momentos = {i["nome"]: i["minutos"] for i in graficos["momentos_jogo"]["itens"]}
        self.assertEqual(mapa_momentos["Ataque"], 40)
        self.assertEqual(mapa_momentos["Defesa"], 20)
        self.assertEqual(mapa_momentos["Transição Defensiva"], 15)

        # 3. Fases de Jogo: 1ª Construção (15), Criação (25), Finalização (25), Bola Parada (20) = 85
        self.assertEqual(graficos["fases_jogo"]["total_minutos"], 85)
        self.assertEqual(len(graficos["fases_jogo"]["itens"]), 4)

        # 4. Atributos Técnicos
        self.assertEqual(graficos["atributos_tecnicos"]["total_minutos"], 60)
        mapa_atributos = {i["nome"]: i["minutos"] for i in graficos["atributos_tecnicos"]["itens"]}
        self.assertEqual(mapa_atributos["Finalização"], 25)
        self.assertEqual(mapa_atributos["Cabeceio"], 20)
        self.assertEqual(mapa_atributos["Passe Curto"], 15)

        # 5. Espaços de Treino (Pequeno: 15, Médio: 25, Grande: 20)
        self.assertEqual(graficos["espacos_treino"]["total_minutos"], 60)
        self.assertEqual(len(graficos["espacos_treino"]["itens"]), 3)

        # 6. Comportamentos de Treino
        self.assertEqual(graficos["comportamentos_treino"]["total_minutos"], 60)
        mapa_comp = {i["nome"]: i["minutos"] for i in graficos["comportamentos_treino"]["itens"]}
        self.assertEqual(mapa_comp["Infiltração"], 25)
        self.assertEqual(mapa_comp["Compactação Defensiva"], 20)
        self.assertEqual(mapa_comp["Pressão Pós-Perda"], 15)

    def test_04_sessao_sem_atividades_e_campos_opcionais_vazios(self):
        """4. Estabilidade e estado vazio (RN07) em sessão sem atividades e com campos vazios."""
        # Sessão 1 sem atividades
        resp = self.client.get(f"/api/treinos/sessoes/{self.sessao1.id}/relatorio/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        dados = resp.json()

        self.assertEqual(dados["sessao"]["total_atividades"], 0)
        self.assertEqual(dados["sessao"]["tempo_total_bruto"], 0)
        self.assertEqual(dados["sessao"]["tempo_liquido"], 0)
        self.assertEqual(dados["sessao"]["numero_execucoes"], 0)
        self.assertEqual(dados["sessao"]["atividades"], [])

        for chave_grafico in [
            "atividades",
            "momentos_jogo",
            "fases_jogo",
            "atributos_tecnicos",
            "espacos_treino",
            "comportamentos_treino",
        ]:
            grafico = dados["graficos"][chave_grafico]
            self.assertTrue(grafico["estado_vazio"], f"Gráfico {chave_grafico} deveria estar vazio")
            self.assertEqual(grafico["total_minutos"], 0)
            self.assertEqual(grafico["total_execucoes"], 0)
            self.assertEqual(grafico["itens"], [])
            self.assertTrue(bool(grafico["mensagem_vazio"]))

        # Adiciona uma atividade com orientação PDI e campos opcionais nulos (RN05)
        AtividadeSessao.objects.create(
            sessao=self.sessao1,
            nome="Atividade Mínima PDI",
            tipologia="Situacional",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            ordem=1,
            tempo=10,
        )
        resp2 = self.client.get(f"/api/treinos/sessoes/{self.sessao1.id}/relatorio/")
        self.assertEqual(resp2.status_code, status.HTTP_200_OK)
        dados2 = resp2.json()
        self.assertEqual(dados2["sessao"]["total_atividades"], 1)
        # Espaços de treino permanece vazio (dimensão "Não Definido" ignorada)
        self.assertTrue(dados2["graficos"]["espacos_treino"]["estado_vazio"])

    def test_05_sessao_inexistente_retorna_404(self):
        """5. Retorno 404 Not Found para sessão inexistente."""
        resp = self.client.get("/api/treinos/sessoes/999999/relatorio/")
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)


class SincronizacaoPrincipiosTaticosAtividadeTests(UsuarioAprovadoMixin, APITestCase):
    """Testa a sincronização entre princípios táticos das atividades e o catálogo ComportamentoTatico."""

    def test_criacao_atividade_biblioteca_reutiliza_existente_e_cadastra_novo_principio(self):
        ComportamentoTatico.objects.create(nome="Reação Pós-Perda")

        response = self.client.post(
            "/api/treinos/biblioteca/",
            {
                "nome": "Circ+CabRebFrontLat",
                "tipologia": "Dinâmica ProtDef",
                "tipo_ssp": "Dirigido",
                "orientacao": "PDI",
                "comportamentos": ["reacao pos-perda", "CoordLinDef"],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.json()["comportamentos"],
            ["Reação Pós-Perda", "CoordLinDef"],
        )

        catalogo = self.client.get("/api/treinos/comportamentos/").json()
        nomes_catalogo = [item["nome"] for item in catalogo]
        self.assertEqual(nomes_catalogo, ["CoordLinDef", "Reação Pós-Perda"])

    def test_edicao_atividade_biblioteca_cadastra_novo_principio_no_catalogo(self):
        atv = AtividadeBiblioteca.objects.create(
            nome="G2XG",
            tipologia="Confrontos",
            tipo_ssp="Especial",
            comportamentos=["Cobertura"],
        )

        response = self.client.patch(
            f"/api/treinos/biblioteca/{atv.id}/",
            {"comportamentos": ["Cobertura", "DefCruz"]},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(ComportamentoTatico.objects.filter(nome="DefCruz").exists())

    def test_criacao_atividade_sessao_cadastra_novo_principio_no_catalogo(self):
        macro = Macrociclo.objects.create(
            nome="2026",
            data_inicio="2026-01-01",
            data_termino="2026-12-31",
        )
        meso = Mesociclo.objects.create(
            macrociclo=macro,
            nome="ME1",
            data_inicio="2026-08-01",
            data_termino="2026-08-15",
        )
        micro = Microciclo.objects.create(
            mesociclo=meso,
            nome="MC1",
            data_inicio="2026-08-03",
            data_termino="2026-08-09",
        )
        sessao = Sessao.objects.create(
            microciclo=micro,
            nome="S01",
            data="2026-08-03",
        )

        response = self.client.post(
            "/api/treinos/atividades-sessao/",
            {
                "sessao": sessao.id,
                "nome": "5Corredores",
                "tipologia": "Coletivo Direcionado",
                "tipo_ssp": "Competitivo",
                "ordem": 1,
                "tempo": 28,
                "comportamentos": ["Amplitude", "Balanço Def"],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(ComportamentoTatico.objects.filter(nome="Amplitude").exists())
        self.assertTrue(ComportamentoTatico.objects.filter(nome="Balanço Def").exists())


class EspacoTreinoUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória, sem banco) da US35 / RF35 (Espaço do treino)."""

    def test_us35_unitario_classifica_faixas_area_rn01_rn02(self):
        """RN01 e RN02: Valida cálculo da área e classificação Pequeno, Médio e Grande."""
        area_p, dim_p = calcular_area_e_dimensao(24, 25, 6)
        self.assertAlmostEqual(area_p, 100.0)
        self.assertEqual(dim_p, "Pequeno")

        area_m, dim_m = calcular_area_e_dimensao(50, 50, 18)
        self.assertAlmostEqual(area_m, 2500 / 18)
        self.assertEqual(dim_m, "Médio")

        area_g, dim_g = calcular_area_e_dimensao(52, 60, 12)
        self.assertAlmostEqual(area_g, 260.0)
        self.assertEqual(dim_g, "Grande")

    def test_us35_unitario_normaliza_dimensoes_e_sinonimos(self):
        """Valida unitariamente a normalização de nomes, acentos e sinônimos de espaço."""
        self.assertEqual(normalizar_dimensao_espaco("Pequeno"), "Pequeno")
        self.assertEqual(normalizar_dimensao_espaco("reduzido"), "Pequeno")
        self.assertEqual(normalizar_dimensao_espaco("medio"), "Médio")
        self.assertEqual(normalizar_dimensao_espaco("amplo"), "Grande")
        self.assertEqual(normalizar_dimensao_espaco("nao definido"), "Não Definido")
        self.assertEqual(normalizar_dimensao_espaco("invalido"), "")

    def test_us35_unitario_consolida_espacos_e_simultaneas_pdi_rn03(self):
        """RN01/RN02/RN03: Consolida minutos líquidos, brutos e área média em memória."""
        atividades = [
            # CF1: 24x25/6 = 100 -> Pequeno (29 min)
            AtividadeSessao(
                id=1,
                sessao_id=1,
                codigo="CF1",
                nome="G2XG",
                tipologia="Confrontos",
                tipo_ssp="Especial",
                orientacao="Aquisição",
                ordem=1,
                tempo=29,
                comprimento=24,
                largura=25,
                numero_jogadores=6,
            ),
            # JC1: 50x50/18 = 138.89 -> Médio (20 min)
            AtividadeSessao(
                id=2,
                sessao_id=1,
                codigo="JC1",
                nome="RecPosPerd",
                tipologia="Jogo Condicionante",
                tipo_ssp="Especial",
                orientacao="Aquisição",
                ordem=2,
                tempo=20,
                comprimento=50,
                largura=50,
                numero_jogadores=18,
            ),
            # Duas atividades PDI simultâneas na Sessão 2, Ordem 1 (18 min cada)
            AtividadeSessao(
                id=3,
                sessao_id=2,
                codigo="DF1",
                nome="FinCruz/Chap",
                tipologia="Dinâmica de Finalização",
                tipo_ssp="Dirigido",
                orientacao="PDI",
                ordem=1,
                tempo=18,
            ),
            AtividadeSessao(
                id=4,
                sessao_id=2,
                codigo="DPD1",
                nome="Circ+CabRebFrontLat",
                tipologia="Dinâmica ProtDef",
                tipo_ssp="Dirigido",
                orientacao="PDI",
                ordem=1,
                tempo=18,
            ),
        ]

        resultado = calcular_informacoes_espaco_treino(atividades)

        self.assertFalse(resultado["estado_vazio"])
        self.assertIsNone(resultado["mensagem"])
        self.assertEqual(resultado["total_dimensoes_utilizadas"], 3)
        self.assertEqual(resultado["total_registros"], 4)
        self.assertEqual(resultado["total_execucoes"], 3)
        # 29 + 20 + 18 (simultâneas contam 1x) = 67 min líquidos | 85 min brutos
        self.assertEqual(resultado["minutos_totais_liquidos"], 67)
        self.assertEqual(resultado["minutos_totais_brutos"], 85)

        por_dim = {item["dimensao_espaco"]: item for item in resultado["espacos"]}
        self.assertEqual(por_dim["Pequeno"]["minutos"], 29)
        self.assertAlmostEqual(por_dim["Pequeno"]["area_media_por_jogador"], 100.0)
        self.assertEqual(por_dim["Médio"]["minutos"], 20)
        self.assertEqual(por_dim["Não Definido"]["minutos"], 18)
        self.assertEqual(por_dim["Não Definido"]["minutos_brutos"], 36)
        self.assertEqual(por_dim["Não Definido"]["execucoes"], 1)
        self.assertEqual(por_dim["Não Definido"]["registros"], 2)
        self.assertIsNone(por_dim["Não Definido"]["area_media_por_jogador"])

        # Categorias sempre retornam as 4 faixas da RN02 (Grande com 0 min)
        cats = {c["dimensao_espaco"]: c for c in resultado["categorias"]}
        self.assertEqual(cats["Grande"]["minutos"], 0)
        self.assertEqual(cats["Grande"]["percentual_tempo"], 0.0)

    def test_us35_unitario_resultado_vazio_exibe_zeros_e_mensagem_rn07(self):
        """RN07: Sem dados no período, retorna visual neutro (0 min e 0%) e mensagem."""
        resultado = calcular_informacoes_espaco_treino([])

        self.assertTrue(resultado["estado_vazio"])
        self.assertEqual(resultado["mensagem"], MENSAGEM_ESPACO_VAZIO)
        self.assertEqual(resultado["total_dimensoes_utilizadas"], 0)
        self.assertEqual(resultado["total_registros"], 0)
        self.assertEqual(resultado["total_execucoes"], 0)
        self.assertEqual(resultado["minutos_totais_liquidos"], 0)
        self.assertEqual(resultado["minutos_totais_brutos"], 0)
        self.assertEqual(resultado["espacos"], [])
        self.assertEqual(len(resultado["categorias"]), 4)
        for cat in resultado["categorias"]:
            self.assertEqual(cat["minutos"], 0)
            self.assertEqual(cat["percentual_tempo"], 0.0)

    def test_us35_unitario_serializador_espaco_formata_campos(self):
        """Valida unitariamente o InformacoesEspacoTreinoSerializer em memória."""
        dados = calcular_informacoes_espaco_treino([])
        serializer = InformacoesEspacoTreinoSerializer(dados)

        self.assertTrue(serializer.data["estado_vazio"])
        self.assertEqual(serializer.data["mensagem"], MENSAGEM_ESPACO_VAZIO)
        self.assertEqual(len(serializer.data["categorias"]), 4)


class InformacoesEspacoTreinoApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes de API da US35 / RF35 validados com as 27 linhas da planilha oficial."""

    url = "/api/treinos/espacos/"

    def setUp(self):
        super().setUp()
        self.macrociclo = Macrociclo.objects.create(
            nome="2026",
            data_inicio="2026-01-01",
            data_termino="2026-12-31",
        )
        self.me1 = Mesociclo.objects.create(
            macrociclo=self.macrociclo,
            nome="ME1",
            data_inicio="2026-08-01",
            data_termino="2026-08-15",
        )
        self.me2 = Mesociclo.objects.create(
            macrociclo=self.macrociclo,
            nome="ME2",
            data_inicio="2026-08-16",
            data_termino="2026-08-31",
        )
        self.mc1 = Microciclo.objects.create(
            mesociclo=self.me1,
            nome="MC1",
            data_inicio="2026-08-03",
            data_termino="2026-08-09",
        )
        self.mc2 = Microciclo.objects.create(
            mesociclo=self.me1,
            nome="MC2",
            data_inicio="2026-08-10",
            data_termino="2026-08-15",
        )
        self.mc3 = Microciclo.objects.create(
            mesociclo=self.me2,
            nome="MC3",
            data_inicio="2026-08-16",
            data_termino="2026-08-23",
        )

    def _popular_espacos_planilha_oficial(self):
        # Tuplas: (ordem, codigo, tempo, orientacao, comprimento, largura, jogadores)
        sessoes_planilha = [
            (
                "S01",
                self.mc1,
                "2026-08-03",
                [
                    (1, "CF1", 29, "Aquisição", 24, 25, 6),
                    (2, "JC1", 20, "Aquisição", 50, 50, 18),
                ],
            ),
            (
                "S02",
                self.mc1,
                "2026-08-04",
                [
                    (1, "DP1", 23, "PDI", None, None, None),
                    (2, "JP1", 23, "Aquisição", 20, 20, 7),
                    (3, "JC2", 27, "Aquisição", 52, 60, 18),
                ],
            ),
            (
                "S03",
                self.mc1,
                "2026-08-05",
                [
                    (1, "RD1", 16, "Aplicação", 12, 12, 2),
                    (2, "JS1", 22, "Aquisição", 52, 60, 12),
                    (3, "CD1", 28, "Aplicação", 104, 60, 22),
                ],
            ),
            (
                "S04",
                self.mc1,
                "2026-08-06",
                [
                    (1, "DF1", 18, "PDI", None, None, None),
                    (1, "DPD1", 18, "PDI", None, None, None),
                    (2, "JBP1", 29, "Aplicação", 104, 60, 22),
                ],
            ),
            (
                "S05",
                self.mc1,
                "2026-08-07",
                [
                    (1, "SIT1", 20, "Aquisição", 52, 68, 7),
                    (2, "JS2", 45, "Aplicação", 52, 68, 14),
                ],
            ),
            (
                "S08",
                self.mc2,
                "2026-08-11",
                [
                    (1, "RD1", 14, "Aquisição", 12, 12, 3),
                    (2, "JP1", 29, "Aquisição", 25, 25, 12),
                ],
            ),
            (
                "S09",
                self.mc2,
                "2026-08-12",
                [
                    (1, "DP2", 14, "PDI", None, None, None),
                    (2, "JS1", 28, "Aplicação", 50, 60, 14),
                    (3, "CD1", 33, "Aplicação", 100, 60, 22),
                ],
            ),
            (
                "S10",
                self.mc2,
                "2026-08-13",
                [
                    (1, "DF1", 21, "PDI", None, None, None),
                    (1, "DPD1", 21, "PDI", None, None, None),
                    (2, "SIT1", 24, "Aquisição", 52, 68, 7),
                ],
            ),
            (
                "S11",
                self.mc2,
                "2026-08-14",
                [
                    (1, "JBP2", 39, "Aplicação", 60, 60, 22),
                    (2, "EC1", 16, "Eq Carga", 50, 60, 22),
                ],
            ),
            (
                "S12",
                self.mc3,
                "2026-08-17",
                [
                    (1, "DP1", 20, "PDI", None, None, None),
                    (1, "DPD2", 20, "PDI", None, None, None),
                    (1, "DF2", 20, "PDI", None, None, None),
                    (2, "EC1", 20, "Eq Carga", 60, 60, 19),
                ],
            ),
        ]

        for nome_sessao, micro, data_str, itens in sessoes_planilha:
            sessao = Sessao.objects.create(
                microciclo=micro, nome=nome_sessao, data=data_str
            )
            for ordem, codigo, tempo, orientacao, comp, larg, jog in itens:
                AtividadeSessao.objects.create(
                    sessao=sessao,
                    codigo=codigo,
                    nome=f"Atividade {codigo}",
                    tipologia="Confrontos",
                    tipo_ssp="Especial",
                    orientacao=orientacao,
                    ordem=ordem,
                    tempo=tempo,
                    comprimento=comp,
                    largura=larg,
                    numero_jogadores=jog,
                )

    def test_us35_consolida_dimensoes_de_espaco_conforme_planilha_oficial(self):
        self._popular_espacos_planilha_oficial()

        response = self.client.get(f"{self.url}?mes=Ago")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertFalse(data["estado_vazio"])
        self.assertIsNone(data["mensagem"])
        self.assertEqual(data["total_dimensoes_utilizadas"], 4)
        self.assertEqual(data["total_registros"], 27)
        self.assertEqual(data["total_execucoes"], 23)
        self.assertEqual(data["minutos_totais_liquidos"], 558)
        self.assertEqual(data["minutos_totais_brutos"], 637)

        por_dim = {item["dimensao_espaco"]: item for item in data["espacos"]}
        self.assertEqual(por_dim["Grande"]["minutos"], 229)
        self.assertEqual(por_dim["Grande"]["execucoes"], 8)
        self.assertEqual(por_dim["Grande"]["atividades_distintas"], 5)

        self.assertEqual(por_dim["Médio"]["minutos"], 122)
        self.assertEqual(por_dim["Médio"]["execucoes"], 5)
        self.assertEqual(por_dim["Médio"]["atividades_distintas"], 4)

        self.assertEqual(por_dim["Pequeno"]["minutos"], 111)
        self.assertEqual(por_dim["Pequeno"]["execucoes"], 5)
        self.assertEqual(por_dim["Pequeno"]["atividades_distintas"], 3)

        self.assertEqual(por_dim["Não Definido"]["minutos"], 96)
        self.assertEqual(por_dim["Não Definido"]["minutos_brutos"], 175)
        self.assertEqual(por_dim["Não Definido"]["execucoes"], 5)
        self.assertEqual(por_dim["Não Definido"]["registros"], 9)
        self.assertEqual(por_dim["Não Definido"]["atividades_distintas"], 6)

    def test_us35_filtra_por_periodizacao_espaco_e_trata_estado_vazio_rn07(self):
        self._popular_espacos_planilha_oficial()

        # Filtro por espaço Grande
        r_grande = self.client.get(f"{self.url}?espaco=Grande")
        self.assertEqual(r_grande.status_code, status.HTTP_200_OK)
        self.assertEqual(r_grande.json()["total_dimensoes_utilizadas"], 1)
        self.assertEqual(r_grande.json()["minutos_totais_liquidos"], 229)

        # Filtro por ME2 (apenas S12: 20 min Não Definido líquido + 20 min Médio = 40 min)
        r_me2 = self.client.get(f"{self.url}?mesociclo={self.me2.id}")
        self.assertEqual(r_me2.json()["total_dimensoes_utilizadas"], 2)
        self.assertEqual(r_me2.json()["minutos_totais_liquidos"], 40)

        # Filtro sem correspondência -> estado vazio neutro (RN07)
        r_vazio = self.client.get(f"{self.url}?microciclo=99999")
        self.assertEqual(r_vazio.status_code, status.HTTP_200_OK)
        self.assertTrue(r_vazio.json()["estado_vazio"])
        self.assertEqual(r_vazio.json()["mensagem"], MENSAGEM_ESPACO_VAZIO)
        self.assertEqual(r_vazio.json()["minutos_totais_liquidos"], 0)


class InformacoesComportamentosTreinoUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória, sem banco de dados) da US39 / RF39."""

    def _criar_atividade_em_memoria(
        self,
        *,
        atv_id,
        sessao_id,
        ordem,
        codigo,
        nome,
        tipologia="Jogo Setorial",
        tipo_ssp="Dirigido",
        tempo=20,
        comportamentos=None,
    ):
        sessao = Sessao(
            id=sessao_id,
            nome=f"S{sessao_id:02d}",
            data=date(2026, 8, 3),
        )
        sessao.sequencia = sessao_id
        return AtividadeSessao(
            id=atv_id,
            sessao=sessao,
            sessao_id=sessao_id,
            codigo=codigo,
            nome=nome,
            tipologia=tipologia,
            tipo_ssp=tipo_ssp,
            ordem=ordem,
            tempo=tempo,
            comportamentos=comportamentos or [],
        )

    def test_lista_vazia_retorna_estado_neutro_sem_divisao_por_zero(self):
        resultado = calcular_informacoes_comportamentos_treino([], catalogo_nomes={})

        self.assertTrue(resultado["estado_vazio"])
        self.assertEqual(resultado["mensagem"], MENSAGEM_COMPORTAMENTO_VAZIO)
        self.assertEqual(resultado["total_comportamentos_distintos"], 0)
        self.assertEqual(resultado["total_registros"], 0)
        self.assertEqual(resultado["total_registros_com_comportamento"], 0)
        self.assertEqual(resultado["total_registros_sem_comportamento"], 0)
        self.assertEqual(resultado["minutos_totais_comportamentos"], 0)
        self.assertEqual(resultado["minutos_totais_liquidos"], 0)
        self.assertEqual(resultado["comportamentos"], [])
        self.assertEqual(resultado["por_comportamento"], [])

    def test_atividades_sem_comportamento_retornam_estado_vazio_rn05(self):
        atividades = [
            self._criar_atividade_em_memoria(
                atv_id=1,
                sessao_id=1,
                ordem=1,
                codigo="JBP1",
                nome="Escanteio",
                tempo=25,
                comportamentos=[],
            ),
            self._criar_atividade_em_memoria(
                atv_id=2,
                sessao_id=1,
                ordem=2,
                codigo="EC1",
                nome="Complemento",
                tempo=15,
                comportamentos=[],
            ),
        ]

        resultado = calcular_informacoes_comportamentos_treino(
            atividades, catalogo_nomes={}
        )

        self.assertTrue(resultado["estado_vazio"])
        self.assertEqual(resultado["total_registros"], 2)
        self.assertEqual(resultado["total_registros_com_comportamento"], 0)
        self.assertEqual(resultado["total_registros_sem_comportamento"], 2)
        self.assertEqual(resultado["minutos_totais_comportamentos"], 0)
        self.assertEqual(resultado["mensagem"], MENSAGEM_COMPORTAMENTO_VAZIO)

    def test_associacao_multipla_e_consolidacao_sem_duplicar_por_acento_ou_caixa(self):
        atividades = [
            self._criar_atividade_em_memoria(
                atv_id=1,
                sessao_id=1,
                ordem=1,
                codigo="CF1",
                nome="1v1/2v2",
                tempo=20,
                comportamentos=["Contenção", "Cobertura", "contencao"],
            ),
            self._criar_atividade_em_memoria(
                atv_id=2,
                sessao_id=2,
                ordem=1,
                codigo="RD1",
                nome="4v2",
                tempo=15,
                comportamentos=["contencao", "  COBERTURA ", "MantPoss"],
            ),
        ]
        catalogo = {
            "contencao": (10, "Contenção"),
            "cobertura": (11, "Cobertura"),
        }

        resultado = calcular_informacoes_comportamentos_treino(
            atividades, catalogo_nomes=catalogo
        )

        self.assertFalse(resultado["estado_vazio"])
        self.assertIsNone(resultado["mensagem"])
        self.assertEqual(resultado["total_comportamentos_distintos"], 3)
        self.assertEqual(resultado["minutos_totais_comportamentos"], 85)
        self.assertEqual(resultado["minutos_totais_liquidos"], 35)

        por_nome = {item["nome"]: item for item in resultado["comportamentos"]}
        self.assertEqual(
            [item["nome"] for item in resultado["comportamentos"]],
            ["Cobertura", "Contenção", "MantPoss"],
        )
        self.assertEqual(por_nome["Contenção"]["catalogo_id"], 10)
        self.assertEqual(por_nome["Contenção"]["minutos"], 35)
        self.assertEqual(por_nome["Contenção"]["execucoes"], 2)
        self.assertEqual(por_nome["Contenção"]["atividades_distintas"], 2)
        self.assertEqual(por_nome["Contenção"]["sessoes_distintas"], 2)
        self.assertEqual(por_nome["Contenção"]["percentual_tempo"], 41.18)
        self.assertEqual(por_nome["Contenção"]["percentual_tempo_liquido"], 100.0)
        self.assertIsNone(por_nome["MantPoss"]["catalogo_id"])
        self.assertEqual(por_nome["MantPoss"]["minutos"], 15)
        self.assertEqual(por_nome["MantPoss"]["percentual_tempo"], 17.65)
        self.assertEqual(por_nome["MantPoss"]["percentual_tempo_liquido"], 42.86)

    def test_rn03_atividades_simultaneas_evitam_dupla_contagem_no_mesmo_comportamento(self):
        atividades = [
            self._criar_atividade_em_memoria(
                atv_id=1,
                sessao_id=1,
                ordem=1,
                codigo="DF1",
                nome="Finalizacao Grupo A",
                tempo=20,
                comportamentos=["Atacar Espaço", "DefCruz"],
            ),
            self._criar_atividade_em_memoria(
                atv_id=2,
                sessao_id=1,
                ordem=1,
                codigo="DPD1",
                nome="Defesa Grupo B",
                tempo=15,
                comportamentos=["Atacar Espaço", "CoordLinDef"],
            ),
        ]

        resultado = calcular_informacoes_comportamentos_treino(
            atividades, catalogo_nomes={}
        )

        self.assertEqual(resultado["total_execucoes_com_comportamento"], 1)
        self.assertEqual(resultado["minutos_totais_liquidos"], 20)
        self.assertEqual(resultado["minutos_totais_comportamentos"], 55)

        por_nome = {item["nome"]: item for item in resultado["comportamentos"]}
        self.assertEqual(por_nome["Atacar Espaço"]["minutos"], 20)
        self.assertEqual(por_nome["Atacar Espaço"]["minutos_brutos"], 35)
        self.assertEqual(por_nome["Atacar Espaço"]["execucoes"], 1)
        self.assertEqual(por_nome["Atacar Espaço"]["registros"], 2)
        self.assertEqual(por_nome["DefCruz"]["minutos"], 20)
        self.assertEqual(por_nome["CoordLinDef"]["minutos"], 15)

    def test_filtro_explicito_por_comportamento_isola_somente_o_selecionado(self):
        atividades = [
            self._criar_atividade_em_memoria(
                atv_id=1,
                sessao_id=1,
                ordem=1,
                codigo="CF1",
                nome="1v1/2v2",
                tempo=29,
                comportamentos=["Cobertura", "Contenção"],
            ),
        ]

        resultado = calcular_informacoes_comportamentos_treino(
            atividades,
            comportamento_filtro="contencao",
            catalogo_nomes={},
        )

        self.assertFalse(resultado["estado_vazio"])
        self.assertEqual(resultado["total_comportamentos_distintos"], 1)
        self.assertEqual(resultado["comportamentos"][0]["nome"], "Contenção")
        self.assertEqual(resultado["comportamentos"][0]["minutos"], 29)
        self.assertEqual(resultado["comportamentos"][0]["percentual_tempo"], 100.0)

    def test_serializador_us39_mantem_contrato_completo(self):
        atividades = [
            self._criar_atividade_em_memoria(
                atv_id=1,
                sessao_id=1,
                ordem=1,
                codigo="JC1",
                nome="RecPosPerd",
                tempo=20,
                comportamentos=["RecPosPerd"],
            ),
        ]
        dados = calcular_informacoes_comportamentos_treino(
            atividades,
            catalogo_nomes={"recposperd": (7, "RecPosPerd")},
        )

        payload = InformacoesComportamentosTreinoSerializer(dados).data
        self.assertEqual(payload["total_comportamentos_distintos"], 1)
        self.assertEqual(payload["comportamentos"], payload["por_comportamento"])
        item = payload["comportamentos"][0]
        self.assertEqual(item["id"], "comportamento-recposperd")
        self.assertEqual(item["catalogo_id"], 7)
        self.assertEqual(item["codigo"], "RecPosPerd")
        self.assertEqual(item["comportamento"], "RecPosPerd")
        self.assertEqual(item["nome"], "RecPosPerd")
        self.assertEqual(item["rotulo"], "RecPosPerd")
        self.assertEqual(item["minutos"], 20)
        self.assertEqual(item["percentual_tempo"], 100.0)


class InformacoesComportamentosTreinoApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes automatizados da US39 / RF39 com dados da planilha oficial (05_Comportamentos)."""

    url = "/api/treinos/comportamentos-treino/"

    def setUp(self):
        super().setUp()
        self.macro = Macrociclo.objects.create(
            nome="2026",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 12, 31),
        )
        self.me1 = Mesociclo.objects.create(
            macrociclo=self.macro,
            nome="ME1",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 8, 16),
        )
        self.me2 = Mesociclo.objects.create(
            macrociclo=self.macro,
            nome="ME2",
            data_inicio=date(2026, 8, 17),
            data_termino=date(2026, 8, 31),
        )
        self.mc1 = Microciclo.objects.create(
            mesociclo=self.me1,
            nome="MC1",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 8, 9),
        )
        self.mc2 = Microciclo.objects.create(
            mesociclo=self.me1,
            nome="MC2",
            data_inicio=date(2026, 8, 10),
            data_termino=date(2026, 8, 16),
        )
        self.mc3 = Microciclo.objects.create(
            mesociclo=self.me2,
            nome="MC3",
            data_inicio=date(2026, 8, 17),
            data_termino=date(2026, 8, 23),
        )

    def _popular_planilha_oficial(self):
        self.cat_recposperd = ComportamentoTatico.objects.create(nome="RecPosPerd")
        self.cat_contencao = ComportamentoTatico.objects.create(nome="Contenção")

        self.s01 = Sessao.objects.create(
            microciclo=self.mc1, nome="S01", data=date(2026, 8, 3)
        )
        self.s02 = Sessao.objects.create(
            microciclo=self.mc1, nome="S02", data=date(2026, 8, 4)
        )
        self.s03 = Sessao.objects.create(
            microciclo=self.mc1, nome="S03", data=date(2026, 8, 5)
        )
        self.s04 = Sessao.objects.create(
            microciclo=self.mc1, nome="S04", data=date(2026, 8, 6)
        )
        self.s05 = Sessao.objects.create(
            microciclo=self.mc1, nome="S05", data=date(2026, 8, 7)
        )
        self.s08 = Sessao.objects.create(
            microciclo=self.mc2, nome="S08", data=date(2026, 8, 11)
        )
        self.s09 = Sessao.objects.create(
            microciclo=self.mc2, nome="S09", data=date(2026, 8, 12)
        )
        self.s10 = Sessao.objects.create(
            microciclo=self.mc2, nome="S10", data=date(2026, 8, 13)
        )
        self.s11 = Sessao.objects.create(
            microciclo=self.mc2, nome="S11", data=date(2026, 8, 14)
        )
        self.s12 = Sessao.objects.create(
            microciclo=self.mc3, nome="S12", data=date(2026, 8, 17)
        )

        # 27 atividades da planilha oficial (01_Sessoes + 05_Comportamentos)
        registros = [
            (self.s01, 1, "CF1", "1v1/2v2", "CF", "Especial", 29, ["Cobertura", "Contenção"]),
            (self.s01, 2, "JC1", "RecPosPerd", "JC", "Dirigido", 20, ["RecPosPerd"]),
            (self.s02, 1, "DP1", "DomOrien", "DP", "Especial", 23, []),
            (self.s02, 2, "JP1", "MantPoss", "JP", "Dirigido", 23, ["MantPoss", "RecPosPerd"]),
            (self.s02, 3, "JC2", "AtqGol", "JC", "Dirigido", 27, ["RecPosPerd", "Atq o Gol/AO"]),
            (
                self.s03,
                1,
                "RD1",
                "4v2",
                "RD",
                "Especial",
                16,
                ["Cobertura", "Contenção", "MantPoss", "Quebrar Linha"],
            ),
            (self.s03, 2, "JS1", "Const", "JS", "Dirigido", 22, ["JogoEntrelinhas"]),
            (self.s03, 3, "CD1", "2T", "CD", "Competitivo", 28, ["Balanço Def", "Amplitude"]),
            (self.s04, 1, "DF1", "Zon3", "DF", "Especial", 18, ["Atacar Espaço"]),
            (self.s04, 1, "DPD1", "Cruz", "DPD", "Especial", 18, ["CoordLinDef", "DefCruz"]),
            (self.s04, 2, "JBP1", "Escanteio", "JBP", "Competitivo", 29, []),
            (self.s05, 1, "SIT1", "CAeAR", "SIT", "Dirigido", 20, ["Atq o Gol/CAeAR"]),
            (self.s05, 2, "JS2", "CriFin", "JS", "Dirigido", 45, ["Atq o Gol/AO", "RecPosPerd"]),
            (
                self.s08,
                1,
                "RD1",
                "4v2",
                "RD",
                "Especial",
                14,
                ["Cobertura", "Contenção", "MantPoss", "Quebrar Linha"],
            ),
            (self.s08, 2, "JP1", "MantPoss", "JP", "Dirigido", 29, ["RecPosPerd", "MantPoss"]),
            (self.s09, 1, "DP2", "Passe", "DP", "Especial", 14, []),
            (self.s09, 2, "JS1", "Const", "JS", "Dirigido", 28, ["JogoEntrelinhas"]),
            (
                self.s09,
                3,
                "CD1",
                "2T",
                "CD",
                "Competitivo",
                33,
                ["Balanço Def", "Abrir o Campo"],
            ),
            (self.s10, 1, "DF1", "Zon3", "DF", "Especial", 21, ["Atacar Espaço"]),
            (self.s10, 1, "DPD1", "Cruz", "DPD", "Especial", 21, ["CoordLinDef", "DefCruz"]),
            (self.s10, 2, "SIT1", "CAeAR", "SIT", "Dirigido", 24, ["Atq o Gol/CAeAR"]),
            (self.s11, 1, "JBP2", "Faltas", "JBP", "Competitivo", 39, []),
            (self.s11, 2, "EC1", "EqCarga", "JC", "Competitivo", 16, []),
            (self.s12, 1, "DP1", "DomOrien", "DP", "Especial", 20, []),
            (self.s12, 1, "DPD2", "Prof", "DPD", "Especial", 20, ["ContrProf", "DefCruz"]),
            (self.s12, 1, "DF2", "Area", "DF", "Especial", 20, ["Atacar Espaço", "Pisar Área"]),
            (self.s12, 2, "EC1", "EqCarga", "JC", "Competitivo", 20, []),
        ]

        for sessao, ordem, codigo, nome, tip, ssp, tempo, comps in registros:
            AtividadeSessao.objects.create(
                sessao=sessao,
                ordem=ordem,
                codigo=codigo,
                nome=nome,
                tipologia=tip,
                tipo_ssp=ssp,
                tempo=tempo,
                comportamentos=comps,
            )

    def test_us39_estado_vazio_sem_atividades_cadastradas(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertTrue(body["estado_vazio"])
        self.assertEqual(body["mensagem"], MENSAGEM_COMPORTAMENTO_VAZIO)
        self.assertEqual(body["total_comportamentos_distintos"], 0)
        self.assertEqual(body["minutos_totais_comportamentos"], 0)
        self.assertEqual(body["comportamentos"], [])
        self.assertEqual(body["por_comportamento"], [])

    def test_us39_consolidacao_completa_planilha_oficial(self):
        self._popular_planilha_oficial()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertFalse(body["estado_vazio"])
        self.assertIsNone(body["mensagem"])
        self.assertEqual(body["total_comportamentos_distintos"], 16)
        self.assertEqual(body["total_registros"], 27)
        self.assertEqual(body["total_registros_com_comportamento"], 20)
        self.assertEqual(body["total_registros_sem_comportamento"], 7)
        self.assertEqual(body["total_execucoes_com_comportamento"], 17)
        self.assertEqual(body["minutos_totais_comportamentos"], 859)
        self.assertEqual(body["minutos_totais_liquidos"], 417)
        self.assertEqual(body["comportamentos"], body["por_comportamento"])

        por_nome = {item["nome"]: item for item in body["comportamentos"]}
        self.assertEqual(body["comportamentos"][0]["nome"], "RecPosPerd")
        self.assertEqual(por_nome["RecPosPerd"]["minutos"], 144)
        self.assertEqual(por_nome["RecPosPerd"]["execucoes"], 5)
        self.assertEqual(por_nome["RecPosPerd"]["catalogo_id"], self.cat_recposperd.id)
        self.assertEqual(por_nome["MantPoss"]["minutos"], 82)
        self.assertEqual(por_nome["MantPoss"]["execucoes"], 4)
        self.assertEqual(por_nome["Atq o Gol/AO"]["minutos"], 72)
        self.assertEqual(por_nome["Balanço Def"]["minutos"], 61)
        self.assertEqual(por_nome["Contenção"]["minutos"], 59)
        self.assertEqual(por_nome["Contenção"]["execucoes"], 3)
        self.assertEqual(por_nome["Contenção"]["catalogo_id"], self.cat_contencao.id)
        self.assertEqual(por_nome["JogoEntrelinhas"]["minutos"], 50)
        self.assertEqual(por_nome["Pisar Área"]["minutos"], 20)

    def test_us39_filtros_periodizacao_e_sessao_sem_comportamento_rn05(self):
        self._popular_planilha_oficial()

        # ME2 (S12): 2 atividades simultâneas com comportamento (20 min) + 2 sem comportamento
        r_me2 = self.client.get(f"{self.url}?mesociclo={self.me2.id}")
        self.assertEqual(r_me2.status_code, status.HTTP_200_OK)
        body_me2 = r_me2.json()
        self.assertFalse(body_me2["estado_vazio"])
        self.assertEqual(body_me2["total_comportamentos_distintos"], 4)
        self.assertEqual(body_me2["total_registros"], 4)
        self.assertEqual(body_me2["total_registros_com_comportamento"], 2)
        self.assertEqual(body_me2["total_registros_sem_comportamento"], 2)
        self.assertEqual(body_me2["total_execucoes_com_comportamento"], 1)
        self.assertEqual(body_me2["minutos_totais_comportamentos"], 80)
        self.assertEqual(body_me2["minutos_totais_liquidos"], 20)

        # S11: possui 2 atividades (JBP2 e EC1), mas nenhuma com comportamento -> estado vazio
        r_s11 = self.client.get(f"{self.url}?sessao={self.s11.id}")
        self.assertEqual(r_s11.status_code, status.HTTP_200_OK)
        body_s11 = r_s11.json()
        self.assertTrue(body_s11["estado_vazio"])
        self.assertEqual(body_s11["total_registros"], 2)
        self.assertEqual(body_s11["total_registros_com_comportamento"], 0)
        self.assertEqual(body_s11["total_registros_sem_comportamento"], 2)
        self.assertEqual(body_s11["minutos_totais_comportamentos"], 0)
        self.assertEqual(body_s11["mensagem"], MENSAGEM_COMPORTAMENTO_VAZIO)

        # Filtro por data única (S04: DF1 18 + DPD1 18 simultâneas na ordem 1 + JBP1 sem comp.)
        r_data = self.client.get(
            f"{self.url}?data_inicio=2026-08-06&data_termino=2026-08-06"
        )
        self.assertEqual(r_data.status_code, status.HTTP_200_OK)
        body_data = r_data.json()
        self.assertEqual(body_data["total_comportamentos_distintos"], 3)
        self.assertEqual(body_data["minutos_totais_comportamentos"], 54)
        self.assertEqual(body_data["minutos_totais_liquidos"], 18)
        self.assertEqual(body_data["total_execucoes_com_comportamento"], 1)

        # Filtro por mês textual e numérico
        r_mes = self.client.get(f"{self.url}?mes=agosto")
        self.assertEqual(r_mes.json()["minutos_totais_comportamentos"], 859)

    def test_us39_filtro_por_comportamento_nome_acento_e_id_catalogo(self):
        self._popular_planilha_oficial()

        # Filtro por nome sem acento / minúsculas
        r_nome = self.client.get(f"{self.url}?comportamento=contencao")
        self.assertEqual(r_nome.status_code, status.HTTP_200_OK)
        body_nome = r_nome.json()
        self.assertFalse(body_nome["estado_vazio"])
        self.assertEqual(body_nome["total_comportamentos_distintos"], 1)
        self.assertEqual(body_nome["comportamentos"][0]["nome"], "Contenção")
        self.assertEqual(body_nome["comportamentos"][0]["minutos"], 59)
        self.assertEqual(body_nome["comportamentos"][0]["execucoes"], 3)
        self.assertEqual(body_nome["comportamentos"][0]["percentual_tempo"], 100.0)

        # Filtro por ID do catálogo ComportamentoTatico
        r_id = self.client.get(f"{self.url}?comportamento={self.cat_recposperd.id}")
        self.assertEqual(r_id.status_code, status.HTTP_200_OK)
        body_id = r_id.json()
        self.assertEqual(body_id["total_comportamentos_distintos"], 1)
        self.assertEqual(body_id["comportamentos"][0]["nome"], "RecPosPerd")
        self.assertEqual(body_id["comportamentos"][0]["minutos"], 144)
        self.assertEqual(body_id["comportamentos"][0]["execucoes"], 5)

        # Alias principio_tatico
        r_alias = self.client.get(f"{self.url}?principio_tatico=pisar area")
        self.assertEqual(r_alias.status_code, status.HTTP_200_OK)
        self.assertEqual(r_alias.json()["comportamentos"][0]["nome"], "Pisar Área")
        self.assertEqual(r_alias.json()["comportamentos"][0]["minutos"], 20)

        # Integração do mesmo filtro na listagem de atividades da sessão e na US24
        r_sessoes = self.client.get("/api/treinos/atividades-sessao/?comportamento=contencao")
        self.assertEqual(r_sessoes.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r_sessoes.json()), 3)

        r_us24 = self.client.get("/api/treinos/atividades-treino/?comportamento=RecPosPerd")
        self.assertEqual(r_us24.status_code, status.HTTP_200_OK)
        self.assertEqual(r_us24.json()["total_registros"], 5)

    def test_us39_filtros_invalidos_retornam_estado_vazio_seguro_rn07(self):
        self._popular_planilha_oficial()

        consultas_invalidas = [
            f"{self.url}?microciclo=abc",
            f"{self.url}?mes=13",
            f"{self.url}?data_inicio=data-invalida",
            f"{self.url}?comportamento=999999",
            f"{self.url}?comportamento=ComportamentoInexistente",
        ]
        for consulta in consultas_invalidas:
            response = self.client.get(consulta)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            body = response.json()
            self.assertTrue(body["estado_vazio"])
            self.assertEqual(body["minutos_totais_comportamentos"], 0)
            self.assertEqual(body["comportamentos"], [])
            self.assertEqual(body["mensagem"], MENSAGEM_COMPORTAMENTO_VAZIO)
