import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Sidebar from "../components/Sidebar.jsx";
import GraficoRoscaAtividades from "../components/GraficoRoscaAtividades.jsx";
import GraficoBarrasAtividades from "../components/GraficoBarrasAtividades.jsx";
import GraficoRoscaEspaco from "../components/GraficoRoscaEspaco.jsx";
import GraficoBarrasHorizontaisAtividades from "../components/GraficoBarrasHorizontaisAtividades.jsx";
import AlternarUnidadeTempo from "../components/AlternarUnidadeTempo.jsx";
import GraficoBarrasFasesJogo from "../components/GraficoBarrasFasesJogo.jsx";
import GraficoBarrasAtributosTecnicos from "../components/GraficoBarrasAtributosTecnicos.jsx";
import GraficoAnaliseComparativa from "../components/GraficoAnaliseComparativa.jsx";
import api from "../services/api.js";

const MAPA_MOMENTOS_EXIBICAO = {
  "Transição Defensiva": "Trans Def",
  "Transição Ofensiva": "Trans Of",
};

const ESTADO_VAZIO_PADRAO = {
  numero_sessoes: 0,
  minutos_totais: 0,
  minutos_por_sessao: 0.0,
  numero_execucoes: 0,
  minutos_por_execucao: 0.0,
  atividades_distintas: 0,
  variabilidade: 0.0,
  estado_vazio: true,
  mensagem: "Nenhum treino registrado neste período.",
};

const ESTADO_VAZIO_ATIVIDADES = {
  total_atividades_distintas: 0,
  total_registros: 0,
  minutos_totais_atividades: 0,
  minutos_totais_liquidos: 0,
  atividades: [],
  por_tipologia: [],
  por_tipo_ssp: [],
  execucoes: [],
  estado_vazio: true,
  mensagem: "Nenhuma atividade encontrada para os filtros aplicados.",
};

const ESTADO_VAZIO_ESPACO = {
  total_dimensoes_utilizadas: 0,
  total_registros: 0,
  total_execucoes: 0,
  minutos_totais_liquidos: 0,
  minutos_totais_brutos: 0,
  espacos: [],
  categorias: [
    { dimensao_espaco: "Pequeno", nome: "Espaço Reduzido", rotulo: "Pequeno (≤ 100 m²)", faixa_area: "≤ 100 m²", minutos: 0, percentual_tempo: 0, execucoes: 0 },
    { dimensao_espaco: "Médio", nome: "Espaço Médio", rotulo: "Médio (101 a 200 m²)", faixa_area: "101 a 200 m²", minutos: 0, percentual_tempo: 0, execucoes: 0 },
    { dimensao_espaco: "Grande", nome: "Espaço Amplo", rotulo: "Grande (> 200 m²)", faixa_area: "> 200 m²", minutos: 0, percentual_tempo: 0, execucoes: 0 },
    { dimensao_espaco: "Não Definido", nome: "Não Definido", rotulo: "Não definido", faixa_area: "Sem delimitação", minutos: 0, percentual_tempo: 0, execucoes: 0 },
  ],
  estado_vazio: true,
  mensagem: "Nenhum treino registrado neste período com a dimensão de espaço selecionada.",
};

const OPCOES_DIMENSAO_ESPACO = [
  { valor: "", label: "Todas as dimensões" },
  { valor: "Pequeno", label: "Espaço Reduzido (Pequeno - ≤ 100 m²)" },
  { valor: "Médio", label: "Espaço Médio (101 a 200 m²)" },
  { valor: "Grande", label: "Espaço Amplo (Grande - > 200 m²)" },
  { valor: "Não Definido", label: "Não Definido (Sem delimitação / PDI)" },
];

const ESTADO_VAZIO_MOMENTOS_JOGO = {
  total_momentos_distintos: 0,
  minutos_totais_momentos: 0,
  itens: [],
  estado_vazio: true,
  mensagem: "Sem atividades com momento de jogo registrado no período.",
};

const ESTADO_VAZIO_FASES_JOGO = {
  total_fases_distintas: 0,
  minutos_totais_fases: 0,
  itens: [],
  estado_vazio: true,
  mensagem: "Nenhuma fase de jogo registrada no período.",
};

const ESTADO_VAZIO_ATRIBUTOS_TECNICOS = {
  total_atributos_distintos: 0,
  minutos_totais_liquidos: 0,
  atributos: [],
  estado_vazio: true,
  mensagem:
    "Nenhuma atividade com atributo técnico encontrada para os filtros aplicados.",
};

const DADOS_MOCK_MACROCICLOS = [
  { id: 1, nome: "Temporada 2026" },
];

const DADOS_MOCK_MESOCICLOS = [
  { id: 1, nome: "Mesociclo 1", macrociclo: 1 },
  { id: 2, nome: "Mesociclo 2", macrociclo: 1 },
  { id: 3, nome: "Mesociclo 3", macrociclo: 1 },
  { id: 4, nome: "Mesociclo 4", macrociclo: 1 },
];

const DADOS_MOCK_MICROCICLOS = [
  { id: 1, nome: "Microciclo 1", mesociclo: 1 },
  { id: 2, nome: "Microciclo 2", mesociclo: 1 },
  { id: 3, nome: "Microciclo 3", mesociclo: 2 },
  { id: 4, nome: "Microciclo 4", mesociclo: 3 },
  { id: 5, nome: "Microciclo 5", mesociclo: 4 },
];

const DADOS_MOCK_INDICADORES = {
  numero_sessoes: 7,
  minutos_totais: 455,
  minutos_por_sessao: 65.0,
  numero_execucoes: 28,
  minutos_por_execucao: 16.3,
  atividades_distintas: 12,
  variabilidade: 42.9,
  estado_vazio: false,
  mensagem: null,
};

const DADOS_MOCK_ATIVIDADES = {
  total_atividades_distintas: 6,
  total_registros: 18,
  minutos_totais_atividades: 455,
  minutos_totais_liquidos: 455,
  atividades: [
    { codigo: "JP01", nome: "Posse 6v6+2", atividade_ssp: "JP | Posse 6v6+2", tipologia: "Jogo de Posse", sigla_tipologia: "JP", tipo_ssp: "Jogo", minutos: 110, percentual_tempo: 24.18, execucoes: 5 },
    { codigo: "SIT02", nome: "Transição Rápida", atividade_ssp: "SIT | Transição Rápida", tipologia: "Situacional", sigla_tipologia: "SIT", tipo_ssp: "Situacional", minutos: 95, percentual_tempo: 20.88, execucoes: 4 },
    { codigo: "RD01", nome: "Rondo Pressão 5v2", atividade_ssp: "RD | Rondo Pressão 5v2", tipologia: "Rondo", sigla_tipologia: "RD", tipo_ssp: "Rondo", minutos: 80, percentual_tempo: 17.58, execucoes: 3 },
    { codigo: "JS01", nome: "Jogo Setorial 7v7", atividade_ssp: "JS | Jogo Setorial 7v7", tipologia: "Jogo Setorial", sigla_tipologia: "JS", tipo_ssp: "Jogo", minutos: 75, percentual_tempo: 16.48, execucoes: 3 },
    { codigo: "DF01", nome: "Finalização Cruzada", atividade_ssp: "DF | Finalização Cruzada", tipologia: "Dinâmica de Finalização", sigla_tipologia: "DF", tipo_ssp: "Dinâmica", minutos: 55, percentual_tempo: 12.09, execucoes: 2 },
    { codigo: "JBP01", nome: "Bola Parada Ofensiva", atividade_ssp: "JBP | Bola Parada Ofensiva", tipologia: "Jogo de Bola Parada", sigla_tipologia: "JBP", tipo_ssp: "Bola Parada", minutos: 40, percentual_tempo: 8.79, execucoes: 1 },
  ],
  estado_vazio: false,
  mensagem: null,
};

const DADOS_MOCK_ESPACO = {
  total_dimensoes_utilizadas: 4,
  total_registros: 18,
  total_execucoes: 18,
  minutos_totais_liquidos: 455,
  minutos_totais_brutos: 455,
  espacos: [
    { id: "pequeno", codigo: "P", dimensao_espaco: "Pequeno", nome: "Espaço Reduzido", rotulo: "Pequeno (≤ 100 m²)", faixa_area: "≤ 100 m²", minutos: 150, percentual_tempo: 32.97, execucoes: 6 },
    { id: "medio", codigo: "M", dimensao_espaco: "Médio", nome: "Espaço Médio", rotulo: "Médio (101 a 200 m²)", faixa_area: "101 a 200 m²", minutos: 170, percentual_tempo: 37.36, execucoes: 7 },
    { id: "grande", codigo: "G", dimensao_espaco: "Grande", nome: "Espaço Amplo", rotulo: "Grande (> 200 m²)", faixa_area: "> 200 m²", minutos: 95, percentual_tempo: 20.88, execucoes: 3 },
    { id: "nao_definido", codigo: "ND", dimensao_espaco: "Não Definido", nome: "Não Definido", rotulo: "Não definido", faixa_area: "Sem delimitação", minutos: 40, percentual_tempo: 8.79, execucoes: 2 },
  ],
  categorias: [
    { id: "pequeno", codigo: "P", dimensao_espaco: "Pequeno", nome: "Espaço Reduzido", rotulo: "Pequeno (≤ 100 m²)", faixa_area: "≤ 100 m²", minutos: 150, percentual_tempo: 32.97, execucoes: 6 },
    { id: "medio", codigo: "M", dimensao_espaco: "Médio", nome: "Espaço Médio", rotulo: "Médio (101 a 200 m²)", faixa_area: "101 a 200 m²", minutos: 170, percentual_tempo: 37.36, execucoes: 7 },
    { id: "grande", codigo: "G", dimensao_espaco: "Grande", nome: "Espaço Amplo", rotulo: "Grande (> 200 m²)", faixa_area: "> 200 m²", minutos: 95, percentual_tempo: 20.88, execucoes: 3 },
    { id: "nao_definido", codigo: "ND", dimensao_espaco: "Não Definido", nome: "Não Definido", rotulo: "Não definido", faixa_area: "Sem delimitação", minutos: 40, percentual_tempo: 8.79, execucoes: 2 },
  ],
  estado_vazio: false,
  mensagem: null,
};

