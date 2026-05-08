package algoritmos;

import java.util.concurrent.ForkJoinPool;
import java.util.stream.IntStream;

/**
 * Bubble Sort - implementacoes sequencial e paralela.
 *
 * A versao paralela usa o esquema "odd-even transposition sort", que
 * e a forma classica de paralelizar o bubble sort. Em cada fase pares
 * de indices (i, i+1) sao independentes entre si e podem ser comparados
 * em paralelo. Alternamos entre fases pares (i = 0, 2, 4, ...) e fases
 * impares (i = 1, 3, 5, ...) ate que nenhuma troca ocorra em uma passada
 * completa.
 *
 * Complexidade temporal: O(n^2) (sequencial) / O(n) com n processadores
 * Complexidade espacial: O(1) (in place)
 */
public final class BubbleSort {

    private BubbleSort() { }

    /* =========================================================
     *  VERSAO SEQUENCIAL
     * ========================================================= */
    public static void sortSequencial(int[] vetor) {
        final int n = vetor.length;
        boolean trocou;
        for (int i = 0; i < n - 1; i++) {
            trocou = false;
            for (int j = 0; j < n - 1 - i; j++) {
                if (vetor[j] > vetor[j + 1]) {
                    int tmp = vetor[j];
                    vetor[j] = vetor[j + 1];
                    vetor[j + 1] = tmp;
                    trocou = true;
                }
            }
            // Otimizacao: se nao houve troca, ja esta ordenado
            if (!trocou) break;
        }
    }

    /* =========================================================
     *  VERSAO PARALELA (Odd-Even Transposition)
     * ========================================================= */
    public static void sortParalelo(int[] vetor, int numThreads) {
        final int n = vetor.length;
        if (n < 2) return;

        // Pool dedicado com a paralelidade solicitada (nao usar o common pool
        // para nao misturar threads de outras execucoes do benchmark).
        ForkJoinPool pool = new ForkJoinPool(numThreads);
        try {
            for (int fase = 0; fase < n; fase++) {
                final int inicio = fase % 2; // 0 = par, 1 = impar
                // Em cada fase comparamos pares disjuntos, portanto sao
                // todos independentes e podem rodar em paralelo.
                pool.submit(() ->
                    IntStream.range(0, (n - inicio) / 2)
                             .parallel()
                             .forEach(k -> {
                                 int j = inicio + 2 * k;
                                 if (j + 1 < n && vetor[j] > vetor[j + 1]) {
                                     int tmp = vetor[j];
                                     vetor[j] = vetor[j + 1];
                                     vetor[j + 1] = tmp;
                                 }
                             })
                ).join();
            }
        } finally {
            pool.shutdown();
        }
    }
}
