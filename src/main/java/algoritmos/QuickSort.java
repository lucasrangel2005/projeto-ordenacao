package algoritmos;

import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.RecursiveAction;

/**
 * Quick Sort - implementacoes sequencial e paralela.
 *
 * A versao paralela usa o framework Fork/Join. Cada chamada recursiva
 * com particao "grande" e disparada em paralelo via fork(); para
 * particoes menores que UM_LIMIAR de elementos caimos no quick sort
 * sequencial para evitar overhead de criacao de tasks.
 *
 * Complexidade temporal medio caso: O(n log n)
 * Complexidade temporal pior caso: O(n^2)
 */
public final class QuickSort {

    private QuickSort() { }

    /** Abaixo desse tamanho fazemos sequencial dentro do paralelo. */
    private static final int LIMIAR_SEQUENCIAL = 4096;

    /* =========================================================
     *  VERSAO SEQUENCIAL
     * ========================================================= */
    public static void sortSequencial(int[] vetor) {
        quickSort(vetor, 0, vetor.length - 1);
    }

    private static void quickSort(int[] v, int inicio, int fim) {
        if (inicio < fim) {
            int p = particionar(v, inicio, fim);
            quickSort(v, inicio, p - 1);
            quickSort(v, p + 1, fim);
        }
    }

    /** Particionamento de Lomuto com pivo no meio (mais robusto contra
     *  vetores ja ordenados, que sao um pior caso para pivo na ponta). */
    private static int particionar(int[] v, int inicio, int fim) {
        int meio = inicio + (fim - inicio) / 2;
        int pivo = v[meio];
        // joga o pivo para o final
        int tmp = v[meio]; v[meio] = v[fim]; v[fim] = tmp;

        int i = inicio - 1;
        for (int j = inicio; j < fim; j++) {
            if (v[j] <= pivo) {
                i++;
                int aux = v[i]; v[i] = v[j]; v[j] = aux;
            }
        }
        int aux = v[i + 1]; v[i + 1] = v[fim]; v[fim] = aux;
        return i + 1;
    }

    /* =========================================================
     *  VERSAO PARALELA (Fork/Join)
     * ========================================================= */
    public static void sortParalelo(int[] vetor, int numThreads) {
        ForkJoinPool pool = new ForkJoinPool(numThreads);
        try {
            pool.invoke(new QuickSortTask(vetor, 0, vetor.length - 1));
        } finally {
            pool.shutdown();
        }
    }

    /** Tarefa Fork/Join que ordena um sub-vetor [inicio..fim]. */
    private static final class QuickSortTask extends RecursiveAction {
        private static final long serialVersionUID = 1L;
        private final int[] v;
        private final int inicio, fim;

        QuickSortTask(int[] v, int inicio, int fim) {
            this.v = v; this.inicio = inicio; this.fim = fim;
        }

        @Override
        protected void compute() {
            if (fim - inicio < LIMIAR_SEQUENCIAL) {
                quickSort(v, inicio, fim);
                return;
            }
            if (inicio < fim) {
                int p = particionar(v, inicio, fim);
                QuickSortTask esquerda = new QuickSortTask(v, inicio, p - 1);
                QuickSortTask direita  = new QuickSortTask(v, p + 1, fim);
                // dispara a esquerda em outra thread e processa a direita
                // na thread atual - menos overhead que dois forks.
                invokeAll(esquerda, direita);
            }
        }
    }
}
