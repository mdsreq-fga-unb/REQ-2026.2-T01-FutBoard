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
from .serializers import MacrocicloSerializer, MicrocicloSerializer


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
