"""Testes do módulo de Ciclos e da API de periodização."""

from datetime import date

from django.apps import apps
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.exceptions import ValidationError as DRFValidationError

from apps.treinos.models import Sessao
from apps.usuarios.test_utils import UsuarioAprovadoMixin

from .models import Macrociclo, Mesociclo, Microciclo
from .serializers import MacrocicloSerializer, MesocicloSerializer, MicrocicloSerializer


class MacrocicloUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US01 / RF01 (Cadastrar macrociclo)."""

    def test_us01_unitario_representacao_str_macrociclo(self):
        """Valida unitariamente a formatação textual (__str__) do Macrociclo."""
        macro = Macrociclo(
            codigo="MC-01",
            nome="Temporada 2026.2 - Sub-17",
            data_inicio=date(2026, 8, 3),
            data_termino=date(2026, 12, 20),
        )
        self.assertEqual(str(macro), "MC-01 - Temporada 2026.2 - Sub-17")

    def test_us01_unitario_clean_aceita_datas_validas(self):
        """Valida unitariamente clean() do Macrociclo com datas válidas."""
        macro = Macrociclo(
            nome="Temporada 2026.2",
            data_inicio=date(2026, 8, 3),
            data_termino=date(2026, 12, 20),
        )
        macro.clean()

    def test_us01_unitario_clean_rejeita_data_termino_anterior_a_data_inicio(self):
        """Valida unitariamente que clean() falha se data_termino < data_inicio."""
        macro = Macrociclo(
            nome="Temporada Inválida",
            data_inicio=date(2026, 12, 20),
            data_termino=date(2026, 8, 3),
        )
        with self.assertRaises(ValidationError) as ctx:
            macro.clean()
        self.assertIn("data_termino", ctx.exception.message_dict)

    def test_us01_unitario_serializer_valida_payload_cadastro(self):
        """Valida unitariamente o MacrocicloSerializer com dados válidos."""
        serializer = MacrocicloSerializer(
            data={
                "nome": "Temporada 2026.2 - Sub-17",
                "data_inicio": "2026-08-03",
                "data_termino": "2026-12-20",
            }
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["nome"], "Temporada 2026.2 - Sub-17")
        self.assertEqual(serializer.validated_data["data_inicio"], date(2026, 8, 3))
        self.assertEqual(serializer.validated_data["data_termino"], date(2026, 12, 20))

    def test_us01_unitario_serializer_rejeita_datas_invertidas_e_campos_ausentes(self):
        """Valida rejeições do MacrocicloSerializer para datas e campos obrigatórios."""
        s_datas = MacrocicloSerializer(
            data={
                "nome": "Temporada 2026",
                "data_inicio": "2026-12-20",
                "data_termino": "2026-08-03",
            }
        )
        self.assertFalse(s_datas.is_valid())
        self.assertIn("data_termino", s_datas.errors)

        s_vazio = MacrocicloSerializer(data={})
        self.assertFalse(s_vazio.is_valid())
        self.assertIn("nome", s_vazio.errors)
        self.assertIn("data_inicio", s_vazio.errors)
        self.assertIn("data_termino", s_vazio.errors)


class MacrocicloEdicaoUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US02 / RF02 (Editar macrociclo)."""

    def _macrociclo_existente_em_memoria(self):
        return Macrociclo(
            id=1,
            codigo="MC-01",
            nome="Temporada 2026.2 - Sub-17",
            data_inicio=date(2026, 8, 3),
            data_termino=date(2026, 12, 20),
        )

    def test_us02_unitario_edita_nome_e_datas_mantendo_codigo_inalteravel(self):
        """Valida unitariamente a edição parcial de nome e datas preservando o código."""
        macro = self._macrociclo_existente_em_memoria()
        serializer = MacrocicloSerializer(
            instance=macro,
            data={
                "codigo": "MC-99",
                "nome": "Temporada 2026.2 - Sub-17 (Revisada)",
                "data_termino": "2026-12-28",
            },
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(
            serializer.validated_data["nome"],
            "Temporada 2026.2 - Sub-17 (Revisada)",
        )
        self.assertEqual(serializer.validated_data["data_termino"], date(2026, 12, 28))
        self.assertNotIn("codigo", serializer.validated_data)
        self.assertEqual(macro.codigo, "MC-01")

    def test_us02_unitario_rejeita_edicao_com_data_termino_anterior_ao_inicio_existente(self):
        """Valida que editar data_termino para antes de data_inicio é bloqueado."""
        macro = self._macrociclo_existente_em_memoria()
        serializer = MacrocicloSerializer(
            instance=macro,
            data={"data_termino": "2026-07-15"},
            partial=True,
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("data_termino", serializer.errors)

        macro.data_termino = date(2026, 7, 15)
        with self.assertRaises(ValidationError) as ctx:
            macro.clean()
        self.assertIn("data_termino", ctx.exception.message_dict)

    def test_us02_unitario_rejeita_edicao_com_data_inicio_posterior_ao_termino_existente(self):
        """Valida que editar data_inicio para depois de data_termino é bloqueado."""
        macro = self._macrociclo_existente_em_memoria()
        serializer = MacrocicloSerializer(
            instance=macro,
            data={"data_inicio": "2026-12-25"},
            partial=True,
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("data_termino", serializer.errors)

    def test_us02_unitario_valida_integridade_hierarquica_com_mesociclo_filho_rn04(self):
        """Valida (RN04) que datas do macrociclo incompatíveis com o mesociclo geram erro."""
        macro = self._macrociclo_existente_em_memoria()
        mesociclo = Mesociclo(
            id=1,
            macrociclo=macro,
            nome="ME1 - Preparatório",
            data_inicio=date(2026, 8, 3),
            data_termino=date(2026, 8, 31),
        )
        mesociclo.clean()

        # Simula edição do macrociclo encurtando início para depois do início do mesociclo filho
        macro.data_inicio = date(2026, 8, 10)
        with self.assertRaises(ValidationError) as ctx:
            mesociclo.clean()
        self.assertIn("data_inicio", ctx.exception.message_dict)


class MesocicloUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US04 / RF04 (Cadastrar mesociclo)."""

    def _macrociclo_ativo_em_memoria(self):
        return Macrociclo(
            id=1,
            codigo="MC-01",
            nome="Temporada 2026.2",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 12, 20),
        )

    def test_us04_unitario_cenario1_valida_mesociclo_com_macrociclo_pai(self):
        """Cenário 1: Valida mesociclo com nome, datas e vínculo ao macrociclo ativo."""
        macro = self._macrociclo_ativo_em_memoria()
        mesociclo = Mesociclo(
            macrociclo=macro,
            nome="ME1 - Preparatório",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 8, 15),
        )
        mesociclo.clean()
        self.assertEqual(str(mesociclo), "ME1 - Preparatório (2026-08-01 - 2026-08-15)")

        attrs = {
            "macrociclo": macro,
            "nome": "ME1 - Preparatório",
            "data_inicio": date(2026, 8, 1),
            "data_termino": date(2026, 8, 15),
        }
        validado = MesocicloSerializer().validate(attrs)
        self.assertEqual(validado["macrociclo"], macro)
        self.assertEqual(validado["nome"], "ME1 - Preparatório")

    def test_us04_unitario_cenario2_impede_cadastro_sem_macrociclo_pai(self):
        """Cenário 2 (Erro) / RN04: Impede cadastro sem macrociclo pai (ausente, nulo ou vazio)."""
        payloads_invalidos = [
            {
                "nome": "ME1 - Sem Pai",
                "data_inicio": "2026-08-01",
                "data_termino": "2026-08-15",
            },
            {
                "macrociclo": None,
                "nome": "ME1 - Pai Nulo",
                "data_inicio": "2026-08-01",
                "data_termino": "2026-08-15",
            },
            {
                "macrociclo": "",
                "nome": "ME1 - Pai Vazio",
                "data_inicio": "2026-08-01",
                "data_termino": "2026-08-15",
            },
        ]

        for payload in payloads_invalidos:
            with self.subTest(macrociclo=payload.get("macrociclo", "<ausente>")):
                serializer = MesocicloSerializer(data=payload)
                self.assertFalse(serializer.is_valid())
                self.assertIn("macrociclo", serializer.errors)
                self.assertTrue(len(serializer.errors["macrociclo"]) > 0)

    def test_us04_unitario_model_impede_mesociclo_sem_macrociclo_pai_rn04(self):
        """RN04: Valida no modelo que um mesociclo sem macrociclo pai falha na validação."""
        mesociclo = Mesociclo(
            nome="ME1 - Sem Macrociclo",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 8, 15),
        )
        with self.assertRaises(ValidationError) as ctx:
            mesociclo.clean_fields()
        self.assertIn("macrociclo", ctx.exception.message_dict)

    def test_us04_unitario_rejeita_campos_obrigatorios_ausentes_ou_vazios(self):
        """Cenário 1/2: Rejeita cadastro quando nome ou datas obrigatórias faltam."""
        serializer = MesocicloSerializer(data={"nome": ""})
        self.assertFalse(serializer.is_valid())
        self.assertIn("macrociclo", serializer.errors)
        self.assertIn("nome", serializer.errors)
        self.assertIn("data_inicio", serializer.errors)
        self.assertIn("data_termino", serializer.errors)

    def test_us04_unitario_rejeita_datas_fora_do_macrociclo_ou_invertidas_rn04(self):
        """RN04: Impede cadastro com datas fora do macrociclo pai ou término < início."""
        macro = self._macrociclo_ativo_em_memoria()

        meso_fora = Mesociclo(
            macrociclo=macro,
            nome="ME1 Fora do Intervalo",
            data_inicio=date(2026, 7, 20),
            data_termino=date(2026, 12, 25),
        )
        with self.assertRaises(ValidationError) as ctx:
            meso_fora.clean()
        self.assertIn("data_inicio", ctx.exception.message_dict)
        self.assertIn("data_termino", ctx.exception.message_dict)

        with self.assertRaises(DRFValidationError) as ctx_ser:
            MesocicloSerializer().validate(
                {
                    "macrociclo": macro,
                    "nome": "ME1 Datas Invertidas",
                    "data_inicio": date(2026, 8, 15),
                    "data_termino": date(2026, 8, 1),
                }
            )
        self.assertIn("data_termino", ctx_ser.exception.detail)


class MesocicloEdicaoUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US05 / RF05 (Editar mesociclo)."""

    def _macrociclo_em_memoria(self, macro_id=1, codigo="MC-01", nome="Temporada 2026.2"):
        return Macrociclo(
            id=macro_id,
            codigo=codigo,
            nome=nome,
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 12, 20),
        )

    def _mesociclo_em_memoria(self, macro=None):
        macro_pai = macro or self._macrociclo_em_memoria()
        return Mesociclo(
            id=10,
            macrociclo=macro_pai,
            nome="ME1 - Preparatório",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 8, 31),
        )

    def test_us05_unitario_cenario1_edita_nome_e_datas_mantendo_macrociclo_pai(self):
        """Cenário 1: Edita nome e datas do mesociclo mantendo o vínculo ao macrociclo pai."""
        macro = self._macrociclo_em_memoria()
        mesociclo = self._mesociclo_em_memoria(macro)

        serializer = MesocicloSerializer(
            instance=mesociclo,
            data={
                "nome": "ME1 - Preparatório Atualizado",
                "data_inicio": "2026-08-05",
                "data_termino": "2026-09-10",
            },
            partial=True,
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["nome"], "ME1 - Preparatório Atualizado")
        self.assertEqual(serializer.validated_data["data_inicio"], date(2026, 8, 5))
        self.assertEqual(serializer.validated_data["data_termino"], date(2026, 9, 10))

        mesociclo.nome = serializer.validated_data["nome"]
        mesociclo.data_inicio = serializer.validated_data["data_inicio"]
        mesociclo.data_termino = serializer.validated_data["data_termino"]
        mesociclo.clean()
        self.assertEqual(mesociclo.macrociclo_id, macro.id)
        self.assertEqual(
            str(mesociclo),
            "ME1 - Preparatório Atualizado (2026-08-05 - 2026-09-10)",
        )

    def test_us05_unitario_cenario2_impede_alterar_macrociclo_pai_rn04(self):
        """Cenário 2 (Erro) / RN04: Impede trocar o macrociclo pai na edição."""
        macro_original = self._macrociclo_em_memoria(macro_id=1, codigo="MC-01")
        outro_macro = self._macrociclo_em_memoria(
            macro_id=2,
            codigo="MC-02",
            nome="Temporada 2027.1",
        )
        mesociclo = self._mesociclo_em_memoria(macro_original)

        with self.assertRaises(DRFValidationError) as ctx:
            MesocicloSerializer(instance=mesociclo).validate({"macrociclo": outro_macro})
        self.assertIn("macrociclo", ctx.exception.detail)

    def test_us05_unitario_cenario2_impede_desvincular_macrociclo_com_nulo_ou_vazio_rn04(self):
        """Cenário 2 (Erro) / RN04: Impede desvincular macrociclo pai com nulo ou vazio."""
        mesociclo = self._mesociclo_em_memoria()

        for valor in (None, ""):
            with self.subTest(macrociclo=valor):
                serializer = MesocicloSerializer(
                    instance=mesociclo,
                    data={"macrociclo": valor},
                    partial=True,
                )
                self.assertFalse(serializer.is_valid())
                self.assertIn("macrociclo", serializer.errors)

    def test_us05_unitario_rejeita_edicao_com_datas_fora_do_macrociclo_ou_invertidas_rn04(self):
        """RN04: Impede edição com datas fora do macrociclo pai ou término < início."""
        mesociclo = self._mesociclo_em_memoria()

        casos = [
            ("data_inicio", {"data_inicio": "2026-07-15"}),
            ("data_termino", {"data_termino": "2026-12-31"}),
            ("data_termino", {"data_inicio": "2026-09-10", "data_termino": "2026-09-01"}),
        ]

        for campo_esperado, payload in casos:
            with self.subTest(payload=payload):
                serializer = MesocicloSerializer(
                    instance=mesociclo,
                    data=payload,
                    partial=True,
                )
                self.assertFalse(serializer.is_valid())
                self.assertIn(campo_esperado, serializer.errors)

    def test_us05_unitario_rejeita_edicao_com_nome_vazio(self):
        """Cenário 1/2: Impede salvar edição de mesociclo com nome vazio."""
        mesociclo = self._mesociclo_em_memoria()
        serializer = MesocicloSerializer(
            instance=mesociclo,
            data={"nome": ""},
            partial=True,
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("nome", serializer.errors)


class MicrocicloUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US07 / RF07 (Cadastrar microciclo)."""

    def _mesociclo_ativo_em_memoria(self):
        macro = Macrociclo(
            id=1,
            codigo="MC-01",
            nome="Temporada 2026.2",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 12, 20),
        )
        return Mesociclo(
            id=10,
            macrociclo=macro,
            nome="ME1 - Preparatório",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 8, 31),
        )

    def test_us07_unitario_cenario1_valida_microciclo_com_mesociclo_pai(self):
        """Cenário 1: Valida microciclo com nome, datas e vínculo ao mesociclo ativo."""
        meso = self._mesociclo_ativo_em_memoria()
        microciclo = Microciclo(
            mesociclo=meso,
            nome="Semana 1 - Aclimação",
            data_inicio=date(2026, 8, 3),
            data_termino=date(2026, 8, 9),
        )
        microciclo.clean()
        self.assertEqual(str(microciclo), "Semana 1 - Aclimação (2026-08-03 - 2026-08-09)")

        attrs = {
            "mesociclo": meso,
            "nome": "Semana 1 - Aclimação",
            "data_inicio": date(2026, 8, 3),
            "data_termino": date(2026, 8, 9),
        }
        validado = MicrocicloSerializer().validate(attrs)
        self.assertEqual(validado["mesociclo"], meso)
        self.assertEqual(validado["nome"], "Semana 1 - Aclimação")

    def test_us07_unitario_cenario2_impede_cadastro_sem_mesociclo_pai(self):
        """Cenário 2 (Erro) / RN04: Impede cadastro sem mesociclo pai (ausente, nulo ou vazio)."""
        payloads_invalidos = [
            {
                "nome": "Semana 1 - Sem Pai",
                "data_inicio": "2026-08-03",
                "data_termino": "2026-08-09",
            },
            {
                "mesociclo": None,
                "nome": "Semana 1 - Pai Nulo",
                "data_inicio": "2026-08-03",
                "data_termino": "2026-08-09",
            },
            {
                "mesociclo": "",
                "nome": "Semana 1 - Pai Vazio",
                "data_inicio": "2026-08-03",
                "data_termino": "2026-08-09",
            },
        ]

        for payload in payloads_invalidos:
            with self.subTest(mesociclo=payload.get("mesociclo", "<ausente>")):
                serializer = MicrocicloSerializer(data=payload)
                self.assertFalse(serializer.is_valid())
                self.assertIn("mesociclo", serializer.errors)
                self.assertTrue(len(serializer.errors["mesociclo"]) > 0)

    def test_us07_unitario_model_impede_microciclo_sem_mesociclo_pai_rn04(self):
        """RN04: Valida no modelo que um microciclo sem mesociclo pai falha na validação."""
        microciclo = Microciclo(
            nome="Semana 1 - Sem Mesociclo",
            data_inicio=date(2026, 8, 3),
            data_termino=date(2026, 8, 9),
        )
        with self.assertRaises(ValidationError) as ctx:
            microciclo.clean_fields()
        self.assertIn("mesociclo", ctx.exception.message_dict)

    def test_us07_unitario_cenario3_rejeita_campos_obrigatorios_nao_preenchidos(self):
        """Cenário 3 (Erro): Impede cadastro quando nome, início ou fim não são preenchidos."""
        casos = [
            ({}, ("nome", "data_inicio", "data_termino")),
            (
                {"nome": "", "data_inicio": None, "data_termino": ""},
                ("nome", "data_inicio", "data_termino"),
            ),
            ({"nome": "   ", "data_inicio": "2026-08-03", "data_termino": "2026-08-09"}, ("nome",)),
            ({"nome": "Semana 1", "data_termino": "2026-08-09"}, ("data_inicio",)),
            ({"nome": "Semana 1", "data_inicio": "2026-08-03"}, ("data_termino",)),
        ]

        for payload, campos_esperados in casos:
            with self.subTest(payload=payload):
                serializer = MicrocicloSerializer(data=payload)
                self.assertFalse(serializer.is_valid())
                for campo in campos_esperados:
                    self.assertIn(campo, serializer.errors)

    def test_us07_unitario_rejeita_datas_fora_do_mesociclo_ou_invertidas_rn04(self):
        """RN04: Impede cadastro com datas fora do mesociclo pai ou término < início."""
        meso = self._mesociclo_ativo_em_memoria()

        micro_fora = Microciclo(
            mesociclo=meso,
            nome="Semana Fora do Intervalo",
            data_inicio=date(2026, 7, 25),
            data_termino=date(2026, 9, 5),
        )
        with self.assertRaises(ValidationError) as ctx:
            micro_fora.clean()
        self.assertIn("data_inicio", ctx.exception.message_dict)
        self.assertIn("data_termino", ctx.exception.message_dict)

        casos_serializer = [
            ("data_termino", date(2026, 8, 10), date(2026, 8, 3)),
            ("data_inicio", date(2026, 7, 25), date(2026, 8, 9)),
            ("data_termino", date(2026, 8, 25), date(2026, 9, 5)),
        ]
        for campo_erro, inicio, termino in casos_serializer:
            with self.subTest(campo_erro=campo_erro, inicio=inicio, termino=termino):
                with self.assertRaises(DRFValidationError) as ctx_ser:
                    MicrocicloSerializer().validate(
                        {
                            "mesociclo": meso,
                            "nome": "Semana Inválida",
                            "data_inicio": inicio,
                            "data_termino": termino,
                        }
                    )
                self.assertIn(campo_erro, ctx_ser.exception.detail)


class MicrocicloEdicaoUnitTests(SimpleTestCase):
    """Testes unitários puros (em memória) da US08 / RF08 (Editar microciclo)."""

    def _mesociclo_em_memoria(self, meso_id=10, nome="ME1 - Preparatório"):
        macro = Macrociclo(
            id=1,
            codigo="MC-01",
            nome="Temporada 2026.2",
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 12, 20),
        )
        return Mesociclo(
            id=meso_id,
            macrociclo=macro,
            nome=nome,
            data_inicio=date(2026, 8, 1),
            data_termino=date(2026, 8, 31),
        )

    def _microciclo_em_memoria(self, meso=None):
        meso_pai = meso or self._mesociclo_em_memoria()
        return Microciclo(
            id=100,
            mesociclo=meso_pai,
            nome="Semana 1 - Aclimação",
            data_inicio=date(2026, 8, 2),
            data_termino=date(2026, 8, 8),
        )

    def test_us08_unitario_cenario1_edita_microciclo_preservando_vinculo_pai_e_sessao(self):
        """Cenário 1 / RN04: Edita microciclo mantendo mesociclo pai e sessão vinculada íntegros."""
        meso = self._mesociclo_em_memoria()
        microciclo = self._microciclo_em_memoria(meso)
        sessao = Sessao(
            id=200,
            microciclo=microciclo,
            sequencia=1,
            nome="Treino Tático 01",
            data=date(2026, 8, 5),
        )

        serializer = MicrocicloSerializer(
            instance=microciclo,
            data={
                "nome": "Semana 1 - Carga Intensa",
                "data_inicio": "2026-08-03",
                "data_termino": "2026-08-09",
            },
            partial=True,
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["nome"], "Semana 1 - Carga Intensa")
        self.assertEqual(serializer.validated_data["data_inicio"], date(2026, 8, 3))
        self.assertEqual(serializer.validated_data["data_termino"], date(2026, 8, 9))

        microciclo.nome = serializer.validated_data["nome"]
        microciclo.data_inicio = serializer.validated_data["data_inicio"]
        microciclo.data_termino = serializer.validated_data["data_termino"]
        microciclo.clean()
        sessao.clean()

        self.assertEqual(microciclo.mesociclo_id, meso.id)
        self.assertEqual(sessao.microciclo_id, microciclo.id)
        self.assertEqual(str(microciclo), "Semana 1 - Carga Intensa (2026-08-03 - 2026-08-09)")

    def test_us08_unitario_rn04_impede_alterar_ou_desvincular_mesociclo_pai(self):
        """RN04: Impede trocar ou desvincular o mesociclo pai durante a edição."""
        meso_original = self._mesociclo_em_memoria(meso_id=10, nome="ME1 - Original")
        outro_meso = self._mesociclo_em_memoria(meso_id=11, nome="ME2 - Outro")
        microciclo = self._microciclo_em_memoria(meso_original)

        with self.assertRaises(DRFValidationError) as ctx:
            MicrocicloSerializer(instance=microciclo).validate({"mesociclo": outro_meso})
        self.assertIn("mesociclo", ctx.exception.detail)

        for valor_invalido in (None, ""):
            with self.subTest(mesociclo=valor_invalido):
                serializer = MicrocicloSerializer(
                    instance=microciclo,
                    data={"mesociclo": valor_invalido},
                    partial=True,
                )
                self.assertFalse(serializer.is_valid())
                self.assertIn("mesociclo", serializer.errors)

    def test_us08_unitario_rn04_rejeita_edicao_com_datas_fora_do_mesociclo_ou_invertidas(self):
        """RN04: Impede edição com datas fora do mesociclo pai ou término < início."""
        microciclo = self._microciclo_em_memoria()

        casos = [
            ("data_inicio", {"data_inicio": "2026-07-25"}),
            ("data_termino", {"data_termino": "2026-09-05"}),
            ("data_termino", {"data_inicio": "2026-08-10", "data_termino": "2026-08-03"}),
        ]
        for campo_erro, payload in casos:
            with self.subTest(payload=payload):
                serializer = MicrocicloSerializer(
                    instance=microciclo,
                    data=payload,
                    partial=True,
                )
                self.assertFalse(serializer.is_valid())
                self.assertIn(campo_erro, serializer.errors)

    def test_us08_unitario_rn04_valida_integridade_temporal_da_sessao_vinculada(self):
        """RN04: Garante validação da sessão atrelada frente ao intervalo do microciclo."""
        microciclo = self._microciclo_em_memoria()
        sessao = Sessao(
            id=201,
            microciclo=microciclo,
            sequencia=1,
            nome="Sessão de Campo",
            data=date(2026, 8, 5),
        )
        sessao.clean()

        microciclo.data_inicio = date(2026, 8, 6)
        with self.assertRaises(ValidationError) as ctx:
            sessao.clean()
        self.assertIn("data", ctx.exception.message_dict)

    def test_us08_unitario_rejeita_edicao_com_nome_vazio_ou_espacos(self):
        """Cenário 1: Impede salvar edição de microciclo com nome vazio ou em branco."""
        microciclo = self._microciclo_em_memoria()
        for nome_invalido in ("", "   "):
            with self.subTest(nome=nome_invalido):
                serializer = MicrocicloSerializer(
                    instance=microciclo,
                    data={"nome": nome_invalido},
                    partial=True,
                )
                self.assertFalse(serializer.is_valid())
                self.assertIn("nome", serializer.errors)


class CiclosInfraTests(TestCase):
    """Valida o registro da aplicação ciclos e os endpoints de infraestrutura da API."""

    def test_app_ciclos_registered(self):
        app_config = apps.get_app_config("ciclos")
        self.assertEqual(app_config.name, "apps.ciclos")

    def test_api_root_endpoint(self):
        response = self.client.get(reverse("api-root"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("endpoints", response.json())

    def test_api_health_endpoint(self):
        response = self.client.get(reverse("api-health"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["status"], "healthy")


class MacrocicloApiTests(UsuarioAprovadoMixin, TestCase):
    """Valida o cadastro, a edição e as regras de macrociclos."""

    list_url = "/api/ciclos/macrociclos/"

    def dados_validos(self):
        return {
            "nome": "Temporada 2026.2 - Sub-17",
            "data_inicio": "2026-08-03",
            "data_termino": "2026-12-20",
        }

    def test_cadastra_macrociclo_com_dados_validos(self):
        response = self.client.post(
            self.list_url,
            self.dados_validos(),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Macrociclo.objects.count(), 1)
        self.assertEqual(response.json()["codigo"], "MC-01")
        self.assertEqual(
            response.json()["nome"],
            "Temporada 2026.2 - Sub-17",
        )

    def test_edita_macrociclo_existente(self):
        macrociclo = Macrociclo.objects.create(**self.dados_validos())

        response = self.client.patch(
            f"{self.list_url}{macrociclo.id}/",
            {"nome": "Temporada 2026.2 atualizada"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        macrociclo.refresh_from_db()
        self.assertEqual(macrociclo.nome, "Temporada 2026.2 atualizada")
        self.assertEqual(response.json()["codigo"], macrociclo.codigo)

    def test_rejeita_data_de_termino_anterior_a_data_de_inicio(self):
        dados = self.dados_validos()
        dados["data_inicio"] = "2026-12-20"
        dados["data_termino"] = "2026-08-03"

        response = self.client.post(
            self.list_url,
            dados,
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data_termino", response.json())
        self.assertEqual(Macrociclo.objects.count(), 0)


class MesocicloApiTests(UsuarioAprovadoMixin, TestCase):
    list_url = "/api/ciclos/mesociclos/"

    def setUp(self):
        super().setUp()
        self.macrociclo = Macrociclo.objects.create(
            nome="Temporada 2026",
            data_inicio="2026-01-01",
            data_termino="2026-12-31",
        )

    def dados_validos(self):
        return {
            "macrociclo": self.macrociclo.id,
            "nome": "Preparação física",
            "data_inicio": "2026-02-01",
            "data_termino": "2026-03-31",
        }

    def test_cadastra_mesociclo_associado_ao_macrociclo(self):
        """Cenário 1 (API): Salva mesociclo com nome, datas e macrociclo pai válido."""
        response = self.client.post(
            self.list_url,
            self.dados_validos(),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Mesociclo.objects.count(), 1)
        body = response.json()
        self.assertEqual(body["macrociclo"], self.macrociclo.id)
        self.assertEqual(body["nome"], "Preparação física")
        self.assertEqual(body["data_inicio"], "2026-02-01")
        self.assertEqual(body["data_termino"], "2026-03-31")

    def test_us04_api_cenario2_impede_cadastro_sem_macrociclo_pai_rn04(self):
        """Cenário 2 (Erro) / RN04 (API): Impede cadastro sem macrociclo pai válido."""
        casos = [
            {
                "nome": "Mesociclo sem pai",
                "data_inicio": "2026-02-01",
                "data_termino": "2026-03-31",
            },
            {
                "macrociclo": None,
                "nome": "Mesociclo pai nulo",
                "data_inicio": "2026-02-01",
                "data_termino": "2026-03-31",
            },
            {
                "macrociclo": 99999,
                "nome": "Mesociclo pai inexistente",
                "data_inicio": "2026-02-01",
                "data_termino": "2026-03-31",
            },
        ]

        for payload in casos:
            with self.subTest(macrociclo=payload.get("macrociclo", "<ausente>")):
                response = self.client.post(
                    self.list_url,
                    payload,
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("macrociclo", response.json())
                self.assertEqual(Mesociclo.objects.count(), 0)

    def test_us04_api_rejeita_campos_obrigatorios_ausentes(self):
        """Cenário 1/2 (API): Impede cadastro quando nome ou datas obrigatórias faltam."""
        response = self.client.post(
            self.list_url,
            {"macrociclo": self.macrociclo.id},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        body = response.json()
        self.assertIn("nome", body)
        self.assertIn("data_inicio", body)
        self.assertIn("data_termino", body)
        self.assertEqual(Mesociclo.objects.count(), 0)

    def test_edita_nome_sem_alterar_macrociclo(self):
        mesociclo = Mesociclo.objects.create(
            **{**self.dados_validos(), "macrociclo": self.macrociclo}
        )

        response = self.client.patch(
            f"{self.list_url}{mesociclo.id}/",
            {"nome": "Preparação física atualizada"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mesociclo.refresh_from_db()
        self.assertEqual(mesociclo.nome, "Preparação física atualizada")
        self.assertEqual(mesociclo.macrociclo_id, self.macrociclo.id)

    def test_rejeita_mesociclo_fora_do_macrociclo(self):
        dados = self.dados_validos()
        dados["data_termino"] = "2027-01-01"

        response = self.client.post(
            self.list_url,
            dados,
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data_termino", response.json())
        self.assertEqual(Mesociclo.objects.count(), 0)

    def test_us05_api_cenario1_edita_nome_e_datas_mantendo_arvore_intacta(self):
        """Cenário 1 (API): Atualiza nome/datas mantendo vínculo com pai e filhos intactos."""
        mesociclo = Mesociclo.objects.create(
            **{**self.dados_validos(), "macrociclo": self.macrociclo}
        )
        microciclo = Microciclo.objects.create(
            mesociclo=mesociclo,
            nome="Semana 1",
            data_inicio="2026-02-05",
            data_termino="2026-02-11",
        )

        response = self.client.patch(
            f"{self.list_url}{mesociclo.id}/",
            {
                "nome": "Preparação Específica",
                "data_inicio": "2026-02-02",
                "data_termino": "2026-04-15",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mesociclo.refresh_from_db()
        microciclo.refresh_from_db()
        self.assertEqual(mesociclo.nome, "Preparação Específica")
        self.assertEqual(str(mesociclo.data_inicio), "2026-02-02")
        self.assertEqual(str(mesociclo.data_termino), "2026-04-15")
        self.assertEqual(mesociclo.macrociclo_id, self.macrociclo.id)
        self.assertEqual(microciclo.mesociclo_id, mesociclo.id)

    def test_us05_api_cenario2_impede_desvincular_ou_trocar_macrociclo_pai_rn04(self):
        """Cenário 2 (Erro) / RN04 (API): Impede desvincular ou trocar o macrociclo pai."""
        outro_macro = Macrociclo.objects.create(
            nome="Temporada 2027",
            data_inicio="2027-01-01",
            data_termino="2027-12-31",
        )
        mesociclo = Mesociclo.objects.create(
            **{**self.dados_validos(), "macrociclo": self.macrociclo}
        )

        for payload in (
            {"macrociclo": outro_macro.id},
            {"macrociclo": None},
            {"macrociclo": ""},
        ):
            with self.subTest(payload=payload):
                response = self.client.patch(
                    f"{self.list_url}{mesociclo.id}/",
                    payload,
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("macrociclo", response.json())
                mesociclo.refresh_from_db()
                self.assertEqual(mesociclo.macrociclo_id, self.macrociclo.id)

    def test_us05_api_rejeita_edicao_com_datas_invalidas_rn04(self):
        """RN04 (API): Impede edição com término < início ou fora do macrociclo pai."""
        mesociclo = Mesociclo.objects.create(
            **{**self.dados_validos(), "macrociclo": self.macrociclo}
        )

        for payload in (
            {"data_inicio": "2026-03-10", "data_termino": "2026-03-01"},
            {"data_termino": "2027-01-15"},
        ):
            with self.subTest(payload=payload):
                response = self.client.patch(
                    f"{self.list_url}{mesociclo.id}/",
                    payload,
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("data_termino", response.json())
                mesociclo.refresh_from_db()
                self.assertEqual(str(mesociclo.data_termino), "2026-03-31")


class MicrocicloApiTests(UsuarioAprovadoMixin, TestCase):
    list_url = "/api/ciclos/microciclos/"

    def setUp(self):
        super().setUp()
        self.macrociclo = Macrociclo.objects.create(
            nome="Temporada 2026",
            data_inicio="2026-01-01",
            data_termino="2026-12-31",
        )
        self.mesociclo = Mesociclo.objects.create(
            macrociclo=self.macrociclo,
            nome="Preparação Geral",
            data_inicio="2026-02-01",
            data_termino="2026-03-31",
        )

    def dados_validos(self):
        return {
            "mesociclo": self.mesociclo.id,
            "nome": "Semana 1 - Aclimação",
            "data_inicio": "2026-02-02",
            "data_termino": "2026-02-08",
        }

    def test_cadastra_microciclo_associado_ao_mesociclo(self):
        """Cenário 1 (API): Salva microciclo com nome, datas e mesociclo pai válido."""
        response = self.client.post(
            self.list_url,
            self.dados_validos(),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Microciclo.objects.count(), 1)
        body = response.json()
        self.assertEqual(body["mesociclo"], self.mesociclo.id)
        self.assertEqual(body["nome"], "Semana 1 - Aclimação")
        self.assertEqual(body["data_inicio"], "2026-02-02")
        self.assertEqual(body["data_termino"], "2026-02-08")

    def test_us07_api_cenario2_impede_cadastro_sem_mesociclo_pai_rn04(self):
        """Cenário 2 (Erro) / RN04 (API): Impede cadastro sem mesociclo pai válido."""
        casos = [
            {
                "nome": "Semana sem pai",
                "data_inicio": "2026-02-02",
                "data_termino": "2026-02-08",
            },
            {
                "mesociclo": None,
                "nome": "Semana pai nulo",
                "data_inicio": "2026-02-02",
                "data_termino": "2026-02-08",
            },
            {
                "mesociclo": 99999,
                "nome": "Semana pai inexistente",
                "data_inicio": "2026-02-02",
                "data_termino": "2026-02-08",
            },
        ]

        for payload in casos:
            with self.subTest(mesociclo=payload.get("mesociclo", "<ausente>")):
                response = self.client.post(
                    self.list_url,
                    payload,
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("mesociclo", response.json())
                self.assertEqual(Microciclo.objects.count(), 0)

    def test_us07_api_cenario3_impede_cadastro_com_campos_obrigatorios_vazios(self):
        """Cenário 3 (Erro) (API): Impede cadastro quando nome ou datas não são preenchidos."""
        casos = [
            ({"mesociclo": self.mesociclo.id, "nome": ""}, ("nome", "data_inicio", "data_termino")),
            (
                {
                    "mesociclo": self.mesociclo.id,
                    "nome": "",
                    "data_inicio": "2026-02-02",
                    "data_termino": "2026-02-08",
                },
                ("nome",),
            ),
            (
                {
                    "mesociclo": self.mesociclo.id,
                    "nome": "Semana 1",
                    "data_termino": "2026-02-08",
                },
                ("data_inicio",),
            ),
            (
                {
                    "mesociclo": self.mesociclo.id,
                    "nome": "Semana 1",
                    "data_inicio": "2026-02-02",
                },
                ("data_termino",),
            ),
        ]

        for payload, campos_esperados in casos:
            with self.subTest(payload=payload):
                response = self.client.post(
                    self.list_url,
                    payload,
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                body = response.json()
                for campo in campos_esperados:
                    self.assertIn(campo, body)
                self.assertEqual(Microciclo.objects.count(), 0)

    def test_lista_microciclos(self):
        Microciclo.objects.create(**{**self.dados_validos(), "mesociclo": self.mesociclo})

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.json()), 1)

    def test_edita_microciclo_sem_alterar_mesociclo(self):
        microciclo = Microciclo.objects.create(
            **{**self.dados_validos(), "mesociclo": self.mesociclo}
        )

        response = self.client.patch(
            f"{self.list_url}{microciclo.id}/",
            {"nome": "Semana 1 - Carga Intensa"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        microciclo.refresh_from_db()
        self.assertEqual(microciclo.nome, "Semana 1 - Carga Intensa")
        self.assertEqual(microciclo.mesociclo_id, self.mesociclo.id)

    def test_rejeita_microciclo_fora_do_mesociclo(self):
        dados = self.dados_validos()
        dados["data_termino"] = "2026-04-05"  # Mesociclo termina em 2026-03-31

        response = self.client.post(
            self.list_url,
            dados,
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data_termino", response.json())
        self.assertEqual(Microciclo.objects.count(), 0)

    def test_rejeita_microciclo_com_data_termino_anterior_a_data_inicio(self):
        dados = self.dados_validos()
        dados["data_inicio"] = "2026-02-08"
        dados["data_termino"] = "2026-02-02"

        response = self.client.post(
            self.list_url,
            dados,
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data_termino", response.json())
        self.assertEqual(Microciclo.objects.count(), 0)

    def test_rejeita_alteracao_do_mesociclo_associado(self):
        outro_meso = Mesociclo.objects.create(
            macrociclo=self.macrociclo,
            nome="Outro Mesociclo",
            data_inicio="2026-04-01",
            data_termino="2026-04-30",
        )
        microciclo = Microciclo.objects.create(
            **{**self.dados_validos(), "mesociclo": self.mesociclo}
        )

        response = self.client.patch(
            f"{self.list_url}{microciclo.id}/",
            {"mesociclo": outro_meso.id},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("mesociclo", response.json())

    def test_us08_api_cenario1_edita_microciclo_sem_desconectar_sessoes_vinculadas(self):
        """Cenário 1 / RN04 (API): Atualiza microciclo preservando sessões vinculadas."""
        microciclo = Microciclo.objects.create(
            **{**self.dados_validos(), "mesociclo": self.mesociclo}
        )
        sessao_1 = Sessao.objects.create(
            microciclo=microciclo,
            nome="Treino Técnico 01",
            data="2026-02-04",
        )
        sessao_2 = Sessao.objects.create(
            microciclo=microciclo,
            nome="Treino Tático 02",
            data="2026-02-06",
        )

        response = self.client.patch(
            f"{self.list_url}{microciclo.id}/",
            {
                "nome": "Semana 1 - Ajustada",
                "data_inicio": "2026-02-03",
                "data_termino": "2026-02-10",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = response.json()
        self.assertEqual(body["nome"], "Semana 1 - Ajustada")
        self.assertEqual(body["data_inicio"], "2026-02-03")
        self.assertEqual(body["data_termino"], "2026-02-10")

        microciclo.refresh_from_db()
        sessao_1.refresh_from_db()
        sessao_2.refresh_from_db()
        self.assertEqual(microciclo.mesociclo_id, self.mesociclo.id)
        self.assertEqual(microciclo.sessoes.count(), 2)
        self.assertEqual(sessao_1.microciclo_id, microciclo.id)
        self.assertEqual(sessao_2.microciclo_id, microciclo.id)
        self.assertEqual(sessao_1.sequencia, 1)
        self.assertEqual(sessao_2.sequencia, 2)
        sessao_1.full_clean()
        sessao_2.full_clean()

    def test_us08_api_rn04_impede_edicao_invalida_preservando_microciclo_e_sessao(self):
        """RN04 (API): Rejeita desvincular pai ou datas inválidas mantendo sessão intacta."""
        microciclo = Microciclo.objects.create(
            **{**self.dados_validos(), "mesociclo": self.mesociclo}
        )
        sessao = Sessao.objects.create(
            microciclo=microciclo,
            nome="Treino Preservado",
            data="2026-02-05",
        )

        casos = [
            ("mesociclo", {"mesociclo": None}),
            ("mesociclo", {"mesociclo": ""}),
            ("data_termino", {"data_inicio": "2026-02-10", "data_termino": "2026-02-02"}),
            ("data_termino", {"data_termino": "2026-04-10"}),
        ]

        for campo_erro, payload in casos:
            with self.subTest(payload=payload):
                response = self.client.patch(
                    f"{self.list_url}{microciclo.id}/",
                    payload,
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(campo_erro, response.json())
                microciclo.refresh_from_db()
                sessao.refresh_from_db()
                self.assertEqual(microciclo.mesociclo_id, self.mesociclo.id)
                self.assertEqual(str(microciclo.data_termino), "2026-02-08")
                self.assertEqual(sessao.microciclo_id, microciclo.id)
