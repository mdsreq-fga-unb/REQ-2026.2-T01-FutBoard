"""Testes unitários puros (em memória) da US32 / RF32 (Registrar atributo técnico)."""

from datetime import date
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from rest_framework.exceptions import ValidationError as DRFValidationError

from apps.ciclos.models import Macrociclo, Mesociclo, Microciclo

from .models import (
    AtividadeBiblioteca,
    AtividadeSessao,
    AtributoTecnico,
    Sessao,
    preparar_nome_atributo_tecnico,
)
from .serializers import (
    AtividadeBibliotecaSerializer,
    AtividadeSessaoSerializer,
    AtributoTecnicoSerializer,
)


class AtributoTecnicoUs32UnitTests(SimpleTestCase):
    """Testes unitários puros (sem banco) da US32 / RF32 (Atributos técnicos)."""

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
            data_termino=date(2026, 5, 31),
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

    def test_us32_unitario_cenario1_rejeita_atributo_em_branco_no_modelo_e_serializers(self):
        """Cenário 1: Não permite cadastro de atributo técnico vazio ou só com espaços."""
        for nome_invalido in ("", "   ", "\t\n"):
            with self.subTest(nome=repr(nome_invalido)):
                atributo = AtributoTecnico(nome=nome_invalido)
                with self.assertRaises(ValidationError) as ctx_model:
                    atributo.clean()
                self.assertIn("nome", ctx_model.exception.message_dict)

                ser_cat = AtributoTecnicoSerializer(data={"nome": nome_invalido})
                self.assertFalse(ser_cat.is_valid())
                self.assertIn("nome", ser_cat.errors)

        for ser in (AtividadeBibliotecaSerializer(), AtividadeSessaoSerializer()):
            for lista_invalida in ([""], ["Passe curto", "   "], ["\t"]):
                with self.subTest(serializer=ser.__class__.__name__, lista=lista_invalida):
                    with self.assertRaises(DRFValidationError):
                        ser.validate_atributos_tecnicos(lista_invalida)

    def test_us32_unitario_cenario2_permite_multiplos_atributos_tecnicos_normalizados(self):
        """Cenário 2: Permite cadastrar múltiplos atributos por vez normalizando espaços."""
        entrada = ["  Domínio   orientado  ", "Passe curto", "Passe  curto", "Finalização"]
        esperado = ["Domínio orientado", "Passe curto", "Finalização"]

        ser_bib = AtividadeBibliotecaSerializer()
        ser_ses = AtividadeSessaoSerializer()
        self.assertEqual(ser_bib.validate_atributos_tecnicos(entrada), esperado)
        self.assertEqual(ser_ses.validate_atributos_tecnicos(entrada), esperado)

        atv_bib = AtividadeBiblioteca(
            nome="Exercício Técnico",
            tipologia="Dinâmica de Passe",
            tipo_ssp="Dirigido",
            atributos_tecnicos=esperado,
        )
        atv_bib.clean()
        self.assertEqual(atv_bib.atributos_tecnicos, esperado)

    def test_us32_unitario_rn32_atributos_tecnicos_permanecem_opcionais(self):
        """RN32: Permite salvar atividade sem atributos técnicos quando não é objetivo central."""
        sessao = self._sessao_em_memoria()

        atv_bib = AtividadeBiblioteca(
            nome="Rondo Tático",
            tipologia="Rondo",
            tipo_ssp="Especial",
        )
        atv_bib.clean()
        self.assertEqual(atv_bib.atributos_tecnicos, [])

        atv_ses = AtividadeSessao(
            sessao=sessao,
            nome="Rondo Tático",
            tipologia="Rondo",
            tipo_ssp="Especial",
            ordem=1,
            tempo=15,
        )
        atv_ses.clean()
        self.assertEqual(atv_ses.atributos_tecnicos, [])

        for ser in (AtividadeBibliotecaSerializer(), AtividadeSessaoSerializer()):
            self.assertEqual(ser.validate_atributos_tecnicos([]), [])
            self.assertEqual(ser.validate_atributos_tecnicos(None), [])

    def test_us32_unitario_normaliza_nome_e_gera_chave_equivalente_sem_acento_ou_caixa(self):
        """Normaliza espaços e gera chave idêntica para variações de caixa e acentuação."""
        nome_1, chave_1 = preparar_nome_atributo_tecnico("  Domínio   orientado  ")
        nome_2, chave_2 = preparar_nome_atributo_tecnico("DOMINIO ORIENTADO")

        self.assertEqual(nome_1, "Domínio orientado")
        self.assertEqual(chave_1, chave_2)
        self.assertEqual(len(chave_1), 64)

        atributo = AtributoTecnico(nome="  Domínio   orientado  ")
        atributo.clean()
        self.assertEqual(atributo.nome, "Domínio orientado")
        self.assertEqual(atributo.chave_normalizada, chave_1)
        self.assertEqual(str(atributo), "Domínio orientado")

    def test_us32_unitario_rejeita_duplicata_no_catalogo_sem_banco(self):
        """Serializer rejeita criação quando o atributo técnico já existe no catálogo."""
        existente = AtributoTecnico(id=1, nome="Domínio orientado")
        serializer = AtributoTecnicoSerializer()

        with patch.object(
            AtributoTecnico.objects,
            "get_or_create",
            return_value=(existente, False),
        ):
            with self.assertRaises(DRFValidationError) as ctx:
                serializer.create({"nome": "DOMINIO ORIENTADO"})

        self.assertIn("nome", ctx.exception.detail)

    def test_us32_unitario_rejeita_tipos_invalidos_no_catalogo_e_nas_atividades(self):
        """Rejeita valores não-string ou estruturas não-lista para atributos técnicos."""
        for invalido in (123, None, ["Passe"], {"nome": "Passe"}):
            with self.subTest(catalogo=invalido):
                ser_cat = AtributoTecnicoSerializer(data={"nome": invalido})
                self.assertFalse(ser_cat.is_valid())
                self.assertIn("nome", ser_cat.errors)

        for ser in (AtividadeBibliotecaSerializer(), AtividadeSessaoSerializer()):
            for invalido in ("Passe curto", {"a": 1}, [123], [None]):
                with self.subTest(serializer=ser.__class__.__name__, valor=invalido):
                    with self.assertRaises(DRFValidationError):
                        ser.validate_atributos_tecnicos(invalido)
