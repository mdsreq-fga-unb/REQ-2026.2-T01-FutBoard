import React, { useEffect, useMemo, useState } from "react";
import AtividadeSessaoModal from "./AtividadeSessaoModal.jsx";
import SelecionarAtividadeBibliotecaModal from "./SelecionarAtividadeBibliotecaModal.jsx";
import api from "../services/api.js";




const MESES_ANO = [
  "Janeiro",
  "Fevereiro",
  "Março",
  "Abril",
  "Maio",
  "Junho",
  "Julho",
  "Agosto",
  "Setembro",
  "Outubro",
  "Novembro",
  "Dezembro",
];

const SSP_BADGE_STYLES = {
  Especial: "bg-[#C6E96B] text-[#10281E]",
  Dirigido: "bg-[#0E3A29]/15 text-[#0E3A29]",
  Competitivo: "bg-[#10281E] text-[#FFFFFF]",
};

function formatarDataCurta(isoDate) {
  if (!isoDate) return "";
  const partes = String(isoDate).split("-");
  if (partes.length !== 3) return isoDate;
  return `${partes[2]}/${partes[1]}/${partes[0]}`;
}

export default function SessaoModal({
  isOpen,
  initialData = null,
  microciclos = [],
  defaultMicrocicloId = null,
  onClose,
  onSave,
}) {
  const isEditing = Boolean(initialData);

  const [nome, setNome] = useState(initialData?.nome || "");
  const [data, setData] = useState(initialData?.data || "");
  const [mes, setMes] = useState(initialData?.mes || "");
  const [atividades, setAtividades] = useState(initialData?.atividades || []);
  const [modalAtividadeOpen, setModalAtividadeOpen] = useState(false);
  const [modalBibliotecaOpen, setModalBibliotecaOpen] = useState(false);
  const [atividadeEditando, setAtividadeEditando] = useState(null);
  const [microcicloId, setMicrocicloId] = useState(
    initialData?.microcicloId !== undefined && initialData?.microcicloId !== null
      ? String(initialData.microcicloId)
      : initialData?.microciclo !== undefined && initialData?.microciclo !== null
        ? String(initialData.microciclo)
        : defaultMicrocicloId !== undefined && defaultMicrocicloId !== null
          ? String(defaultMicrocicloId)
          : "",
  );
  const [erro, setErro] = useState("");

  useEffect(() => {
    if (initialData?.id) {
      api
        .get("/treinos/atividades-sessao/", {
          params: { sessao: initialData.id },
        })
        .then((resp) => {
          if (Array.isArray(resp.data) && resp.data.length > 0) {
            setAtividades(resp.data);
          }
        })
        .catch((err) => {
          console.warn("Erro ao carregar atividades da sessão:", err);
        });
    }
  }, [initialData?.id]);

  const microcicloSelecionado = useMemo(() => {
    if (!microcicloId) return null;
    return (
      microciclos.find((item) => String(item.id) === String(microcicloId)) ||
      null
    );
  }, [microciclos, microcicloId]);

  if (!isOpen) return null;

  const camposPreenchidos = Boolean(
    nome.trim() && data && mes && microcicloId,
  );

  const formatarOpcaoMicrociclo = (micro) => {
    const inicio = formatarDataCurta(micro.dataInicio || micro.data_inicio);
    const termino = formatarDataCurta(micro.dataTermino || micro.data_termino);
    const periodo = inicio && termino ? ` (${inicio} a ${termino})` : "";
    const vinculoPai = micro.macrocicloNome
      ? ` · ${micro.macrocicloNome}`
      : micro.mesocicloNome
        ? ` · ${micro.mesocicloNome}`
        : "";
    return `${micro.nome}${periodo}${vinculoPai}`;
  };

  const abrirNovaAtividadeSessao = () => {
    setAtividadeEditando(null);
    setModalAtividadeOpen(true);
  };

  const abrirEdicaoAtividadeSessao = (atividade) => {
    setAtividadeEditando(atividade);
    setModalAtividadeOpen(true);
  };

  const fecharModalAtividadeSessao = () => {
    setModalAtividadeOpen(false);
    setAtividadeEditando(null);
  };

  const handleSalvarAtividade = async (dadosAtividade) => {
    const codigoNormalizado = (dadosAtividade.codigo || "").trim().toUpperCase();

    if (codigoNormalizado) {
      const duplicada = atividades.some(
        (atv) =>
          atv.id !== atividadeEditando?.id &&
          atv.codigo &&
          codigoNormalizado &&
          atv.codigo.toUpperCase() === codigoNormalizado,
      );

      if (duplicada) {
        throw new Error(
          `A atividade com código "${codigoNormalizado}" já foi adicionada a esta sessão.`,
        );
      }
    }

    const payloadBackend = {
      sessao: initialData?.id || undefined,
      atividade_biblioteca:
        dadosAtividade.bibliotecaId ||
        dadosAtividade.atividade_biblioteca ||
        atividadeEditando?.atividade_biblioteca ||
        atividadeEditando?.bibliotecaId ||
        null,
      codigo: codigoNormalizado || "",
      nome: dadosAtividade.nome,
      tipologia: dadosAtividade.tipologia,
      tipo_ssp: dadosAtividade.tipo_ssp,
      orientacao: dadosAtividade.orientacao || "",
      ordem:
        dadosAtividade.ordem ||
        (atividadeEditando?.ordem || atividades.length + 1),
      tempo: dadosAtividade.tempo || 15,
      comprimento: dadosAtividade.comprimento ?? null,
      largura: dadosAtividade.largura ?? null,
      numero_jogadores: dadosAtividade.numero_jogadores ?? null,
      momentos_jogo: Array.isArray(dadosAtividade.momentos_jogo)
        ? [...dadosAtividade.momentos_jogo]
        : [],
      fases_jogo: Array.isArray(dadosAtividade.fases_jogo)
        ? [...dadosAtividade.fases_jogo]
        : [],
      comportamentos: Array.isArray(dadosAtividade.comportamentos)
        ? [...dadosAtividade.comportamentos]
        : [],
      atributos_tecnicos: Array.isArray(dadosAtividade.atributos_tecnicos)
        ? [...dadosAtividade.atributos_tecnicos]
        : [],
    };

    if (atividadeEditando) {
      let atividadeAtualizada = {
        ...atividadeEditando,
        codigo: codigoNormalizado,
        nome: dadosAtividade.nome,
        atividade_ssp: dadosAtividade.nome,
        tipologia: dadosAtividade.tipologia,
        sigla_tipologia: dadosAtividade.sigla_tipologia,
        tipo_ssp: dadosAtividade.tipo_ssp,
        ordem: dadosAtividade.ordem || atividadeEditando.ordem,
        tempo: dadosAtividade.tempo || atividadeEditando.tempo || 15,
        comprimento: dadosAtividade.comprimento,
        largura: dadosAtividade.largura,
        numero_jogadores: dadosAtividade.numero_jogadores,
        area_por_jogador: dadosAtividade.area_por_jogador,
        dimensao_espaco: dadosAtividade.dimensao_espaco,
        momentos_jogo: dadosAtividade.momentos_jogo || [],
        fases_jogo: dadosAtividade.fases_jogo || [],
        comportamentos: dadosAtividade.comportamentos || [],
        atributos_tecnicos: dadosAtividade.atributos_tecnicos || [],
      };

      if (
        initialData?.id &&
        atividadeEditando.id &&
        typeof atividadeEditando.id === "number" &&
        atividadeEditando.id < 1000000000
      ) {
        try {
          const resp = await api.patch(
            `/treinos/atividades-sessao/${atividadeEditando.id}/`,
            payloadBackend,
          );
          if (resp?.data) {
            atividadeAtualizada = { ...atividadeAtualizada, ...resp.data };
          }
        } catch (apiErr) {
          console.warn("Erro ao atualizar atividade no backend:", apiErr);
          if (apiErr.response?.data) {
            const detalhe = Object.entries(apiErr.response.data)
              .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(", ") : v}`)
              .join(" | ");
            throw new Error(`Erro na API ao atualizar atividade: ${detalhe}`);
          }
        }
      }

      setAtividades((prev) =>
        prev.map((atv) =>
          atv.id === atividadeEditando.id ? atividadeAtualizada : atv,
        ),
      );
    } else {
      let novaAtividade = {
        id: Date.now() + Math.random(),
        codigo: codigoNormalizado,
        nome: dadosAtividade.nome,
        atividade_ssp: dadosAtividade.nome,
        tipologia: dadosAtividade.tipologia,
        sigla_tipologia: dadosAtividade.sigla_tipologia,
        tipo_ssp: dadosAtividade.tipo_ssp,
        ordem: dadosAtividade.ordem || atividades.length + 1,
        tempo: dadosAtividade.tempo || 15,
        comprimento: dadosAtividade.comprimento,
        largura: dadosAtividade.largura,
        numero_jogadores: dadosAtividade.numero_jogadores,
        area_por_jogador: dadosAtividade.area_por_jogador,
        dimensao_espaco: dadosAtividade.dimensao_espaco,
        momentos_jogo: dadosAtividade.momentos_jogo || [],
        fases_jogo: dadosAtividade.fases_jogo || [],
        comportamentos: dadosAtividade.comportamentos || [],
        atributos_tecnicos: dadosAtividade.atributos_tecnicos || [],
      };

      if (initialData?.id) {
        try {
          const resp = await api.post(
            "/treinos/atividades-sessao/",
            payloadBackend,
          );
          if (resp?.data) {
            novaAtividade = {
              ...novaAtividade,
              ...resp.data,
              id: resp.data.id,
            };
          }
        } catch (apiErr) {
          console.warn("Erro ao cadastrar atividade no backend:", apiErr);
          if (apiErr.response?.data) {
            const detalhe = Object.entries(apiErr.response.data)
              .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(", ") : v}`)
              .join(" | ");
            throw new Error(`Erro na API ao criar atividade: ${detalhe}`);
          }
        }
      }

      setAtividades((prev) => [...prev, novaAtividade]);
    }

    if (Array.isArray(dadosAtividade.comportamentos)) {
      dadosAtividade.comportamentos.forEach((cNome) => {
        const limpo = (cNome || "").trim();
        if (limpo) {
          api.post("/treinos/comportamentos/", { nome: limpo }).catch(() => {});
        }
      });
    }

    setModalAtividadeOpen(false);
    setAtividadeEditando(null);
  };

  const handleRemoverAtividade = (idAtividade) => {
    setAtividades((prev) => prev.filter((atv) => atv.id !== idAtividade));
  };

  const handleAdicionarDaBiblioteca = (atividadesSelecionadas) => {
    setAtividades((prev) => {
      const codigosExistentes = new Set(
        prev.map((a) => (a.codigo || "").trim().toUpperCase()).filter(Boolean),
      );
      const idsBibliotecaExistentes = new Set(
        prev.map((a) => a.bibliotecaId || a.atividade_biblioteca).filter(Boolean),
      );

      const novasAtividades = [];

      atividadesSelecionadas.forEach((atv) => {
        const codigoNormalizado = (atv.codigo || "").trim().toUpperCase();
        if (
          (codigoNormalizado && codigosExistentes.has(codigoNormalizado)) ||
          (atv.id && idsBibliotecaExistentes.has(atv.id))
        ) {
          return;
        }

        if (codigoNormalizado) {
          codigosExistentes.add(codigoNormalizado);
        }
        if (atv.id) {
          idsBibliotecaExistentes.add(atv.id);
        }

        novasAtividades.push({
          id: Date.now() + Math.random(),
          bibliotecaId: atv.id,
          atividade_biblioteca: atv.id,
          codigo: codigoNormalizado,
          nome: atv.nome,
          atividade_ssp: atv.atividade_ssp || atv.nome,
          tipologia: atv.tipologia,
          sigla_tipologia: atv.sigla_tipologia,
          tipo_ssp: atv.tipo_ssp,
          orientacao: atv.orientacao || "",
          ordem: prev.length + novasAtividades.length + 1,
          tempo: atv.tempo || 15,
          comprimento: atv.comprimento ?? null,
          largura: atv.largura ?? null,
          numero_jogadores: atv.numero_jogadores ?? null,
          area_por_jogador: atv.area_por_jogador ?? null,
          dimensao_espaco: atv.dimensao_espaco || "Não Definido",
          momentos_jogo: Array.isArray(atv.momentos_jogo)
            ? [...atv.momentos_jogo]
            : [],
          fases_jogo: Array.isArray(atv.fases_jogo)
            ? [...atv.fases_jogo]
            : [],
          comportamentos: Array.isArray(atv.comportamentos)
            ? [...atv.comportamentos]
            : [],
          atributos_tecnicos: Array.isArray(atv.atributos_tecnicos)
            ? [...atv.atributos_tecnicos]
            : [],
        });
      });

      if (initialData?.id && novasAtividades.length > 0) {
        novasAtividades.forEach(async (novaAtv) => {
          try {
            const payloadAtv = {
              sessao: initialData.id,
              atividade_biblioteca: novaAtv.bibliotecaId,
              codigo: novaAtv.codigo || "",
              nome: novaAtv.nome,
              tipologia: novaAtv.tipologia,
              tipo_ssp: novaAtv.tipo_ssp,
              orientacao: novaAtv.orientacao || "",
              ordem: novaAtv.ordem,
              tempo: novaAtv.tempo || 15,
              comprimento: novaAtv.comprimento,
              largura: novaAtv.largura,
              numero_jogadores: novaAtv.numero_jogadores,
              momentos_jogo: novaAtv.momentos_jogo,
              fases_jogo: novaAtv.fases_jogo,
              comportamentos: novaAtv.comportamentos,
              atributos_tecnicos: novaAtv.atributos_tecnicos,
            };
            const resp = await api.post("/treinos/atividades-sessao/", payloadAtv);
            if (resp?.data) {
              setAtividades((current) =>
                current.map((item) =>
                  item.id === novaAtv.id
                    ? { ...item, ...resp.data, id: resp.data.id }
                    : item,
                ),
              );
            }
          } catch (err) {
            console.warn("Erro ao salvar atividade da biblioteca na sessão:", err);
          }
        });
      }

      return [...prev, ...novasAtividades];
    });

    setModalBibliotecaOpen(false);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setErro("");

    if (!microcicloId) {
      setErro(
        "Selecione um microciclo para vincular à sessão antes de continuar.",
      );
      return;
    }

    if (!nome.trim() || !data || !mes) {
      setErro(
        "Preencha todos os campos obrigatórios (Microciclo, Nome, Data e Mês).",
      );
      return;
    }

    const idNumerico = Number(microcicloId);

    onSave({
      id: initialData?.id,
      nome: nome.trim(),
      data,
      mes,
      atividades,
      microcicloId: idNumerico,
      microciclo: idNumerico,
      microcicloNome: microcicloSelecionado?.nome || "",
      microcicloPeriodo:
        microcicloSelecionado &&
        (microcicloSelecionado.dataInicio || microcicloSelecionado.data_inicio)
          ? `${formatarDataCurta(microcicloSelecionado.dataInicio || microcicloSelecionado.data_inicio)} a ${formatarDataCurta(microcicloSelecionado.dataTermino || microcicloSelecionado.data_termino)}`
          : "",
    });
  };

  return (
    <>
      <div
        className="fixed inset-0 z-50 flex items-center justify-center p-4"
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-sessao-titulo"
      >
        <div
          className="fixed inset-0 bg-[#10281E]/65 backdrop-blur-xs"
          onClick={onClose}
        />

        <div className="relative z-10 flex max-h-[90vh] w-full max-w-[540px] flex-col overflow-hidden rounded-2xl border border-[#E4DFD2] bg-[#FFFFFF] shadow-2xl">
          {/* Cabeçalho do Modal */}
          <div className="flex shrink-0 items-start justify-between px-6 pt-5 pb-2">
            <div>
              <span className="font-mono text-[10px] font-medium uppercase tracking-[0.12em] text-[#8A8D80]">
                PLANEJAMENTO · SESSÃO
              </span>
              <h2
                id="modal-sessao-titulo"
                className="mt-0.5 font-display text-xl font-bold text-[#10281E]"
              >
                {isEditing ? "Editar sessão" : "Nova sessão"}
              </h2>
            </div>

            <button
              type="button"
              onClick={onClose}
              className="rounded-lg p-1 text-[#8A8D80] transition hover:bg-[#F5F2EA] hover:text-[#10281E]"
              aria-label="Fechar modal"
            >
              <svg
                className="h-4 w-4"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="M6 18L18 6M6 6l12 12"
                />
              </svg>
            </button>
          </div>

{/* Corpo do Formulário */}
          <form
            onSubmit={handleSubmit}
            className="flex flex-1 flex-col overflow-hidden"
            noValidate
          >
            <div className="flex-1 space-y-4 overflow-y-auto px-6 py-4">
              {erro && (
                <div
                  role="alert"
                  className="rounded-xl border border-red-200 bg-red-50 px-3.5 py-2.5 text-xs font-medium text-red-700"
                >
                  {erro}
                </div>
              )}

              {/* Campo Microciclo */}
              <div>
                <label
                  htmlFor="sessao-microciclo"
                  className="mb-1.5 block text-xs font-medium text-[#10281E]"
                >
                  Microciclo *
                </label>

                <select
                  id="sessao-microciclo"
                  value={microcicloId}
                  onChange={(e) => {
                    setMicrocicloId(e.target.value);
                    setErro("");
                  }}
                  className="w-full rounded-xl border border-[#E4DFD2] bg-[#FAF9F5] px-3.5 py-2.5 text-sm text-[#10281E] outline-none transition focus:border-[#0E3A29] focus:bg-[#FFFFFF]"
                >
                  <option value="">Selecione um microciclo</option>
                  {microciclos.map((micro) => (
                    <option key={micro.id} value={String(micro.id)}>
                      {formatarOpcaoMicrociclo(micro)}
                    </option>
                  ))}
                </select>
              </div>

              {/* Campo Nome */}
              <div>
                <label
                  htmlFor="sessao-nome"
                  className="mb-1.5 block text-xs font-medium text-[#10281E]"
                >
                  Nome *
                </label>
                <input
                  id="sessao-nome"
                  type="text"
                  value={nome}
                  onChange={(e) => {
                    setNome(e.target.value);
                    setErro("");
                  }}
                  placeholder="Sessão 1"
                  className="w-full rounded-xl border border-[#0E3A29]/60 bg-[#FAF9F5] px-3.5 py-2.5 text-sm text-[#10281E] placeholder-[#8A8D80] outline-none transition focus:border-[#0E3A29] focus:bg-[#FFFFFF]"
                />
              </div>

              {/* Linha Data e Mês */}
              <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="sessao-data"
                    className="mb-1.5 block text-xs font-medium text-[#10281E]"
                  >
                    Data *
                  </label>
                  <input
                    id="sessao-data"
                    type="date"
                    value={data}
                    onChange={(e) => {
                      setData(e.target.value);
                      setErro("");
                    }}
                    className="w-full rounded-xl border border-[#E4DFD2] bg-[#FAF9F5] px-3.5 py-2.5 text-sm text-[#10281E] outline-none transition focus:border-[#0E3A29] focus:bg-[#FFFFFF]"
                  />
                </div>

                <div>
                  <label
                    htmlFor="sessao-mes"
                    className="mb-1.5 block text-xs font-medium text-[#10281E]"
                  >
                    Mês *
                  </label>
                  <select
                    id="sessao-mes"
                    value={mes}
                    onChange={(e) => {
                      setMes(e.target.value);
                      setErro("");
                    }}
                    className="w-full rounded-xl border border-[#E4DFD2] bg-[#FAF9F5] px-3.5 py-2.5 text-sm text-[#10281E] outline-none transition focus:border-[#0E3A29] focus:bg-[#FFFFFF]"
                  >
                    <option value="">Selecione o mês</option>
                    {MESES_ANO.map((nomeMes) => (
                      <option key={nomeMes} value={nomeMes}>
                        {nomeMes}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Botões de atividades da sessão */}
              <div className="grid grid-cols-1 gap-3 pt-1 sm:grid-cols-2">
                <button
                  type="button"
                  onClick={abrirNovaAtividadeSessao}
                  className="w-full rounded-full border border-[#E4DFD2] bg-[#FAF9F5] px-4 py-2.5 text-xs font-medium text-[#10281E] transition hover:border-[#0E3A29]/40 hover:bg-[#F5F2EA]"
                >
                  + Cadastrar atividade na sessão
                </button>

                <button
                  type="button"
                  onClick={() => setModalBibliotecaOpen(true)}
                  className="w-full rounded-full border border-[#E4DFD2] bg-[#FAF9F5] px-4 py-2.5 text-xs font-medium text-[#10281E] transition hover:border-[#0E3A29]/40 hover:bg-[#F5F2EA]"
                >
                  + Adicionar atividade da biblioteca
                </button>
              </div>

              {/* Lista de atividades cadastradas/incluídas na sessão */}
              {atividades.length > 0 && (
                <div className="space-y-2.5 pt-2">
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-[10px] font-semibold uppercase tracking-[0.12em] text-[#8A8D80]">
                      ATIVIDADES INCLUÍDAS NA SESSÃO · {atividades.length}
                    </span>
                  </div>

                  <div className="max-h-48 space-y-2 overflow-y-auto pr-1">
                    {atividades.map((atv, index) => {
                      const badgeSsp =
                        SSP_BADGE_STYLES[atv.tipo_ssp] ||
                        "bg-[#E4DFD2] text-[#10281E]";

                      return (
                        <div
                          key={atv.id || `${atv.codigo}-${index}`}
                          className="fb-session-activity-item flex items-center justify-between gap-3 px-3.5 py-2.5"
                        >
                          <div className="min-w-0 flex-1">
                            <div className="flex flex-wrap items-center gap-1.5">
                              <span
                                className="inline-flex h-4 w-4 shrink-0 items-center justify-center rounded-full bg-[#C6E96B] text-[10px] font-bold text-[#10281E]"
                                title="Atividade incluída na sessão"
                              >
                                ✓
                              </span>

                              {atv.ordem && (
                                <span className="font-mono text-[10px] font-semibold text-[#8A8D80]">
                                  #{atv.ordem}
                                </span>
                              )}

                              {atv.codigo && (
                                <span className="rounded-full bg-[#0E3A29] px-2 py-0.5 font-mono text-[10px] font-bold text-[#FFFFFF]">
                                  {atv.codigo}
                                </span>
                              )}

                              <span
                                className={`rounded-full px-2 py-0.5 font-mono text-[10px] font-semibold ${badgeSsp}`}
                              >
                                {atv.tipo_ssp}
                              </span>

                              <span className="rounded-full bg-[#0E3A29]/10 px-2 py-0.5 text-[10px] font-medium text-[#0E3A29]">
                                {atv.tipologia}
                              </span>

                              {atv.tempo && (
                                <span className="font-mono text-[10px] font-medium text-[#8A8D80]">
                                  · {atv.tempo} min
                                </span>
                              )}
                            </div>

                            <p className="mt-1 truncate text-xs font-semibold text-[#10281E]">
                              {atv.nome}
                            </p>

                            {Array.isArray(atv.atributos_tecnicos) &&
                              atv.atributos_tecnicos.length > 0 && (
                                <div className="mt-1 flex flex-wrap gap-1">
                                  {atv.atributos_tecnicos.map((attr) => (
                                    <span
                                      key={attr}
                                      className="rounded-md border border-[#C6E96B]/80 bg-[#C6E96B]/25 px-1.5 py-0.5 font-mono text-[10px] text-[#0E3A29]"
                                    >
                                      {attr}
                                    </span>
                                  ))}
                                </div>
                              )}
                          </div>

                          <div className="flex shrink-0 items-center gap-1">
                            <button
                              type="button"
                              onClick={() => abrirEdicaoAtividadeSessao(atv)}
                              className="inline-flex items-center gap-1 rounded-full border border-[#E4DFD2] bg-white px-2.5 py-1 text-[11px] font-medium text-[#10281E] transition hover:border-[#0E3A29] hover:bg-[#F5F2EA]"
                              aria-label={`Editar atividade ${atv.nome}`}
                              title="Editar atividade"
                            >
                              <svg
                                className="h-3 w-3 text-[#0E3A29]"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="2"
                              >
                                <path
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                  d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"
                                />
                                <path
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                  d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"
                                />
                              </svg>
                              <span>Editar</span>
                            </button>

                            <button
                              type="button"
                              onClick={() => handleRemoverAtividade(atv.id)}
                              className="rounded-lg p-1 text-[#8A8D80] transition hover:bg-red-50 hover:text-red-600"
                              aria-label={`Remover atividade ${atv.nome}`}
                              title="Remover atividade da sessão"
                            >
                              <svg
                                className="h-3.5 w-3.5"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="2"
                              >
                                <path
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                  d="M6 18L18 6M6 6l12 12"
                                />
                              </svg>
                            </button>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>

            {/* Rodapé do Modal */}
            <div className="mt-2 flex shrink-0 items-center justify-end gap-4 border-t border-[#E4DFD2] bg-[#FAF9F5] px-6 py-4">
              <button
                type="button"
                onClick={onClose}
                className="px-2 py-1.5 text-xs font-medium text-[#10281E] transition hover:opacity-75"
              >
                Cancelar
              </button>

              <button
                type="submit"
                className={`rounded-full px-5 py-2.5 text-xs font-medium text-[#FFFFFF] transition ${
                  camposPreenchidos
                    ? "bg-[#0E3A29] hover:bg-[#10281E]"
                    : "bg-[#93A39B] hover:bg-[#0E3A29]"
                }`}
              >
                {isEditing ? "Salvar alterações" : "Criar sessão"}
              </button>
            </div>
          </form>
        </div>
      </div>

      {/* Modal de Cadastro e Edição de Atividade na Sessão sobreposto ao Modal de Sessão */}
      <AtividadeSessaoModal
        isOpen={modalAtividadeOpen}
        initialData={atividadeEditando}
        atividadesDaSessao={atividades}
        onClose={fecharModalAtividadeSessao}
        onSave={handleSalvarAtividade}
      />

      {/* Modal de Seleção de Atividades da Biblioteca sobreposto ao Modal de Sessão */}
      <SelecionarAtividadeBibliotecaModal
        isOpen={modalBibliotecaOpen}
        atividadesJaIncluidas={atividades}
        onClose={() => setModalBibliotecaOpen(false)}
        onConfirm={handleAdicionarDaBiblioteca}
      />
    </>
  );
}