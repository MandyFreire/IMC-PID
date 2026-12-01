"""Gera todas as figuras e tabelas do README.

    python run.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from imcpid import FOPDT, imc_pid, ziegler_nichols_curva, simulate, metrics

# Processo de exemplo (o mesmo do artigo original): K = 2,5 · τ = 50 s · θ = 10 s
K, TAU, THETA, DT = 2.5, 50.0, 10.0, 0.1
LAM = THETA          # escolha comum de partida: λ = θ (Skogestad, 2003)

OUT_FIG, OUT_RES = "figs", "results"
os.makedirs(OUT_FIG, exist_ok=True)
os.makedirs(OUT_RES, exist_ok=True)

TUNINGS = [ziegler_nichols_curva(K, TAU, THETA), imc_pid(K, TAU, THETA, LAM)]
CORES = {"Ziegler-Nichols": "#d1495b", "IMC": "#2e86ab"}
cor = lambda t: CORES["IMC"] if t.nome.startswith("IMC") else CORES["Ziegler-Nichols"]

CENARIOS = {
    "nominal": dict(K=K, tau=TAU, theta=THETA, noise=0.0),
    "processo real diferente do modelo (K +20 %, θ +30 %)": dict(K=K * 1.2, tau=TAU, theta=THETA * 1.3, noise=0.0),
    "ruído de medição (σ = 1 % do degrau)": dict(K=K, tau=TAU, theta=THETA, noise=0.01),
}


def plot_resposta(rs, titulo, arquivo):
    fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
    ax[0].plot(rs[0][1]["t"], rs[0][1]["sp"], "k--", lw=1, label="setpoint")
    for tun, r in rs:
        ax[0].plot(r["t"], r["y"], color=cor(tun), lw=2, label=tun.nome)
        ax[1].plot(r["t"], r["u"], color=cor(tun), lw=1.5)
    ax[0].axvline(rs[0][1]["load_step"][0], color="gray", lw=1, ls=":")
    ax[0].text(rs[0][1]["load_step"][0] + 3, 0.15, "perturbação de carga", color="gray", fontsize=9)
    ax[0].set_ylabel("saída do processo")
    ax[0].set_title(titulo, loc="left")
    ax[0].legend(loc="lower right")
    ax[1].set_ylabel("saída do controlador")
    ax[1].set_xlabel("tempo [s]")
    for a in ax:
        a.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_FIG, arquivo), dpi=130)
    plt.close(fig)


def main():
    resultados = {}
    for i, (nome, c) in enumerate(CENARIOS.items(), start=1):
        rs = []
        for tun in TUNINGS:
            plant = FOPDT(c["K"], c["tau"], c["theta"], DT)
            r = simulate(tun, plant, noise_std=c["noise"])
            rs.append((tun, r))
            resultados.setdefault(nome, {})[tun.nome] = metrics(r)
        plot_resposta(rs, f"{i} · {nome}", f"fig{i}_{['nominal', 'descasamento', 'ruido'][i - 1]}.png")

    # o botão do IMC: varredura de λ
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for lam, c in [(5, "#f6ae2d"), (10, "#2e86ab"), (20, "#33658a"), (40, "#86bbd8")]:
        r = simulate(imc_pid(K, TAU, THETA, lam), FOPDT(K, TAU, THETA, DT))
        ax.plot(r["t"], r["y"], color=c, lw=2, label=f"λ = {lam} s")
    ax.plot(r["t"], r["sp"], "k--", lw=1)
    ax.set_title("4 · IMC-PID: um único botão (λ) troca velocidade por robustez", loc="left")
    ax.set_xlabel("tempo [s]"); ax.set_ylabel("saída do processo")
    ax.grid(alpha=0.3); ax.legend(loc="lower right")
    fig.tight_layout(); fig.savefig(os.path.join(OUT_FIG, "fig4_lambda.png"), dpi=130); plt.close(fig)

    # tabelas
    linhas = ["# Métricas (gerado por `python run.py`)", "",
              f"Processo: K = {K}, τ = {TAU} s, θ = {THETA} s · passo {DT} s · degrau de setpoint 0 → 1 em t = 10 s · "
              "perturbação de carga −0,2 na entrada do processo em t = 200 s.", ""]
    linhas += ["## Parâmetros", "", "| Sintonia | Kc | Ti [s] | Td [s] |", "|---|---:|---:|---:|"]
    linhas += [f"| {t.nome} | {t.Kc:.3f} | {t.Ti:.2f} | {t.Td:.2f} |" for t in TUNINGS]
    for nome, por_tun in resultados.items():
        nomes = list(por_tun)
        linhas += ["", f"## Cenário: {nome}", "", "| Métrica | " + " | ".join(nomes) + " |",
                   "|---|" + "---:|" * len(nomes)]
        for m in next(iter(por_tun.values())):
            linhas.append(f"| {m} | " + " | ".join(f"{por_tun[n][m]:.3f}" for n in nomes) + " |")
    with open(os.path.join(OUT_RES, "metricas.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")
    with open(os.path.join(OUT_RES, "metricas.json"), "w", encoding="utf-8") as f:
        json.dump({"parametros": {t.nome: vars(t) for t in TUNINGS}, "cenarios": resultados}, f, ensure_ascii=False, indent=1)
    print("\n".join(linhas))


if __name__ == "__main__":
    main()
