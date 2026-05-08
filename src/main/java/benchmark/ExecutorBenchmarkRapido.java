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
 * Versao reduzida do ExecutorBenchmark para gerar dados em ambientes
 * com poucos nucleos (CI / sandbox). Mantem >= 5 amostras por cenario
 * e cobre todas as combinacoes de natureza e thread, mas usa tamanhos
 * menores em Bubble Sort.
 */
public class ExecutorBenchmarkRapido {

    private static final int[] TAMANHOS         = {1_000, 5_000, 10_000, 50_000, 100_000};
    private static final int[] TAMANHOS_BUBBLE  = {1_000, 3_000, 5_000};
    private static final int[] THREADS          = {2, 4};
    private static final int   AMOSTRAS         = 5;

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

            long inicioTotal = System.currentTimeMillis();
            for (String alg : ALGORITMOS) {
                int[] tamanhos = alg.equals("BubbleSort") ? TAMANHOS_BUBBLE : TAMANHOS;
                for (Natureza nat : NATUREZAS) {
                    for (int n : tamanhos) {
                        for (int s = 1; s <= AMOSTRAS; s++) {
                            int[] vetor = GeradorDados.gerar(n, nat, 1000L * n + s);
                            long ini = System.nanoTime();
                            executarSerial(alg, vetor);
                            long fim = System.nanoTime();
                            verificar(alg, vetor);
                            csv.printf(Locale.US, "%s,SERIAL,1,%s,%d,%d,%.4f%n",
                                       alg, nat.name(), n, s, (fim - ini) / 1e6);
                        }
                        for (int t : THREADS) {
                            for (int s = 1; s <= AMOSTRAS; s++) {
                                int[] vetor = GeradorDados.gerar(n, nat, 1000L * n + s);
                                long ini = System.nanoTime();
                                executarParalelo(alg, vetor, t);
                                long fim = System.nanoTime();
                                verificar(alg, vetor);
                                csv.printf(Locale.US, "%s,PARALELO,%d,%s,%d,%d,%.4f%n",
                                           alg, t, nat.name(), n, s, (fim - ini) / 1e6);
                            }
                        }
                        long elapsed = (System.currentTimeMillis() - inicioTotal) / 1000;
                        System.out.printf("[%4ds] %-12s %-15s n=%-6d ok%n",
                                          elapsed, alg, nat, n);
                        csv.flush();
                    }
                }
            }
            System.out.println("Concluido.");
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
        for (int i = 0; i < 2; i++) {
            int[] v = GeradorDados.gerar(10_000, Natureza.ALEATORIO, 42 + i);
            QuickSort.sortSequencial(v.clone());
            MergeSort.sortSequencial(v.clone());
            CountingSort.sortSequencial(v.clone());
            BubbleSort.sortSequencial(GeradorDados.gerar(2_000, Natureza.ALEATORIO, 42 + i));
            QuickSort.sortParalelo(v.clone(), 2);
            MergeSort.sortParalelo(v.clone(), 2);
        }
        System.out.println("OK");
    }
}
