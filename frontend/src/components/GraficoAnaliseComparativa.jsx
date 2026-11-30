import React, { useState } from "react";

const OPCOES_TIPOLOGIA = [
  { valor: "", label: "Tipologia da Atividade" },
  { valor: "Confrontos", label: "CF — Confrontos" },
  { valor: "Jogo Condicionante", label: "JC — Jogo Condicionante" },
  { valor: "Jogo de Posse", label: "JP — Jogo de Posse" },
  { valor: "Rondo", label: "RD — Rondo" },
  { valor: "Jogo Setorial", label: "JS — Jogo Setorial" },
  { valor: "Situacional", label: "SIT — Situacional" },
  { valor: "Dinâmica de Passe", label: "DP — Dinâmica de Passe" },
  { valor: "Dinâmica de Finalização", label: "DF — Dinâmica de Finalização" },
  { valor: "Dinâmica ProtDef", label: "DPD — Dinâmica ProtDef" },
  { valor: "Coletivo Direcionado", label: "CD — Coletivo Direcionado" },
  { valor: "Jogo de Bola Parada", label: "JBP — Jogo de Bola Parada" },
];

const OPCOES_DIMENSAO_ESPACO = [
  { valor: "", label: "Dimensão do Espaço" },
  { valor: "Pequeno", label: "Pequeno (≤ 100 m²)" },
  { valor: "Médio", label: "Médio (101 a 200 m²)" },
  { valor: "Grande", label: "Grande (> 200 m²)" },
  { valor: "Não Definido", label: "Não Definido" },
];

const OPCOES_MOMENTO_JOGO = [
  { valor: "", label: "Momento de Jogo" },
  { valor: "Ataque", label: "Ataque" },
  { valor: "Defesa", label: "Defesa" },
  { valor: "Trans Of", label: "Transição Ofensiva (Trans Of)" },
  { valor: "Trans Def", label: "Transição Defensiva (Trans Def)" },
  { valor: "Bola Parada", label: "Bola Parada" },
];

const OPCOES_FASE_JOGO = [
  { valor: "", label: "Fases de Jogo" },
  { valor: "1ª Construção", label: "1ª Construção" },
  { valor: "2ª Construção", label: "2ª Construção" },
  { valor: "Criação", label: "Criação" },
  { valor: "Finalização", label: "Finalização" },
  { valor: "Bola Parada", label: "Bola Parada" },
];

const ABREVIACOES_MES = [
  "Jan",
  "Fev",
  "Mar",
  "Abr",
  "Mai",
  "Jun",
  "Jul",
  "Ago",
  "Set",
  "Out",
  "Nov",
  "Dez",
];

function formatarMinutos(valor) {
  const num = Number(valor ?? 0);
  if (!Number.isFinite(num) || num <= 0) return "0 min";
  const texto = Number.isInteger(num)
    ? String(num)
    : num.toLocaleString("pt-BR", {
        minimumFractionDigits: 1,
        maximumFractionDigits: 1,
      });
  return `${texto} min`;
}

function formatarPercentual(valor) {
  const num = Number(valor ?? 0);
  if (!Number.isFinite(num) || num <= 0) return "0%";
  const texto = Number.isInteger(num)
    ? String(num)
    : num.toLocaleString("pt-BR", {
        minimumFractionDigits: 1,
        maximumFractionDigits: 2,
      });
  return `${texto}%`;
}

/**
 * Formata o rótulo curto do eixo horizontal (X) para cada dimensão de periodização,
 * preservando a separação de ano/mês na visualização mensal e a identidade de cada período.
 */
