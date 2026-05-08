package algoritmos;

import java.util.Arrays;
import java.util.concurrent.ForkJoinPool;
import java.util.stream.IntStream;

/**
 * Counting Sort - implementacoes sequencial e paralela.
 *
 * Counting sort e um algoritmo nao-comparativo: para cada valor inteiro
 * dentro de uma faixa [min..max] contamos quantas ocorrencias existem,
 * depois reconstruimos o vetor ordenado a partir dessas contagens.
 *
 * Na versao paralela, dividimos o vetor em blocos, cada thread monta
 * um histograma local; depois somamos os histogramas (operacao com
 * complexidade dependente apenas da faixa, nao do tamanho do vetor)
 * e reconstruimos. Esse e o padrao classico "histogram + scan".
 *
 * Complexidade temporal: O(n + k), onde k = max - min + 1.
 * Limite: so funciona bem se k for "razoavel" frente a n.
 */
public final class CountingSort {

    private CountingSort() { }

    /* =========================================================
     *  VERSAO SEQUENCIAL
     * ========================================================= */
    public static void sortSequencial(int[] vetor) {
        if (vetor.length == 0) return;

        int min = vetor[0], max = vetor[0];
        for (int x : vetor) {
            if (x < min) min = x;
            if (x > max) max = x;
        }
        int faixa = max - min + 1;
        int[] contagem = new int[faixa];

        for (int x : vetor) contagem[x - min]++;

        int idx = 0;
        for (int i = 0; i < faixa; i++) {
            while (contagem[i]-- > 0) vetor[idx++] = i + min;
        }
    }

    /* =========================================================
     *  VERSAO PARALELA
     * ========================================================= */
    public static void sortParalelo(int[] vetor, int numThreads) {
        final int n = vetor.length;
        if (n == 0) return;

        ForkJoinPool pool = new ForkJoinPool(numThreads);
        try {
            // 1) min e max em paralelo
            int[] minMax = pool.submit(() ->
                Arrays.stream(vetor).parallel()
                      .collect(() -> new int[]{Integer.MAX_VALUE, Integer.MIN_VALUE},
                               (acc, x) -> { if (x < acc[0]) acc[0] = x; if (x > acc[1]) acc[1] = x; },
                               (a, b)   -> { if (b[0] < a[0]) a[0] = b[0]; if (b[1] > a[1]) a[1] = b[1]; })
            ).join();
            final int min = minMax[0];
            final int max = minMax[1];
            final int faixa = max - min + 1;

            // 2) histogramas locais por bloco
            final int blocos = numThreads;
            final int tamBloco = (n + blocos - 1) / blocos;
            final int[][] hist = new int[blocos][faixa];

            pool.submit(() -> IntStream.range(0, blocos).parallel().forEach(b -> {
                int ini = b * tamBloco;
                int fim = Math.min(ini + tamBloco, n);
                int[] h = hist[b];
                for (int i = ini; i < fim; i++) h[vetor[i] - min]++;
            })).join();

            // 3) histograma global = soma dos locais (paralelo na dimensao
            //    da faixa, nao do vetor; serial e suficiente quando faixa
            //    e pequena).
            int[] contagem = new int[faixa];
            for (int b = 0; b < blocos; b++) {
                int[] h = hist[b];
                for (int i = 0; i < faixa; i++) contagem[i] += h[i];
            }

            // 4) reconstrucao do vetor ordenado.
            //    Como counting sort grava posicoes determinadas pelo prefix
            //    sum, paralelizamos por "intervalos de valor": cada thread
            //    cuida de uma faixa de valores e escreve em uma fatia
            //    distinta do vetor.
            int[] inicios = new int[faixa + 1];
            for (int i = 0; i < faixa; i++) inicios[i + 1] = inicios[i] + contagem[i];

            pool.submit(() -> IntStream.range(0, faixa).parallel().forEach(i -> {
                int ini = inicios[i];
                int qtd = contagem[i];
                int valor = i + min;
                for (int k = 0; k < qtd; k++) vetor[ini + k] = valor;
            })).join();
        } finally {
            pool.shutdown();
        }
    }
}
