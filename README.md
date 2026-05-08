# Análise de Desempenho de Algoritmos de Ordenação - Sequencial vs Paralelo

Projeto em Java 21 que compara o desempenho de quatro algoritmos de ordenação
(**Bubble Sort, Quick Sort, Merge Sort, Counting Sort**) em suas versões
**sequencial** e **paralela**, variando tamanho do vetor, natureza dos dados
e quantidade de threads.

## Estrutura

```
projeto-ordenacao/
├── src/main/java/
│   ├── algoritmos/
│   │   ├── BubbleSort.java        # serial + paralelo (odd-even transposition)
│   │   ├── QuickSort.java         # serial + paralelo (Fork/Join)
│   │   ├── MergeSort.java         # serial + paralelo (Fork/Join)
│   │   └── CountingSort.java      # serial + paralelo (histogram + scan)
│   ├── util/
│   │   └── GeradorDados.java      # gera vetores aleatorios/ordenados/inversos
│   └── benchmark/
│       └── ExecutorBenchmark.java # orquestra os testes e gera o CSV
├── resultados/                    # CSVs gerados pelo benchmark
└── graficos/                      # PNGs de analise (gerados a parte)
```

## Como compilar e rodar

```bash
# 1) Compilar
cd projeto-ordenacao
mkdir -p out
find src/main/java -name "*.java" > sources.txt
javac -d out @sources.txt

# 2) Executar o benchmark (gera resultados/resultados_completo.csv)
java -cp out benchmark.ExecutorBenchmark
```

## Parametros do experimento

Definidos como constantes em `ExecutorBenchmark.java`:

- **Tamanhos**: 1.000 / 5.000 / 10.000 / 50.000 / 100.000 elementos
  (Bubble Sort vai apenas até 50.000 por ser O(n²))
- **Natureza dos dados**: aleatório, ordenado, inverso, quase-ordenado
- **Threads (modo paralelo)**: 2, 4 e 8
- **Amostras por cenário**: 5 (atende ao requisito mínimo)
- **Aquecimento da JVM** antes das medições, para evitar viés do JIT

## Saida

Arquivo CSV com as colunas:
```
algoritmo, modo, threads, natureza, tamanho, amostra, tempo_ms
```

## Geração dos gráficos

Os gráficos PNG são gerados por um script Python (matplotlib) a partir do CSV.
Veja `graficos/gerar_graficos.py`.