function obterRotuloEixoX(item, tipoGrupo, index, multiplosAnos = false) {
  if (!item || typeof item !== "object") return String(index + 1);

  if (tipoGrupo === "meses") {
    const mesIdx = Number(item.mes) - 1;
    const abrev =
      mesIdx >= 0 && mesIdx < 12
        ? ABREVIACOES_MES[mesIdx]
        : String(item.nome || item.id || "").slice(0, 3);
    const anoCurto = item.ano ? String(item.ano).slice(-2) : "";
    if (multiplosAnos && anoCurto) {
      return `${abrev}/${anoCurto}`;
    }
    return anoCurto ? `${abrev}/${anoCurto}` : abrev;
  }

  if (tipoGrupo === "sessoes") {
    const seq = Number(item.sequencia);
    if (Number.isFinite(seq) && seq > 0) {
      return `S${seq < 10 ? `0${seq}` : seq}`;
    }
    return `S${index + 1 < 10 ? `0${index + 1}` : index + 1}`;
  }

  const nome = String(item.nome || "").trim();
  if (tipoGrupo === "microciclos") {
    const match = nome.match(/microciclo\s*(\d+)/i);
    if (match) {
      const n = Number(match[1]);
      return `MC${n < 10 ? `0${n}` : n}`;
    }
    return nome.length > 10 ? `${nome.slice(0, 9)}…` : nome || `MC0${index + 1}`;
  }

  if (tipoGrupo === "mesociclos") {
    const match = nome.match(/mesociclo\s*(\d+)/i);
    if (match) {
      const n = Number(match[1]);
      return `ME${n < 10 ? `0${n}` : n}`;
    }
    return nome.length > 10 ? `${nome.slice(0, 9)}…` : nome || `ME0${index + 1}`;
  }

  return nome.length > 10 ? `${nome.slice(0, 9)}…` : nome;
}

/**
 * Calcula duas linhas tracejadas de referência para o eixo vertical (Y)
 * seguindo o estilo visual do Protótipo 2 (ex: 100 min e 200 min, ou 50% e 100%).
 */
function calcularTicksReferenciaY(maxValor, metrica) {
  if (metrica === "percentual") {
    const teto = Math.max(100, Math.ceil(maxValor / 25) * 25);
    const metade = Math.round(teto / 2);
    return {
      tetoEscala: teto * 1.12,
      linhasReferencia: [metade, teto],
    };
  }

  if (maxValor <= 0) {
    return {
      tetoEscala: 100,
      linhasReferencia: [50, 100],
    };
  }

  // Escolhe um degrau redondo limpo (10, 20, 30, 50, 100, 150, 200, 300...)
  const degraus = [5, 10, 15, 20, 25, 30, 50, 100, 150, 200, 250, 300, 400, 500];
  const metadeIdeal = maxValor * 0.45;
  const degrau =
    degraus.find((d) => d >= metadeIdeal) ||
    Math.ceil(metadeIdeal / 100) * 100;

  const linha1 = degrau;
  const linha2 = degrau * 2;
  const tetoEscala = Math.max(maxValor * 1.12, linha2 * 1.12);

  return {
    tetoEscala,
    linhasReferencia: [linha1, linha2],
  };
}

/**
 * Subcomponente de gráfico de barras verticais para uma dimensão de periodização
 * (Microciclo, Mesociclo, Mês ou Sessão), fiel ao Protótipo 2.
 */
