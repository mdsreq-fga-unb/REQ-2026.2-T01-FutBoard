import React, { useState } from "react";

/**
 * Gráfico de barras horizontais de Comportamentos do Treino (US38 / RF38).
 * Apresenta a distribuição de minutagem e percentual dedicada a cada comportamento tático
 * trabalhado (ex: Cobertura, Contenção, Reação pós-perda, Amplitude, Quebrar linha, Abrir o campo).
 *
 * Segue a paleta de cores, tipografia, dimensões e identidade visual oficial do FutBoard:
 * - Design tokens: #10281E (escuro), #0E3A29 (verde primário), #D9D6CB (barra neutra), #E4DFD2 (bordas), #F5F2EA (fundo suave).
 * - Suporta alternância dinâmica de unidade: Minutos absolutos ou Percentual relativo (US26).
 * - Cenário 2 (Resultado Vazio): Exibe estado neutro com a mensagem oficial "Sem atividades com comportamento no período.".
 * - Responsivo e adaptável a telas menores (RNF02).
 */
export default function GraficoBarrasComportamentosTreino({
  comportamentos = [],
  minutosTotaisLiquidos = 0,
  titulo = "Comportamentos do Treino",
  estadoVazio = false,
  carregando = false,
  mensagemVazio = "Sem atividades com comportamento no período.",
  unidadeTempo = "minutos",
}) {
  const [itemHover, setItemHover] = useState(null);

  const exibirPercentual = unidadeTempo === "percentual";

  // Normaliza a lista de itens tratando com segurança dados ausentes, nulos ou <= 0
  const itensNormalizados = estadoVazio
    ? []
    : (Array.isArray(comportamentos) ? comportamentos : [])
        .map((item, index) => {
          if (!item || typeof item !== "object") return null;

          const nomeExibicao = String(
            item.nome ||
              item.comportamento ||
              item.rotulo ||
              item.codigo ||
              item.id ||
              ""
          ).trim();

          const minutosBrutos = Number(item.minutos ?? item.tempo ?? 0);
          const minutos =
            Number.isFinite(minutosBrutos) && minutosBrutos > 0
              ? Math.round(minutosBrutos * 10) / 10
              : 0;

          const percentualTempo = Number(
            item.percentual_tempo ?? item.percentual ?? 0
          );
          const execucoes = Number(item.execucoes ?? item.ocorrencias ?? 1);

          if (!nomeExibicao || minutos <= 0) {
            return null;
          }

          return {
            id: item.id ?? `comportamento-${nomeExibicao}-${index}`,
            codigo: item.codigo ? String(item.codigo).trim() : "",
            nome: nomeExibicao,
            minutos,
            percentual_tempo: Number.isFinite(percentualTempo)
              ? percentualTempo
              : 0,
            execucoes:
              Number.isFinite(execucoes) && execucoes > 0 ? execucoes : 1,
          };
        })
        .filter(Boolean);

  // Ordena por tempo (minutos) de forma decrescente
  const itensOrdenados = [...itensNormalizados].sort((a, b) => {
    if (b.minutos !== a.minutos) return b.minutos - a.minutos;
    return a.nome.localeCompare(b.nome, "pt-BR");
  });

  // Limita até 12 comportamentos para manter nitidez visual no gráfico
  const itensExibidos = itensOrdenados.slice(0, 12);

  const totalMinutos = itensExibidos.reduce(
    (acc, item) => acc + (item.minutos || 0),
    0
  );

  const referenciaPercentual =
    minutosTotaisLiquidos > 0 ? minutosTotaisLiquidos : totalMinutos;

  // Recalcula percentual relativo se não vier pronto do backend
  const itensComPercentual = itensExibidos.map((item) => {
    const perc =
      item.percentual_tempo > 0
        ? item.percentual_tempo
        : referenciaPercentual > 0
          ? Number(((item.minutos / referenciaPercentual) * 100).toFixed(1))
          : 0;
    return { ...item, percentual_tempo: perc };
  });

  const valorExibido = (item) =>
    exibirPercentual ? item.percentual_tempo : item.minutos || 0;

  const maiorValor = Math.max(
    5,
    ...itensComPercentual.map((item) => Math.ceil(valorExibido(item)))
  );

  // Em % o eixo arredonda na dezena seguinte para ticks estéticos (ex: 58% -> 60%)
  const maxMinutos = exibirPercentual
    ? Math.ceil(maiorValor / 10) * 10
    : maiorValor;

  // Dimensões do gráfico SVG (460x270, padrão de todos os gráficos horizontais do FutBoard)
  const svgWidth = 460;
  const svgHeight = 270;
  const marginTop = 20;
  const marginBottom = 30;
  const marginLeft = 104; // Espaço para os rótulos dos comportamentos no eixo Y
  const marginRight = 54; // Espaço para o tempo em minutos ou % à direita das barras

  const chartWidth = svgWidth - marginLeft - marginRight;
  const chartHeight = svgHeight - marginTop - marginBottom;

  const rowSlotHeight =
    itensComPercentual.length > 0
      ? chartHeight / itensComPercentual.length
      : 36;
  const barHeight = Math.min(24, rowSlotHeight * 0.62);

  // Ticks do eixo X (0 até maxMinutos) com linhas de grade tracejadas (#E4DFD2)
  const xTicks = [];
  const passo =
    maxMinutos <= 15
      ? 5
      : exibirPercentual
        ? Math.max(10, Math.ceil(maxMinutos / 50) * 10)
        : Math.ceil(maxMinutos / 5);
  for (let val = 0; val <= maxMinutos; val += passo) {
    xTicks.push(val);
  }
  if (!xTicks.includes(maxMinutos)) {
    xTicks.push(maxMinutos);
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
    return `${valor.toLocaleString("pt-BR", {
      minimumFractionDigits: 0,
      maximumFractionDigits: 1,
    })}%`;
  };

  const formatarValorBarra = (item) =>
    exibirPercentual
      ? formatarPercentual(item.percentual_tempo)
      : formatarMinutos(item.minutos);

  return (
    <div className="fb-card flex h-full flex-col justify-between rounded-2xl border border-[#E4DFD2] bg-white p-5 shadow-2xs">
      {/* Cabeçalho do Card */}
      <div className="mb-3 flex items-center justify-between">
        <span className="font-mono text-[11px] font-semibold uppercase tracking-[0.1em] text-[#8A8D80]">
          {titulo}
        </span>
        {!carregando && itensComPercentual.length > 0 && (
          <span className="font-mono text-xs font-medium text-[#10281E]">
            {exibirPercentual
              ? `100% = ${formatarMinutos(referenciaPercentual)}`
              : `${formatarMinutos(totalMinutos)} totais`}
          </span>
        )}
      </div>

      {/* Estados de Carregamento ou Vazio */}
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
            Carregando comportamentos do treino...
          </p>
        </div>
      ) : itensComPercentual.length === 0 ? (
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
          <p className="mt-3 text-xs text-[#8A8D80]">{mensagemVazio}</p>
        </div>
      ) : (
        <div className="relative flex w-full justify-center overflow-x-auto select-none">
          <svg
            width="100%"
            height="100%"
            viewBox={`0 0 ${svgWidth} ${svgHeight}`}
            className="max-h-[280px] w-full"
            preserveAspectRatio="xMidYMid meet"
            role="img"
            aria-label={titulo}
          >
            {/* Linhas de Grade Verticais e Valores do Eixo X */}
            {xTicks.map((val) => {
              const xPos = marginLeft + (val / maxMinutos) * chartWidth;
              return (
                <g key={val}>
                  <line
                    x1={xPos}
                    y1={marginTop}
                    x2={xPos}
                    y2={marginTop + chartHeight}
                    stroke="#E4DFD2"
                    strokeDasharray={val === 0 ? "0" : "3 3"}
                    strokeWidth="1"
                  />
                  <text
                    x={xPos}
                    y={marginTop + chartHeight + 16}
                    textAnchor="middle"
                    className="font-mono text-[10px] fill-[#8A8D80]"
                  >
                    {exibirPercentual ? `${val}%` : `${val}m`}
                  </text>
                </g>
              );
            })}

            {/* Barras Horizontais e Rótulos do Eixo Y */}
            {itensComPercentual.map((item, index) => {
              const barWidth =
                maxMinutos > 0
                  ? (valorExibido(item) / maxMinutos) * chartWidth
                  : 0;
              const ySlot = marginTop + index * rowSlotHeight;
              const yCenter = ySlot + rowSlotHeight / 2;
              const yBar = yCenter - barHeight / 2;

              const isHovered = itemHover?.id === item.id;
              const rotuloExibicao = item.nome;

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
                    )} · ${item.execucoes} ${
                      item.execucoes === 1 ? "execução" : "execuções"
                    })`}
                  </title>

                  {/* Rótulo do Comportamento no Eixo Y */}
                  <text
                    x={marginLeft - 12}
                    y={yCenter + 3.5}
                    textAnchor="end"
                    className={`font-sans text-[11px] transition-colors ${
                      isHovered
                        ? "font-bold fill-[#10281E]"
                        : "font-medium fill-[#8A8D80]"
                    }`}
                  >
                    {rotuloExibicao.length > 18
                      ? `${rotuloExibicao.slice(0, 16)}...`
                      : rotuloExibicao}
                  </text>

                  {/* Barra Horizontal SVG */}
                  <rect
                    x={marginLeft}
                    y={yBar}
                    width={Math.max(4, barWidth)}
                    height={barHeight}
                    rx={3}
                    ry={3}
                    fill={isHovered ? "#0E3A29" : "#D9D6CB"}
                    className="transition-colors duration-150"
                  />

                  {/* Minutagem ou % à direita da barra */}
                  <text
                    x={marginLeft + Math.max(4, barWidth) + 8}
                    y={yCenter + 3.5}
                    textAnchor="start"
                    className={`font-mono text-[10px] font-bold transition-colors ${
                      isHovered ? "fill-[#0E3A29]" : "fill-[#8A8D80]"
                    }`}
                  >
                    {formatarValorBarra(item)}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>
      )}
    </div>
  );
}
