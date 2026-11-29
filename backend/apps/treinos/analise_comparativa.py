from collections import defaultdict
from dataclasses import dataclass
from datetime import date

from apps.ciclos.models import Microciclo

from .models import (
    NOMES_MESES_PT,
    TIPOLOGIAS_MAPA,
    AtividadeSessao,
    Sessao,
    _registrar_maior_tempo,
    identificador_atividade_distinta,
    normalizar_dimensao_espaco,
    normalizar_nome_comportamento,
)

MENSAGEM_COMPARATIVO_VAZIO = "Nenhuma atividade encontrada na temporada para os filtros aplicados."
CAMPOS_LISTA = {
    "momento_jogo": "momentos_jogo",
    "fase_jogo": "fases_jogo",
    "principio_tatico": "comportamentos",
}


def _percentual(valor, total):
    return round(valor * 100 / total, 2) if total else 0.0


@dataclass
class TempoPeriodo:
    liquido: int = 0
    filtrado: int = 0
    tem_dados: bool = False

    def incluir(self, tempo):
        self.liquido += tempo.liquido
        self.filtrado += tempo.filtrado
        self.tem_dados |= tempo.tem_dados

    def para_grafico(self):
        return {
            "minutos_totais_liquidos": self.liquido,
            "minutos_filtrados": self.filtrado,
            "percentual_tempo": _percentual(self.filtrado, self.liquido),
            "sem_dados": not self.tem_dados,
        }


def _chave_mes(data):
    return f"{data.year:04d}-{data.month:02d}"


def _meses_do_macrociclo(macrociclo):
    ano, mes = macrociclo.data_inicio.year, macrociclo.data_inicio.month
    fim = (macrociclo.data_termino.year, macrociclo.data_termino.month)
    while (ano, mes) <= fim:
        yield {
            "id": _chave_mes(date(ano, mes, 1)),
            "nome": f"{NOMES_MESES_PT[mes - 1]}/{ano}",
            "ano": ano,
            "mes": mes,
        }
        if mes == 12:
            ano, mes = ano + 1, 1
        else:
            mes += 1


def _consultar_periodos(macrociclo):
    mesociclos = macrociclo.mesociclos.order_by("data_inicio", "id").values("id", "nome")
    microciclos = Microciclo.objects.filter(mesociclo__macrociclo=macrociclo)
    sessoes = Sessao.objects.filter(
        microciclo__mesociclo__macrociclo=macrociclo,
        data__range=(macrociclo.data_inicio, macrociclo.data_termino),
    )
    return {
        "mesociclos": list(mesociclos),
        "microciclos": list(microciclos.order_by("data_inicio", "id").values("id", "nome")),
        "meses": list(_meses_do_macrociclo(macrociclo)),
        "sessoes": list(
            sessoes.order_by("data", "sequencia", "id").values(
                "id", "nome", "sequencia", "data", "microciclo_id", "microciclo__mesociclo_id"
            )
        ),
    }


def _normalizar_filtros(filtros):
    normalizados = {campo: normalizar_nome_comportamento(valor) for campo, valor in filtros.items()}
    if "tipologia" in filtros:
        valor = filtros["tipologia"].strip()
        normalizados["tipologia"] = normalizar_nome_comportamento(
            TIPOLOGIAS_MAPA.get(valor.upper(), valor)
        )
    if "dimensao_espaco" in filtros:
        normalizados["dimensao_espaco"] = normalizar_dimensao_espaco(filtros["dimensao_espaco"])
    return normalizados


def _corresponde(atividade, filtros):
    for campo, esperado in filtros.items():
        if not esperado:
            return False
        if campo in CAMPOS_LISTA:
            valores = getattr(atividade, CAMPOS_LISTA[campo])
            if not isinstance(valores, list) or not any(
                isinstance(valor, str) and normalizar_nome_comportamento(valor) == esperado
                for valor in valores
            ):
                return False
        elif campo == "tipologia":
            if normalizar_nome_comportamento(atividade.tipologia) != esperado:
                return False
        elif atividade.dimensao_espaco != esperado:
            return False
    return True


def _tempos_por_sessao(atividades, filtros):
    """Calcula a referência pela RN03 e as métricas dos registros correspondentes.

    Com filtro de conteúdo, cada registro contribui com sua duração integral,
    inclusive se for simultâneo. Essa atribuição ainda depende de validação do cliente.
    """
    maximos = {}
    tempos = defaultdict(TempoPeriodo)
    execucoes = set()
    distintas = set()

    for atividade in atividades:
        chave_ordem = (atividade.sessao_id, atividade.ordem)
        _registrar_maior_tempo(maximos, chave_ordem, atividade.tempo)
        if _corresponde(atividade, filtros):
            tempo = tempos[atividade.sessao_id]
            tempo.tem_dados = True
            tempo.filtrado += atividade.tempo
            execucoes.add(chave_ordem)
            distintas.add(identificador_atividade_distinta(atividade))

    for (sessao_id, _), minutos in maximos.items():
        tempos[sessao_id].liquido += minutos
    if not filtros:
        for tempo in tempos.values():
            tempo.filtrado = tempo.liquido

    return tempos, len(execucoes), len(distintas)


def _consolidar_periodos(periodos, tempos):
    comparativos = {grupo: defaultdict(TempoPeriodo) for grupo in periodos}
    total = TempoPeriodo()
    for sessao in periodos["sessoes"]:
        tempo = tempos[sessao["id"]]
        mesociclo_id = sessao.pop("microciclo__mesociclo_id")
        sessao["mesociclo_id"] = mesociclo_id
        comparativos["mesociclos"][mesociclo_id].incluir(tempo)
        comparativos["microciclos"][sessao["microciclo_id"]].incluir(tempo)
        comparativos["meses"][_chave_mes(sessao["data"])].incluir(tempo)
        comparativos["sessoes"][sessao["id"]] = tempo
        total.incluir(tempo)

    return total, {
        grupo: [periodo | comparativos[grupo][periodo["id"]].para_grafico() for periodo in itens]
        for grupo, itens in periodos.items()
    }


def calcular_analise_comparativa_treino(macrociclo, filtros):
    """US40: compara períodos cadastrados usando os tempos da temporada como referência."""
    periodos = _consultar_periodos(macrociclo)
    atividades = (
        AtividadeSessao.objects.filter(
            sessao_id__in=[sessao["id"] for sessao in periodos["sessoes"]]
        )
        .only(
            "sessao",
            "ordem",
            "tempo",
            "codigo",
            "nome",
            "tipologia",
            "atividade_biblioteca",
            "dimensao_espaco",
            *CAMPOS_LISTA.values(),
        )
        .order_by()
    )
    tempos, execucoes, distintas = _tempos_por_sessao(
        atividades.iterator(), _normalizar_filtros(filtros)
    )
    total, comparativos = _consolidar_periodos(periodos, tempos)

    return {
        "macrociclo": {"id": macrociclo.pk, "nome": macrociclo.nome},
        "indicadores": {
            "numero_sessoes": sum(tempo.tem_dados for tempo in tempos.values()),
            "minutos_totais_liquidos": total.liquido,
            "minutos_filtrados": total.filtrado,
            "numero_execucoes": execucoes,
            "atividades_distintas": distintas,
            "variabilidade": _percentual(distintas, execucoes),
        },
        "comparativos": comparativos,
        "estado_vazio": not total.tem_dados,
        "mensagem": None if total.tem_dados else MENSAGEM_COMPARATIVO_VAZIO,
    }