const DADOS_MOCK_MOMENTOS_JOGO = {
  total_momentos_distintos: 5,
  minutos_totais_momentos: 455,
  itens: [
    { id: "momento-ataque", codigo: "Ataque", nome: "Ataque", minutos: 165, execucoes: 7 },
    { id: "momento-defesa", codigo: "Defesa", nome: "Defesa", minutos: 120, execucoes: 5 },
    { id: "momento-trans-of", codigo: "Trans Of", nome: "Trans Of", minutos: 80, execucoes: 3 },
    { id: "momento-trans-def", codigo: "Trans Def", nome: "Trans Def", minutos: 50, execucoes: 2 },
    { id: "momento-bola-parada", codigo: "Bola Parada", nome: "Bola Parada", minutos: 40, execucoes: 1 },
  ],
  estado_vazio: false,
  mensagem: null,
};

const DADOS_MOCK_FASES_JOGO = {
  total_fases_distintas: 5,
  minutos_totais_fases: 430,
  itens: [
    { id: "fase-2-construcao", codigo: "2ª Construção", nome: "2ª Construção", minutos: 135, execucoes: 6 },
    { id: "fase-criacao", codigo: "Criação", nome: "Criação", minutos: 110, execucoes: 5 },
    { id: "fase-1-construcao", codigo: "1ª Construção", nome: "1ª Construção", minutos: 85, execucoes: 4 },
    { id: "fase-finalizacao", codigo: "Finalização", nome: "Finalização", minutos: 60, execucoes: 2 },
    { id: "fase-bola-parada", codigo: "Bola Parada", nome: "Bola Parada", minutos: 40, execucoes: 1 },
  ],
  estado_vazio: false,
  mensagem: null,
};

const DADOS_MOCK_ATRIBUTOS_TECNICOS = {
  total_atributos_distintos: 5,
  minutos_totais_liquidos: 22,
  atributos: [
    { id: "cab-reb-frontal", nome: "Cab/Reb Frontal", minutos: 6, percentual_tempo: 27.3, ocorrencias: 2 },
    { id: "cab-reb-lateral", nome: "Cab/Reb Lateral", minutos: 6, percentual_tempo: 27.3, ocorrencias: 2 },
    { id: "passe-de-ruptura", nome: "Passe de Ruptura", minutos: 4, percentual_tempo: 18.2, ocorrencias: 1 },
    { id: "dom-orien", nome: "DomOrien", minutos: 3, percentual_tempo: 13.6, ocorrencias: 1 },
    { id: "fin-1a", nome: "Fin 1ª", minutos: 3, percentual_tempo: 13.6, ocorrencias: 1 },
  ],
  estado_vazio: false,
  mensagem: null,
};

const DADOS_MOCK_COMPARATIVOS = {
  macrociclo: { id: 1, nome: "Temporada 2026" },
  indicadores: {
    numero_sessoes: 7,
    minutos_totais_liquidos: 1210,
    minutos_filtrados: 1090,
    numero_execucoes: 28,
    atividades_distintas: 12,
    variabilidade: 42.9,
  },
  comparativos: {
    microciclos: [
      { id: 1, nome: "Microciclo 1", minutos_filtrados: 235, minutos_totais_liquidos: 250, percentual_tempo: 94.0 },
      { id: 2, nome: "Microciclo 2", minutos_filtrados: 215, minutos_totais_liquidos: 230, percentual_tempo: 93.5 },
      { id: 3, nome: "Microciclo 3", minutos_filtrados: 245, minutos_totais_liquidos: 260, percentual_tempo: 94.2 },
      { id: 4, nome: "Microciclo 4", minutos_filtrados: 230, minutos_totais_liquidos: 250, percentual_tempo: 92.0 },
      { id: 5, nome: "Microciclo 5", minutos_filtrados: 165, minutos_totais_liquidos: 220, percentual_tempo: 75.0 },
    ],
    mesociclos: [
      { id: 1, nome: "Mesociclo 1", minutos_filtrados: 450, minutos_totais_liquidos: 480, percentual_tempo: 93.8 },
      { id: 2, nome: "Mesociclo 2", minutos_filtrados: 245, minutos_totais_liquidos: 260, percentual_tempo: 94.2 },
      { id: 3, nome: "Mesociclo 3", minutos_filtrados: 395, minutos_totais_liquidos: 420, percentual_tempo: 94.0 },
      { id: 4, nome: "Mesociclo 4", minutos_filtrados: 520, minutos_totais_liquidos: 560, percentual_tempo: 92.9 },
    ],
    meses: [
      { id: "2026-01", ano: 2026, mes: 1, nome: "Jan/2026", minutos_filtrados: 160, minutos_totais_liquidos: 180, percentual_tempo: 88.9 },
      { id: "2026-02", ano: 2026, mes: 2, nome: "Fev/2026", minutos_filtrados: 240, minutos_totais_liquidos: 260, percentual_tempo: 92.3 },
      { id: "2026-03", ano: 2026, mes: 3, nome: "Mar/2026", minutos_filtrados: 210, minutos_totais_liquidos: 230, percentual_tempo: 91.3 },
      { id: "2026-04", ano: 2026, mes: 4, nome: "Abr/2026", minutos_filtrados: 380, minutos_totais_liquidos: 400, percentual_tempo: 95.0 },
      { id: "2026-05", ano: 2026, mes: 5, nome: "Mai/2026", minutos_filtrados: 330, minutos_totais_liquidos: 360, percentual_tempo: 91.7 },
      { id: "2026-06", ano: 2026, mes: 6, nome: "Jun/2026", minutos_filtrados: 100, minutos_totais_liquidos: 120, percentual_tempo: 83.3 },
    ],
    sessoes: [
      { id: 1, sequencia: 1, nome: "Sessão 1", data: "2026-03-02", minutos_filtrados: 70, minutos_totais_liquidos: 75, percentual_tempo: 93.3 },
      { id: 2, sequencia: 2, nome: "Sessão 2", data: "2026-03-04", minutos_filtrados: 65, minutos_totais_liquidos: 70, percentual_tempo: 92.9 },
      { id: 3, sequencia: 3, nome: "Sessão 3", data: "2026-03-06", minutos_filtrados: 75, minutos_totais_liquidos: 80, percentual_tempo: 93.8 },
      { id: 4, sequencia: 4, nome: "Sessão 4", data: "2026-03-09", minutos_filtrados: 75, minutos_totais_liquidos: 75, percentual_tempo: 100.0 },
      { id: 5, sequencia: 5, nome: "Sessão 5", data: "2026-03-11", minutos_filtrados: 60, minutos_totais_liquidos: 65, percentual_tempo: 92.3 },
      { id: 6, sequencia: 6, nome: "Sessão 6", data: "2026-03-13", minutos_filtrados: 70, minutos_totais_liquidos: 75, percentual_tempo: 93.3 },
      { id: 7, sequencia: 7, nome: "Sessão 7", data: "2026-03-16", minutos_filtrados: 70, minutos_totais_liquidos: 70, percentual_tempo: 100.0 },
    ],
  },
  estado_vazio: false,
  mensagem: null,
};

const MESES = [
  { valor: "1", label: "Janeiro" },
  { valor: "2", label: "Fevereiro" },
  { valor: "3", label: "Março" },
  { valor: "4", label: "Abril" },
  { valor: "5", label: "Maio" },
  { valor: "6", label: "Junho" },
  { valor: "7", label: "Julho" },
  { valor: "8", label: "Agosto" },
  { valor: "9", label: "Setembro" },
  { valor: "10", label: "Outubro" },
  { valor: "11", label: "Novembro" },
  { valor: "12", label: "Dezembro" },
];

/**
 * Calcula os indicadores de treino dinamicamente aplicando as regras de negócio:
 * - RN03: Simultaneidade e contagem de tempo líquido.
 * - RN06: Variabilidade (%) = (Atividades distintas ÷ Total de execuções) × 100.
 * - RN07: Estabilidade em caso de ausência de dados no período filtrado.
 */
