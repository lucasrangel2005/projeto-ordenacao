package algoritmos;

import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.RecursiveAction;

/**
 * Merge Sort - implementacoes sequencial e paralela.
 *
 * Merge sort e o algoritmo de "dividir para conquistar" mais classico
 * para paralelizacao: cada metade pode ser ordenada em paralelo, com
 * a unica sincronizacao acontecendo na fase de merge.
 *
 * Complexidade temporal: O(n log n) (tanto serial quanto paralela em
 * trabalho total). Em wall-clock a paralela tende a O(n log n / p).
 * Complexidade espacial: O(n) (buffer auxiliar).
 */
public final class MergeSort {

    private MergeSort() { }

    private static final int LIMIAR_SEQUENCIAL = 4096;

    /* =========================================================
     *  VERSAO SEQUENCIAL
     * ========================================================= */
    public static void sortSequencial(int[] vetor) {
        if (vetor.length < 2) return;
        int[] aux = new int[vetor.length];
        mergeSort(vetor, aux, 0, vetor.length - 1);
    }

    private static void mergeSort(int[] v, int[] aux, int inicio, int fim) {
        if (inicio >= fim) return;
        int meio = inicio + (fim - inicio) / 2;
        mergeSort(v, aux, inicio, meio);
        mergeSort(v, aux, meio + 1, fim);
        merge(v, aux, inicio, meio, fim);
    }

    private static void merge(int[] v, int[] aux, int inicio, int meio, int fim) {
        // copia para o buffer auxiliar
        for (int k = inicio; k <= fim; k++) aux[k] = v[k];

        int i = inicio, j = meio + 1;
        for (int k = inicio; k <= fim; k++) {
            if      (i > meio)         v[k] = aux[j++];
            else if (j > fim)          v[k] = aux[i++];
            else if (aux[j] < aux[i])  v[k] = aux[j++];
            else                       v[k] = aux[i++];
        }
    }

    /* =========================================================
     *  VERSAO PARALELA (Fork/Join)
     * ========================================================= */
    public static void sortParalelo(int[] vetor, int numThreads) {
        if (vetor.length < 2) return;
        int[] aux = new int[vetor.length];
        ForkJoinPool pool = new ForkJoinPool(numThreads);
        try {
            pool.invoke(new MergeSortTask(vetor, aux, 0, vetor.length - 1));
        } finally {
            pool.shutdown();
        }
    }

    private static final class MergeSortTask extends RecursiveAction {
        private static final long serialVersionUID = 1L;
        private final int[] v, aux;
        private final int inicio, fim;

        MergeSortTask(int[] v, int[] aux, int inicio, int fim) {
            this.v = v; this.aux = aux;
            this.inicio = inicio; this.fim = fim;
        }

        @Override
        protected void compute() {
            if (fim - inicio < LIMIAR_SEQUENCIAL) {
                mergeSort(v, aux, inicio, fim);
                return;
            }
            int meio = inicio + (fim - inicio) / 2;
            MergeSortTask esq = new MergeSortTask(v, aux, inicio, meio);
            MergeSortTask dir = new MergeSortTask(v, aux, meio + 1, fim);
            invokeAll(esq, dir);
            // O merge precisa ser feito apos as duas metades estarem prontas
            // - portanto e uma barreira de sincronizacao natural.
            merge(v, aux, inicio, meio, fim);
        }
    }
}
