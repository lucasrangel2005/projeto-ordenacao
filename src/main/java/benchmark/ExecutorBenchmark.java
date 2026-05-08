package benchmark;

import algoritmos.BubbleSort;
import algoritmos.CountingSort;
import algoritmos.MergeSort;
import algoritmos.QuickSort;
import util.GeradorDados;
import util.GeradorDados.Natureza;

import java.io.IOException;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Locale;

/**
 * Benchmark de algoritmos de ordenação (serial e paralelo).
 * Gera resultados_completo.csv com tempos de execução.
 */
public class ExecutorBenchmark {

    private static final int[] TAMANHOS = {1_000, 5_000, 10_000, 50_000, 100_000};
    // Bubble Sort é O(n^2), limitado a tamanhos menores
    private static final int[] TAMANHOS_BUBBLE = {1_000, 5_000, 10_000, 50_000};
    private static final int[] THREADS = {2, 4, 8};
    private static final int AMOSTRAS = 5;
    private static final Natureza[] NATUREZAS = {
        Natureza.ALEATORIO, Natureza.ORDENADO, Natureza.INVERSO, Natureza.QUASE_ORDENADO
    };
    private static final String[] ALGORITMOS =
        {"BubbleSort", "QuickSort", "MergeSort", "CountingSort"};

    public static void main(String[] args) throws IOException {
        Path dir = Paths.get("resultados");
        Files.createDirectories(dir);

        try (PrintWriter csv = new PrintWriter(
                Files.newBufferedWriter(dir.resolve("resultados_completo.csv")))) {

            csv.println("algoritmo,modo,threads,natureza,tamanho,amostra,tempo_ms");

            aquecer();

            int totalCenarios = ALGORITMOS.length * (1 + THREADS.length)
                              * NATUREZAS.length * AMOSTRAS;
            int feitos = 0;
            long inicioTotal = System.currentTimeMillis();

            for (String alg : ALGORITMOS) {
                int[] tamanhos = alg.equals("BubbleSort") ? TAMANHOS_BUBBLE : TAMANHOS;

                for (Natureza nat : NATUREZAS) {
                    for (int n : tamanhos) {
                        // Serial
                        for (int s = 1; s <= AMOSTRAS; s++) {
                            int[] vetor = GeradorDados.gerar(n, nat, 1000L * n + s);
                            long ini = System.nanoTime();
                            executarSerial(alg, vetor);
                            long fim = System.nanoTime();
                            verificar(alg, vetor);
                            double ms = (fim - ini) / 1e6;
                            csv.printf(Locale.US,
                                "%s,SERIAL,1,%s,%d,%d,%.4f%n",
                                alg, nat.name(), n, s, ms);
                            feitos++;
                        }

                        // Paralelo
                        for (int t : THREADS) {
                            for (int s = 1; s <= AMOSTRAS; s++) {
                                int[] vetor = GeradorDados.gerar(n, nat, 1000L * n + s);
                                long ini = System.nanoTime();
                                executarParalelo(alg, vetor, t);
                                long fim = System.nanoTime();
                                verificar(alg, vetor);
                                double ms = (fim - ini) / 1e6;
                                csv.printf(Locale.US,
                                    "%s,PARALELO,%d,%s,%d,%d,%.4f%n",
                                    alg, t, nat.name(), n, s, ms);
                                feitos++;
                            }
                        }

                        long elapsed = (System.currentTimeMillis() - inicioTotal) / 1000;
                        System.out.printf(
                            "[%4ds] %-12s | %-15s | n=%-6d  -> %d/%d cenarios%n",
                            elapsed, alg, nat, n, feitos, totalCenarios);
                        csv.flush();
                    }
                }
            }
            System.out.println("\nBenchmark concluido. Resultados em resultados/resultados_completo.csv");
        }
    }

    private static void executarSerial(String alg, int[] v) {
        switch (alg) {
            case "BubbleSort"   -> BubbleSort.sortSequencial(v);
            case "QuickSort"    -> QuickSort.sortSequencial(v);
            case "MergeSort"    -> MergeSort.sortSequencial(v);
            case "CountingSort" -> CountingSort.sortSequencial(v);
            default -> throw new IllegalArgumentException(alg);
        }
    }

    private static void executarParalelo(String alg, int[] v, int t) {
        switch (alg) {
            case "BubbleSort"   -> BubbleSort.sortParalelo(v, t);
            case "QuickSort"    -> QuickSort.sortParalelo(v, t);
            case "MergeSort"    -> MergeSort.sortParalelo(v, t);
            case "CountingSort" -> CountingSort.sortParalelo(v, t);
            default -> throw new IllegalArgumentException(alg);
        }
    }

    private static void verificar(String alg, int[] v) {
        if (!GeradorDados.estaOrdenado(v)) {
            throw new IllegalStateException("Vetor nao ficou ordenado: " + alg);
        }
    }

    private static void aquecer() {
        System.out.print("Aquecendo a JVM... ");
        for (int i = 0; i < 3; i++) {
            int[] v = GeradorDados.gerar(20_000, Natureza.ALEATORIO, 42 + i);
            QuickSort.sortSequencial(v.clone());
            MergeSort.sortSequencial(v.clone());
            CountingSort.sortSequencial(v.clone());
            BubbleSort.sortSequencial(GeradorDados.gerar(2_000, Natureza.ALEATORIO, 42 + i));
            QuickSort.sortParalelo(v.clone(), 4);
            MergeSort.sortParalelo(v.clone(), 4);
            CountingSort.sortParalelo(v.clone(), 4);
        }
        System.out.println("OK");
    }
}
