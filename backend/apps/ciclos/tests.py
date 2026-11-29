"""Testes do módulo de Ciclos e da API de periodização."""

from datetime import date

from django.apps import apps
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.exceptions import ValidationError as DRFValidationError

from apps.usuarios.test_utils import UsuarioAprovadoMixin

from .models import Macrociclo, Mesociclo, Microciclo
from .serializers import MacrocicloSerializer, MesocicloSerializer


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
        response = self.client.post(
            self.list_url,
            self.dados_validos(),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Mesociclo.objects.count(), 1)
        self.assertEqual(response.json()["macrociclo"], self.macrociclo.id)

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
        response = self.client.post(
            self.list_url,
            self.dados_validos(),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Microciclo.objects.count(), 1)
        self.assertEqual(response.json()["mesociclo"], self.mesociclo.id)
        self.assertEqual(response.json()["nome"], "Semana 1 - Aclimação")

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