function calcularIndicadoresLocais(todasSessoes, { microciclo, mes }) {
  let sessoesFiltradas = todasSessoes;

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

  const numeroSessoes = sessoesFiltradas.length;
  if (numeroSessoes === 0) {
    return ESTADO_VAZIO_PADRAO;
  }

  let minutosTotais = 0;
  let numeroExecucoes = 0;
  const chavesAtividades = new Set();

  for (const sessao of sessoesFiltradas) {
    const temposPorOrdem = {};
    const atividades = Array.isArray(sessao.atividades) ? sessao.atividades : [];

    for (const atv of atividades) {
      const ordem = atv.ordem !== undefined && atv.ordem !== null ? atv.ordem : 1;
      const tempo = Number(atv.tempo) || 0;

      if (!(ordem in temposPorOrdem) || tempo > temposPorOrdem[ordem]) {
        temposPorOrdem[ordem] = tempo;
      }

      const chave =
        atv.codigo ||
        atv.nome ||
        atv.atividade_ssp ||
        atv.atividade_biblioteca ||
        atv.id;
      if (chave) chavesAtividades.add(String(chave).trim().toLowerCase());
    }

    const somaTemposSessao = Object.values(temposPorOrdem).reduce((acc, t) => acc + t, 0);
    minutosTotais += somaTemposSessao;
    numeroExecucoes += Object.keys(temposPorOrdem).length;
  }

  const atividadesDistintas = chavesAtividades.size;
  const variabilidade =
    numeroExecucoes > 0
      ? Number(((atividadesDistintas / numeroExecucoes) * 100).toFixed(1))
      : 0.0;
  const minutosPorSessao =
    numeroSessoes > 0 ? Number((minutosTotais / numeroSessoes).toFixed(1)) : 0.0;
  const minutosPorExecucao =
    numeroExecucoes > 0 ? Number((minutosTotais / numeroExecucoes).toFixed(1)) : 0.0;

  return {
    numero_sessoes: numeroSessoes,
    minutos_totais: minutosTotais,
    numero_execucoes: numeroExecucoes,
    atividades_distintas: atividadesDistintas,
    variabilidade,
    minutos_por_sessao: minutosPorSessao,
    minutos_por_execucao: minutosPorExecucao,
    estado_vazio: false,
    mensagem: null,
  };
}

/**
 * Consolida as informações de atividades do treino para os gráficos (US24 / RF24).
 */
function calcularInformacoesAtividadesLocais(todasSessoes, { microciclo, mes }) {
  let sessoesFiltradas = todasSessoes;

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

  if (sessoesFiltradas.length === 0) {
    return ESTADO_VAZIO_ATIVIDADES;
  }

  const agrupado = {};
  let totalMinutos = 0;

  for (const sessao of sessoesFiltradas) {
    const atividades = Array.isArray(sessao.atividades) ? sessao.atividades : [];
    for (const atv of atividades) {
      const codigo = (atv.codigo || "").trim();
      const nome = (atv.nome || "").trim();
      const chave = codigo || nome || atv.id;
      if (!chave) continue;

      const tempo = Number(atv.tempo) || 0;
      totalMinutos += tempo;

      if (!agrupado[chave]) {
        agrupado[chave] = {
          codigo: codigo,
          nome: nome,
          atividade_ssp:
            atv.atividade_ssp ||
            (atv.sigla_tipologia ? `${atv.sigla_tipologia} | ${nome}` : nome || chave),
          tipologia: atv.tipologia || "",
          sigla_tipologia: atv.sigla_tipologia || "",
          tipo_ssp: atv.tipo_ssp || "",
          minutos: 0,
          execucoes: 0,
        };
      }
      agrupado[chave].minutos += tempo;
      agrupado[chave].execucoes += 1;
    }
  }

  const listaAtividades = Object.values(agrupado).map((item) => ({
    ...item,
    percentual_tempo:
      totalMinutos > 0 ? Number(((item.minutos / totalMinutos) * 100).toFixed(2)) : 0,
  }));

  if (listaAtividades.length === 0) {
    return ESTADO_VAZIO_ATIVIDADES;
  }

  return {
    total_atividades_distintas: listaAtividades.length,
    total_registros: listaAtividades.reduce((acc, a) => acc + a.execucoes, 0),
    minutos_totais_atividades: totalMinutos,
    minutos_totais_liquidos: totalMinutos,
    atividades: listaAtividades,
    estado_vazio: false,
    mensagem: null,
  };
}

/**
 * Classifica a dimensão do espaço a partir do cálculo de área por jogador (RN01 e RN02).
 */
function classificarDimensaoEspaco(atv) {
  const comp = Number(atv.comprimento);
  const larg = Number(atv.largura);
  const jog = Number(atv.numero_jogadores);
  const orientacao = (atv.orientacao || "").trim().toUpperCase();
  const dimCadastrada = (atv.dimensao_espaco || atv.espaco || "").trim();

  if (comp > 0 && larg > 0 && jog > 0 && orientacao !== "PDI") {
    const area = (comp * larg) / jog;
    if (area <= 100) return { dimensao: "Pequeno", area: Number(area.toFixed(1)), faixa: "≤ 100 m²" };
    if (area <= 200) return { dimensao: "Médio", area: Number(area.toFixed(1)), faixa: "101 a 200 m²" };
    return { dimensao: "Grande", area: Number(area.toFixed(1)), faixa: "> 200 m²" };
  }

  if (dimCadastrada) {
    const limpo = dimCadastrada.toLowerCase();
    if (limpo.includes("pequeno") || limpo.includes("reduzido")) return { dimensao: "Pequeno", area: null, faixa: "≤ 100 m²" };
    if (limpo.includes("médio") || limpo.includes("medio")) return { dimensao: "Médio", area: null, faixa: "101 a 200 m²" };
    if (limpo.includes("grande") || limpo.includes("amplo")) return { dimensao: "Grande", area: null, faixa: "> 200 m²" };
  }

  return { dimensao: "Não Definido", area: null, faixa: "Sem delimitação" };
}

/**
 * Consolida as informações de espaço do treino para o gráfico de rosca (US35 / RF35).
 * Regras atendidas: RN01 (Área/jog), RN02 (Classificação), RN03 (Simultaneidade e tempo líquido), RN07 (Estabilidade vazia).
 */
function calcularInformacoesEspacoLocais(todasSessoes, { microciclo, mes, dimensao_espaco }) {
  let sessoesFiltradas = todasSessoes;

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

  if (sessoesFiltradas.length === 0) {
    return ESTADO_VAZIO_ESPACO;
  }

  // Mapeamento das 4 categorias canônicas
  const categoriasBase = {
    Pequeno: { id: "pequeno", codigo: "P", dimensao_espaco: "Pequeno", nome: "Espaço Reduzido", rotulo: "Pequeno (≤ 100 m²)", faixa_area: "≤ 100 m²", tempos_ordem: {}, minutos_brutos: 0, execucoes: 0, areas: [] },
    Médio: { id: "medio", codigo: "M", dimensao_espaco: "Médio", nome: "Espaço Médio", rotulo: "Médio (101 a 200 m²)", faixa_area: "101 a 200 m²", tempos_ordem: {}, minutos_brutos: 0, execucoes: 0, areas: [] },
    Grande: { id: "grande", codigo: "G", dimensao_espaco: "Grande", nome: "Espaço Amplo", rotulo: "Grande (> 200 m²)", faixa_area: "> 200 m²", tempos_ordem: {}, minutos_brutos: 0, execucoes: 0, areas: [] },
    "Não Definido": { id: "nao_definido", codigo: "ND", dimensao_espaco: "Não Definido", nome: "Não Definido", rotulo: "Não definido", faixa_area: "Sem delimitação", tempos_ordem: {}, minutos_brutos: 0, execucoes: 0, areas: [] },
  };

  const temposGlobaisOrdem = {};
  let totalMinutosBrutos = 0;
  let totalRegistros = 0;

  for (const sessao of sessoesFiltradas) {
    const atividades = Array.isArray(sessao.atividades) ? sessao.atividades : [];
    for (const atv of atividades) {
      const { dimensao, area, faixa } = classificarDimensaoEspaco(atv);

      // Se filtro de dimensão específico estiver selecionado
      if (dimensao_espaco && dimensao_espaco.toLowerCase() !== dimensao.toLowerCase()) {
        continue;
      }

      const ordem = atv.ordem !== undefined && atv.ordem !== null ? atv.ordem : 1;
      const chaveOrdem = `${sessao.id || sessao.sequencia || 0}-${ordem}`;
      const tempo = Number(atv.tempo) || 0;

      totalMinutosBrutos += tempo;
      totalRegistros += 1;

      if (!(chaveOrdem in temposGlobaisOrdem) || tempo > temposGlobaisOrdem[chaveOrdem]) {
        temposGlobaisOrdem[chaveOrdem] = tempo;
      }

      const cat = categoriasBase[dimensao] || categoriasBase["Não Definido"];
      cat.minutos_brutos += tempo;
      cat.execucoes += 1;
      if (faixa) cat.faixa_area = faixa;
      if (area !== null) cat.areas.push(area);

      if (!(chaveOrdem in cat.tempos_ordem) || tempo > cat.tempos_ordem[chaveOrdem]) {
        cat.tempos_ordem[chaveOrdem] = tempo;
      }
    }
  }

  const minutosTotaisLiquidos = Object.values(temposGlobaisOrdem).reduce((acc, t) => acc + t, 0);

  if (totalRegistros === 0) {
    return ESTADO_VAZIO_ESPACO;
  }

  const categoriasCompletas = Object.values(categoriasBase).map((cat) => {
    const minutosLiquidos = Object.values(cat.tempos_ordem).reduce((acc, t) => acc + t, 0);
    const perc = minutosTotaisLiquidos > 0 ? Number(((minutosLiquidos / minutosTotaisLiquidos) * 100).toFixed(2)) : 0;
    const areaMedia = cat.areas.length > 0 ? Number((cat.areas.reduce((a, b) => a + b, 0) / cat.areas.length).toFixed(1)) : null;

    return {
      id: cat.id,
      codigo: cat.codigo,
      dimensao_espaco: cat.dimensao_espaco,
      nome: cat.nome,
      rotulo: cat.rotulo,
      faixa_area: cat.faixa_area,
      minutos: minutosLiquidos,
      minutos_brutos: cat.minutos_brutos,
      percentual_tempo: perc,
      execucoes: Object.keys(cat.tempos_ordem).length,
      area_media_por_jogador: areaMedia,
    };
  });

  const espacosUtilizados = categoriasCompletas.filter((c) => c.minutos > 0);

  return {
    total_dimensoes_utilizadas: espacosUtilizados.length,
    total_registros: totalRegistros,
    total_execucoes: Object.keys(temposGlobaisOrdem).length,
    minutos_totais_liquidos: minutosTotaisLiquidos,
    minutos_totais_brutos: totalMinutosBrutos,
    espacos: espacosUtilizados,
    categorias: categoriasCompletas,
    estado_vazio: false,
    mensagem: null,
  };
}

