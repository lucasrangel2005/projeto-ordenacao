"""
Geracao de graficos de analise a partir de resultados/resultados_completo.csv.

Salva os PNGs em graficos/.
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

CSV   = "resultados/resultados_completo.csv"
OUT   = "graficos"
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(CSV)

# Agregamos por (algoritmo, modo, threads, natureza, tamanho) calculando
# media e desvio-padrao do tempo - ja que temos varias amostras.
agg = (df.groupby(["algoritmo", "modo", "threads", "natureza", "tamanho"])
         ["tempo_ms"].agg(["mean", "std", "min", "max", "count"])
         .reset_index())
agg.to_csv(os.path.join(OUT, "estatisticas.csv"), index=False)
print("Estatisticas em graficos/estatisticas.csv")

CORES = {
    "BubbleSort":   "#e74c3c",
    "QuickSort":    "#2980b9",
    "MergeSort":    "#27ae60",
    "CountingSort": "#8e44ad",
}

# =======================================================================
# Grafico 1: Serial vs Paralelo - tempo por tamanho (vetor aleatorio)
#   Um subplot por algoritmo, eixo y log para acomodar bubble sort.
# =======================================================================
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
axes = axes.flatten()
for i, alg in enumerate(["BubbleSort", "QuickSort", "MergeSort", "CountingSort"]):
    ax = axes[i]
    sub = agg[(agg.algoritmo == alg) & (agg.natureza == "ALEATORIO")]
    if sub.empty:
        ax.set_visible(False); continue
    serial = sub[sub.modo == "SERIAL"].sort_values("tamanho")
    ax.plot(serial.tamanho, serial["mean"], "-o",
            color="#34495e", linewidth=2, label="Serial")
    for t in sorted(sub[sub.modo == "PARALELO"].threads.unique()):
        par = sub[(sub.modo == "PARALELO") & (sub.threads == t)].sort_values("tamanho")
        ax.plot(par.tamanho, par["mean"], "--s",
                linewidth=1.6, label=f"Paralelo {int(t)} threads")
    ax.set_title(alg, fontweight="bold")
    ax.set_xlabel("Tamanho do vetor (n)")
    ax.set_ylabel("Tempo medio (ms)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
fig.suptitle("Serial vs Paralelo - vetor aleatorio (escala log-log)",
             fontsize=13, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "01_serial_vs_paralelo_aleatorio.png"), dpi=140)
plt.close(fig)
print("01_serial_vs_paralelo_aleatorio.png")

# =======================================================================
# Grafico 2: Comparativo entre algoritmos (modo serial, vetor aleatorio)
# =======================================================================
fig, ax = plt.subplots(figsize=(9, 6))
for alg in ["BubbleSort", "QuickSort", "MergeSort", "CountingSort"]:
    sub = agg[(agg.algoritmo == alg) & (agg.modo == "SERIAL") &
              (agg.natureza == "ALEATORIO")].sort_values("tamanho")
    if sub.empty: continue
    ax.errorbar(sub.tamanho, sub["mean"], yerr=sub["std"],
                marker="o", capsize=4, linewidth=1.8,
                color=CORES[alg], label=alg)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Tamanho do vetor (n)")
ax.set_ylabel("Tempo medio (ms, escala log)")
ax.set_title("Comparativo entre algoritmos - execucao SERIAL\n(vetor aleatorio, barras = desvio-padrao)",
             fontweight="bold")
ax.grid(True, which="both", alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(OUT, "02_comparativo_serial.png"), dpi=140)
plt.close(fig)
print("02_comparativo_serial.png")

# =======================================================================
# Grafico 3: Speedup paralelo (T_serial / T_paralelo) por num de threads
#   - so para os algoritmos que paralelizam de fato (Quick/Merge/Counting)
# =======================================================================
fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
for ax, alg in zip(axes, ["QuickSort", "MergeSort", "CountingSort"]):
    sub = agg[(agg.algoritmo == alg) & (agg.natureza == "ALEATORIO")]
    if sub.empty:
        ax.set_visible(False); continue
    tamanhos = sorted(sub.tamanho.unique())
    for n in tamanhos:
        ts = sub[(sub.modo == "SERIAL") & (sub.tamanho == n)]["mean"].values
        if len(ts) == 0: continue
        t_serial = ts[0]
        threads, speedups = [], []
        for t in sorted(sub[sub.modo == "PARALELO"].threads.unique()):
            tp = sub[(sub.modo == "PARALELO") & (sub.tamanho == n) &
                     (sub.threads == t)]["mean"].values
            if len(tp) == 0: continue
            threads.append(int(t))
            speedups.append(t_serial / tp[0])
        if threads:
            ax.plot(threads, speedups, "-o", linewidth=1.8, label=f"n={n}")
    ax.axhline(1.0, color="gray", linestyle=":", alpha=0.7)
    ax.set_title(alg, fontweight="bold")
    ax.set_xlabel("Numero de threads")
    ax.set_ylabel("Speedup (T_serial / T_paralelo)")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)
fig.suptitle("Speedup x numero de threads - vetor aleatorio",
             fontsize=13, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "03_speedup.png"), dpi=140)
plt.close(fig)
print("03_speedup.png")

# =======================================================================
# Grafico 4: Impacto da natureza dos dados de entrada (modo serial)
# =======================================================================
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
axes = axes.flatten()
for i, alg in enumerate(["BubbleSort", "QuickSort", "MergeSort", "CountingSort"]):
    ax = axes[i]
    sub = agg[(agg.algoritmo == alg) & (agg.modo == "SERIAL")]
    if sub.empty:
        ax.set_visible(False); continue
    for nat in ["ALEATORIO", "ORDENADO", "INVERSO", "QUASE_ORDENADO"]:
        s = sub[sub.natureza == nat].sort_values("tamanho")
        if s.empty: continue
        ax.plot(s.tamanho, s["mean"], "-o", linewidth=1.6, label=nat.lower())
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_title(alg, fontweight="bold")
    ax.set_xlabel("Tamanho do vetor (n)")
    ax.set_ylabel("Tempo medio (ms)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
fig.suptitle("Impacto da natureza dos dados (execucao SERIAL)",
             fontsize=13, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "04_natureza_dados.png"), dpi=140)
plt.close(fig)
print("04_natureza_dados.png")

# =======================================================================
# Grafico 5: Barras com tempos do maior tamanho - todas as configuracoes
# =======================================================================
N_ALVO = agg[agg.algoritmo != "BubbleSort"]["tamanho"].max()
fig, ax = plt.subplots(figsize=(10, 6))
algoritmos = ["QuickSort", "MergeSort", "CountingSort"]
modos      = ["SERIAL", "PARALELO_2", "PARALELO_4"]
x = np.arange(len(algoritmos))
largura = 0.27

for i, modo in enumerate(modos):
    valores = []
    erros   = []
    for alg in algoritmos:
        if modo == "SERIAL":
            s = agg[(agg.algoritmo == alg) & (agg.modo == "SERIAL") &
                    (agg.natureza == "ALEATORIO") & (agg.tamanho == N_ALVO)]
        else:
            t = int(modo.split("_")[1])
            s = agg[(agg.algoritmo == alg) & (agg.modo == "PARALELO") &
                    (agg.threads == t) & (agg.natureza == "ALEATORIO") &
                    (agg.tamanho == N_ALVO)]
        valores.append(s["mean"].values[0] if not s.empty else 0)
        erros.append(s["std"].values[0]   if not s.empty else 0)
    ax.bar(x + (i - 1) * largura, valores, largura, yerr=erros,
           capsize=3, label=modo.replace("_", " "))
ax.set_xticks(x); ax.set_xticklabels(algoritmos)
ax.set_ylabel("Tempo medio (ms)")
ax.set_title(f"Tempos para n = {N_ALVO} (vetor aleatorio)", fontweight="bold")
ax.legend()
ax.grid(True, axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "05_barras_n_grande.png"), dpi=140)
plt.close(fig)
print("05_barras_n_grande.png")

print("\nTodos os graficos foram gerados em", OUT)
