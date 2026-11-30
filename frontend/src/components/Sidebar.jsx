import React from "react";

export default function Sidebar({
  activeNav = "biblioteca",
  onSelectNav,
  mobileOpen = false,
  onCloseMobile,
  totalMacrociclos = 0,
  totalMesociclos = 0,
  totalMicrociclos = 0,
  totalSessoes = 0,
  totalAtividades = 0,
  totalComportamentos = 0,
  totalAtributosTecnicos = 0,
}) {
  const handleSelect = (itemKey) => {
    if (onSelectNav) onSelectNav(itemKey);
    if (onCloseMobile) onCloseMobile();
  };

  const navContent = (
    <div className="flex h-full flex-col justify-between px-4 py-6 select-none">
      <div>
        {/* Brand Header */}
        <div className="mb-6 flex items-center justify-between px-1.5">
          <div className="flex items-center gap-3">
            <div
              className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#C6E96B] font-display text-sm font-bold text-[#10281E] shadow-sm"
              aria-hidden="true"
            >
              F
            </div>
            <span className="font-display text-[19px] font-bold tracking-tight text-[#FFFFFF]">
              FutBoard
            </span>
          </div>

          {onCloseMobile && (
            <button
              type="button"
              onClick={onCloseMobile}
              className="rounded-lg p-1.5 text-[#E4DFD2]/80 transition hover:bg-white/10 hover:text-white lg:hidden"
              aria-label="Fechar menu lateral"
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
                  d="M6 18L18 6M6 6l12 12"
                />
              </svg>
            </button>
          )}
        </div>

        {/* Section: PLANEJAMENTO */}
        <div className="mb-6">
          <p className="mb-3 px-2 font-mono text-[10px] font-medium uppercase tracking-[0.14em] text-[#8A8D80]">
            PLANEJAMENTO
          </p>

          <nav className="space-y-1" aria-label="Menu de Planejamento">
            {/* Macrociclos */}
            <button
              type="button"
              onClick={() => handleSelect("macrociclos")}
              className={`group flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition ${
                activeNav === "macrociclos"
                  ? "bg-white/[0.11] text-[#FFFFFF] shadow-inner ring-1 ring-white/[0.08]"
                  : "text-[#8A8D80] hover:bg-white/[0.06] hover:text-[#FFFFFF]"
              }`}
            >
              <span className="flex items-center gap-2.5">
                <svg
                  className="h-4 w-4 shrink-0"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                >
                  <rect x="3" y="4" width="18" height="18" rx="2.5" />
                  <path strokeLinecap="round" d="M16 2v4M8 2v4M3 10h18" />
                  <circle cx="8.5" cy="14.5" r="1" fill="currentColor" />
                  <circle cx="12" cy="14.5" r="1" fill="currentColor" />
                  <circle cx="15.5" cy="14.5" r="1" fill="currentColor" />
                </svg>
                <span>Macrociclos</span>
              </span>

              <span className="flex items-center gap-1.5">
                {totalMacrociclos > 0 && (
                  <span className="hidden rounded-md bg-[#10281E]/60 px-1.5 py-0.5 font-mono text-[10px] text-[#C6E96B] group-hover:inline-block">
                    {totalMacrociclos}
                  </span>
                )}
                {activeNav === "macrociclos" && (
                  <svg
                    className="h-3.5 w-3.5 text-[#C6E96B] transition-transform group-hover:translate-x-0.5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.4"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M9 6l6 6-6 6"
                    />
                  </svg>
                )}
              </span>
            </button>

            {/* Mesociclos */}
            <button
              type="button"
              onClick={() => handleSelect("mesociclos")}
              className={`group flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition ${
                activeNav === "mesociclos"
                  ? "bg-white/[0.11] text-[#FFFFFF] shadow-inner ring-1 ring-white/[0.08]"
                  : "text-[#8A8D80] hover:bg-white/[0.06] hover:text-[#FFFFFF]"
              }`}
            >
              <span className="flex items-center gap-2.5">
                <svg
                  className="h-4 w-4 shrink-0"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M12 3l9 4.5-9 4.5-9-4.5L12 3z"
                  />
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M3 12l9 4.5 9-4.5M3 16.5l9 4.5 9-4.5"
                  />
                </svg>
                <span>Mesociclos</span>
              </span>

              <span className="flex items-center gap-1.5">
                {totalMesociclos > 0 && (
                  <span className="hidden rounded-md bg-[#10281E]/60 px-1.5 py-0.5 font-mono text-[10px] text-[#C6E96B] group-hover:inline-block">
                    {totalMesociclos}
                  </span>
                )}
                {activeNav === "mesociclos" && (
                  <svg
                    className="h-3.5 w-3.5 text-[#C6E96B] transition-transform group-hover:translate-x-0.5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.4"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M9 6l6 6-6 6"
                    />
                  </svg>
                )}
              </span>
            </button>

            {/* Microciclos */}
            <button
              type="button"
              onClick={() => handleSelect("microciclos")}
              className={`group flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition ${
                activeNav === "microciclos"
                  ? "bg-white/[0.11] text-[#FFFFFF] shadow-inner ring-1 ring-white/[0.08]"
                  : "text-[#8A8D80] hover:bg-white/[0.06] hover:text-[#FFFFFF]"
              }`}
            >
              <span className="flex items-center gap-2.5">
                <svg
                  className="h-4 w-4 shrink-0"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                >
                  <rect x="3" y="4" width="18" height="18" rx="2.5" />
                  <path strokeLinecap="round" d="M16 2v4M8 2v4M3 10h18" />
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M8 14h8M8 17h5"
                  />
                </svg>
                <span>Microciclos</span>
              </span>

              <span className="flex items-center gap-1.5">
                {totalMicrociclos > 0 && (
                  <span className="hidden rounded-md bg-[#10281E]/60 px-1.5 py-0.5 font-mono text-[10px] text-[#C6E96B] group-hover:inline-block">
                    {totalMicrociclos}
                  </span>
                )}
                {activeNav === "microciclos" && (
                  <svg
                    className="h-3.5 w-3.5 text-[#C6E96B] transition-transform group-hover:translate-x-0.5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.4"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M9 6l6 6-6 6"
                    />
                  </svg>
                )}
              </span>
            </button>

            {/* Sessão */}
            <button
              type="button"
              onClick={() => handleSelect("sessoes")}
              className={`group flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition ${
                activeNav === "sessoes"
                  ? "bg-white/[0.11] text-[#FFFFFF] shadow-inner ring-1 ring-white/[0.08]"
                  : "text-[#8A8D80] hover:bg-white/[0.06] hover:text-[#FFFFFF]"
              }`}
            >
              <span className="flex items-center gap-2.5">
                <svg
                  className="h-4 w-4 shrink-0"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                >
                  <rect x="5" y="3" width="14" height="18" rx="2" />
                  <path strokeLinecap="round" d="M9 7h6M9 11h6M9 15h4" />
                </svg>
                <span>Sessão</span>
              </span>

              <span className="flex items-center gap-1.5">
                {totalSessoes > 0 && (
                  <span className="hidden rounded-md bg-[#10281E]/60 px-1.5 py-0.5 font-mono text-[10px] text-[#C6E96B] group-hover:inline-block">
                    {totalSessoes}
                  </span>
                )}
                {activeNav === "sessoes" && (
                  <svg
                    className="h-3.5 w-3.5 text-[#C6E96B] transition-transform group-hover:translate-x-0.5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.4"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M9 6l6 6-6 6"
                    />
                  </svg>
                )}
              </span>
            </button>

            {/* Biblioteca */}
            <button
              type="button"
              onClick={() => handleSelect("biblioteca")}
              className={`group flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition ${
                activeNav === "biblioteca"
                  ? "bg-white/[0.11] text-[#FFFFFF] shadow-inner ring-1 ring-white/[0.08]"
                  : "text-[#8A8D80] hover:bg-white/[0.06] hover:text-[#FFFFFF]"
              }`}
            >
              <span className="flex items-center gap-2.5">
                <svg
                  className="h-4 w-4 shrink-0"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"
                  />
                </svg>
                <span>Biblioteca</span>
              </span>

              <span className="flex items-center gap-1.5">
                {totalAtividades > 0 && (
                  <span className="hidden rounded-md bg-[#10281E]/60 px-1.5 py-0.5 font-mono text-[10px] text-[#C6E96B] group-hover:inline-block">
                    {totalAtividades}
                  </span>
                )}
                {activeNav === "biblioteca" && (
                  <svg
                    className="h-3.5 w-3.5 text-[#C6E96B] transition-transform group-hover:translate-x-0.5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.4"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M9 6l6 6-6 6"
                    />
                  </svg>
                )}
              </span>
            </button>

            {/* Dashboard */}
            <button
              type="button"
              onClick={() => handleSelect("dashboard")}
              className={`group flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition ${
                activeNav === "dashboard"
                  ? "bg-white/[0.11] text-[#FFFFFF] shadow-inner ring-1 ring-white/[0.08]"
                  : "text-[#8A8D80] hover:bg-white/[0.06] hover:text-[#FFFFFF]"
              }`}
            >
              <span className="flex items-center gap-2.5">
                <svg
                  className="h-4 w-4 shrink-0"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                >
                  <rect x="3" y="3" width="7" height="9" rx="1.5" />
                  <rect x="14" y="3" width="7" height="5" rx="1.5" />
                  <rect x="14" y="12" width="7" height="9" rx="1.5" />
                  <rect x="3" y="16" width="7" height="5" rx="1.5" />
                </svg>
                <span>Dashboard</span>
              </span>

              <span className="flex items-center gap-1.5">
                {activeNav === "dashboard" && (
                  <svg
                    className="h-3.5 w-3.5 text-[#C6E96B] transition-transform group-hover:translate-x-0.5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.4"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M9 6l6 6-6 6"
                    />
                  </svg>
                )}
              </span>
            </button>
          </nav>
        </div>

        {/* Section: BIBLIOTECA */}
        <div className="mb-6">
          <p className="mb-3 px-2 font-mono text-[10px] font-medium uppercase tracking-[0.14em] text-[#8A8D80]">
            BIBLIOTECA
          </p>

          <nav className="space-y-1" aria-label="Menu da Biblioteca">
            {/* Princípios táticos */}
            <button
              type="button"
              onClick={() => handleSelect("comportamentos")}
              className={`group flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition ${
                activeNav === "comportamentos"
                  ? "bg-white/[0.11] text-[#FFFFFF] shadow-inner ring-1 ring-white/[0.08]"
                  : "text-[#8A8D80] hover:bg-white/[0.06] hover:text-[#FFFFFF]"
              }`}
            >
              <span className="flex items-center gap-2.5">
                <svg
                  className="h-4 w-4 shrink-0"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                >
                  <circle cx="6" cy="6" r="2.5" />
                  <circle cx="18" cy="18" r="2.5" />
                  <path strokeLinecap="round" strokeLinejoin="round" d="M8.5 6H15a3 3 0 010 6H9a3 3 0 000 6h6.5" />
                </svg>
                <span>Princípios Táticos</span>
              </span>

              <span className="flex items-center gap-1.5">
                {totalComportamentos > 0 && (
                  <span className="hidden rounded-md bg-[#10281E]/60 px-1.5 py-0.5 font-mono text-[10px] text-[#C6E96B] group-hover:inline-block">
                    {totalComportamentos}
                  </span>
                )}
                {activeNav === "comportamentos" && (
                  <svg
                    className="h-3.5 w-3.5 text-[#C6E96B] transition-transform group-hover:translate-x-0.5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.4"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 6l6 6-6 6" />
                  </svg>
                )}
              </span>
            </button>

            {/* Atributos técnicos (US32) */}
            <button
              type="button"
              onClick={() => handleSelect("atributos-tecnicos")}
              className={`group flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition ${
                activeNav === "atributos-tecnicos"
                  ? "bg-white/[0.11] text-[#FFFFFF] shadow-inner ring-1 ring-white/[0.08]"
                  : "text-[#8A8D80] hover:bg-white/[0.06] hover:text-[#FFFFFF]"
              }`}
            >
              <span className="flex items-center gap-2.5">
                <svg
                  className="h-4 w-4 shrink-0"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                >
                  <circle cx="12" cy="12" r="9" />
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 7.5l3.8 2.8-1.5 4.4H9.7l-1.5-4.4L12 7.5z" />
                </svg>
                <span>Atributos Técnicos</span>
              </span>

              <span className="flex items-center gap-1.5">
                {totalAtributosTecnicos > 0 && (
                  <span className="hidden rounded-md bg-[#10281E]/60 px-1.5 py-0.5 font-mono text-[10px] text-[#C6E96B] group-hover:inline-block">
                    {totalAtributosTecnicos}
                  </span>
                )}
                {activeNav === "atributos-tecnicos" && (
                  <svg
                    className="h-3.5 w-3.5 text-[#C6E96B] transition-transform group-hover:translate-x-0.5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.4"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 6l6 6-6 6" />
                  </svg>
                )}
              </span>
            </button>
          </nav>
        </div>
      </div>

      {/* Club Context Footer */}
      <div className="border-t border-white/[0.08] pt-4 px-1.5">
        <div className="flex items-center gap-2.5">
          <div className="min-w-0">
            <p className="truncate text-xs font-semibold uppercase tracking-wider text-[#FFFFFF]">
              Canaã EC
            </p>
            <p className="truncate font-mono text-[10px] text-[#8A8D80]">
              Sub-17 · 2026
            </p>
            <p className="truncate text-[10px] text-[#8A8D80]/80">
              Marcus V. Rodrigues
            </p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => handleSelect("sair")}
          className="mt-3 w-full rounded-lg px-2 py-2 text-left text-sm font-medium text-white transition hover:bg-white/10"
        >
          Sair
        </button>
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Sidebar */}
      <aside className="fb-sidebar hidden w-[228px] shrink-0 lg:block">
        {navContent}
      </aside>

      {/* Mobile Drawer Overlay */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-50 flex lg:hidden"
          role="dialog"
          aria-modal="true"
        >
          <div
            className="fixed inset-0 bg-[#10281E]/60 backdrop-blur-xs transition-opacity"
            onClick={onCloseMobile}
          />
          <aside className="fb-sidebar relative z-10 flex w-[250px] max-w-[80vw] flex-col shadow-2xl">
            {navContent}
          </aside>
        </div>
      )}
    </>
  );
}