function SubGraficoVerticalPeriodizacao({
  titulo,
  tipoGrupo,
  itens = [],
  metrica = "minutos",
  mensagemVazioGrupo = "Nenhum período cadastrado neste macrociclo.",
}) {
  const [hoverKey, setHoverKey] = useState(null);

  const lista = Array.isArray(itens) ? itens : [];

  // Identifica se os meses abrangem múltiplos anos para reforçar a distinção visual
  const anosDistintos =
    tipoGrupo === "meses"
      ? new Set(lista.map((it) => it?.ano).filter(Boolean)).size
      : 0;
  const multiplosAnos = anosDistintos > 1;

  const obterValor = (item) =>
    metrica === "percentual"
      ? Number(item?.percentual_tempo ?? 0) || 0
      : Number(item?.minutos_filtrados ?? 0) || 0;

  const maxValor = Math.max(0, ...lista.map((it) => obterValor(it)));
  const { tetoEscala, linhasReferencia } = calcularTicksReferenciaY(
    maxValor,
    metrica
  );

  // Ajusta largura dinâmica caso haja muitas sessões/períodos na temporada
  const svgWidth = Math.max(460, 74 + lista.length * 46);
  const svgHeight = 235;
  const marginTop = 24;
  const marginBottom = 42;
  const marginLeft = 66;
  const marginRight = 18;

  const chartWidth = svgWidth - marginLeft - marginRight;
  const chartHeight = svgHeight - marginTop - marginBottom;

  const slotWidth = lista.length > 0 ? chartWidth / lista.length : 48;
  const barWidth = Math.min(36, Math.max(14, slotWidth * 0.62));

  const formatarTickY = (val) =>
    metrica === "percentual" ? `${val}%` : `${val} min`;

  const formatarValorItem = (item) =>
    metrica === "percentual"
      ? formatarPercentual(item?.percentual_tempo)
      : formatarMinutos(item?.minutos_filtrados);

  const itemEmHover =
    hoverKey !== null
      ? lista.find(
          (it, idx) => String(it?.id ?? idx) === String(hoverKey)
        ) || null
      : null;

  return (
    <div className="flex h-full flex-col justify-between rounded-2xl border border-[#E4DFD2] bg-[#FAF9F5]/60 p-4 shadow-2xs">
      {/* Título centralizado conforme o Protótipo 2 ("Tempo por Microciclo", etc.) */}
      <div className="mb-2 text-center">
        <h3 className="font-display text-sm font-bold tracking-tight text-[#10281E]">
          {titulo}
        </h3>
      </div>

      {lista.length === 0 ? (
        <div className="flex h-44 flex-col items-center justify-center text-center">
          <p className="px-3 text-xs text-[#8A8D80]">{mensagemVazioGrupo}</p>
        </div>
      ) : (
        <>
          <div className="relative flex w-full justify-center overflow-x-auto select-none">
            <svg
              width="100%"
              height="100%"
              viewBox={`0 0 ${svgWidth} ${svgHeight}`}
              className="max-h-[240px] w-full"
              preserveAspectRatio="xMidYMid meet"
              role="img"
              aria-label={titulo}
            >
              {/* Linhas Horizontais Tracejadas de Referência (conforme Protótipo 2) */}
              {linhasReferencia.map((valRef) => {
                const yPos =
                  marginTop +
                  chartHeight -
                  Math.min(1, valRef / tetoEscala) * chartHeight;
                return (
                  <g key={valRef}>
                    <line
                      x1={marginLeft}
                      y1={yPos}
                      x2={marginLeft + chartWidth}
                      y2={yPos}
                      stroke="#10281E"
                      strokeDasharray="5 4"
                      strokeWidth="1"
                      opacity="0.7"
                    />
                    <text
                      x={marginLeft - 8}
                      y={yPos + 3.5}
                      textAnchor="end"
                      className="font-mono text-[10px] font-medium fill-[#10281E]"
                    >
                      {formatarTickY(valRef)}
                    </text>
                  </g>
                );
              })}

              {/* Barras Verticais de cada Período (preservando períodos zerados) */}
              {lista.map((item, index) => {
                const chaveUnica = String(item?.id ?? `${tipoGrupo}-${index}`);
                const valor = obterValor(item);
                const proporcao =
                  tetoEscala > 0 ? Math.min(1, valor / tetoEscala) : 0;
                const alturaBarra = valor > 0 ? Math.max(4, proporcao * chartHeight) : 0;

                const xSlot = marginLeft + index * slotWidth;
                const xBar = xSlot + (slotWidth - barWidth) / 2;
                const yBase = marginTop + chartHeight;
                const yBar = yBase - alturaBarra;

                const isHovered = hoverKey === chaveUnica;
                const rotuloX = obterRotuloEixoX(
                  item,
                  tipoGrupo,
                  index,
                  multiplosAnos
                );
                const nomeCompleto =
                  tipoGrupo === "sessoes" && item?.data
                    ? `${item.nome} (${item.data})`
                    : item?.nome || rotuloX;

                return (
                  <g
                    key={chaveUnica}
                    className="cursor-pointer"
                    onMouseEnter={() => setHoverKey(chaveUnica)}
                    onMouseLeave={() => setHoverKey(null)}
                  >
                    <title>
                      {`${nomeCompleto}: ${formatarMinutos(
                        item?.minutos_filtrados
                      )} filtrados / ${formatarMinutos(
                        item?.minutos_totais_liquidos
                      )} líquidos (${formatarPercentual(item?.percentual_tempo)})`}
                    </title>

                    {/* Barra Vertical com preenchimento claro e borda escura fiel ao Protótipo 2 */}
                    {alturaBarra > 0 ? (
                      <rect
                        x={xBar}
                        y={yBar}
                        width={barWidth}
                        height={alturaBarra}
                        rx={1.5}
                        ry={1.5}
                        fill={isHovered ? "#0E3A29" : "#E9E7F0"}
                        stroke="#10281E"
                        strokeWidth="1.15"
                        className="transition-colors duration-150"
                      />
                    ) : (
                      /* Indicador neutro na base para períodos sem correspondência (0 min / 0%) */
                      <line
                        x1={xBar}
                        y1={yBase - 1}
                        x2={xBar + barWidth}
                        y2={yBase - 1}
                        stroke={isHovered ? "#0E3A29" : "#8A8D80"}
                        strokeWidth="2"
                      />
                    )}

                    {/* Valor numérico no topo da barra */}
                    <text
                      x={xBar + barWidth / 2}
                      y={alturaBarra > 0 ? yBar - 5 : yBase - 5}
                      textAnchor="middle"
                      className={`font-mono text-[9.5px] font-bold ${
                        isHovered
                          ? "fill-[#0E3A29]"
                          : valor > 0
                            ? "fill-[#10281E]"
                            : "fill-[#8A8D80]"
                      }`}
                    >
                      {formatarValorItem(item)}
                    </text>

                    {/* Identificação do período no eixo horizontal (X) */}
                    <text
                      x={xBar + barWidth / 2}
                      y={yBase + 15}
                      textAnchor="middle"
                      className={`font-sans text-[10.5px] ${
                        isHovered
                          ? "font-bold fill-[#0E3A29]"
                          : "font-medium fill-[#10281E]"
                      }`}
                    >
                      {rotuloX}
                    </text>
                  </g>
                );
              })}

              {/* Linha de base sólida do Eixo Horizontal (X) */}
              <line
                x1={marginLeft}
                y1={marginTop + chartHeight}
                x2={marginLeft + chartWidth}
                y2={marginTop + chartHeight}
                stroke="#10281E"
                strokeWidth="1.3"
              />
            </svg>
          </div>

          {/* Legenda rápida do período sob o cursor */}
          <div className="mt-1.5 flex min-h-[20px] items-center justify-between border-t border-[#E4DFD2]/60 pt-1.5 font-mono text-[10.5px] text-[#8A8D80]">
            {itemEmHover ? (
              <>
                <span className="truncate font-semibold text-[#10281E]">
                  {itemEmHover.nome}
                  {itemEmHover.data ? ` · ${itemEmHover.data}` : ""}
                </span>
                <span>
                  {formatarMinutos(itemEmHover.minutos_filtrados)} /{" "}
                  {formatarMinutos(itemEmHover.minutos_totais_liquidos)} líq. (
                  {formatarPercentual(itemEmHover.percentual_tempo)})
                </span>
              </>
            ) : (
              <span>
                {lista.length}{" "}
                {lista.length === 1 ? "período exibido" : "períodos exibidos"}
              </span>
            )}
          </div>
        </>
      )}
    </div>
  );
}

