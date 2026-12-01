import api from "./api.js";

export const MENSAGEM_COMPORTAMENTO_VAZIO =
  "Sem atividades com comportamento no período.";

export const ESTADO_VAZIO_COMPORTAMENTOS = {
  total_comportamentos_distintos: 0,
  minutos_totais_comportamentos: 0,
  minutos_totais_liquidos: 0,
  comportamentos: [],
  por_comportamento: [],
  estado_vazio: true,
  mensagem: MENSAGEM_COMPORTAMENTO_VAZIO,
};

/**
 * Busca da API os dados consolidados de comportamentos do treino (US38 / RF38).
 */
export async function buscarComportamentosTreino(filtros = {}) {
  const params = {};
  if (filtros.macrociclo) params.macrociclo = filtros.macrociclo;
  if (filtros.mesociclo) params.mesociclo = filtros.mesociclo;
  if (filtros.microciclo) params.microciclo = filtros.microciclo;
  if (filtros.mes) params.mes = filtros.mes;
  if (filtros.sessao) params.sessao = filtros.sessao;
  if (filtros.comportamento) params.comportamento = filtros.comportamento;
  if (filtros.principio_tatico) params.principio_tatico = filtros.principio_tatico;

  const resposta = await api.get("/treinos/comportamentos-treino/", { params });
  return resposta.data;
}

/**
 * Consolida os dados para o gráfico de barras horizontais de Comportamentos do Treino (US38 / RF38).
 *
 * Regras de Negócio aplicadas:
 * - [RN39] Distribuição de Comportamentos: Uma atividade pode conter múltiplos comportamentos
 *   táticos registrados, contabilizando o tempo integral da execução para cada comportamento vinculado.
 * - [RN03] Simultaneidade e contagem de tempo líquido: atividades com a mesma ordem na mesma sessão
 *   possuem maior tempo registrado contabilizado na duração líquida da sessão/período.
 * - [RN07] Estado vazio estável: quando não existirem treinos com comportamentos no período filtrado,
 *   retorna ESTADO_VAZIO_COMPORTAMENTOS com visual neutro e a mensagem:
 *   "Sem atividades com comportamento no período."
 */
