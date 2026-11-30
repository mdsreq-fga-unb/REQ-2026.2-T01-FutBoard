import React, { useState } from "react";

/**
 * Gráfico de barras horizontais de Atributos Técnicos do Treino (US40 / RF39-RF40).
 * Segue o protótipo oficial e a identidade visual do Dashboard do FutBoard.
 *
 * Consome diretamente o contrato retornado por `GET /api/treinos/atributos-tecnicos-treino/`:
 * {
 *   total_atributos_distintos: number,
 *   minutos_totais_liquidos: number,
 *   atributos: [
 *     {
 *       id: string,
 *       nome: string,
 *       minutos: number,
 *       percentual_tempo: number,
 *       ocorrencias: number,
 *     }
 *   ],
 *   estado_vazio: boolean,
 *   mensagem: string | null,
 * }
 */
export default function GraficoBarrasAtributosTecnicos({
  atributos = [],
  minutosTotaisLiquidos = 0,
  totalAtributosDistintos = 0,
  titulo = "Atributos Técnicos",
  estadoVazio = false,
  carregando = false,
  erro = "",
  mensagemVazio = "Nenhuma atividade com atributo técnico encontrada para os filtros aplicados.",
  filtroAtributo = "",
  opcoesAtributos = [],
  onChangeFiltroAtributo = null,
}) {
  const [itemHover, setItemHover] = useState(null);
  const [metrica, setMetrica] = useState("minutos"); // 'minutos' | 'percentual'

  // Preserva os valores exatos calculados pelo backend (sem recalcular tempo líquido ou percentuais)
  const itensNormalizados = estadoVazio
    ? []
    : (Array.isArray(atributos) ? atributos : [])
        .map((item, index) => {
          if (!item || typeof item !== "object") return null;

          const nomeExibicao = String(item.nome || item.id || "").trim();
          const minutos = Number(item.minutos ?? 0);
          const percentualTempo = Number(item.percentual_tempo ?? 0);
          const ocorrencias = Number(item.ocorrencias ?? 0);

          if (!nomeExibicao || !Number.isFinite(minutos) || minutos < 0) {
            return null;
          }

          return {
            id: item.id ?? `atributo-${nomeExibicao}-${index}`,
            nome: nomeExibicao,
            minutos,
            percentual_tempo: Number.isFinite(percentualTempo)
              ? percentualTempo
              : 0,
            ocorrencias:
              Number.isFinite(ocorrencias) && ocorrencias >= 0
                ? ocorrencias
                : 0,
          };
        })
        .filter(Boolean);

  // Limita até 12 atributos para manter nitidez visual no SVG
  const itensExibidos = itensNormalizados.slice(0, 12);

  const obterValorMetrica = (item) =>
    metrica === "percentual" ? item.percentual_tempo : item.minutos;

  const maxValor = Math.max(
    metrica === "percentual" ? 10 : 5,
    ...itensExibidos.map((item) => obterValorMetrica(item) || 0)
  );

  // Dimensões do gráfico SVG alinhadas aos demais gráficos horizontais do Dashboard
  const svgWidth = 460;
  const svgHeight = 270;
  const marginTop = 18;
  const marginBottom = 28;
  const marginLeft = 118; // Espaço para nomes como "Cab/Reb Frontal" e "Passe de Ruptura"
  const marginRight = 64; // Espaço para rótulo "6 min" ou "65,1%" à direita da barra

  const chartWidth = svgWidth - marginLeft - marginRight;
  const chartHeight = svgHeight - marginTop - marginBottom;

  const rowSlotHeight =
    itensExibidos.length > 0 ? chartHeight / Math.max(itensExibidos.length, 3) : 36;
  const barHeight = Math.min(24, Math.max(14, rowSlotHeight * 0.62));

  // Ticks do eixo X
  const xTicks = [];
  const passo =
    maxValor <= 10
      ? 2
      : maxValor <= 25
        ? 5
        : Math.ceil(maxValor / 5);
  for (let val = 0; val <= maxValor; val += passo) {
    xTicks.push(val);
  }
  if (!xTicks.includes(maxValor)) {
    xTicks.push(Math.round(maxValor * 10) / 10);
  }

  const formatarMinutos = (valor) => {
    if (!Number.isFinite(valor) || valor <= 0) return "0 min";
    const formatado = Number.isInteger(valor)
      ? String(valor)
      : valor.toLocaleString("pt-BR", {
          minimumFractionDigits: 1,
          maximumFractionDigits: 1,
        });
    return `${formatado} min`;
  };

  const formatarPercentual = (valor) => {
    if (!Number.isFinite(valor) || valor <= 0) return "0%";
    const formatado = Number.isInteger(valor)
      ? String(valor)
      : valor.toLocaleString("pt-BR", {
          minimumFractionDigits: 1,
          maximumFractionDigits: 2,
        });
    return `${formatado}%`;
  };

  const formatarValorBarra = (item) =>
    metrica === "percentual"
      ? formatarPercentual(item.percentual_tempo)
      : formatarMinutos(item.minutos);

  const totalDistintos =
    totalAtributosDistintos > 0
      ? totalAtributosDistintos
      : itensNormalizados.length;

  return (
    <div className="fb-card flex h-full flex-col justify-between rounded-2xl border border-[#E4DFD2] bg-white p-5 shadow-2xs">
      {/* Cabeçalho do gráfico */}
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div>
          <span className="font-mono text-[11px] font-semibold uppercase tracking-[0.1em] text-[#8A8D80]">
            {titulo}
          </span>
          {!carregando && !erro && itensExibidos.length > 0 && (
            <p className="mt-0.5 font-mono text-[11px] text-[#8A8D80]">
              {totalDistintos}{" "}
              {totalDistintos === 1 ? "atributo" : "atributos"} · Tempo líquido:{" "}
              <strong className="text-[#10281E]">
                {formatarMinutos(minutosTotaisLiquidos)}
              </strong>
            </p>
          )}
        </div>

        <div className="flex items-center gap-2">
          {/* Filtro opcional por atributo técnico específico */}
          {typeof onChangeFiltroAtributo === "function" &&
            opcoesAtributos.length > 0 && (
              <select
                aria-label="Filtrar por atributo técnico"
                value={filtroAtributo}
                onChange={(e) => onChangeFiltroAtributo(e.target.value)}
                className="max-w-[155px] truncate rounded-lg border border-[#E4DFD2] bg-[#F5F2EA]/50 px-2.5 py-1 text-[11px] font-medium text-[#10281E] focus:border-[#0E3A29] focus:outline-none"
              >
                <option value="">Todos os atributos</option>
                {opcoesAtributos.map((nomeAtributo) => (
                  <option key={nomeAtributo} value={nomeAtributo}>
                    {nomeAtributo}
                  </option>
                ))}
              </select>
            )}

          {/* Alternador de métrica (Min | %) */}
          <div
            className="inline-flex overflow-hidden rounded-lg border border-[#10281E]/20 bg-[#F5F2EA]"
            role="group"
            aria-label="Métrica de exibição de atributos técnicos"
          >
            <button
              type="button"
              onClick={() => setMetrica("minutos")}
              className={`px-2.5 py-1 font-mono text-[11px] font-semibold transition ${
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
              className={`px-2.5 py-1 font-mono text-[11px] font-semibold transition ${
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

      {/* Estados de Carregamento, Erro ou Vazio */}
      {carregando ? (
        <div className="flex h-56 flex-col items-center justify-center text-center">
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
            Carregando atributos técnicos...
          </p>
        </div>
      ) : erro ? (
        <div
          role="alert"
          className="flex h-56 flex-col items-center justify-center rounded-xl border border-red-200 bg-red-50/60 p-4 text-center"
        >
          <p className="text-xs font-semibold text-red-800">{erro}</p>
          <p className="mt-1 text-[11px] text-red-600">
            Verifique a conexão com o servidor ou tente atualizar os dados.
          </p>
        </div>
      ) : itensExibidos.length === 0 ? (
        <div className="flex h-56 flex-col items-center justify-center text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#F5F2EA] text-[#8A8D80]">
            <svg
              className="h-6 w-6"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.8"
            >
              <rect x="4" y="5" width="16" height="3.5" rx="1" />
              <rect x="4" y="10.25" width="11" height="3.5" rx="1" />
              <rect x="4" y="15.5" width="7" height="3.5" rx="1" />
            </svg>
          </div>
          <p className="mt-3 px-4 text-xs text-[#8A8D80]">{mensagemVazio}</p>
          {minutosTotaisLiquidos > 0 && (
            <span className="mt-1 font-mono text-[11px] text-[#8A8D80]">
              Tempo líquido do período: {formatarMinutos(minutosTotaisLiquidos)}
            </span>
          )}
        </div>
      ) : (
        <div className="relative flex w-full flex-col justify-center overflow-x-auto select-none">
          <svg
            width="100%"
            height="100%"
            viewBox={`0 0 ${svgWidth} ${svgHeight}`}
            className="max-h-[280px] w-full"
            preserveAspectRatio="xMidYMid meet"
            role="img"
            aria-label={titulo}
          >
            {/* Linhas de Grade Verticais e Ticks do Eixo X */}
            {xTicks.map((val) => {
              const xPos =
                marginLeft + (maxValor > 0 ? (val / maxValor) * chartWidth : 0);
              return (
                <g key={val}>
                  <line
                    x1={xPos}
                    y1={marginTop}
                    x2={xPos}
                    y2={marginTop + chartHeight}
                    stroke={val === 0 ? "#10281E" : "#E4DFD2"}
                    strokeDasharray={val === 0 ? "0" : "3 3"}
                    strokeWidth={val === 0 ? "1.3" : "1"}
                  />
                  <text
                    x={xPos}
                    y={marginTop + chartHeight + 16}
                    textAnchor="middle"
                    className="font-mono text-[10px] fill-[#8A8D80]"
                  >
                    {metrica === "percentual" ? `${val}%` : `${val}m`}
                  </text>
                </g>
              );
            })}

            {/* Barras Horizontais de Atributos Técnicos (fiel ao Protótipo 1) */}
            {itensExibidos.map((item, index) => {
              const valorAtual = obterValorMetrica(item);
              const barWidth =
                maxValor > 0 ? (valorAtual / maxValor) * chartWidth : 0;
              const ySlot = marginTop + index * rowSlotHeight;
              const yCenter = ySlot + rowSlotHeight / 2;
              const yBar = yCenter - barHeight / 2;

              const isHovered = itemHover?.id === item.id;
              const rotuloExibicao = item.nome;
              const larguraBarra = valorAtual > 0 ? Math.max(4, barWidth) : 0;

              return (
                <g
                  key={item.id}
                  className="cursor-pointer"
                  onMouseEnter={() => setItemHover(item)}
                  onMouseLeave={() => setItemHover(null)}
                >
                  <title>
                    {`${rotuloExibicao}: ${formatarMinutos(item.minutos)} (${formatarPercentual(
                      item.percentual_tempo
                    )} · ${item.ocorrencias} ${
                      item.ocorrencias === 1 ? "ocorrência" : "ocorrências"
                    })`}
                  </title>

                  {/* Nome do Atributo Técnico à esquerda do eixo vertical */}
                  <text
                    x={marginLeft - 10}
                    y={yCenter + 3.5}
                    textAnchor="end"
                    className={`font-sans text-[11px] transition-colors ${
                      isHovered
                        ? "font-bold fill-[#10281E]"
                        : "font-medium fill-[#10281E]"
                    }`}
                  >
                    {rotuloExibicao.length > 18
                      ? `${rotuloExibicao.slice(0, 17)}…`
                      : rotuloExibicao}
                  </text>

                  {/* Barra Horizontal com contorno nítido conforme o protótipo */}
                  <rect
                    x={marginLeft}
                    y={yBar}
                    width={larguraBarra}
                    height={barHeight}
                    rx={2}
                    ry={2}
                    fill={isHovered ? "#0E3A29" : "#E9E7F0"}
                    stroke="#10281E"
                    strokeWidth="1.1"
                    className="transition-colors duration-150"
                  />

                  {/* Valor numérico à direita da barra ("6 min" ou "%") */}
                  <text
                    x={marginLeft + larguraBarra + 8}
                    y={yCenter + 3.5}
                    textAnchor="start"
                    className={`font-mono text-[10.5px] font-bold transition-colors ${
                      isHovered ? "fill-[#0E3A29]" : "fill-[#10281E]"
                    }`}
                  >
                    {formatarValorBarra(item)}
                  </text>
                </g>
              );
            })}
          </svg>

          {/* Rodapé de detalhes do atributo em foco (minutos, percentual e ocorrências) */}
          <div className="mt-2 flex min-h-[22px] items-center justify-between border-t border-[#E4DFD2]/60 pt-2 font-mono text-[11px] text-[#8A8D80]">
            {itemHover ? (
              <>
                <span className="truncate font-semibold text-[#10281E]">
                  {itemHover.nome}
                </span>
                <span>
                  {formatarMinutos(itemHover.minutos)} ·{" "}
                  {formatarPercentual(itemHover.percentual_tempo)} ·{" "}
                  {itemHover.ocorrencias}{" "}
                  {itemHover.ocorrencias === 1 ? "ocorrência" : "ocorrências"}
                </span>
              </>
            ) : (
              <span>
                Passe o cursor sobre uma barra para ver minutos, % e ocorrências
              </span>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