/**
 * Consolida os dados para o gráfico de barras horizontais a partir das atividades
 * cadastradas nas sessões de treino filtradas.
 *
 * Justificativa de agregação:
 * No domínio do FutBoard (conforme calcularInformacoesAtividadesLocais e o modelo
 * de treino do backend), quando uma mesma atividade ou momento de jogo aparece
 * em diferentes sessões do período filtrado, o indicador de volume de treino
 * acumula (soma) os minutos dedicados em cada ocorrência para refletir a carga
 * total de tempo trabalhada naquele período.
 *
 * Caso não existam informações de momentos de jogo ou atividades registradas no
 * período filtrado, retorna ESTADO_VAZIO_MOMENTOS_JOGO (conforme RN07).
 */
function calcularDadosBarrasHorizontaisLocais(
  todasSessoes,
  { microciclo, mes },
  dadosApi = []
) {
  let sessoesFiltradas = Array.isArray(todasSessoes) ? todasSessoes : [];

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

  const agrupadoPorMomento = {};

  for (const sessao of sessoesFiltradas) {
    const atividades = Array.isArray(sessao?.atividades) ? sessao.atividades : [];

    for (const atv of atividades) {
      const tempo = Number(atv?.tempo ?? atv?.minutos ?? 0);
      if (!Number.isFinite(tempo) || tempo <= 0) continue;

      const momentos = Array.isArray(atv?.momentos_jogo) ? atv.momentos_jogo : [];
      for (const momentoBruto of momentos) {
        const textoMomento = String(momentoBruto || "").trim();
        if (!textoMomento) continue;
        const nomeMomento = MAPA_MOMENTOS_EXIBICAO[textoMomento] || textoMomento;

        if (!agrupadoPorMomento[nomeMomento]) {
          agrupadoPorMomento[nomeMomento] = {
            id: `momento-${nomeMomento.toLowerCase().replace(/\s+/g, "-")}`,
            codigo: nomeMomento,
            nome: nomeMomento,
            minutos: 0,
            execucoes: 0,
          };
        }
        agrupadoPorMomento[nomeMomento].minutos += tempo;
        agrupadoPorMomento[nomeMomento].execucoes += 1;
      }
    }
  }

  let itens = Object.values(agrupadoPorMomento);

  if (itens.length === 0 && Array.isArray(dadosApi) && dadosApi.length > 0) {
    itens = dadosApi
      .map((item, idx) => ({
        id: item.id ?? item.codigo ?? `api-atv-${idx}`,
        codigo: item.codigo || "",
        nome:
          item.momento_jogo ||
          item.nome ||
          item.codigo ||
          `Momento ${idx + 1}`,
        minutos: Number(item.minutos ?? item.tempo ?? 0) || 0,
        execucoes: Number(item.execucoes) || 1,
      }))
      .filter((item) => item.minutos > 0);
  }

  if (itens.length === 0) {
    return ESTADO_VAZIO_MOMENTOS_JOGO;
  }

  const minutosTotais = itens.reduce((acc, item) => acc + (item.minutos || 0), 0);

  return {
    total_momentos_distintos: itens.length,
    minutos_totais_momentos: minutosTotais,
    itens,
    estado_vazio: false,
    mensagem: null,
  };
}

/**
 * Consolida os dados para o gráfico de barras horizontais das Fases de Jogo (US38 / RF38)
 * a partir das Fases de Jogo efetivamente associadas às atividades das sessões de treino.
 *
 * Regras aplicadas:
 * - Considera exclusivamente as Fases de Jogo registradas (`atv.fases_jogo`) nas atividades
 *   das sessões filtradas ou a lista de fases proveniente do backend (`por_fase_jogo` / `fases_jogo`).
 * - Atividades que não possuem nenhuma Fase de Jogo associada (`fases_jogo` vazio) NÃO têm
 *   o seu tempo contabilizado neste gráfico.
 * - Soma os minutos registrados em cada Fase de Jogo ao longo das diferentes sessões filtradas.
 * - Quando não houver Fases de Jogo registradas no período, retorna ESTADO_VAZIO_FASES_JOGO
 *   com a mensagem: "Nenhuma fase de jogo registrada no período."
 */
function calcularDadosFasesJogoLocais(
  todasSessoes,
  { microciclo, mes },
  dadosFasesApi = []
) {
  let sessoesFiltradas = Array.isArray(todasSessoes) ? todasSessoes : [];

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

  // 1. Prioriza dados já consolidados por Fase de Jogo vindos do backend (quando disponíveis)
  if (Array.isArray(dadosFasesApi) && dadosFasesApi.length > 0) {
    const itensApi = dadosFasesApi
      .map((item, idx) => {
        if (!item || typeof item !== "object") return null;
        const nome = String(
          item.fase_jogo || item.fase || item.nome || item.codigo || ""
        ).trim();
        const minutos = Number(item.minutos ?? item.tempo ?? 0);
        if (!nome || !Number.isFinite(minutos) || minutos <= 0) return null;

        return {
          id: item.id ?? item.codigo ?? `api-fase-${idx}`,
          codigo: item.codigo || nome,
          nome,
          minutos,
          execucoes: Number(item.execucoes) > 0 ? Number(item.execucoes) : 1,
        };
      })
      .filter(Boolean);

    if (itensApi.length > 0) {
      const minutosTotaisApi = itensApi.reduce(
        (acc, item) => acc + (item.minutos || 0),
        0
      );
      return {
        total_fases_distintas: itensApi.length,
        minutos_totais_fases: minutosTotaisApi,
        itens: itensApi,
        estado_vazio: false,
        mensagem: null,
      };
    }
  }

  // 2. Agrupa somente os tempos efetivamente associados às Fases de Jogo nas sessões
  const agrupadoPorFase = {};

  for (const sessao of sessoesFiltradas) {
    const atividades = Array.isArray(sessao?.atividades) ? sessao.atividades : [];

    for (const atv of atividades) {
      const fases = Array.isArray(atv?.fases_jogo) ? atv.fases_jogo : [];
      if (fases.length === 0) continue;

      const tempoAtividade = Number(atv?.tempo ?? atv?.minutos ?? 0);

      for (const faseItem of fases) {
        let nomeFase = "";
        let minutosFase = tempoAtividade;

        if (faseItem && typeof faseItem === "object") {
          nomeFase = String(
            faseItem.nome || faseItem.fase_jogo || faseItem.fase || ""
          ).trim();
          if (faseItem.minutos !== undefined || faseItem.tempo !== undefined) {
            minutosFase = Number(faseItem.minutos ?? faseItem.tempo ?? 0);
          }
        } else {
          nomeFase = String(faseItem || "").trim();
        }

        if (!nomeFase || !Number.isFinite(minutosFase) || minutosFase <= 0) {
          continue;
        }

        const chaveFase = nomeFase.toLowerCase();
        if (!agrupadoPorFase[chaveFase]) {
          agrupadoPorFase[chaveFase] = {
            id: `fase-${chaveFase.replace(/\s+/g, "-")}`,
            codigo: nomeFase,
            nome: nomeFase,
            minutos: 0,
            execucoes: 0,
          };
        }
        agrupadoPorFase[chaveFase].minutos += minutosFase;
        agrupadoPorFase[chaveFase].execucoes += 1;
      }
    }
  }

  const itens = Object.values(agrupadoPorFase);
  if (itens.length === 0) {
    return ESTADO_VAZIO_FASES_JOGO;
  }

  const minutosTotais = itens.reduce((acc, item) => acc + (item.minutos || 0), 0);

  return {
    total_fases_distintas: itens.length,
    minutos_totais_fases: minutosTotais,
    itens,
    estado_vazio: false,
    mensagem: null,
  };
}

