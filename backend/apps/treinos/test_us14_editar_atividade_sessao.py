"""Testes unitários e de API da US14 / RF14 (Editar atividade da sessão)."""

from datetime import date
from unittest.mock import PropertyMock, patch

from django.core.exceptions import ValidationError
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
    calcular_informacoes_atividades_treino,
)
from .serializers import AtividadeSessaoSerializer


class AtividadeSessaoEdicaoUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US14 / RF14 (Editar atividade da sessão)."""

    def _sessao_em_memoria(self, sessao_id=200, nome="Sessão 01"):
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
            sequencia=1,
            nome=nome,
            data=date(2026, 3, 2),
        )

    def _atividade_em_memoria(self, sessao=None, **overrides):
        dados = {
            "id": 10,
            "sessao": sessao or self._sessao_em_memoria(),
            "codigo": "JP1",
            "nome": "Posse 6x6",
            "tipologia": "Jogo de Posse",
            "tipo_ssp": "Especial",
            "orientacao": "Aquisição",
            "ordem": 1,
            "tempo": 20,
            "comprimento": 24,
            "largura": 25,
            "numero_jogadores": 6,
            "momentos_jogo": ["Ataque"],
            "fases_jogo": ["Criação"],
            "comportamentos": ["Amplitude"],
            "atributos_tecnicos": ["Passe"],
        }
        dados.update(overrides)
        atividade = AtividadeSessao(**dados)
        atividade.clean()
        return atividade

    def test_us14_unitario_cenario1_rn01_rn02_recalcula_area_e_reclassifica_dimensao(self):
        """Cenário 1 / RN01 e RN02: Editar dimensões ou jogadores recalcula área e espaço."""
        atividade = self._atividade_em_memoria()
        self.assertAlmostEqual(atividade.area_por_jogador, 100.0)
        self.assertEqual(atividade.dimensao_espaco, "Pequeno")

        transicoes = [
            ("numero_jogadores -> Médio", {"numero_jogadores": 4}, 150.0, "Médio"),
            ("comprimento/largura -> Grande", {"comprimento": 52, "largura": 60}, 780.0, "Grande"),
            (
                "limite superior Médio",
                {"comprimento": 40, "largura": 40, "numero_jogadores": 8},
                200.0,
                "Médio",
            ),
            (
                "retorno para Pequeno",
                {"comprimento": 20, "largura": 20, "numero_jogadores": 8},
                50.0,
                "Pequeno",
            ),
        ]
        for descricao, alteracoes, area_esperada, dimensao_esperada in transicoes:
            with self.subTest(transicao=descricao):
                for campo, valor in alteracoes.items():
                    setattr(atividade, campo, valor)
                atividade.clean()
                self.assertAlmostEqual(atividade.area_por_jogador, area_esperada)
                self.assertEqual(atividade.dimensao_espaco, dimensao_esperada)

    def test_us14_unitario_cenario1_rn01_rn02_transicao_pdi_e_remocao_de_medidas(self):
        """Cenário 1 / RN01 e RN02: Mudar para PDI ou limpar medidas redefine Não Definido."""
        atividade = self._atividade_em_memoria()
        self.assertEqual(atividade.dimensao_espaco, "Pequeno")

        # Transição para PDI no serializer e no modelo zera medidas
        serializer = AtividadeSessaoSerializer(instance=atividade)
        validado_pdi = serializer.validate({"orientacao": "PDI"})
        self.assertIsNone(validado_pdi["comprimento"])
        self.assertIsNone(validado_pdi["largura"])
        self.assertIsNone(validado_pdi["numero_jogadores"])

        atividade.orientacao = "PDI"
        atividade.clean()
        self.assertIsNone(atividade.comprimento)
        self.assertIsNone(atividade.largura)
        self.assertIsNone(atividade.numero_jogadores)
        self.assertIsNone(atividade.area_por_jogador)
        self.assertEqual(atividade.dimensao_espaco, "Não Definido")

        # Retorno de PDI para Aquisição com novas medidas recalcula área e dimensão
        atividade.orientacao = "Aquisição"
        atividade.comprimento = 45
        atividade.largura = 40
        atividade.numero_jogadores = 12
        atividade.clean()
        self.assertAlmostEqual(atividade.area_por_jogador, 150.0)
        self.assertEqual(atividade.dimensao_espaco, "Médio")

        # Remoção completa das 3 medidas volta para Não Definido
        atividade.comprimento = None
        atividade.largura = None
        atividade.numero_jogadores = None
        atividade.clean()
        self.assertIsNone(atividade.area_por_jogador)
        self.assertEqual(atividade.dimensao_espaco, "Não Definido")

    def test_us14_unitario_cenario2_rn03_reagrupa_e_separa_simultaneas_ao_alterar_ordem(self):
        """Cenário 2 / RN03: Alterar ordem separa ou reagrupa simultâneas e ajusta tempo total."""
        sessao = self._sessao_em_memoria()
        atv_a = self._atividade_em_memoria(
            id=1, sessao=sessao, codigo="DP1", nome="Grupo A", ordem=1, tempo=15
        )
        atv_b = self._atividade_em_memoria(
            id=2, sessao=sessao, codigo="DPD1", nome="Grupo B", ordem=1, tempo=25
        )
        atv_c = self._atividade_em_memoria(
            id=3, sessao=sessao, codigo="RD1", nome="Rondo", ordem=2, tempo=10
        )
        atividades = [atv_a, atv_b, atv_c]

        with patch.object(Sessao, "atividades", new_callable=PropertyMock) as mock_atividades:
            mock_atividades.return_value.all.return_value = atividades

            # Estado inicial: atv_a (15) e atv_b (25) simultâneas na ordem 1 -> max=25 + 10 = 35
            self.assertEqual(sessao.tempo_liquido, 35)
            self.assertEqual(sessao.numero_execucoes, 2)
            self.assertEqual(calcular_indicadores_treino([sessao])["minutos_totais"], 35)

            # Separa atv_b para ordem 3 -> 15 + 25 + 10 = 50 (3 execuções)
            atv_b.ordem = 3
            self.assertEqual(sessao.tempo_liquido, 50)
            self.assertEqual(sessao.numero_execucoes, 3)
            indicadores_sep = calcular_indicadores_treino([sessao])
            self.assertEqual(indicadores_sep["minutos_totais"], 50)
            self.assertEqual(indicadores_sep["numero_execucoes"], 3)

            info_sep = calcular_informacoes_atividades_treino(atividades)
            self.assertEqual(info_sep["minutos_totais_liquidos"], 50)

            # Reagrupa atv_b com atv_c na ordem 2 -> ordem 1 (15) + ordem 2 (max(25, 10)=25) = 40
            atv_b.ordem = 2
            self.assertEqual(sessao.tempo_liquido, 40)
            self.assertEqual(sessao.numero_execucoes, 2)
            indicadores_reag = calcular_indicadores_treino([sessao])
            self.assertEqual(indicadores_reag["minutos_totais"], 40)
            self.assertEqual(indicadores_reag["numero_execucoes"], 2)

            info_reag = calcular_informacoes_atividades_treino(atividades)
            self.assertEqual(info_reag["minutos_totais_liquidos"], 40)

    def test_us14_unitario_edita_dados_base_e_atualiza_sigla_e_atividade_ssp(self):
        """Edição atualiza nome, código, tipologia, tipo_ssp e campos derivados."""
        atividade = self._atividade_em_memoria()
        atividade.codigo = " js2 "
        atividade.nome = "  1ª/2ªConst   Ajustada  "
        atividade.tipologia = "Jogo Setorial"
        atividade.tipo_ssp = "Competitivo"
        atividade.clean()

        self.assertEqual(atividade.codigo, "JS2")
        self.assertEqual(atividade.nome, "1ª/2ªConst Ajustada")
        self.assertEqual(atividade.sigla_tipologia, "JS")
        self.assertEqual(atividade.atividade_ssp, "JS | 1ª/2ªConst Ajustada")

        serializer = AtividadeSessaoSerializer(instance=atividade)
        self.assertEqual(serializer.validate_tipologia("cf"), "Confrontos")
        self.assertEqual(
            serializer.validate_momentos_jogo(["Defesa", "Defesa", "Trans Def"]),
            ["Defesa", "Trans Def"],
        )
        self.assertEqual(
            serializer.validate_comportamentos(["  Compactação  ", "Compactação"]),
            ["Compactação"],
        )

    def test_us14_unitario_serializer_bloqueia_troca_de_sessao_e_valida_edicao_parcial(self):
        """Bloqueia troca de sessão na edição e valida combinações parciais de medidas."""
        sessao_1 = self._sessao_em_memoria(sessao_id=200, nome="Sessão 01")
        sessao_2 = self._sessao_em_memoria(sessao_id=201, nome="Sessão 02")
        atividade = self._atividade_em_memoria(sessao=sessao_1)

        serializer = AtividadeSessaoSerializer(instance=atividade)

        # Não pode trocar a sessão na edição
        with self.assertRaises(DRFValidationError) as ctx_sessao:
            serializer.validate({"sessao": sessao_2})
        self.assertIn("sessao", ctx_sessao.exception.detail)

        # Alterar apenas numero_jogadores aproveita comprimento e largura já salvos na instância
        validado = serializer.validate({"numero_jogadores": 10})
        self.assertEqual(validado["numero_jogadores"], 10)

        # Se a instância não tinha medidas, informar apenas comprimento deve falhar
        atividade_sem_medidas = self._atividade_em_memoria(
            sessao=sessao_1,
            comprimento=None,
            largura=None,
            numero_jogadores=None,
        )
        serializer_sem_medidas = AtividadeSessaoSerializer(instance=atividade_sem_medidas)
        with self.assertRaises(DRFValidationError) as ctx_parcial:
            serializer_sem_medidas.validate({"comprimento": 30})
        self.assertIn("dimensao_espaco", ctx_parcial.exception.detail)

        # Valores não positivos na edição são rejeitados
        with self.assertRaises(DRFValidationError) as ctx_neg:
            serializer.validate({"comprimento": 0, "largura": -5, "numero_jogadores": 0})
        for campo in ("comprimento", "largura", "numero_jogadores"):
            self.assertIn(campo, ctx_neg.exception.detail)

    def test_us14_unitario_rejeita_campos_obrigatorios_vazios_e_ordem_ou_tempo_invalidos(self):
        """Rejeita limpeza indevida de campos obrigatórios e ordem/tempo menores que 1."""
        atividade = self._atividade_em_memoria()
        serializer = AtividadeSessaoSerializer(instance=atividade)

        with self.assertRaises(DRFValidationError) as ctx_obr:
            serializer.validate({"nome": "", "tipologia": "", "tipo_ssp": ""})
        for campo in ("nome", "tipologia", "tipo_ssp"):
            self.assertIn(campo, ctx_obr.exception.detail)

        atividade.ordem = 0
        atividade.tempo = 0
        with self.assertRaises(ValidationError) as ctx_min:
            atividade.clean_fields(exclude=["sessao", "atividade_biblioteca"])
        self.assertIn("ordem", ctx_min.exception.message_dict)
        self.assertIn("tempo", ctx_min.exception.message_dict)


class AtividadeSessaoEdicaoApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes de API complementares da US14 / RF14 (Editar atividade da sessão)."""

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
        self.outra_sessao = Sessao.objects.create(
            microciclo=self.microciclo,
            nome="Sessão 02 - Técnica",
            data="2026-03-03",
        )

    def _detail_url(self, atividade_id):
        return f"{self.list_url}{atividade_id}/"

    def test_us14_api_cenario1_rn01_rn02_patch_e_put_recalculam_area_e_reclassificam_espaco(self):
        """Cenário 1 / RN01 e RN02 (API): PATCH/PUT recalculam área e ignoram campos read-only."""
        atividade = AtividadeSessao.objects.create(
            sessao=self.sessao,
            nome="Posse 6x6",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            ordem=1,
            tempo=20,
            comprimento=24,
            largura=25,
            numero_jogadores=6,
        )
        self.assertEqual(atividade.dimensao_espaco, "Pequeno")

        # PATCH apenas numero_jogadores -> 600 / 4 = 150.0 (Médio) + tenta forçar dimensao_espaco
        resp_medio = self.client.patch(
            self._detail_url(atividade.id),
            {
                "numero_jogadores": 4,
                "area_por_jogador": 999.0,
                "dimensao_espaco": "Grande",
            },
            format="json",
        )
        self.assertEqual(resp_medio.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(resp_medio.json()["area_por_jogador"], 150.0)
        self.assertEqual(resp_medio.json()["dimensao_espaco"], "Médio")

        # PATCH dimensões -> 52 * 60 / 12 = 260.0 (Grande)
        resp_grande = self.client.patch(
            self._detail_url(atividade.id),
            {"comprimento": 52, "largura": 60, "numero_jogadores": 12},
            format="json",
        )
        self.assertEqual(resp_grande.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(resp_grande.json()["area_por_jogador"], 260.0)
        self.assertEqual(resp_grande.json()["dimensao_espaco"], "Grande")

        # PUT alterando orientação para PDI limpa medidas e redefine Não Definido
        resp_pdi = self.client.put(
            self._detail_url(atividade.id),
            {
                "sessao": self.sessao.id,
                "nome": "Posse PDI",
                "tipologia": "JP",
                "tipo_ssp": "Dirigido",
                "orientacao": "PDI",
                "ordem": 1,
                "tempo": 15,
                "comprimento": 30,
                "largura": 30,
                "numero_jogadores": 6,
            },
            format="json",
        )
        self.assertEqual(resp_pdi.status_code, status.HTTP_200_OK)
        body_pdi = resp_pdi.json()
        self.assertIsNone(body_pdi["comprimento"])
        self.assertIsNone(body_pdi["largura"])
        self.assertIsNone(body_pdi["numero_jogadores"])
        self.assertIsNone(body_pdi["area_por_jogador"])
        self.assertEqual(body_pdi["dimensao_espaco"], "Não Definido")

    def test_us14_api_cenario2_rn03_alterar_ordem_separa_e_reagrupa_atividades_e_tempo(self):
        """Cenário 2 / RN03 (API): Editar ordem separa e reagrupa simultâneas nos indicadores."""
        atv_1 = AtividadeSessao.objects.create(
            sessao=self.sessao,
            nome="Grupo A",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            ordem=1,
            tempo=15,
        )
        atv_2 = AtividadeSessao.objects.create(
            sessao=self.sessao,
            nome="Grupo B",
            tipologia="Dinâmica ProtDef",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            ordem=1,
            tempo=25,
        )

        # Inicialmente simultâneas (ordem 1 e 1) -> tempo líquido = 25, execuções = 1
        ind_inicial = self.client.get(f"/api/treinos/indicadores/?sessao={self.sessao.id}").json()
        self.assertEqual(ind_inicial["minutos_totais"], 25)
        self.assertEqual(ind_inicial["numero_execucoes"], 1)

        # Separa atv_2 para ordem 2 -> tempo líquido = 40, execuções = 2
        resp_sep = self.client.patch(
            self._detail_url(atv_2.id),
            {"ordem": 2},
            format="json",
        )
        self.assertEqual(resp_sep.status_code, status.HTTP_200_OK)

        lista_sep = self.client.get(f"{self.list_url}?sessao={self.sessao.id}").json()
        self.assertEqual([(item["id"], item["ordem"]) for item in lista_sep], [
            (atv_1.id, 1),
            (atv_2.id, 2),
        ])
        ind_sep = self.client.get(f"/api/treinos/indicadores/?sessao={self.sessao.id}").json()
        self.assertEqual(ind_sep["minutos_totais"], 40)
        self.assertEqual(ind_sep["numero_execucoes"], 2)

        # Reagrupa atv_2 de volta na ordem 1 -> tempo líquido volta para 25, execuções = 1
        resp_reag = self.client.patch(
            self._detail_url(atv_2.id),
            {"ordem": 1},
            format="json",
        )
        self.assertEqual(resp_reag.status_code, status.HTTP_200_OK)

        lista_reag = self.client.get(f"{self.list_url}?sessao={self.sessao.id}").json()
        self.assertEqual([item["ordem"] for item in lista_reag], [1, 1])
        ind_reag = self.client.get(f"/api/treinos/indicadores/?sessao={self.sessao.id}").json()
        self.assertEqual(ind_reag["minutos_totais"], 25)
        self.assertEqual(ind_reag["numero_execucoes"], 1)

    def test_us14_api_editar_atividade_sessao_nao_altera_biblioteca_origem(self):
        """Editar atividade importada da biblioteca mantém a matriz original intacta."""
        biblioteca = AtividadeBiblioteca.objects.create(
            nome="Rondo Matriz 5x2",
            tipologia="Rondo",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            comprimento=20,
            largura=20,
            numero_jogadores=8,
            comportamentos=["Cobertura"],
        )
        atv_sessao = AtividadeSessao.objects.create(
            sessao=self.sessao,
            atividade_biblioteca=biblioteca,
            codigo=biblioteca.codigo,
            nome=biblioteca.nome,
            tipologia=biblioteca.tipologia,
            tipo_ssp=biblioteca.tipo_ssp,
            orientacao=biblioteca.orientacao,
            ordem=1,
            tempo=15,
            comprimento=biblioteca.comprimento,
            largura=biblioteca.largura,
            numero_jogadores=biblioteca.numero_jogadores,
            comportamentos=list(biblioteca.comportamentos),
        )

        resp = self.client.patch(
            self._detail_url(atv_sessao.id),
            {
                "nome": "Rondo Ajustado na Sessão",
                "comprimento": 40,
                "largura": 40,
                "numero_jogadores": 8,
                "comportamentos": ["Pressão Pós-Perda"],
            },
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json()["dimensao_espaco"], "Médio")

        biblioteca.refresh_from_db()
        self.assertEqual(biblioteca.nome, "Rondo Matriz 5x2")
        self.assertEqual(biblioteca.comprimento, 20)
        self.assertEqual(biblioteca.largura, 20)
        self.assertEqual(biblioteca.numero_jogadores, 8)
        self.assertEqual(biblioteca.dimensao_espaco, "Pequeno")
        self.assertEqual(biblioteca.comportamentos, ["Cobertura"])

    def test_us14_api_rejeita_troca_de_sessao_e_dados_invalidos_preservando_estado(self):
        """Rejeita troca de sessão, valores inválidos e preserva o registro original no banco."""
        atividade = AtividadeSessao.objects.create(
            sessao=self.sessao,
            nome="Rondo Estável",
            tipologia="Rondo",
            tipo_ssp="Especial",
            orientacao="Aquisição",
            ordem=1,
            tempo=15,
        )

        casos = [
            ("sessao", {"sessao": self.outra_sessao.id}),
            ("nome", {"nome": "   "}),
            ("ordem", {"ordem": 0}),
            ("tempo", {"tempo": 0}),
            ("dimensao_espaco", {"comprimento": 30}),
            ("comprimento", {"comprimento": -10, "largura": 20, "numero_jogadores": 8}),
        ]
        for campo_erro, payload in casos:
            with self.subTest(campo=campo_erro):
                resp = self.client.patch(self._detail_url(atividade.id), payload, format="json")
                self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(campo_erro, resp.json())

        atividade.refresh_from_db()
        self.assertEqual(atividade.sessao_id, self.sessao.id)
        self.assertEqual(atividade.nome, "Rondo Estável")
        self.assertEqual(atividade.ordem, 1)
        self.assertEqual(atividade.tempo, 15)
        self.assertEqual(atividade.dimensao_espaco, "Não Definido")