export function calcularDadosComportamentosLocais(
  todasSessoes,
  { microciclo, mes, macrociclo, mesociclo } = {},
  dadosApi = []
) {
  let sessoesFiltradas = Array.isArray(todasSessoes) ? todasSessoes : [];

  if (macrociclo) {
    sessoesFiltradas = sessoesFiltradas.filter(
      (s) => String(s.macrocicloId ?? s.macrociclo) === String(macrociclo)
    );
  }

  if (mesociclo) {
    sessoesFiltradas = sessoesFiltradas.filter(
      (s) => String(s.mesocicloId ?? s.mesociclo) === String(mesociclo)
    );
  }

  if (microciclo) {
    sessoesFiltradas = sessoesFiltradas.filter(
      (s) => String(s.microcicloId ?? s.microciclo) === String(microciclo)
    );
  }

  if (mes) {
    sessoesFiltradas = sessoesFiltradas.filter((s) => {
      if (s.mes && String(s.mes) === String(mes)) return true;
      if (s.data) {
        const partes = String(s.data).split("-");
        if (partes.length >= 2) {
          const mesNum = parseInt(partes[1], 10);
          return String(mesNum) === String(mes);
        }
      }
      return false;
    });
  }

  // Se a API já retornou comportamentos consolidados válidos, prioriza os dados da API
  if (Array.isArray(dadosApi) && dadosApi.length > 0) {
    const itensApi = dadosApi
      .map((item, idx) => {
        if (!item || typeof item !== "object") return null;
        const nome = String(
          item.nome || item.comportamento || item.rotulo || item.codigo || ""
        ).trim();
        const minutos = Number(item.minutos ?? item.tempo ?? 0);
        if (!nome || !Number.isFinite(minutos) || minutos <= 0) return null;
        return {
          id: item.id ?? `api-comp-${idx}`,
          codigo: item.codigo || nome,
          nome,
          minutos,
          percentual_tempo: Number(item.percentual_tempo ?? 0),
          execucoes: Number(item.execucoes) > 0 ? Number(item.execucoes) : 1,
        };
      })
      .filter(Boolean);

    if (itensApi.length > 0) {
      const minutosTotais = itensApi.reduce((acc, it) => acc + (it.minutos || 0), 0);
      return {
        total_comportamentos_distintos: itensApi.length,
        minutos_totais_comportamentos: minutosTotais,
        minutos_totais_liquidos: minutosTotais,
        comportamentos: itensApi,
        por_comportamento: itensApi,
        estado_vazio: false,
        mensagem: null,
      };
    }
  }

  // Agrupamento local aplicando RN39 e RN03
  const agrupado = {};
  const temposGlobaisOrdem = {};

  for (const sessao of sessoesFiltradas) {
    const atividades = Array.isArray(sessao?.atividades) ? sessao.atividades : [];

    for (const atv of atividades) {
      const tempo = Number(atv?.tempo ?? atv?.minutos ?? 0);
      if (!Number.isFinite(tempo) || tempo <= 0) continue;

      const comps = Array.isArray(atv?.comportamentos)
        ? atv.comportamentos
        : Array.isArray(atv?.principios_taticos)
          ? atv.principios_taticos
          : [];

      if (comps.length === 0) continue;

      const ordem = atv.ordem !== undefined && atv.ordem !== null ? atv.ordem : 1;
      const chaveOrdem = `${sessao.id || sessao.sequencia || 0}-${ordem}`;

      if (!(chaveOrdem in temposGlobaisOrdem) || tempo > temposGlobaisOrdem[chaveOrdem]) {
        temposGlobaisOrdem[chaveOrdem] = tempo;
      }

      // RN39: cada comportamento da atividade recebe o tempo da execução
      const nomesProcessados = new Set();
      for (const compItem of comps) {
        let nome = "";
        if (compItem && typeof compItem === "object") {
          nome = String(compItem.nome || compItem.comportamento || compItem.rotulo || "").trim();
        } else {
          nome = String(compItem || "").trim();
        }

        if (!nome) continue;
        const chaveNormalizada = nome.toLowerCase();
        if (nomesProcessados.has(chaveNormalizada)) continue;
        nomesProcessados.add(chaveNormalizada);

        if (!agrupado[chaveNormalizada]) {
          agrupado[chaveNormalizada] = {
            id: `comp-${chaveNormalizada.replace(/\s+/g, "-")}`,
            codigo: nome,
            nome,
            tempos_ordem: {},
            execucoes: 0,
          };
        }

        const dadosComp = agrupado[chaveNormalizada];
        if (!(chaveOrdem in dadosComp.tempos_ordem) || tempo > dadosComp.tempos_ordem[chaveOrdem]) {
          dadosComp.tempos_ordem[chaveOrdem] = tempo;
        }
        dadosComp.execucoes += 1;
      }
    }
  }

  const chaves = Object.keys(agrupado);
  if (chaves.length === 0) {
    return ESTADO_VAZIO_COMPORTAMENTOS;
  }

  const minutosTotaisLiquidos = Object.values(temposGlobaisOrdem).reduce((acc, t) => acc + t, 0);

  const listaComportamentos = chaves.map((chave) => {
    const dados = agrupado[chave];
    const minutosLiquidos = Object.values(dados.tempos_ordem).reduce((acc, t) => acc + t, 0);
    const perc =
      minutosTotaisLiquidos > 0
        ? Number(((minutosLiquidos / minutosTotaisLiquidos) * 100).toFixed(1))
        : 0;

    return {
      id: dados.id,
      codigo: dados.codigo,
      nome: dados.nome,
      minutos: minutosLiquidos,
      percentual_tempo: perc,
      execucoes: Object.keys(dados.tempos_ordem).length,
    };
  });

  listaComportamentos.sort((a, b) => {
    if (b.minutos !== a.minutos) return b.minutos - a.minutos;
    return a.nome.localeCompare(b.nome, "pt-BR");
  });

  const somaMinutosComportamentos = listaComportamentos.reduce((acc, it) => acc + it.minutos, 0);

  return {
    total_comportamentos_distintos: listaComportamentos.length,
    minutos_totais_comportamentos: somaMinutosComportamentos,
    minutos_totais_liquidos: minutosTotaisLiquidos,
    comportamentos: listaComportamentos,
    por_comportamento: listaComportamentos,
    estado_vazio: false,
    mensagem: null,
  };
}