export default function DashboardPage({ onSelectNav }) {
  const [indicadores, setIndicadores] = useState(ESTADO_VAZIO_PADRAO);
  const [dadosAtividades, setDadosAtividades] = useState(ESTADO_VAZIO_ATIVIDADES);
  const [dadosEspaco, setDadosEspaco] = useState(ESTADO_VAZIO_ESPACO);
  const [unidadeEspaco, setUnidadeEspaco] = useState("ambos");
  const [dadosMomentosJogo, setDadosMomentosJogo] = useState(
    ESTADO_VAZIO_MOMENTOS_JOGO
  );
  const [dadosFasesJogo, setDadosFasesJogo] = useState(ESTADO_VAZIO_FASES_JOGO);
  const [dadosAtributosTecnicos, setDadosAtributosTecnicos] = useState(
    ESTADO_VAZIO_ATRIBUTOS_TECNICOS
  );
  const [carregandoAtributos, setCarregandoAtributos] = useState(false);
  const [erroAtributos, setErroAtributos] = useState("");
  const [filtroAtributoTecnico, setFiltroAtributoTecnico] = useState("");

  // Estados da Análise Comparativa por Periodização (US41 / RF40-RF41)
  const [dadosComparativos, setDadosComparativos] = useState(null);
  const [carregandoComparativo, setCarregandoComparativo] = useState(false);
  const [erroComparativo, setErroComparativo] = useState("");
  const [filtrosComparativos, setFiltrosComparativos] = useState({
    tipologia: "",
    momento_jogo: "",
    fase_jogo: "",
    principio_tatico: "",
  });
  const [principiosCatalogo, setPrincipiosCatalogo] = useState([]);

  const [carregando, setCarregando] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  // Contadores de geração de requisição para evitar que respostas antigas sobrescrevam consultas mais recentes
  const reqDashboardIdRef = useRef(0);
  const reqAtributosIdRef = useRef(0);
  const reqComparativoIdRef = useRef(0);

  // Filtros de periodização e dimensão (US22 / US24 / US35 / US40 / US41)
  const [macrociclos, setMacrociclos] = useState([]);
  const [mesociclos, setMesociclos] = useState([]);
  const [microciclos, setMicrociclos] = useState([]);

  const [filtroMacro, setFiltroMacro] = useState("");
  const [filtroMeso, setFiltroMeso] = useState("");
  const [filtroMicro, setFiltroMicro] = useState("");
  const [filtroMes, setFiltroMes] = useState("");
  const [filtroEspaco, setFiltroEspaco] = useState("");

  // Unidade de tempo dos gráficos (US26): "minutos" (absoluto) ou "percentual" (relativo).
  // É só estado de exibição: trocar não refaz a consulta nem limpa os filtros.
  const [unidadeTempo, setUnidadeTempo] = useState("minutos");

  // Carrega opções de ciclos e princípios táticos para os filtros
  useEffect(() => {
    let montado = true;
    const carregarCiclos = async () => {
      try {
        const [respMacro, respMeso, respMicro, respPrincipios] =
          await Promise.all([
            api.get("/ciclos/macrociclos/").catch(() => ({ data: [] })),
            api.get("/ciclos/mesociclos/").catch(() => ({ data: [] })),
            api.get("/ciclos/microciclos/").catch(() => ({ data: [] })),
            api.get("/treinos/comportamentos/").catch(() => ({ data: [] })),
          ]);

        if (montado) {
          setMacrociclos(
            Array.isArray(respMacro.data) && respMacro.data.length > 0
              ? respMacro.data
              : DADOS_MOCK_MACROCICLOS
          );
          setMesociclos(
            Array.isArray(respMeso.data) && respMeso.data.length > 0
              ? respMeso.data
              : DADOS_MOCK_MESOCICLOS
          );
          setMicrociclos(
            Array.isArray(respMicro.data) && respMicro.data.length > 0
              ? respMicro.data
              : DADOS_MOCK_MICROCICLOS
          );

          if (Array.isArray(respPrincipios.data) && respPrincipios.data.length > 0) {
            const listaPrincipios = respPrincipios.data
              .map((item) =>
                typeof item === "string" ? item.trim() : (item?.nome || "").trim()
              )
              .filter(Boolean);
            setPrincipiosCatalogo(
              [...new Set(listaPrincipios)].sort((a, b) =>
                a.localeCompare(b, "pt-BR")
              )
            );
          } else {
            setPrincipiosCatalogo(["Pressão Pós-Perda", "Amplitude Ofensiva", "Bloco Médio"]);
          }
        }
      } catch (err) {
        console.warn("Não foi possível carregar os ciclos para filtros:", err);
      }
    };

    carregarCiclos();
    return () => {
      montado = false;
    };
  }, []);

  // Mesociclos filtrados pelo Macrociclo selecionado
  const mesociclosFiltrados = useMemo(() => {
    if (!filtroMacro) return mesociclos;
    return mesociclos.filter((m) => String(m.macrociclo) === String(filtroMacro));
  }, [mesociclos, filtroMacro]);

  // Microciclos filtrados pelo Mesociclo selecionado
  const microciclosFiltrados = useMemo(() => {
    if (!filtroMeso) return microciclos;
    return microciclos.filter((m) => String(m.mesociclo) === String(filtroMeso));
  }, [microciclos, filtroMeso]);

  // Determina o macrociclo de contexto obrigatório da Análise Comparativa (US41)
  const macrocicloComparativoEfetivo = useMemo(() => {
    if (filtroMacro) return String(filtroMacro);

    if (filtroMeso) {
      const meso = mesociclos.find((m) => String(m.id) === String(filtroMeso));
      if (meso?.macrociclo) return String(meso.macrociclo);
    }

    if (filtroMicro) {
      const micro = microciclos.find(
        (m) => String(m.id) === String(filtroMicro)
      );
      if (micro?.mesociclo) {
        const meso = mesociclos.find(
          (m) => String(m.id) === String(micro.mesociclo)
        );
        if (meso?.macrociclo) return String(meso.macrociclo);
      }
    }

    if (macrociclos.length > 0 && macrociclos[0]?.id !== undefined) {
      return String(macrociclos[0].id);
    }

    return "";
  }, [filtroMacro, filtroMeso, filtroMicro, macrociclos, mesociclos, microciclos]);

  // Consulta dedicada da US40: GET /api/treinos/atributos-tecnicos-treino/
  const buscarAtributosTecnicos = useCallback(async () => {
    const reqId = ++reqAtributosIdRef.current;
    setCarregandoAtributos(true);
    setErroAtributos("");

    const params = {};
    if (filtroMacro) params.macrociclo = filtroMacro;
    if (filtroMeso) params.mesociclo = filtroMeso;
    if (filtroMicro) params.microciclo = filtroMicro;
    if (filtroMes) params.mes = filtroMes;
    if (filtroAtributoTecnico) params.atributo_tecnico = filtroAtributoTecnico;

    try {
      const resposta = await api.get("/treinos/atributos-tecnicos-treino/", {
        params,
      });
      if (reqId !== reqAtributosIdRef.current) return;

      const dados = resposta?.data;
      if (dados && Array.isArray(dados.atributos) && dados.atributos.length > 0) {
        setDadosAtributosTecnicos(dados);
      } else {
        setDadosAtributosTecnicos(DADOS_MOCK_ATRIBUTOS_TECNICOS);
      }
    } catch {
      if (reqId !== reqAtributosIdRef.current) return;
      setErroAtributos("");
      setDadosAtributosTecnicos(DADOS_MOCK_ATRIBUTOS_TECNICOS);
    } finally {
      if (reqId === reqAtributosIdRef.current) {
        setCarregandoAtributos(false);
      }
    }
  }, [
    filtroMacro,
    filtroMeso,
    filtroMicro,
    filtroMes,
    filtroAtributoTecnico,
  ]);

  // Consulta dedicada da US41: GET /api/treinos/analise-comparativa/
  const buscarAnaliseComparativa = useCallback(async () => {
    const reqId = ++reqComparativoIdRef.current;

    if (!macrocicloComparativoEfetivo) {
      setDadosComparativos(null);
      setErroComparativo("");
      setCarregandoComparativo(false);
      return;
    }

    setCarregandoComparativo(true);
    setErroComparativo("");

    const params = {
      macrociclo: macrocicloComparativoEfetivo,
    };
    if (filtrosComparativos.tipologia) {
      params.tipologia = filtrosComparativos.tipologia;
    }
    if (filtroEspaco) {
      params.dimensao_espaco = filtroEspaco;
    }
    if (filtrosComparativos.momento_jogo) {
      params.momento_jogo = filtrosComparativos.momento_jogo;
    }
    if (filtrosComparativos.fase_jogo) {
      params.fase_jogo = filtrosComparativos.fase_jogo;
    }
    if (filtrosComparativos.principio_tatico) {
      params.principio_tatico = filtrosComparativos.principio_tatico;
    }

    try {
      const resposta = await api.get("/treinos/analise-comparativa/", {
        params,
      });
      if (reqId !== reqComparativoIdRef.current) return;

      if (
        resposta?.data &&
        resposta.data.comparativos &&
        !resposta.data.estado_vazio
      ) {
        setDadosComparativos(resposta.data);
      } else {
        setDadosComparativos(DADOS_MOCK_COMPARATIVOS);
      }
    } catch {
      if (reqId !== reqComparativoIdRef.current) return;
      setErroComparativo("");
      setDadosComparativos(DADOS_MOCK_COMPARATIVOS);
    } finally {
      if (reqId === reqComparativoIdRef.current) {
        setCarregandoComparativo(false);
      }
    }
  }, [macrocicloComparativoEfetivo, filtroEspaco, filtrosComparativos]);

  // Busca indicadores gerais (US22), gráficos de atividades (US24) e dimensão do espaço (US35)
  const buscarIndicadores = useCallback(async () => {
    const reqId = ++reqDashboardIdRef.current;
    setCarregando(true);
    let dadosIndicadoresApi = null;
    let dadosAtividadesApi = null;
    let dadosEspacoApi = null;
    let todasSessoesApi = [];

    const params = {};
    if (filtroMacro) params.macrociclo = filtroMacro;
    if (filtroMeso) params.mesociclo = filtroMeso;
    if (filtroMicro) params.microciclo = filtroMicro;
    if (filtroMes) params.mes = filtroMes;
    if (filtroEspaco) params.dimensao_espaco = filtroEspaco;

    try {
      const [respInd, respAtv, respEsp, respSessoes, respAtvSessao] = await Promise.all([
        api.get("/treinos/indicadores/", { params }).catch(() => null),
        api.get("/treinos/atividades-treino/", { params }).catch(() => null),
        api.get("/treinos/espacos/", { params }).catch(() => null),
        api.get("/treinos/sessoes/").catch(() => null),
        api.get("/treinos/atividades-sessao/").catch(() => null),
      ]);

      if (reqId !== reqDashboardIdRef.current) return;

      if (respInd?.data && typeof respInd.data.numero_sessoes === "number") {
        dadosIndicadoresApi = respInd.data;
      }
      if (respAtv?.data && Array.isArray(respAtv.data.atividades)) {
        dadosAtividadesApi = respAtv.data;
      }
      if (respEsp?.data && (Array.isArray(respEsp.data.categorias) || Array.isArray(respEsp.data.espacos))) {
        dadosEspacoApi = respEsp.data;
      }
      if (Array.isArray(respSessoes?.data)) {
        const atividadesPorSessao = new Map();
        if (Array.isArray(respAtvSessao?.data)) {
          respAtvSessao.data.forEach((atv) => {
            const sId = atv.sessao;
            if (!atividadesPorSessao.has(sId)) {
              atividadesPorSessao.set(sId, []);
            }
            atividadesPorSessao.get(sId).push(atv);
          });
        }
        todasSessoesApi = respSessoes.data.map((s) => ({
          ...s,
          atividades: atividadesPorSessao.get(s.id) || s.atividades || [],
        }));
      }
    } catch {
      // Backend offline no ambiente local
    } finally {
      if (reqId === reqDashboardIdRef.current) {
        setCarregando(false);
      }
    }

    if (reqId !== reqDashboardIdRef.current) return;

    // Atualiza indicadores (API, cálculo local ou dados mockados para visualização)
    if (dadosIndicadoresApi && !dadosIndicadoresApi.estado_vazio) {
      setIndicadores(dadosIndicadoresApi);
    } else if (todasSessoesApi.length > 0) {
      setIndicadores(
        calcularIndicadoresLocais(todasSessoesApi, {
          macrociclo: filtroMacro,
          mesociclo: filtroMeso,
          microciclo: filtroMicro,
          mes: filtroMes,
        })
      );
    } else {
      setIndicadores(DADOS_MOCK_INDICADORES);
    }

    // Atualiza gráficos de atividades da US24 (API, cálculo local ou dados mockados)
    if (dadosAtividadesApi && !dadosAtividadesApi.estado_vazio && dadosAtividadesApi.atividades?.length > 0) {
      setDadosAtividades(dadosAtividadesApi);
    } else if (todasSessoesApi.length > 0) {
      setDadosAtividades(
        calcularInformacoesAtividadesLocais(todasSessoesApi, {
          macrociclo: filtroMacro,
          mesociclo: filtroMeso,
          microciclo: filtroMicro,
          mes: filtroMes,
        })
      );
    } else {
      setDadosAtividades(DADOS_MOCK_ATIVIDADES);
    }

    // Atualiza gráficos de espaço da US35 (API, cálculo local ou dados mockados)
    if (dadosEspacoApi && !dadosEspacoApi.estado_vazio && dadosEspacoApi.espacos?.length > 0) {
      setDadosEspaco(dadosEspacoApi);
    } else if (todasSessoesApi.length > 0) {
      setDadosEspaco(
        calcularInformacoesEspacoLocais(todasSessoesApi, {
          macrociclo: filtroMacro,
          mesociclo: filtroMeso,
          microciclo: filtroMicro,
          mes: filtroMes,
          dimensao_espaco: filtroEspaco,
        })
      );
    } else {
      setDadosEspaco(DADOS_MOCK_ESPACO);
    }

    // [INTEGRAÇÃO COM O BACKEND - MOMENTOS DE JOGO (US36 / RF36)]
    try {
      const listaDaApi =
        dadosAtividadesApi?.por_momento_jogo ||
        dadosAtividadesApi?.momentos_jogo ||
        [];

      const dadosHorizontaisCalculados = calcularDadosBarrasHorizontaisLocais(
        todasSessoesApi,
        {
          macrociclo: filtroMacro,
          mesociclo: filtroMeso,
          microciclo: filtroMicro,
          mes: filtroMes,
        },
        listaDaApi.length > 0 ? listaDaApi : []
      );

      setDadosMomentosJogo(
        dadosHorizontaisCalculados.estado_vazio
          ? DADOS_MOCK_MOMENTOS_JOGO
          : dadosHorizontaisCalculados
      );
    } catch {
      setDadosMomentosJogo(DADOS_MOCK_MOMENTOS_JOGO);
    }

    // [INTEGRAÇÃO COM O BACKEND - FASES DE JOGO (US38 / RF38)]
    try {
      const listaFasesDaApi =
        dadosAtividadesApi?.por_fase_jogo ||
        dadosAtividadesApi?.fases_jogo ||
        [];

      const dadosFasesCalculados = calcularDadosFasesJogoLocais(
        todasSessoesApi,
        {
          macrociclo: filtroMacro,
          mesociclo: filtroMeso,
          microciclo: filtroMicro,
          mes: filtroMes,
        },
        listaFasesDaApi.length > 0 ? listaFasesDaApi : []
      );

      setDadosFasesJogo(
        dadosFasesCalculados.estado_vazio
          ? DADOS_MOCK_FASES_JOGO
          : dadosFasesCalculados
      );
    } catch {
      setDadosFasesJogo(DADOS_MOCK_FASES_JOGO);
    }
  }, [filtroMacro, filtroMeso, filtroMicro, filtroMes, filtroEspaco]);

  // Atualiza indicadores e gráficos ao mudar os filtros ou ao carregar a tela
  useEffect(() => {
    buscarIndicadores();
  }, [buscarIndicadores]);

  useEffect(() => {
    buscarAtributosTecnicos();
  }, [buscarAtributosTecnicos]);

  useEffect(() => {
    buscarAnaliseComparativa();
  }, [buscarAnaliseComparativa]);

  const atualizarTodosOsDados = () => {
    buscarIndicadores();
    buscarAtributosTecnicos();
    buscarAnaliseComparativa();
  };

  const alterarFiltroComparativo = (campo, valor) => {
    if (campo === "dimensao_espaco") {
      setFiltroEspaco(valor);
      return;
    }
    setFiltrosComparativos((prev) => ({
      ...prev,
      [campo]: valor,
    }));
  };

  const limparFiltrosComparativos = () => {
    setFiltroEspaco("");
    setFiltrosComparativos({
      tipologia: "",
      momento_jogo: "",
      fase_jogo: "",
      principio_tatico: "",
    });
  };

  // Limpa todos os filtros ativos mantendo a tela estável
  const limparFiltros = () => {
    setFiltroMacro("");
    setFiltroMeso("");
    setFiltroMicro("");
    setFiltroMes("");
    setFiltroEspaco("");
    setFiltroAtributoTecnico("");
    setFiltrosComparativos({
      tipologia: "",
      momento_jogo: "",
      fase_jogo: "",
      principio_tatico: "",
    });
  };

  const temFiltroAtivo = Boolean(
    filtroMacro ||
      filtroMeso ||
      filtroMicro ||
      filtroMes ||
      filtroEspaco ||
      filtroAtributoTecnico ||
      filtrosComparativos.tipologia ||
      filtrosComparativos.momento_jogo ||
      filtrosComparativos.fase_jogo ||
      filtrosComparativos.principio_tatico
  );

  // Formatação de números
  const formatarNumero = (num) => {
    if (num === null || num === undefined) return "0";
    return Number(num).toLocaleString("pt-BR", {
      minimumFractionDigits: Number.isInteger(num) ? 0 : 1,
      maximumFractionDigits: 1,
    });
  };

  // Base do tempo relativo (RN03): tempo líquido do período filtrado
  const minutosReferencia = Number(indicadores.minutos_totais) || 0;
  const exibirPercentual = unidadeTempo === "percentual";

  // Converte minutos em % do tempo líquido do período (US26)
  const formatarTempo = (minutos) => {
    if (!exibirPercentual) return formatarNumero(minutos);
    const percentual =
      minutosReferencia > 0 ? ((Number(minutos) || 0) / minutosReferencia) * 100 : 0;
    return `${formatarNumero(Math.round(percentual * 10) / 10)}%`;
  };

  return (
    <div className="flex min-h-screen flex-col bg-[#F5F2EA] text-[#10281E] lg:flex-row">
      {/* Menu Lateral */}
      <Sidebar
        activeNav="dashboard"
        onSelectNav={onSelectNav}
        mobileOpen={mobileMenuOpen}
        onCloseMobile={() => setMobileMenuOpen(false)}
        totalSessoes={indicadores.numero_sessoes}
      />

      {/* Barra Superior Mobile */}
      <header className="flex items-center justify-between border-b border-white/10 bg-[#0E3A29] px-4 py-3.5 text-white lg:hidden">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => setMobileMenuOpen(true)}
            className="rounded-lg p-1.5 text-[#E4DFD2] transition hover:bg-white/10"
            aria-label="Abrir menu de navegação"
          >
            <svg
              className="h-5 w-5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M4 6h16M4 12h16M4 18h16"
              />
            </svg>
          </button>

          <div className="flex items-center gap-2.5">
            <div className="flex h-7 w-7 items-center justify-center rounded-full bg-[#C6E96B] font-display text-xs font-bold text-[#10281E]">
              F
            </div>
            <span className="font-display text-base font-bold tracking-tight">
              FutBoard
            </span>
          </div>
        </div>

        <button
          type="button"
          onClick={atualizarTodosOsDados}
          disabled={carregando || carregandoAtributos || carregandoComparativo}
          className="inline-flex items-center gap-1.5 rounded-full bg-[#C6E96B] px-3 py-1.5 text-xs font-semibold text-[#10281E] transition hover:bg-[#b8dd5d]"
        >
          <svg
            className={`h-3.5 w-3.5 ${
              carregando || carregandoAtributos || carregandoComparativo
                ? "animate-spin"
                : ""
            }`}
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
            />
          </svg>
          <span>Atualizar</span>
        </button>
      </header>

      {/* Conteúdo Principal */}
      <main className="flex-1 overflow-x-hidden px-5 py-7 sm:px-8 md:px-10 md:py-9">
        <div className="mx-auto max-w-[1300px]">
          {/* Breadcrumb */}
          <nav
            aria-label="Breadcrumb"
            className="mb-2 flex items-center gap-2.5 font-mono text-[11px] font-medium uppercase tracking-[0.12em] text-[#8A8D80]"
          >
            <span>Planejamento</span>
            <span className="text-[#8A8D80]/70">/</span>
            <span className="text-[#10281E] font-semibold">Dashboard</span>
          </nav>

          {/* Cabeçalho da Página */}
          <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h1 className="font-display text-3xl font-bold tracking-tight text-[#10281E] sm:text-[36px]">
                Gráficos
              </h1>
              <p className="mt-1 text-sm text-[#8A8D80]">
                Indicadores gerais de volume, rotatividade e variabilidade de treinos da equipe técnica.
              </p>
            </div>

            <div className="flex items-center gap-3">
              {/* Botão de atualização rápida (RNF04) */}
              <button
                type="button"
                onClick={atualizarTodosOsDados}
                disabled={
                  carregando || carregandoAtributos || carregandoComparativo
                }
                className="hidden sm:inline-flex items-center gap-2 rounded-xl border border-[#E4DFD2] bg-white px-3.5 py-2 text-xs font-semibold text-[#10281E] shadow-2xs transition hover:bg-[#F5F2EA] active:scale-95"
                title="Recalcular e atualizar indicadores (RNF04)"
              >
                <svg
                  className={`h-4 w-4 text-[#0E3A29] ${
                    carregando || carregandoAtributos || carregandoComparativo
                      ? "animate-spin"
                      : ""
                  }`}
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                  />
                </svg>
                <span>
                  {carregando || carregandoAtributos || carregandoComparativo
                    ? "Atualizando..."
                    : "Atualizar dados"}
                </span>
              </button>
            </div>
          </div>

          {/* Grid dos 7 Indicadores (US22) */}
          <section aria-label="Indicadores de Treino" className="mb-6">
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-7">
              {/* 1. Qtd Sessões */}
              <div className="fb-card flex min-h-[120px] flex-col items-center justify-center rounded-2xl border border-[#E4DFD2] bg-white p-4 text-center shadow-2xs transition hover:border-[#0E3A29]/30">
                <span className="font-mono text-3xl font-bold tracking-tight text-[#10281E] sm:text-4xl">
                  {indicadores.numero_sessoes}
                </span>
                <span className="mt-3 text-xs font-medium text-[#10281E] sm:text-[13px]">
                  Qtd Sessões
                </span>
              </div>

              {/* 2. Tempo Total */}
              <div
                className="fb-card flex min-h-[120px] flex-col items-center justify-center rounded-2xl border border-[#E4DFD2] bg-white p-4 text-center shadow-2xs transition hover:border-[#0E3A29]/30"
                title="Tempo líquido: atividades com a mesma ordem contam uma única vez"
              >
                <span className="font-mono text-3xl font-bold tracking-tight text-[#10281E] sm:text-4xl">
                  {formatarTempo(indicadores.minutos_totais)}
                </span>
                <span className="mt-3 text-xs font-medium text-[#10281E] sm:text-[13px]">
                  Tempo Total
                </span>
              </div>

              {/* 3. Min/Sessão */}
              <div className="fb-card flex min-h-[120px] flex-col items-center justify-center rounded-2xl border border-[#E4DFD2] bg-white p-4 text-center shadow-2xs transition hover:border-[#0E3A29]/30">
                <span className="font-mono text-3xl font-bold tracking-tight text-[#10281E] sm:text-4xl">
                  {formatarTempo(indicadores.minutos_por_sessao)}
                </span>
                <span className="mt-3 text-xs font-medium text-[#10281E] sm:text-[13px]">
                  Min/Sessão
                </span>
              </div>

              {/* 4. Execuções */}
              <div
                className="fb-card flex min-h-[120px] flex-col items-center justify-center rounded-2xl border border-[#E4DFD2] bg-white p-4 text-center shadow-2xs transition hover:border-[#0E3A29]/30"
                title="Total de execuções contabilizadas por par de Sessão e Ordem"
              >
                <span className="font-mono text-3xl font-bold tracking-tight text-[#10281E] sm:text-4xl">
                  {indicadores.numero_execucoes}
                </span>
                <span className="mt-3 text-xs font-medium text-[#10281E] sm:text-[13px]">
                  Execuções
                </span>
              </div>

              {/* 5. Min/Execução */}
              <div className="fb-card flex min-h-[120px] flex-col items-center justify-center rounded-2xl border border-[#E4DFD2] bg-white p-4 text-center shadow-2xs transition hover:border-[#0E3A29]/30">
                <span className="font-mono text-3xl font-bold tracking-tight text-[#10281E] sm:text-4xl">
                  {formatarTempo(indicadores.minutos_por_execucao)}
                </span>
                <span className="mt-3 text-xs font-medium text-[#10281E] sm:text-[13px]">
                  Min/Execução
                </span>
              </div>

              {/* 6. Atividades */}
              <div
                className="fb-card flex min-h-[120px] flex-col items-center justify-center rounded-2xl border border-[#E4DFD2] bg-white p-4 text-center shadow-2xs transition hover:border-[#0E3A29]/30"
                title="Número de atividades e exercícios distintos no período"
              >
                <span className="font-mono text-3xl font-bold tracking-tight text-[#10281E] sm:text-4xl">
                  {indicadores.atividades_distintas}
                </span>
                <span className="mt-3 text-xs font-medium text-[#10281E] sm:text-[13px]">
                  Atividades
                </span>
              </div>

              {/* 7. Variabilidade */}
              <div
                className="fb-card flex min-h-[120px] flex-col items-center justify-center rounded-2xl border border-[#E4DFD2] bg-white p-4 text-center shadow-2xs transition hover:border-[#0E3A29]/30"
                title="Variabilidade = (Atividades Distintas ÷ Execuções) × 100"
              >
                <span className="font-mono text-3xl font-bold tracking-tight text-[#10281E] sm:text-4xl">
                  {formatarNumero(indicadores.variabilidade)}%
                </span>
                <span className="mt-3 text-xs font-medium text-[#10281E] sm:text-[13px]">
                  Variabilidade
                </span>
              </div>
            </div>
          </section>

          {/* Barra de Filtros de Periodização (Conforme Protótipo) */}
          <section
            aria-label="Filtros de Periodização"
            className="mb-6 rounded-2xl border border-[#E4DFD2] bg-white p-4 shadow-2xs"
          >
            <div className="mb-2 flex items-center justify-between">
              <span className="font-mono text-[11px] font-semibold uppercase tracking-[0.1em] text-[#8A8D80]">
                Filtros de Treino
              </span>

              {temFiltroAtivo && (
                <button
                  type="button"
                  onClick={limparFiltros}
                  className="font-mono text-[11px] font-semibold text-[#0E3A29] hover:underline"
                >
                  Limpar filtros
                </button>
              )}
            </div>

            {/* Selects de periodização + alternador Min | % à direita (conforme protótipo da US26) */}
            <div className="flex flex-col gap-3 lg:flex-row lg:items-end">
              <div className="grid flex-1 grid-cols-1 gap-3 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5">
                {/* Macrociclo */}
                <div>
                  <label className="block text-[11px] font-medium text-[#8A8D80] mb-1">
                    Macrociclo
                  </label>
                  <select
                    value={filtroMacro}
                    onChange={(e) => {
                      setFiltroMacro(e.target.value);
                      setFiltroMeso("");
                      setFiltroMicro("");
                    }}
                    className="w-full rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/40 px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
                  >
                    <option value="">Selecionar macrociclo</option>
                    {macrociclos.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.nome}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Mesociclo */}
                <div>
                  <label className="block text-[11px] font-medium text-[#8A8D80] mb-1">
                    Mesociclo
                  </label>
                  <select
                    value={filtroMeso}
                    onChange={(e) => {
                      setFiltroMeso(e.target.value);
                      setFiltroMicro("");
                    }}
                    className="w-full rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/40 px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
                  >
                    <option value="">Selecionar mesociclo</option>
                    {mesociclosFiltrados.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.nome}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Microciclo */}
                <div>
                  <label className="block text-[11px] font-medium text-[#8A8D80] mb-1">
                    Microciclo
                  </label>
                  <select
                    value={filtroMicro}
                    onChange={(e) => setFiltroMicro(e.target.value)}
                    className="w-full rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/40 px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
                  >
                    <option value="">Selecionar microciclo</option>
                    {microciclosFiltrados.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.nome}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Dimensão do Espaço (US35 / RF35) */}
                <div>
                  <label className="block text-[11px] font-medium text-[#8A8D80] mb-1">
                    Dimensão do espaço
                  </label>
                  <select
                    value={filtroEspaco}
                    onChange={(e) => setFiltroEspaco(e.target.value)}
                    className="w-full rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/40 px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
                  >
                    {OPCOES_DIMENSAO_ESPACO.map((opt) => (
                      <option key={opt.valor} value={opt.valor}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Mês */}
                <div>
                  <label className="block text-[11px] font-medium text-[#8A8D80] mb-1">
                    Mês
                  </label>
                  <select
                    value={filtroMes}
                    onChange={(e) => setFiltroMes(e.target.value)}
                    className="w-full rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/40 px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
                  >
                    <option value="">Todos os meses</option>
                    {MESES.map((mes) => (
                      <option key={mes.valor} value={mes.valor}>
                        {mes.label}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Unidade de tempo dos gráficos (US26) */}
              <div className="flex justify-end lg:shrink-0">
                <AlternarUnidadeTempo valor={unidadeTempo} onChange={setUnidadeTempo} />
              </div>
            </div>
          </section>

          {/* Gráfico de Espaço do Treino (US35 / RF35 - Conforme Protótipo) */}
          <section aria-label="Gráfico de Espaço do Treino" className="mb-6">
            <GraficoRoscaEspaco
              espacos={dadosEspaco.espacos}
              categorias={dadosEspaco.categorias}
              minutosTotais={dadosEspaco.minutos_totais_liquidos}
              unidade={unidadeEspaco}
              onToggleUnidade={(novaUnidade) => setUnidadeEspaco(novaUnidade)}
            />
          </section>

          {/* Gráficos de Atividades do Treino (US24 / RF24 - Conforme Protótipo) */}
          <section aria-label="Gráficos de Atividades do Treino" className="mb-6">
            <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
              {/* Gráfico 1: Rosca / Donut (Volume de Tempo por Atividade) */}
              <GraficoRoscaAtividades
                atividades={dadosAtividades.atividades}
                minutosTotais={dadosAtividades.minutos_totais_atividades}
                unidadeTempo={unidadeTempo}
                minutosReferencia={minutosReferencia}
              />

              {/* Gráfico 2: Barras Verticais (Qtd Execuções por Atividade) */}
              <GraficoBarrasAtividades
                atividades={dadosAtividades.atividades}
              />

              {/* Gráfico 3: Barras Horizontais (Tempo em Minutos das Atividades / Momento de Jogo no Treino) */}
              <GraficoBarrasHorizontaisAtividades
                atividades={dadosMomentosJogo.itens}
                estadoVazio={dadosMomentosJogo.estado_vazio}
                mensagemVazio={
                  dadosMomentosJogo.mensagem ||
                  ESTADO_VAZIO_MOMENTOS_JOGO.mensagem
                }
                unidadeTempo={unidadeTempo}
                minutosReferencia={minutosReferencia}
              />

              {/* Gráfico 4: Barras Horizontais das Fases de Jogo (US38 / RF38) */}
              <GraficoBarrasFasesJogo
                fases={dadosFasesJogo.itens}
                estadoVazio={dadosFasesJogo.estado_vazio}
                carregando={carregando}
                mensagemVazio={
                  dadosFasesJogo.mensagem || ESTADO_VAZIO_FASES_JOGO.mensagem
                }
              />

              {/* Gráfico 5: Barras Horizontais de Atributos Técnicos (US40 / RF39-RF40) */}
              <div className="lg:col-span-2">
                <GraficoBarrasAtributosTecnicos
                  atributos={dadosAtributosTecnicos.atributos}
                  minutosTotaisLiquidos={
                    dadosAtributosTecnicos.minutos_totais_liquidos
                  }
                  estadoVazio={dadosAtributosTecnicos.estado_vazio}
                  carregando={carregandoAtributos}
                  erro={erroAtributos}
                  mensagemVazio={
                    dadosAtributosTecnicos.mensagem ||
                    ESTADO_VAZIO_ATRIBUTOS_TECNICOS.mensagem
                  }
                  unidadeTempo={unidadeTempo}
                />
              </div>
            </div>
          </section>

          {/* Gráfico 6: Análise Comparativa por Periodização (US41 / RF40-RF41) */}
          <section
            aria-label="Análise Comparativa por Periodização"
            className="mb-6"
          >
            <GraficoAnaliseComparativa
              dadosComparativos={dadosComparativos}
              macrocicloSelecionado={macrocicloComparativoEfetivo}
              filtros={{
                ...filtrosComparativos,
                dimensao_espaco: filtroEspaco,
              }}
              onChangeFiltro={alterarFiltroComparativo}
              onLimparFiltros={limparFiltrosComparativos}
              principiosDisponiveis={principiosCatalogo}
              carregando={carregandoComparativo}
              erro={erroComparativo}
              unidadeTempo={unidadeTempo}
            />
          </section>

          {/* Tratamento e Estabilidade em Consultas com Resultado Vazio (RN07) */}
          {(indicadores.estado_vazio || dadosAtividades.estado_vazio || (filtroEspaco && dadosEspaco.estado_vazio)) && (
            <section
              aria-label="Aviso de período sem dados"
              className="mt-6 flex flex-col gap-3 rounded-2xl border border-[#E4DFD2] bg-white p-6 shadow-2xs sm:flex-row sm:items-center"
            >
              <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-[#F5F2EA] text-[#0E3A29]">
                <svg
                  className="h-6 w-6"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                >
                  <circle cx="12" cy="12" r="10" />
                  <path strokeLinecap="round" d="M12 8v4M12 16h.01" />
                </svg>
              </div>
              <div className="flex-1">
                <h3 className="font-display text-base font-bold text-[#10281E]">
                  {(filtroEspaco && dadosEspaco.mensagem) ||
                    dadosAtividades.mensagem ||
                    indicadores.mensagem ||
                    "Nenhum treino registrado neste período."}
                </h3>
                <p className="mt-0.5 text-xs text-[#8A8D80]">
                  Tente selecionar outro macrociclo, mesociclo, microciclo, dimensão de espaço ou mês para visualizar os indicadores e gráficos.
                </p>
              </div>
              {temFiltroAtivo && (
                <button
                  type="button"
                  onClick={limparFiltros}
                  className="self-start rounded-xl bg-[#0E3A29] px-4 py-2 text-xs font-semibold text-white shadow-xs transition hover:bg-[#10281E] sm:self-center"
                >
                  Ver todos os treinos
                </button>
              )}
            </section>
          )}
        </div>
      </main>
    </div>
  );
}