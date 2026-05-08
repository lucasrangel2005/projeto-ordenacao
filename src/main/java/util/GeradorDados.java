package util;

import java.util.Random;

/**
 * Geradores de conjuntos de dados de entrada para os benchmarks.
 * A natureza do vetor (aleatorio, ordenado, inverso, quase-ordenado)
 * impacta significativamente o desempenho de cada algoritmo.
 */
public final class GeradorDados {

    private GeradorDados() { }

    public enum Natureza {
        ALEATORIO,         // distribuido uniformemente
        ORDENADO,          // ja em ordem crescente
        INVERSO,           // em ordem decrescente
        QUASE_ORDENADO     // ordenado com 1% de elementos trocados
    }

    /** Gera um vetor de inteiros conforme a natureza solicitada. */
    public static int[] gerar(int n, Natureza natureza, long seed) {
        Random rnd = new Random(seed);
        int[] v = new int[n];

        switch (natureza) {
            case ALEATORIO -> {
                // valores em [0, n) -> mantem k = n para counting sort
                for (int i = 0; i < n; i++) v[i] = rnd.nextInt(n);
            }
            case ORDENADO -> {
                for (int i = 0; i < n; i++) v[i] = i;
            }
            case INVERSO -> {
                for (int i = 0; i < n; i++) v[i] = n - i;
            }
            case QUASE_ORDENADO -> {
                for (int i = 0; i < n; i++) v[i] = i;
                int trocas = Math.max(1, n / 100);
                for (int t = 0; t < trocas; t++) {
                    int a = rnd.nextInt(n);
                    int b = rnd.nextInt(n);
                    int tmp = v[a]; v[a] = v[b]; v[b] = tmp;
                }
            }
        }
        return v;
    }

    /** Verifica se um vetor esta em ordem crescente. */
    public static boolean estaOrdenado(int[] v) {
        for (int i = 1; i < v.length; i++) {
            if (v[i] < v[i - 1]) return false;
        }
        return true;
    }
}
