"""Testes unitários e de API da US23 / RF23 (Reutilizar atividade cadastrada na biblioteca)."""

from datetime import date
from unittest.mock import PropertyMock, patch

from django.test import SimpleTestCase
from rest_framework import status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.test import APITestCase

from apps.ciclos.models import Macrociclo, Mesociclo, Microciclo
from apps.usuarios.test_utils import UsuarioAprovadoMixin

from .models import (
    AtividadeBiblioteca,
    AtividadeSessao,
    Sessao,
    calcular_indicadores_treino,
    identificador_atividade_distinta,
)
from .serializers import AtividadeSessaoSerializer


class ReutilizarAtividadeBibliotecaUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US23 / RF23 (Reutilizar atividade da biblioteca)."""

    def _sessao_em_memoria(self):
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
            id=200,
            microciclo=micro,
            sequencia=1,
            nome="Sessão 01 - Tática",
            data=date(2026, 3, 2),
        )

    def _biblioteca_jc1_em_memoria(self):
        bib = AtividadeBiblioteca(
            id=10,
            codigo="JC1",
            nome="RecPosPerd",
            tipologia="Jogo Condicionante",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            comprimento=50.0,
            largura=50.0,
            numero_jogadores=18,
            momentos_jogo=["Trans Of", "Trans Def"],
            fases_jogo=["1ª Construção", "Criação"],
            comportamentos=["Reação Pós-Perda", "Amplitude"],
            atributos_tecnicos=["Passe Vertical"],
        )
        bib.clean()
        return bib

    def _biblioteca_cf1_em_memoria(self):
        bib = AtividadeBiblioteca(
            id=11,
            codigo="CF1",
            nome="G2XG",
            tipologia="Confrontos",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            comprimento=24.0,
            largura=25.0,
            numero_jogadores=6,
            momentos_jogo=["Ataque", "Defesa"],
            fases_jogo=["Finalização"],
            comportamentos=["Finalização"],
            atributos_tecnicos=["Chute"],
        )
        bib.clean()
        return bib

    def test_us23_unitario_cenario1_popula_campos_descritivos_e_metricos_automaticamente(self):
        """Cenário 1: Importação da biblioteca popula automaticamente todos os campos inerentes."""
        sessao = self._sessao_em_memoria()
        bib = self._biblioteca_jc1_em_memoria()

        validado = AtividadeSessaoSerializer().validate(
            {
                "sessao": sessao,
                "atividade_biblioteca": bib,
                "ordem": 1,
                "tempo": 20,
            }
        )

        self.assertEqual(validado["codigo"], "JC1")
        self.assertEqual(validado["nome"], "RecPosPerd")
        self.assertEqual(validado["tipologia"], "Jogo Condicionante")
        self.assertEqual(validado["tipo_ssp"], "Especial")
        self.assertEqual(validado["orientacao"], "Aquisição")
        self.assertEqual(validado["comprimento"], 50.0)
        self.assertEqual(validado["largura"], 50.0)
        self.assertEqual(validado["numero_jogadores"], 18)
        self.assertEqual(validado["momentos_jogo"], ["Trans Of", "Trans Def"])
        self.assertEqual(validado["fases_jogo"], ["1ª Construção", "Criação"])
        self.assertEqual(validado["comportamentos"], ["Reação Pós-Perda", "Amplitude"])
        self.assertEqual(validado["atributos_tecnicos"], ["Passe Vertical"])

        # Listas copiadas devem ser instâncias independentes da biblioteca matriz
        self.assertIsNot(validado["comportamentos"], bib.comportamentos)
        self.assertIsNot(validado["momentos_jogo"], bib.momentos_jogo)

        atv_sessao = AtividadeSessao(**validado)
        atv_sessao.clean()
        self.assertAlmostEqual(atv_sessao.area_por_jogador, 50 * 50 / 18)
        self.assertEqual(atv_sessao.dimensao_espaco, "Médio")
        self.assertEqual(atv_sessao.atividade_ssp, "JC | RecPosPerd")

    def test_us23_unitario_cenario1_popula_atividade_pdi_com_espaco_nao_definido(self):
        """Cenário 1 / RN01 e RN02: Importação de atividade PDI mantém espaço Não Definido."""
        sessao = self._sessao_em_memoria()
        bib_pdi = AtividadeBiblioteca(
            id=12,
            codigo="DP1",
            nome="DomOrien | Var1",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            momentos_jogo=["Ataque"],
            fases_jogo=["1ª Construção"],
            atributos_tecnicos=["DomOrient", "Passe Curto"],
        )
        bib_pdi.clean()

        validado = AtividadeSessaoSerializer().validate(
            {
                "sessao": sessao,
                "atividade_biblioteca": bib_pdi,
                "ordem": 1,
                "tempo": 12,
            }
        )
        atv = AtividadeSessao(**validado)
        atv.clean()

        self.assertEqual(atv.codigo, "DP1")
        self.assertEqual(atv.orientacao, "PDI")
        self.assertIsNone(atv.comprimento)
        self.assertIsNone(atv.largura)
        self.assertIsNone(atv.numero_jogadores)
        self.assertIsNone(atv.area_por_jogador)
        self.assertEqual(atv.dimensao_espaco, "Não Definido")
        self.assertEqual(atv.atributos_tecnicos, ["DomOrient", "Passe Curto"])

    def test_us23_unitario_cenario2_rn01_rn02_ajustes_locais_nao_alteram_matriz_biblioteca(self):
        """Cenário 2 / RN01 e RN02: Ajustes locais recalculam instância sem alterar biblioteca."""
        sessao = self._sessao_em_memoria()
        bib = self._biblioteca_cf1_em_memoria()
        self.assertAlmostEqual(bib.area_por_jogador, 100.0)
        self.assertEqual(bib.dimensao_espaco, "Pequeno")

        # Ajuste fino já no ato da importação (numero_jogadores: 6 -> 4 => 150.0 / Médio)
        validado = AtividadeSessaoSerializer().validate(
            {
                "sessao": sessao,
                "atividade_biblioteca": bib,
                "nome": "G2XG (Treino do Dia)",
                "ordem": 2,
                "tempo": 18,
                "numero_jogadores": 4,
            }
        )
        atv = AtividadeSessao(id=50, **validado)
        atv.clean()
        self.assertEqual(atv.nome, "G2XG (Treino do Dia)")
        self.assertAlmostEqual(atv.area_por_jogador, 150.0)
        self.assertEqual(atv.dimensao_espaco, "Médio")

        # Edição posterior na instância da sessão (52 x 60 / 12 = 260.0 / Grande)
        editado = AtividadeSessaoSerializer(instance=atv).validate(
            {
                "comprimento": 52.0,
                "largura": 60.0,
                "numero_jogadores": 12,
                "comportamentos": ["Amplitude"],
            }
        )
        for campo, valor in editado.items():
            setattr(atv, campo, valor)
        atv.clean()
        self.assertAlmostEqual(atv.area_por_jogador, 260.0)
        self.assertEqual(atv.dimensao_espaco, "Grande")
        self.assertEqual(atv.comportamentos, ["Amplitude"])

        # Matriz original da biblioteca permanece 100% intacta
        self.assertEqual(bib.nome, "G2XG")
        self.assertEqual(bib.comprimento, 24.0)
        self.assertEqual(bib.largura, 25.0)
        self.assertEqual(bib.numero_jogadores, 6)
        self.assertAlmostEqual(bib.area_por_jogador, 100.0)
        self.assertEqual(bib.dimensao_espaco, "Pequeno")
        self.assertEqual(bib.comportamentos, ["Finalização"])

    def test_us23_unitario_cenario2_edicao_nao_sobrescreve_campos_locais_com_biblioteca(self):
        """Cenário 2: Editar atividade já importada preserva seus valores locais customizados."""
        sessao = self._sessao_em_memoria()
        bib = self._biblioteca_cf1_em_memoria()
        atv = AtividadeSessao(
            id=51,
            sessao=sessao,
            atividade_biblioteca=bib,
            codigo="CF1",
            nome="G2XG Customizado",
            tipologia="Confrontos",
            tipo_ssp="Competitivo",
            orientacao="Aplicação",
            ordem=1,
            tempo=20,
            comprimento=30.0,
            largura=30.0,
            numero_jogadores=6,
            comportamentos=["Pressão Alta"],
        )
        atv.clean()

        validado = AtividadeSessaoSerializer(instance=atv).validate(
            {
                "atividade_biblioteca": bib,
                "tempo": 25,
            }
        )
        self.assertEqual(validado["tempo"], 25)
        self.assertNotIn("nome", validado)
        self.assertNotIn("comportamentos", validado)

    def test_us23_unitario_rn01_rejeita_ajuste_fino_com_medidas_invalidas_na_importacao(self):
        """RN01: Rejeita importação com override de dimensões <= 0 ou medidas parciais."""
        sessao = self._sessao_em_memoria()
        bib = self._biblioteca_cf1_em_memoria()

        for campo_erro, override in (
            ("comprimento", {"comprimento": 0}),
            ("largura", {"largura": -5}),
            ("numero_jogadores", {"numero_jogadores": 0}),
        ):
            with self.subTest(campo=campo_erro):
                with self.assertRaises(DRFValidationError) as ctx:
                    AtividadeSessaoSerializer().validate(
                        {
                            "sessao": sessao,
                            "atividade_biblioteca": bib,
                            "ordem": 1,
                            "tempo": 15,
                            **override,
                        }
                    )
                self.assertIn(campo_erro, ctx.exception.detail)

        bib_sem_medidas = AtividadeBiblioteca(
            id=13,
            codigo="RD1",
            nome="Rondo Base",
            tipologia="Rondo",
            tipo_ssp="Especial",
        )
        with self.assertRaises(DRFValidationError) as ctx_parcial:
            AtividadeSessaoSerializer().validate(
                {
                    "sessao": sessao,
                    "atividade_biblioteca": bib_sem_medidas,
                    "ordem": 1,
                    "tempo": 15,
                    "comprimento": 20,
                }
            )
        self.assertIn("dimensao_espaco", ctx_parcial.exception.detail)

    def test_us23_unitario_rnf04_atividade_importada_integra_indicadores_de_treino(self):
        """RNF04: Atividade importada da biblioteca alimenta os indicadores globais."""
        sessao = self._sessao_em_memoria()
        bib = self._biblioteca_jc1_em_memoria()

        validado = AtividadeSessaoSerializer().validate(
            {
                "sessao": sessao,
                "atividade_biblioteca": bib,
                "ordem": 1,
                "tempo": 20,
            }
        )
        atv = AtividadeSessao(id=60, **validado)
        atv.clean()

        self.assertEqual(identificador_atividade_distinta(atv), ("codigo", "JC1"))

        with patch.object(Sessao, "atividades", new_callable=PropertyMock) as mock_atividades:
            mock_atividades.return_value.all.return_value = [atv]
            indicadores = calcular_indicadores_treino([sessao])

        self.assertFalse(indicadores["estado_vazio"])
        self.assertEqual(indicadores["numero_sessoes"], 1)
        self.assertEqual(indicadores["minutos_totais"], 20)
        self.assertEqual(indicadores["numero_execucoes"], 1)
        self.assertEqual(indicadores["atividades_distintas"], 1)


class ReutilizarAtividadeBibliotecaApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes de API complementares da US23 / RF23 (Reutilizar atividade da biblioteca)."""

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
            nome="Sessão 01 - Tática",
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
            atributos_tecnicos=["Chute"],
        )

    def test_us23_api_cenario1_importa_populando_todos_os_campos_automaticamente(self):
        """Cenário 1 (API): Importar atividade da biblioteca preenche todos os dados."""
        response = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "atividade_biblioteca": self.bib_cf1.id,
                "ordem": 1,
                "tempo": 18,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = response.json()
        self.assertEqual(data["atividade_biblioteca"], self.bib_cf1.id)
        self.assertEqual(data["codigo"], "CF1")
        self.assertEqual(data["nome"], "G2XG")
        self.assertEqual(data["atividade_ssp"], "CF | G2XG")
        self.assertEqual(data["tipologia"], "Confrontos")
        self.assertEqual(data["tipo_ssp"], "Especial")
        self.assertEqual(data["orientacao"], "Aquisição")
        self.assertEqual(data["comprimento"], 24.0)
        self.assertEqual(data["largura"], 25.0)
        self.assertEqual(data["numero_jogadores"], 6)
        self.assertAlmostEqual(data["area_por_jogador"], 100.0)
        self.assertEqual(data["dimensao_espaco"], "Pequeno")
        self.assertEqual(data["momentos_jogo"], ["Ataque", "Defesa"])
        self.assertEqual(data["fases_jogo"], ["Finalização"])
        self.assertEqual(data["comportamentos"], ["Finalização", "Proteção Baliza"])
        self.assertEqual(data["atributos_tecnicos"], ["Chute"])

    def test_us23_api_cenario2_rn01_rn02_ajustes_locais_nao_alteram_biblioteca(self):
        """Cenário 2 / RN01 e RN02 (API): Ajustar na importação e edição preserva matriz."""
        post_resp = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "atividade_biblioteca": self.bib_cf1.id,
                "ordem": 1,
                "tempo": 20,
                "numero_jogadores": 4,
            },
            format="json",
        )
        self.assertEqual(post_resp.status_code, status.HTTP_201_CREATED)
        atv_id = post_resp.json()["id"]
        self.assertAlmostEqual(post_resp.json()["area_por_jogador"], 150.0)
        self.assertEqual(post_resp.json()["dimensao_espaco"], "Médio")

        patch_resp = self.client.patch(
            f"{self.list_url}{atv_id}/",
            {
                "nome": "G2XG Espaço Amplo",
                "comprimento": 52,
                "largura": 60,
                "numero_jogadores": 12,
                "comportamentos": ["Amplitude"],
            },
            format="json",
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(patch_resp.json()["area_por_jogador"], 260.0)
        self.assertEqual(patch_resp.json()["dimensao_espaco"], "Grande")

        bib_resp = self.client.get(f"/api/treinos/biblioteca/{self.bib_cf1.id}/")
        self.assertEqual(bib_resp.status_code, status.HTTP_200_OK)
        bib_data = bib_resp.json()
        self.assertEqual(bib_data["nome"], "G2XG")
        self.assertEqual(bib_data["comprimento"], 24.0)
        self.assertEqual(bib_data["largura"], 25.0)
        self.assertEqual(bib_data["numero_jogadores"], 6)
        self.assertAlmostEqual(bib_data["area_por_jogador"], 100.0)
        self.assertEqual(bib_data["dimensao_espaco"], "Pequeno")
        self.assertEqual(bib_data["comportamentos"], ["Finalização", "Proteção Baliza"])

    def test_us23_api_rnf04_importacao_alimenta_indicadores_e_graficos_imediatamente(self):
        """RNF04 (API): Atividade importada integra-se imediatamente aos indicadores."""
        post_resp = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "atividade_biblioteca": self.bib_cf1.id,
                "ordem": 1,
                "tempo": 20,
            },
            format="json",
        )
        self.assertEqual(post_resp.status_code, status.HTTP_201_CREATED)

        ind_resp = self.client.get("/api/treinos/indicadores/")
        self.assertEqual(ind_resp.status_code, status.HTTP_200_OK)
        ind = ind_resp.json()
        self.assertFalse(ind["estado_vazio"])
        self.assertEqual(ind["numero_sessoes"], 1)
        self.assertEqual(ind["minutos_totais"], 20)
        self.assertEqual(ind["numero_execucoes"], 1)
        self.assertEqual(ind["atividades_distintas"], 1)

        atv_resp = self.client.get("/api/treinos/atividades-treino/")
        self.assertEqual(atv_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(atv_resp.json()["atividades"][0]["codigo"], "CF1")

    def test_us23_api_rejeita_biblioteca_inexistente_ou_ajustes_invalidos(self):
        """Valida rejeição de biblioteca inexistente e parâmetros inválidos na importação."""
        casos = [
            (
                "atividade_biblioteca",
                {
                    "sessao": self.sessao.id,
                    "atividade_biblioteca": 999999,
                    "ordem": 1,
                    "tempo": 15,
                },
            ),
            (
                "tempo",
                {
                    "sessao": self.sessao.id,
                    "atividade_biblioteca": self.bib_cf1.id,
                    "ordem": 1,
                    "tempo": 0,
                },
            ),
            (
                "comprimento",
                {
                    "sessao": self.sessao.id,
                    "atividade_biblioteca": self.bib_cf1.id,
                    "ordem": 1,
                    "tempo": 15,
                    "comprimento": 0,
                },
            ),
        ]
        for campo_erro, payload in casos:
            with self.subTest(campo=campo_erro):
                resp = self.client.post(self.list_url, payload, format="json")
                self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(campo_erro, resp.json())

        self.assertEqual(AtividadeSessao.objects.count(), 0)