/**
 * Componente principal de Análise Comparativa por Periodização (US41 / RF40-RF41).
 * Integra o endpoint `GET /api/treinos/analise-comparativa/` com o contexto obrigatório de Macrociclo,
 * barra de filtros combinados (Tipologia, Dimensão do Espaço, Momento de Jogo, Fases de Jogo e Princípio Tático)
 * e alternador de unidade (Min | %).
 */
export default function GraficoAnaliseComparativa({
  dadosComparativos = null,
  macrociclos = [],
  macrocicloSelecionado = "",
  onSelectMacrociclo = null,
  filtros = {},
  onChangeFiltro = null,
  onLimparFiltros = null,
  principiosDisponiveis = [],
  carregando = false,
  erro = "",
}) {
  // Preserva a métrica ('minutos' | 'percentual') mesmo quando os filtros mudam (Critério de Aceitação #4)
  const [metrica, setMetrica] = useState("minutos");

  const comparativos = dadosComparativos?.comparativos || {
    microciclos: [],
    mesociclos: [],
    meses: [],
    sessoes: [],
  };
  const indicadores = dadosComparativos?.indicadores || {
    numero_sessoes: 0,
    minutos_totais_liquidos: 0,
    minutos_filtrados: 0,
    numero_execucoes: 0,
    atividades_distintas: 0,
    variabilidade: 0.0,
  };

  const temFiltroConteudoAtivo = Boolean(
    filtros.tipologia ||
      filtros.dimensao_espaco ||
      filtros.momento_jogo ||
      filtros.fase_jogo ||
      filtros.principio_tatico
  );

  const alterarCampoFiltro = (campo, valor) => {
    if (typeof onChangeFiltro === "function") {
      onChangeFiltro(campo, valor);
    }
  };

  const todasCategorias = [
    {
      chave: "microciclos",
      titulo: "Tempo por Microciclo",
      itens: comparativos.microciclos,
      mensagemVazioGrupo: "Nenhum microciclo cadastrado nesta temporada.",
    },
    {
      chave: "mesociclos",
      titulo: "Tempo por Mesociclo",
      itens: comparativos.mesociclos,
      mensagemVazioGrupo: "Nenhum mesociclo cadastrado nesta temporada.",
    },
    {
      chave: "meses",
      titulo: "Tempo por Mês",
      itens: comparativos.meses,
      mensagemVazioGrupo: "Nenhum mês registrado no intervalo da temporada.",
    },
    {
      chave: "sessoes",
      titulo: "Tempo por Sessão",
      itens: comparativos.sessoes,
      mensagemVazioGrupo: "Nenhuma sessão de treino cadastrada nesta temporada.",
    },
  ];

  return (
    <div className="fb-card rounded-2xl border border-[#E4DFD2] bg-white p-5 shadow-2xs">
      {/* Barra de Filtros e Controles da Análise Comparativa (fiel ao topo do Protótipo 2) */}
      <div className="mb-4 flex flex-col gap-3">
        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5">
          {/* 1. Tipologia da Atividade */}
          <select
            aria-label="Tipologia da Atividade"
            value={filtros.tipologia || ""}
            onChange={(e) => alterarCampoFiltro("tipologia", e.target.value)}
            className="w-full rounded-xl border border-[#10281E]/30 bg-white px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
          >
            {OPCOES_TIPOLOGIA.map((opt) => (
              <option key={opt.valor} value={opt.valor}>
                {opt.label}
              </option>
            ))}
          </select>

          {/* 2. Dimensão do Espaço */}
          <select
            aria-label="Dimensão do Espaço"
            value={filtros.dimensao_espaco || ""}
            onChange={(e) =>
              alterarCampoFiltro("dimensao_espaco", e.target.value)
            }
            className="w-full rounded-xl border border-[#10281E]/30 bg-white px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
          >
            {OPCOES_DIMENSAO_ESPACO.map((opt) => (
              <option key={opt.valor} value={opt.valor}>
                {opt.label}
              </option>
            ))}
          </select>

          {/* 3. Momento de Jogo */}
          <select
            aria-label="Momento de Jogo"
            value={filtros.momento_jogo || ""}
            onChange={(e) => alterarCampoFiltro("momento_jogo", e.target.value)}
            className="w-full rounded-xl border border-[#10281E]/30 bg-white px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
          >
            {OPCOES_MOMENTO_JOGO.map((opt) => (
              <option key={opt.valor} value={opt.valor}>
                {opt.label}
              </option>
            ))}
          </select>

          {/* 4. Fases de Jogo */}
          <select
            aria-label="Fases de Jogo"
            value={filtros.fase_jogo || ""}
            onChange={(e) => alterarCampoFiltro("fase_jogo", e.target.value)}
            className="w-full rounded-xl border border-[#10281E]/30 bg-white px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
          >
            {OPCOES_FASE_JOGO.map((opt) => (
              <option key={opt.valor} value={opt.valor}>
                {opt.label}
              </option>
            ))}
          </select>

          {/* 5. Princípio Tático (tratado como o mesmo conceito de Comportamento pela API) */}
          <select
            aria-label="Princípio Tático"
            value={filtros.principio_tatico || ""}
            onChange={(e) =>
              alterarCampoFiltro("principio_tatico", e.target.value)
            }
            className="w-full rounded-xl border border-[#10281E]/30 bg-white px-3 py-2 text-xs font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
          >
            <option value="">Princípio Tático</option>
            {principiosDisponiveis.map((nomePrincipio) => (
              <option key={nomePrincipio} value={nomePrincipio}>
                {nomePrincipio}
              </option>
            ))}
          </select>
        </div>

        {/* Linha de Controles: Seletor de Temporada (contexto obrigatório), Limpar Filtros e Alternador [Min | %] */}
        <div className="flex flex-wrap items-center justify-between gap-2.5">
          <div className="flex flex-wrap items-center gap-2.5">
            {typeof onSelectMacrociclo === "function" &&
              macrociclos.length > 0 && (
                <div className="flex items-center gap-1.5">
                  <label
                    htmlFor="select-macrociclo-comparativo"
                    className="font-mono text-[11px] font-medium text-[#8A8D80]"
                  >
                    Temporada:
                  </label>
                  <select
                    id="select-macrociclo-comparativo"
                    value={macrocicloSelecionado}
                    onChange={(e) => onSelectMacrociclo(e.target.value)}
                    className="rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/60 px-3 py-1.5 text-xs font-semibold text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
                  >
                    {macrociclos.map((m) => (
                      <option key={m.id} value={String(m.id)}>
                        {m.nome}
                      </option>
                    ))}
                  </select>
                </div>
              )}

            {temFiltroConteudoAtivo && typeof onLimparFiltros === "function" && (
              <button
                type="button"
                onClick={onLimparFiltros}
                className="font-mono text-[11px] font-semibold text-[#0E3A29] hover:underline"
              >
                Limpar filtros comparativos
              </button>
            )}
          </div>

          {/* Alternador [Min | %] fiel ao Protótipo 2 */}
          <div
            className="inline-flex overflow-hidden rounded-lg border border-[#10281E] bg-white shadow-2xs"
            role="group"
            aria-label="Alternar unidade entre minutos e porcentagem"
          >
            <button
              type="button"
              onClick={() => setMetrica("minutos")}
              className={`px-3.5 py-1.5 font-mono text-xs font-bold transition ${
                metrica === "minutos"
                  ? "bg-[#10281E] text-white"
                  : "bg-white text-[#10281E] hover:bg-[#F5F2EA]"
              }`}
            >
              Min
            </button>
            <button
              type="button"
              onClick={() => setMetrica("percentual")}
              className={`px-3.5 py-1.5 font-mono text-xs font-bold transition ${
                metrica === "percentual"
                  ? "bg-[#10281E] text-white"
                  : "bg-white text-[#10281E] hover:bg-[#F5F2EA]"
              }`}
            >
              %
            </button>
          </div>
        </div>
      </div>

      {/* Resumo dos Indicadores Consolidados da Análise Comparativa (US41) */}
      {!carregando && !erro && macrocicloSelecionado && (
        <div className="mb-4 grid grid-cols-2 gap-2.5 sm:grid-cols-3 lg:grid-cols-6">
          <div className="rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/50 px-3 py-2 text-center">
            <span className="block font-mono text-sm font-bold text-[#10281E]">
              {indicadores.numero_sessoes}
            </span>
            <span className="text-[11px] text-[#8A8D80]">
              Sessões c/ dados
            </span>
          </div>
          <div className="rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/50 px-3 py-2 text-center">
            <span className="block font-mono text-sm font-bold text-[#10281E]">
              {formatarMinutos(indicadores.minutos_filtrados)}
            </span>
            <span className="text-[11px] text-[#8A8D80]">Tempo Filtrado</span>
          </div>
          <div className="rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/50 px-3 py-2 text-center">
            <span className="block font-mono text-sm font-bold text-[#10281E]">
              {formatarMinutos(indicadores.minutos_totais_liquidos)}
            </span>
            <span className="text-[11px] text-[#8A8D80]">
              Tempo Líquido Total
            </span>
          </div>
          <div className="rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/50 px-3 py-2 text-center">
            <span className="block font-mono text-sm font-bold text-[#10281E]">
              {indicadores.numero_execucoes}
            </span>
            <span className="text-[11px] text-[#8A8D80]">Execuções</span>
          </div>
          <div className="rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/50 px-3 py-2 text-center">
            <span className="block font-mono text-sm font-bold text-[#10281E]">
              {indicadores.atividades_distintas}
            </span>
            <span className="text-[11px] text-[#8A8D80]">
              Atividades Distintas
            </span>
          </div>
          <div className="rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/50 px-3 py-2 text-center">
            <span className="block font-mono text-sm font-bold text-[#10281E]">
              {formatarPercentual(indicadores.variabilidade)}
            </span>
            <span className="text-[11px] text-[#8A8D80]">Variabilidade</span>
          </div>
        </div>
      )}

      {/* Tratamento de estados: Sem Macrociclo, Carregando, Erro, Aviso de Estado Vazio e Grid de Gráficos */}
      {!macrocicloSelecionado ? (
        <div className="flex h-56 flex-col items-center justify-center rounded-2xl border border-dashed border-[#E4DFD2] bg-[#FAF9F5] p-6 text-center">
          <p className="text-sm font-semibold text-[#10281E]">
            Selecione ou cadastre um macrociclo para visualizar a análise
            comparativa por periodização.
          </p>
          <p className="mt-1 text-xs text-[#8A8D80]">
            O macrociclo é utilizado como contexto obrigatório da temporada
            (US41).
          </p>
        </div>
      ) : carregando ? (
        <div className="flex h-64 flex-col items-center justify-center text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#F5F2EA] text-[#0E3A29]">
            <svg
              className="h-5 w-5 animate-spin"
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
          </div>
          <p className="mt-3 text-xs text-[#8A8D80]">
            Carregando análise comparativa por periodização...
          </p>
        </div>
      ) : erro ? (
        <div
          role="alert"
          className="flex h-56 flex-col items-center justify-center rounded-xl border border-red-200 bg-red-50/60 p-6 text-center"
        >
          <p className="text-xs font-semibold text-red-800">{erro}</p>
          <p className="mt-1 text-[11px] text-red-600">
            Não foi possível consultar a análise comparativa da temporada.
          </p>
        </div>
      ) : (
        <>
          {/* Banner informativo quando não há atividades correspondentes aos filtros aplicados (RN07) */}
          {dadosComparativos?.estado_vazio && (
            <div
              role="status"
              className="mb-4 flex items-center justify-between gap-3 rounded-xl border border-[#E4DFD2] bg-[#F5F2EA]/70 px-4 py-3 text-xs text-[#10281E]"
            >
              <span>
                {dadosComparativos.mensagem ||
                  "Nenhuma atividade encontrada na temporada para os filtros aplicados."}
              </span>
              {temFiltroConteudoAtivo &&
                typeof onLimparFiltros === "function" && (
                  <button
                    type="button"
                    onClick={onLimparFiltros}
                    className="shrink-0 rounded-lg bg-[#0E3A29] px-3 py-1.5 text-[11px] font-semibold text-white transition hover:bg-[#10281E]"
                  >
                    Restaurar filtros
                  </button>
                )}
            </div>
          )}

          {/* Grid 2x2 com os 4 gráficos verticais sempre à mostra (Tempo por Microciclo, Mesociclo, Mês e Sessão) */}
          <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
            {todasCategorias.map((cat) => (
              <SubGraficoVerticalPeriodizacao
                key={cat.chave}
                titulo={cat.titulo}
                tipoGrupo={cat.chave}
                itens={cat.itens}
                metrica={metrica}
                mensagemVazioGrupo={cat.mensagemVazioGrupo}
              />
            ))}
          </div>
        </>
      )}
    </div>
  );
}
