"""Testes unitários e de API da US13 / RF13 (Cadastrar atividade na sessão)."""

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
    AtividadeSessao,
    Sessao,
    calcular_area_e_dimensao,
    calcular_indicadores_treino,
    calcular_informacoes_atividades_treino,
)
from .serializers import AtividadeSessaoSerializer


class AtividadeSessaoCadastroUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US13 / RF13 (Cadastrar atividade na sessão)."""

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
            nome="Sessão 01",
            data=date(2026, 3, 2),
        )

    def test_us13_unitario_cenarios1_e_2_rn01_rn02_calcula_area_e_classifica_dimensao(self):
        """Cenários 1 e 2 / RN01 e RN02: Calcula área/jogador e classifica espaço."""
        sessao = self._sessao_em_memoria()
        casos = [
            ("G2XG", "Confrontos", 24, 25, 6, 100.0, "Pequeno", "CF", "CF | G2XG"),
            (
                "RecPosPerd",
                "Jogo Condicionante",
                50,
                50,
                18,
                2500 / 18,
                "Médio",
                "JC",
                "JC | RecPosPerd",
            ),
            ("Limite Médio", "Rondo", 20, 10, 1, 200.0, "Médio", "RD", "RD | Limite Médio"),
            (
                "JS | 1ª/2ªConst",
                "Jogo Setorial",
                52,
                60,
                12,
                260.0,
                "Grande",
                "JS",
                "JS | 1ª/2ªConst",
            ),
        ]
        for nome, tip, comp, larg, jog, area_esp, dim_esp, sigla_esp, ssp_esp in casos:
            with self.subTest(dimensao=dim_esp, nome=nome):
                area_fn, dim_fn = calcular_area_e_dimensao(comp, larg, jog)
                self.assertAlmostEqual(area_fn, area_esp)
                self.assertEqual(dim_fn, dim_esp)

                atv = AtividadeSessao(
                    sessao=sessao,
                    nome=nome,
                    tipologia=tip,
                    tipo_ssp="Especial",
                    orientacao="Aquisição",
                    ordem=1,
                    tempo=20,
                    comprimento=comp,
                    largura=larg,
                    numero_jogadores=jog,
                )
                atv.clean()
                self.assertAlmostEqual(atv.area_por_jogador, area_esp)
                self.assertEqual(atv.dimensao_espaco, dim_esp)
                self.assertEqual(atv.sigla_tipologia, sigla_esp)
                self.assertEqual(atv.atividade_ssp, ssp_esp)
                self.assertEqual(str(atv), f"Sessão {sessao.id} - ordem 1 - {nome}")

    def test_us13_unitario_cenarios1_e_2_pdi_dispensa_medidas_e_define_nao_definido(self):
        """Cenários 1 e 2 / RN01 e RN02: Orientação PDI zera medidas e define Não Definido."""
        sessao = self._sessao_em_memoria()
        atv = AtividadeSessao(
            sessao=sessao,
            nome="DomOrien | Var1",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            orientacao="PDI",
            ordem=1,
            tempo=15,
            comprimento=20,
            largura=20,
            numero_jogadores=8,
        )
        atv.clean()
        self.assertIsNone(atv.comprimento)
        self.assertIsNone(atv.largura)
        self.assertIsNone(atv.numero_jogadores)
        self.assertIsNone(atv.area_por_jogador)
        self.assertEqual(atv.dimensao_espaco, "Não Definido")

        validado = AtividadeSessaoSerializer().validate(
            {
                "sessao": sessao,
                "nome": "DomOrien | Var1",
                "tipologia": "Dinâmica de Passe",
                "tipo_ssp": "Dirigido",
                "orientacao": "PDI",
                "ordem": 1,
                "tempo": 15,
                "comprimento": 20,
                "largura": 20,
                "numero_jogadores": 8,
            }
        )
        self.assertIsNone(validado["comprimento"])
        self.assertIsNone(validado["largura"])
        self.assertIsNone(validado["numero_jogadores"])

    def test_us13_unitario_cenario3_rn03_agrupa_atividades_simultaneas_por_ordem(self):
        """Cenário 3 / RN03: Mesmo nº de ordem agrupa eventos simultâneos sem duplicar tempo."""
        sessao = self._sessao_em_memoria()
        atividades = [
            AtividadeSessao(
                id=1,
                sessao=sessao,
                codigo="DP1",
                nome="Grupo A",
                tipologia="Dinâmica de Passe",
                tipo_ssp="Dirigido",
                orientacao="PDI",
                ordem=1,
                tempo=15,
            ),
            AtividadeSessao(
                id=2,
                sessao=sessao,
                codigo="DPD1",
                nome="Grupo B",
                tipologia="Dinâmica ProtDef",
                tipo_ssp="Dirigido",
                orientacao="PDI",
                ordem=1,
                tempo=25,
            ),
            AtividadeSessao(
                id=3,
                sessao=sessao,
                codigo="JP1",
                nome="Posse 6x6",
                tipologia="Jogo de Posse",
                tipo_ssp="Especial",
                ordem=2,
                tempo=20,
            ),
            AtividadeSessao(
                id=4,
                sessao=sessao,
                codigo="RD1",
                nome="Rondo Final",
                tipologia="Rondo",
                tipo_ssp="Especial",
                ordem=3,
                tempo=10,
            ),
        ]

        with patch.object(Sessao, "atividades", new_callable=PropertyMock) as mock_atividades:
            mock_atividades.return_value.all.return_value = atividades
            self.assertEqual(sessao.tempo_liquido, 55)
            self.assertEqual(sessao.numero_execucoes, 3)

            indicadores = calcular_indicadores_treino([sessao])
            self.assertEqual(indicadores["minutos_totais"], 55)
            self.assertEqual(indicadores["numero_execucoes"], 3)

        info = calcular_informacoes_atividades_treino(atividades)
        self.assertEqual(info["minutos_totais_atividades"], 70)
        self.assertEqual(info["minutos_totais_liquidos"], 55)
        self.assertEqual(
            [e["ordem"] for e in info["execucoes"]],
            [1, 1, 2, 3],
        )

    def test_us13_unitario_cenario4_rn05_permite_campos_contextuais_vazios(self):
        """Cenário 4 / RN05: Momentos, fases, princípios e atributos permanecem opcionais."""
        sessao = self._sessao_em_memoria()

        atv = AtividadeSessao(
            sessao=sessao,
            nome="Rondo Livre",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=1,
            tempo=12,
        )
        atv.clean()
        self.assertIsNone(atv.area_por_jogador)
        self.assertEqual(atv.dimensao_espaco, "Não Definido")
        self.assertEqual(atv.momentos_jogo, [])
        self.assertEqual(atv.fases_jogo, [])
        self.assertEqual(atv.comportamentos, [])
        self.assertEqual(atv.atributos_tecnicos, [])

        serializer = AtividadeSessaoSerializer()
        for campo, validador in (
            ("momentos_jogo", serializer.validate_momentos_jogo),
            ("fases_jogo", serializer.validate_fases_jogo),
            ("comportamentos", serializer.validate_comportamentos),
            ("atributos_tecnicos", serializer.validate_atributos_tecnicos),
        ):
            with self.subTest(campo=campo):
                self.assertEqual(validador([]), [])
                self.assertEqual(validador(None), [])

        validado = serializer.validate(
            {
                "sessao": sessao,
                "nome": "Rondo Livre",
                "tipologia": "Rondo",
                "tipo_ssp": "Especial",
                "ordem": 1,
                "tempo": 12,
                "momentos_jogo": [],
                "fases_jogo": [],
                "comportamentos": [],
                "atributos_tecnicos": [],
            }
        )
        self.assertEqual(validado["momentos_jogo"], [])
        self.assertEqual(validado["fases_jogo"], [])
        self.assertEqual(validado["comportamentos"], [])
        self.assertEqual(validado["atributos_tecnicos"], [])

    def test_us13_unitario_rn05_normaliza_tipologia_por_sigla_e_listas_validas(self):
        """RN05: Expande sigla de tipologia e normaliza listas contextuais sem duplicatas."""
        serializer = AtividadeSessaoSerializer()
        self.assertEqual(serializer.validate_nome("  1ª/2ªConst  "), "1ª/2ªConst")
        self.assertEqual(serializer.validate_codigo("  js1 "), "JS1")
        self.assertEqual(serializer.validate_tipologia("js"), "Jogo Setorial")
        self.assertEqual(serializer.validate_tipologia("Jogo Setorial"), "Jogo Setorial")
        self.assertEqual(serializer.validate_tipo_ssp(" Especial "), "Especial")
        self.assertEqual(
            serializer.validate_momentos_jogo(["Ataque", "Ataque", "Defesa"]),
            ["Ataque", "Defesa"],
        )
        self.assertEqual(
            serializer.validate_fases_jogo(["1ª Construção", "Criação"]),
            ["1ª Construção", "Criação"],
        )
        self.assertEqual(
            serializer.validate_comportamentos(["  Amplitude  ", "Amplitude", "Cobertura"]),
            ["Amplitude", "Cobertura"],
        )
        self.assertEqual(
            serializer.validate_atributos_tecnicos(["Passe  Curto", "Passe Curto"]),
            ["Passe Curto"],
        )

    def test_us13_unitario_rn01_rejeita_medidas_parciais_ou_nao_positivas(self):
        """RN01: Rejeita medidas de espaço incompletas ou valores <= 0 no modelo e serializer."""
        sessao = self._sessao_em_memoria()
        serializer = AtividadeSessaoSerializer()

        atv_parcial = AtividadeSessao(
            sessao=sessao,
            nome="Posse Parcial",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            ordem=1,
            tempo=15,
            comprimento=20,
            largura=20,
        )
        with self.assertRaises(ValidationError) as ctx_parcial:
            atv_parcial.clean()
        self.assertIn("dimensao_espaco", ctx_parcial.exception.message_dict)

        with self.assertRaises(DRFValidationError) as ctx_ser_parcial:
            serializer.validate(
                {
                    "sessao": sessao,
                    "nome": "Posse Parcial",
                    "tipologia": "Jogo de Posse",
                    "tipo_ssp": "Especial",
                    "ordem": 1,
                    "tempo": 15,
                    "comprimento": 20,
                    "largura": 20,
                }
            )
        self.assertIn("dimensao_espaco", ctx_ser_parcial.exception.detail)

        atv_zero = AtividadeSessao(
            sessao=sessao,
            nome="Posse Zero",
            tipologia="Jogo de Posse",
            tipo_ssp="Especial",
            ordem=1,
            tempo=15,
            comprimento=0,
            largura=-10,
            numero_jogadores=0,
        )
        with self.assertRaises(ValidationError) as ctx_zero:
            atv_zero.clean()
        for campo in ("comprimento", "largura", "numero_jogadores"):
            self.assertIn(campo, ctx_zero.exception.message_dict)

        with self.assertRaises(DRFValidationError) as ctx_ser_zero:
            serializer.validate(
                {
                    "sessao": sessao,
                    "nome": "Posse Zero",
                    "tipologia": "Jogo de Posse",
                    "tipo_ssp": "Especial",
                    "ordem": 1,
                    "tempo": 15,
                    "comprimento": 0,
                    "largura": -10,
                    "numero_jogadores": 0,
                }
            )
        for campo in ("comprimento", "largura", "numero_jogadores"):
            self.assertIn(campo, ctx_ser_zero.exception.detail)

    def test_us13_unitario_rejeita_campos_obrigatorios_e_ordem_ou_tempo_invalidos(self):
        """Valida obrigatoriedade de nome/tipologia/tipo_ssp e mínimos de ordem e tempo."""
        sessao = self._sessao_em_memoria()
        serializer = AtividadeSessaoSerializer()

        with self.assertRaises(DRFValidationError) as ctx_obr:
            serializer.validate({"sessao": sessao, "ordem": 1, "tempo": 15})
        for campo in ("nome", "tipologia", "tipo_ssp"):
            self.assertIn(campo, ctx_obr.exception.detail)

        with self.assertRaises(DRFValidationError):
            serializer.validate_tipologia("Tipologia Inexistente")
        with self.assertRaises(DRFValidationError):
            serializer.validate_tipo_ssp("Amistoso")
        with self.assertRaises(DRFValidationError):
            serializer.validate_momentos_jogo(["Momento Inválido"])
        with self.assertRaises(DRFValidationError):
            serializer.validate_fases_jogo(["Fase Inválida"])

        atv_invalida = AtividadeSessao(
            sessao=sessao,
            nome="Atividade Inválida",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=0,
            tempo=0,
        )
        with self.assertRaises(ValidationError) as ctx_min:
            atv_invalida.clean_fields(exclude=["sessao", "atividade_biblioteca"])
        self.assertIn("ordem", ctx_min.exception.message_dict)
        self.assertIn("tempo", ctx_min.exception.message_dict)


class AtividadeSessaoCadastroApiTests(UsuarioAprovadoMixin, APITestCase):
    """Testes de API complementares da US13 / RF13 (Cadastrar atividade na sessão)."""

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

    def test_us13_api_cenarios1_e_2_rn01_rn02_classifica_pequeno_medio_grande_e_pdi(self):
        """Cenários 1 e 2 / RN01 e RN02 (API): Calcula área e classifica cada porte."""
        casos = [
            ("G2XG", "CF", "Aquisição", 24, 25, 6, 100.0, "Pequeno"),
            ("Posse Média", "JP", "Aquisição", 30, 30, 6, 150.0, "Médio"),
            ("1ª/2ªConst", "JS", "Aquisição", 52, 60, 12, 260.0, "Grande"),
            ("DomOrien", "DP", "PDI", None, None, None, None, "Não Definido"),
        ]
        for idx, (nome, tip, ori, comp, larg, jog, area_esp, dim_esp) in enumerate(casos, start=1):
            with self.subTest(dimensao=dim_esp):
                payload = {
                    "sessao": self.sessao.id,
                    "nome": nome,
                    "tipologia": tip,
                    "tipo_ssp": "Especial",
                    "orientacao": ori,
                    "ordem": idx,
                    "tempo": 15,
                }
                if comp is not None:
                    payload.update(
                        {
                            "comprimento": comp,
                            "largura": larg,
                            "numero_jogadores": jog,
                        }
                    )
                resp = self.client.post(self.list_url, payload, format="json")
                self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
                body = resp.json()
                if area_esp is None:
                    self.assertIsNone(body["area_por_jogador"])
                else:
                    self.assertAlmostEqual(body["area_por_jogador"], area_esp)
                self.assertEqual(body["dimensao_espaco"], dim_esp)

    def test_us13_api_cenario3_rn03_agrupa_simultaneas_na_exibicao_e_tempo_liquido(self):
        """Cenário 3 / RN03 (API): Agrupa mesma ordem na listagem e calcula tempo líquido."""
        r2 = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "nome": "Bloco 2",
                "tipologia": "Rondo",
                "tipo_ssp": "Especial",
                "ordem": 2,
                "tempo": 20,
            },
            format="json",
        )
        r1a = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "nome": "Bloco 1A",
                "tipologia": "Dinâmica de Passe",
                "tipo_ssp": "Dirigido",
                "orientacao": "PDI",
                "ordem": 1,
                "tempo": 15,
            },
            format="json",
        )
        r1b = self.client.post(
            self.list_url,
            {
                "sessao": self.sessao.id,
                "nome": "Bloco 1B",
                "tipologia": "Dinâmica ProtDef",
                "tipo_ssp": "Dirigido",
                "orientacao": "PDI",
                "ordem": 1,
                "tempo": 25,
            },
            format="json",
        )
        self.assertEqual(r2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r1a.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r1b.status_code, status.HTTP_201_CREATED)

        list_resp = self.client.get(f"{self.list_url}?sessao={self.sessao.id}")
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual([item["ordem"] for item in list_resp.json()], [1, 1, 2])

        self.assertEqual(self.sessao.tempo_liquido, 45)
        self.assertEqual(self.sessao.numero_execucoes, 2)
        ind = self.client.get(f"/api/treinos/indicadores/?sessao={self.sessao.id}").json()
        self.assertEqual(ind["minutos_totais"], 45)
        self.assertEqual(ind["numero_execucoes"], 2)

    def test_us13_api_cenario4_rn05_salva_com_campos_contextuais_vazios_ou_omitidos(self):
        """Cenário 4 / RN05 (API): Permite salvar com campos táticos/técnicos vazios."""
        payloads = [
            {
                "sessao": self.sessao.id,
                "nome": "Rondo Sem Contexto",
                "tipologia": "Rondo",
                "tipo_ssp": "Especial",
                "ordem": 1,
                "tempo": 12,
            },
            {
                "sessao": self.sessao.id,
                "nome": "Rondo Listas Vazias",
                "tipologia": "RD",
                "tipo_ssp": "Dirigido",
                "ordem": 2,
                "tempo": 15,
                "momentos_jogo": [],
                "fases_jogo": [],
                "comportamentos": [],
                "atributos_tecnicos": [],
            },
        ]
        for payload in payloads:
            with self.subTest(nome=payload["nome"]):
                resp = self.client.post(self.list_url, payload, format="json")
                self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
                body = resp.json()
                self.assertEqual(body["momentos_jogo"], [])
                self.assertEqual(body["fases_jogo"], [])
                self.assertEqual(body["comportamentos"], [])
                self.assertEqual(body["atributos_tecnicos"], [])

    def test_us13_api_rejeita_cadastro_invalido_preservando_banco_limpo(self):
        """Valida rejeição de sessão ausente, campos base vazios e ordem/medidas inválidas."""
        base = {
            "sessao": self.sessao.id,
            "nome": "Posse Base",
            "tipologia": "Jogo de Posse",
            "tipo_ssp": "Especial",
            "ordem": 1,
            "tempo": 15,
        }
        casos = [
            ("sessao", {k: v for k, v in base.items() if k != "sessao"}),
            ("nome", {**base, "nome": "   "}),
            ("tipologia", {**base, "tipologia": ""}),
            ("tipo_ssp", {**base, "tipo_ssp": ""}),
            ("ordem", {**base, "ordem": 0}),
            ("comprimento", {**base, "comprimento": 0, "largura": 20, "numero_jogadores": 8}),
        ]
        for campo_erro, payload in casos:
            with self.subTest(campo=campo_erro):
                resp = self.client.post(self.list_url, payload, format="json")
                self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(campo_erro, resp.json())

        self.assertEqual(AtividadeSessao.objects.count(), 0)
