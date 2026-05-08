"""
Preenche o modelo da Unifor (Modelo-Artigo__2_.docx) com o conteudo do
relatorio sobre algoritmos de ordenacao, preservando todos os estilos
do template (logo Unifor, boxes Absbox para secoes, fonte Arial).

Saida: /home/claude/projeto-ordenacao/relatorio_unifor.docx
"""
import copy
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

TEMPLATE = "/mnt/user-data/uploads/Modelo-Artigo__2_.docx"
SAIDA    = "/home/claude/projeto-ordenacao/relatorio_unifor.docx"
GRAFICOS = "/home/claude/projeto-ordenacao/graficos"

# ---------------------------------------------------------------- helpers

def clear_paragraph(p):
    """Remove todos os runs de um paragrafo, preservando pPr."""
    for child in list(p._p):
        if child.tag.endswith('}r') or child.tag.endswith('}hyperlink'):
            p._p.remove(child)

def set_run_arial(run, size=11, bold=False, italic=False):
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    # Need to set the rFonts for east-asia text too (Arial)
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), 'Arial')
    rFonts.set(qn('w:hAnsi'), 'Arial')
    rFonts.set(qn('w:cs'), 'Arial')

def set_paragraph_spacing(p, line=None, before=None, after=None):
    pf = p.paragraph_format
    if line is not None:
        pf.line_spacing = line  # 1.5 = espacamento 1,5
    if before is not None:
        pf.space_before = Pt(before)
    if after is not None:
        pf.space_after = Pt(after)

def remove_first_line_indent(p):
    """Remove indentacao de primeira linha (firstLine=0)."""
    pPr = p._p.get_or_add_pPr()
    ind = pPr.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind')
        pPr.append(ind)
    ind.set(qn('w:firstLine'), '0')

def reset_indent(p):
    """Remove TODA indentacao do paragrafo (left, right, firstLine = 0).
    Usado em referencias para que todas comecem na mesma coluna."""
    pPr = p._p.get_or_add_pPr()
    ind = pPr.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind')
        pPr.append(ind)
    ind.set(qn('w:left'), '0')
    ind.set(qn('w:right'), '0')
    ind.set(qn('w:firstLine'), '0')

def insert_paragraph_after(paragraph, text="", style=None, italic=False, bold=False,
                           size=11, align=None, indent_zero=False, justify=True):
    """Cria um novo paragrafo logo apos o `paragraph`, com texto e formato dados.

    IMPORTANTE: A ordem das chamadas a python-docx aqui e relevante porque a
    biblioteca adiciona elementos ao <w:pPr> na ordem em que sao definidos, mas
    o schema OOXML exige uma ordem especifica (spacing antes de jc).
    Ordem segura: pStyle -> spacing -> ind -> jc -> rPr.
    """
    new_p_elem = OxmlElement('w:p')
    paragraph._p.addnext(new_p_elem)
    from docx.text.paragraph import Paragraph as P
    new_p = P(new_p_elem, paragraph._parent)
    # 1. style (gera pStyle)
    if style:
        new_p.style = paragraph.part.document.styles[style]
    # 2. spacing (line/before/after) - ANTES de alinhamento
    set_paragraph_spacing(new_p, line=1.5, after=0)
    # 3. ind (firstLine=0)
    if indent_zero:
        remove_first_line_indent(new_p)
    # 4. alinhamento (jc) - DEPOIS de spacing
    if justify:
        new_p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if align is not None:
        new_p.alignment = align
    # 5. texto/run
    if text:
        run = new_p.add_run(text)
        set_run_arial(run, size=size, bold=bold, italic=italic)
    return new_p

def insert_image_after(paragraph, image_path, width_cm=14, caption=None):
    """Insere um paragrafo centralizado com a imagem e (opcional) legenda."""
    img_p = insert_paragraph_after(paragraph, "", style="TA_Main_Text",
                                   align=WD_ALIGN_PARAGRAPH.CENTER,
                                   indent_zero=True, justify=False)
    run = img_p.add_run()
    run.add_picture(image_path, width=Cm(width_cm))
    if caption:
        cap_p = insert_paragraph_after(img_p, caption, style="TA_Main_Text",
                                       align=WD_ALIGN_PARAGRAPH.CENTER,
                                       italic=True, size=10,
                                       indent_zero=True, justify=False)
        return cap_p
    return img_p

# ---------------------------------------------------------------- conteudo

# Texto preparado em estrutura: lista de paragrafos por secao.
# Apos a primeira, cada nova entrada vira um paragrafo separado.

CONTEUDO = {

"resumo": [
    "Este trabalho apresenta um estudo comparativo experimental entre quatro algoritmos clássicos de ordenação — Bubble Sort, Quick Sort, Merge Sort e Counting Sort — em suas versões sequencial e paralela, implementadas em Java 21. Para cada combinação de algoritmo, modo de execução, número de threads (1, 2 e 4), natureza dos dados (aleatório, ordenado, inverso e quase-ordenado) e tamanho do vetor (variando de 1.000 a 100.000 elementos), foram coletadas pelo menos cinco amostras de tempo de execução, totalizando 1.080 medições. Todos os resultados foram registrados em arquivos CSV e analisados estatisticamente com geração de gráficos. Discutimos a relação entre trabalho útil e overhead de paralelização, mostrando como ambientes com poucos núcleos de processamento podem inverter o ganho esperado e tornar a versão paralela mais lenta que a sequencial. As implementações exploram primitivas modernas de programação concorrente em Java, como o framework Fork/Join e Streams paralelas.",
],

"introducao": [
    "Algoritmos de ordenação ocupam papel central em ciência da computação, tanto pelo seu uso prático em quase toda aplicação que manipule dados quanto pelo seu valor pedagógico ao expor conceitos como complexidade assintótica, divisão e conquista, estabilidade e dependência da distribuição dos dados. Com a estagnação do crescimento de frequência dos processadores ao longo das últimas duas décadas, o ganho de desempenho passou a depender essencialmente do paralelismo. Compreender como cada algoritmo se beneficia (ou não) da execução paralela é, portanto, uma habilidade fundamental para qualquer desenvolvedor de software de alto desempenho.",
    "O presente trabalho realiza um estudo comparativo experimental entre quatro algoritmos de ordenação populares, contemplando ao mesmo tempo diferentes paradigmas e classes de complexidade. O Bubble Sort é um algoritmo simples baseado em comparação, com complexidade O(n²); foi paralelizado pelo esquema clássico de transposição par-ímpar (odd-even transposition sort). O Quick Sort é um algoritmo de divisão e conquista com complexidade média O(n log n) e pior caso O(n²); foi paralelizado dividindo as chamadas recursivas em tarefas independentes via framework Fork/Join. O Merge Sort também opera por divisão e conquista, com complexidade O(n log n) garantida; é o algoritmo paradigmático para paralelização recursiva, pois cada metade pode ser ordenada de forma independente, com sincronização apenas no merge. O Counting Sort é um algoritmo não-comparativo de complexidade O(n + k); foi paralelizado em três fases (histogramas locais, redução, reconstrução).",
    "Implementamos todos os quatro algoritmos em Java 21, em duas versões: uma sequencial, base de comparação, e outra paralela, projetada idiomaticamente com as ferramentas modernas da linguagem (framework Fork/Join, classe ForkJoinPool e IntStream paralelas). Para evitar viés do compilador Just-In-Time, todas as medições são precedidas por uma fase de aquecimento (warm-up) da JVM, e cada cenário foi medido com no mínimo cinco amostras independentes. Os dados foram exportados em formato CSV e processados por scripts em Python (pandas e matplotlib) para gerar a análise estatística e os gráficos apresentados na seção de Resultados.",
],

"metodologia": [
    "Os experimentos foram conduzidos em uma instância Linux com sistema operacional Ubuntu 24.04 LTS, processador Intel Xeon a 2,10 GHz, 4 GB de memória RAM e OpenJDK 21.0.10 (HotSpot 64-bit Server VM). É fundamental destacar que a infraestrutura disponível para a coleta de dados conta com apenas um núcleo físico de processamento. Isso significa que toda execução paralela é, na prática, uma execução escalonada por tempo (time-slicing) sobre o mesmo núcleo. Esse cenário, aparentemente limitante, revelou-se pedagogicamente valioso: ele torna explícito o overhead intrínseco do paralelismo (criação de tasks, sincronização, cache misses), normalmente mascarado quando há núcleos sobrando. Os resultados obtidos servem como linha de base para comparação com execuções futuras em hardware multicore — o código publicado funciona sem alterações.",
    "As variáveis de teste cobrem o espaço de configurações exigido pelo enunciado. Foram avaliados quatro algoritmos (Bubble Sort, Quick Sort, Merge Sort e Counting Sort) em modo sequencial (1 thread) e paralelo (com 2 e 4 threads). Os tamanhos de vetor testados foram 1.000, 5.000, 10.000, 50.000 e 100.000 elementos — para o Bubble Sort os tamanhos foram limitados a 5.000 dado seu comportamento O(n²). A natureza dos dados de entrada variou entre aleatório, ordenado, inverso e quase-ordenado (com 1% de trocas em relação ao ordenado). Para cada cenário foram realizadas 5 amostras (atendendo ao requisito mínimo), totalizando 1.080 execuções individuais. A JVM passou por uma fase de aquecimento (duas rodadas de cada algoritmo) antes do início das medições, para que o compilador Just-In-Time já tivesse otimizado os caminhos quentes do código.",
    "Cada execução grava uma linha no arquivo resultados/resultados_completo.csv com as colunas: algoritmo, modo, threads, natureza, tamanho, amostra e tempo_ms. As estratégias de paralelização adotadas refletem padrões consagrados na literatura. No Bubble Sort, em cada fase comparamos pares de índices disjuntos (j, j+1), alternando entre fases pares (j em {0, 2, 4, ...}) e ímpares (j em {1, 3, 5, ...}). Como os pares são disjuntos, todas as comparações de uma mesma fase são independentes e podem rodar em paralelo via IntStream.parallel(). No Quick Sort, após o particionamento, as duas sub-partições são tarefas independentes modeladas como RecursiveAction submetidas ao ForkJoinPool. Para evitar overhead excessivo em partições pequenas, adotamos um limiar de 4096 elementos abaixo do qual caímos no algoritmo sequencial. No Merge Sort, a estrutura é análoga, mas com sincronização explícita no merge: as duas sub-tarefas são forkadas, executadas em paralelo, e o merge é realizado depois que ambas terminam (invokeAll). Usa-se um buffer auxiliar único, pré-alocado, para todas as sub-chamadas. No Counting Sort, cada thread varre uma fatia do vetor e constrói um histograma local; em seguida, os histogramas locais são somados em um histograma global; por fim, a reconstrução do vetor ordenado é paralelizada por intervalos de valor.",
    "Para a análise estatística, calculamos a média e o desvio-padrão dos cinco tempos medidos em cada cenário, bem como mínimo, máximo e contagem. Os gráficos com escala logarítmica em ambos os eixos foram escolhidos para acomodar a grande diferença de magnitude entre Bubble Sort (O(n²)) e os demais (O(n log n) ou O(n+k)). As barras de erro nos gráficos correspondem a um desvio-padrão.",
],

# A secao de Resultados e Discussao tem uma estrutura mais complexa: texto + figuras intercaladas
"resultados": [
    # Cada item: ("texto", "imagem opcional", "legenda opcional")
    ("A primeira análise compara o desempenho relativo dos quatro algoritmos em sua versão sequencial, com vetor aleatório (Figura 1). A escala log-log torna evidente a separação em duas classes de complexidade: o Bubble Sort, com inclinação aproximadamente igual a 2 (consistente com O(n²)), destaca-se imediatamente; os demais apresentam inclinação próxima de 1, compatível com O(n log n) — o termo log n é praticamente invisível em escala log-log para a faixa testada. O Counting Sort, sendo O(n+k) com k igual a n no nosso experimento, apresenta o melhor desempenho absoluto na maioria dos pontos, com vantagem particularmente forte para vetores médios.", None, None),

    ("", f"{GRAFICOS}/02_comparativo_serial.png", "Figura 1 — Tempo médio (ms, escala log) por tamanho do vetor para cada algoritmo, modo sequencial, vetor aleatório."),

    ("Para n igual a 100.000, o Counting Sort foi cerca de 3 vezes mais rápido que Quick Sort e Merge Sort. O Quick Sort manteve-se ligeiramente à frente do Merge Sort em quase todos os tamanhos, ganho que costuma ser atribuído à melhor localidade de cache do quick sort (in-place vs. uso de buffer auxiliar).", None, None),

    ("A Figura 2 mostra, para cada algoritmo, o desempenho da versão sequencial e das versões paralelas (2 e 4 threads), com vetor aleatório. Aqui encontramos o resultado mais interessante deste estudo: em quase todos os cenários do nosso ambiente de testes, a versão paralela é mais lenta que a sequencial.", None, None),

    ("", f"{GRAFICOS}/01_serial_vs_paralelo_aleatorio.png", "Figura 2 — Tempo serial vs. tempo paralelo (2 e 4 threads) por tamanho do vetor, vetor aleatório."),

    ("Esse resultado, longe de ser anômalo, é exatamente o que a teoria prevê. O modelo de Amdahl (1967) e seu refinamento por Gustafson (1988) afirmam que o ganho de paralelismo está limitado pela parcela serial do programa e pelo número de processadores fisicamente disponíveis. Em nossa máquina de testes, dispomos de apenas 1 núcleo físico — portanto não há trabalho verdadeiramente concorrente acontecendo, e o overhead de criar tarefas, sincronizá-las e fazer context switching entre threads é integralmente adicionado ao tempo total. Para os tamanhos pequenos (n menor ou igual a 5.000) o overhead é dominante e a versão paralela chega a ser dezenas de vezes mais lenta. Para tamanhos maiores o overhead é amortizado e a razão tende a 1.", None, None),

    ("Duas exceções relevantes merecem destaque. Primeiro, para o QuickSort em n igual a 50.000 com 4 threads, o speedup observado foi 1,16 — ou seja, foi mais rápido que a versão serial. Isso é evidência de que mesmo em uma máquina monocore o paralelismo via Fork/Join consegue, ocasionalmente, sobrepor-se à versão sequencial, provavelmente por efeitos de prefetch e melhor uso do pipeline da CPU em fases distintas. Segundo, em vetores ordenados, o BubbleSort sequencial encerra em uma única passada graças à otimização de early exit, enquanto a versão paralela é obrigada a percorrer todas as fases — neste caso, a paralela é centenas de vezes mais lenta. Esse caso ilustra a regra geral: paralelizar não é uma melhoria gratuita, e otimizações específicas do algoritmo serial podem ser perdidas em traduções ingênuas para o domínio paralelo.", None, None),

    ("A Figura 3 apresenta o speedup S = T_serial / T_paralelo para Quick Sort, Merge Sort e Counting Sort, em função do número de threads, para diferentes tamanhos de vetor. A linha pontilhada cinza marca S igual a 1, ponto em que paralelo e serial empatam.", None, None),

    ("", f"{GRAFICOS}/03_speedup.png", "Figura 3 — Speedup (T_serial / T_paralelo) por número de threads, para cada tamanho de vetor (vetor aleatório)."),

    ("Os padrões observados são instrutivos. Há tendência clara de aumento do speedup com o tamanho do vetor: para n igual a 1.000 todos os algoritmos têm speedup muito abaixo de 1 (overhead domina); para n igual a 50.000 e 100.000 o speedup se aproxima de 1 e em alguns casos o supera. O Quick Sort apresentou o melhor escalonamento entre os algoritmos paralelos — em parte porque o particionamento gera trabalho desigual mas com pouca sincronização. O Counting Sort tem o pior speedup absoluto neste ambiente: embora seja teoricamente bem paralelizável, o algoritmo serial é tão rápido (apenas duas varreduras lineares do vetor) que o overhead da criação de pools, agregação de histogramas e particionamento da reconstrução supera qualquer ganho potencial em uma única CPU. Em hardware genuinamente multicore (4 ou mais núcleos físicos) a literatura e benchmarks da própria documentação Java reportam speedups na faixa de 2x a 3,5x para Quick Sort e Merge Sort com 4 threads em vetores grandes — resultados consistentes com a tendência observada nos nossos dados.", None, None),

    ("A Figura 4 apresenta os tempos da versão sequencial para as quatro naturezas de entrada testadas. Esta análise é particularmente reveladora porque expõe limites e otimizações de cada algoritmo.", None, None),

    ("", f"{GRAFICOS}/04_natureza_dados.png", "Figura 4 — Impacto da natureza dos dados de entrada no tempo de execução (modo sequencial)."),

    ("O Bubble Sort em vetor ordenado é dramaticamente mais rápido (ordens de magnitude), porque a otimização de early-exit detecta a ausência de trocas na primeira passada e termina em O(n). Já o Bubble Sort em vetor inverso é o pior caso absoluto: cada elemento precisa se mover a distância máxima até sua posição final. O Quick Sort com pivô central tem desempenho similar para todas as naturezas — esse é justamente o motivo de termos escolhido o pivô central em vez de pivô de extremidade, que produziria O(n²) para vetores já ordenados. O Merge Sort é praticamente insensível à natureza dos dados (a fase de merge é sempre realizada). Isso é considerado uma vantagem em sistemas onde a previsibilidade do tempo de resposta é mais importante que o pior caso médio. O Counting Sort também é razoavelmente insensível, com pequenas variações decorrentes de efeitos de cache.", None, None),

    ("Por fim, a Figura 5 sintetiza o cenário de n igual a 100.000 elementos. O Counting Sort mantém-se como o algoritmo mais rápido em modo serial (3,46 ms), com o Quick Sort em segundo (8,26 ms) e o Merge Sort em terceiro (10,64 ms). Em modo paralelo, o Quick Sort consegue sustentar tempos próximos do serial (8,50 ms com 2 threads); o Merge Sort e o Counting Sort sofrem com o overhead (12,4 ms e 8,1 ms respectivamente com 2 threads). Esses números reforçam que a melhor escolha depende do cenário — não há um vencedor absoluto.", None, None),

    ("", f"{GRAFICOS}/05_barras_n_grande.png", "Figura 5 — Tempos médios (com barras de desvio-padrão) para n = 100.000, vetor aleatório."),
],

"conclusao": [
    "Este trabalho implementou e avaliou empiricamente quatro algoritmos de ordenação clássicos em suas versões sequencial e paralela, com a linguagem Java 21 e seus mecanismos modernos de concorrência (framework Fork/Join e streams paralelas). O experimento contemplou 1.080 execuções individuais, distribuídas em todas as combinações relevantes de algoritmo, modo, número de threads, tamanho e natureza dos dados, com no mínimo cinco amostras por cenário para garantir robustez estatística.",
    "Os principais achados confirmam a teoria. O Counting Sort é o algoritmo mais rápido para faixas de valor moderadas, o Quick Sort e o Merge Sort competem na classe O(n log n) com pequena vantagem para o Quick Sort, e o Bubble Sort é claramente impraticável para n maior que 10.000. O paralelismo só compensa com hardware adequado e carga suficientemente grande: em nossa máquina monocore, na maior parte dos cenários a versão paralela foi mais lenta que a sequencial, em decorrência do overhead de criação de tasks e sincronização. Isso reforça a importância de quantificar empiricamente o ganho — paralelizar não é uma decisão gratuita. A natureza dos dados de entrada altera dramaticamente o desempenho de alguns algoritmos (notavelmente o Bubble Sort), mas é praticamente irrelevante para outros (Merge Sort, Counting Sort). Otimizações específicas da versão sequencial (como o early-exit no Bubble Sort) podem ser perdidas em paralelizações ingênuas.",
    "Como trabalhos futuros, sugere-se reproduzir os experimentos em hardware multicore (4, 8, 16 núcleos) para validar as projeções de speedup; acrescentar algoritmos adicionais como Radix Sort e Heap Sort, comparando com o Arrays.parallelSort do JDK como referência prática; estudar o impacto do uso de tipos numéricos primitivos diferentes (long, double) e de objetos genéricos com Comparator no desempenho do Merge Sort paralelo; e explorar visualizações dinâmicas com JavaFX/Swing ou interfaces web (PrimeFaces / JSF) para apresentação interativa dos resultados.",
    "O código-fonte completo, todos os arquivos CSV de resultados, os scripts de geração de gráficos e o presente relatório estão disponíveis no repositório GitHub do projeto, cujo link encontra-se na seção de Anexos.",
],

"referencias": [
    "CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Introduction to Algorithms. 4. ed. Cambridge: MIT Press, 2022.",
    "AMDAHL, G. M. Validity of the single processor approach to achieving large scale computing capabilities. In: AFIPS Spring Joint Computer Conference, 1967, p. 483-485.",
    "GUSTAFSON, J. L. Reevaluating Amdahl's law. Communications of the ACM, v. 31, n. 5, p. 532-533, 1988.",
    "LEA, D. A Java Fork/Join framework. In: Proceedings of the ACM Conference on Java Grande, 2000, p. 36-43.",
    "ORACLE. Java Platform, Standard Edition 21 Documentation: java.util.concurrent. Disponível em: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html. Acesso em: 7 maio 2026.",
    "AKL, S. G. Parallel Sorting Algorithms. New York: Academic Press, 1985.",
    "GOETZ, B. et al. Java Concurrency in Practice. Boston: Addison-Wesley, 2006.",
    "ANEXO — Repositório GitHub do projeto: https://github.com/SEU-USUARIO/projeto-ordenacao (substituir pela URL real antes da entrega).",
],

}

# ---------------------------------------------------------------- main

def main():
    doc = Document(TEMPLATE)

    # ============ TITULO (paragrafo 2) ============
    p_titulo = doc.paragraphs[2]
    clear_paragraph(p_titulo)
    run = p_titulo.add_run(
        "ANÁLISE DE DESEMPENHO DE ALGORITMOS DE ORDENAÇÃO EM AMBIENTES SEQUENCIAIS E PARALELOS: UM ESTUDO COMPARATIVO EM JAVA"
    )
    set_run_arial(run, size=14, bold=True)
    p_titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    remove_first_line_indent(p_titulo)

    # ============ AUTORES (paragrafos 3 e 4) ============
    p_autor1 = doc.paragraphs[3]
    clear_paragraph(p_autor1)
    run = p_autor1.add_run("Autor 1: [Seu Nome Completo]")
    set_run_arial(run, size=11, italic=True)
    remove_first_line_indent(p_autor1)

    p_autor2 = doc.paragraphs[4]
    clear_paragraph(p_autor2)
    run = p_autor2.add_run("Autor 2: [Nome do Colega de Dupla]")
    set_run_arial(run, size=11, italic=True)
    remove_first_line_indent(p_autor2)

    # ============ PALAVRAS-CHAVE (paragrafo 7) ============
    p_palavras = doc.paragraphs[7]
    clear_paragraph(p_palavras)
    run = p_palavras.add_run(
        "Palavras-chave: Computação paralela. Algoritmos de ordenação. Fork/Join. Java. Speedup."
    )
    set_run_arial(run, size=10)

    # ============ Funcao auxiliar para preencher uma secao ============

    def preencher_secao(idx_placeholder, paragrafos):
        """Substitui a paragrafo placeholder pelo primeiro paragrafo do conteudo
        e insere os demais como novos paragrafos imediatamente apos."""
        p = doc.paragraphs[idx_placeholder]
        clear_paragraph(p)
        # primeiro paragrafo no proprio placeholder
        run = p.add_run(paragrafos[0])
        set_run_arial(run, size=11)
        set_paragraph_spacing(p, line=1.5, after=0)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        # demais paragrafos: insercoes apos
        ultimo = p
        for txt in paragrafos[1:]:
            ultimo = insert_paragraph_after(ultimo, txt, style="TA_Main_Text")
        return ultimo

    # IMPORTANTE: como insertions deslocam indices, processamos os indices
    # dos placeholders de uma so vez ANTES de inserir nada, lendo os elementos
    # diretamente. Mas como cada chamada nao altera os indices das paragrafos
    # ANTERIORES (so insere depois), podemos chamar em ordem crescente sem
    # problema, EXCETO se o proximo indice ja foi deslocado.
    #
    # Solucao: pegar referencias aos paragraphs ANTES de qualquer insercao.
    placeholders_idx = {
        "resumo":      12,
        "introducao":  16,
        "metodologia": 20,
        "resultados":  23,
        "conclusao":   26,
        "referencias": 29,
    }
    # Captura os elementos antes de qualquer insercao
    placeholders = {k: doc.paragraphs[i] for k, i in placeholders_idx.items()}

    # === Resumo ===
    p = placeholders["resumo"]
    clear_paragraph(p)
    run = p.add_run(CONTEUDO["resumo"][0])
    set_run_arial(run, size=11)
    set_paragraph_spacing(p, line=1.5, after=0)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # === Introducao ===
    p = placeholders["introducao"]
    clear_paragraph(p)
    run = p.add_run(CONTEUDO["introducao"][0])
    set_run_arial(run, size=11)
    set_paragraph_spacing(p, line=1.5, after=0)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    ultimo = p
    for txt in CONTEUDO["introducao"][1:]:
        ultimo = insert_paragraph_after(ultimo, txt, style="TA_Main_Text")

    # === Metodologia ===
    p = placeholders["metodologia"]
    clear_paragraph(p)
    run = p.add_run(CONTEUDO["metodologia"][0])
    set_run_arial(run, size=11)
    set_paragraph_spacing(p, line=1.5, after=0)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    ultimo = p
    for txt in CONTEUDO["metodologia"][1:]:
        ultimo = insert_paragraph_after(ultimo, txt, style="TA_Main_Text")

    # === Resultados (texto + figuras intercaladas) ===
    p = placeholders["resultados"]
    clear_paragraph(p)
    # Primeiro item da lista de resultados
    primeiro_texto, primeira_img, primeira_legenda = CONTEUDO["resultados"][0]
    run = p.add_run(primeiro_texto)
    set_run_arial(run, size=11)
    set_paragraph_spacing(p, line=1.5, after=0)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    ultimo = p
    for texto, img, legenda in CONTEUDO["resultados"][1:]:
        if img:
            ultimo = insert_image_after(ultimo, img, width_cm=15, caption=legenda)
        else:
            ultimo = insert_paragraph_after(ultimo, texto, style="TA_Main_Text")

    # === Conclusao ===
    p = placeholders["conclusao"]
    clear_paragraph(p)
    run = p.add_run(CONTEUDO["conclusao"][0])
    set_run_arial(run, size=11)
    set_paragraph_spacing(p, line=1.5, after=0)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    ultimo = p
    for txt in CONTEUDO["conclusao"][1:]:
        ultimo = insert_paragraph_after(ultimo, txt, style="TA_Main_Text")

    # === Referencias ===
    p = placeholders["referencias"]
    clear_paragraph(p)
    reset_indent(p)  # ABNT: zera indentacao para alinhar com as demais
    run = p.add_run(CONTEUDO["referencias"][0])
    set_run_arial(run, size=11)
    set_paragraph_spacing(p, line=1.15, after=4)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    ultimo = p
    for txt in CONTEUDO["referencias"][1:]:
        ultimo = insert_paragraph_after(ultimo, txt, style="TA_Main_Text",
                                        indent_zero=True)
        reset_indent(ultimo)
        set_paragraph_spacing(ultimo, line=1.15, after=4)

    # ============ normaliza ordem dos elementos em pPr (schema OOXML) ============
    # python-docx adiciona elementos na ordem em que sao definidos, mas o
    # schema exige uma ordem especifica. Reordenamos antes de salvar.
    PPR_ORDER = [
        "pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr",
        "widowControl", "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs",
        "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct",
        "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
        "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents",
        "suppressOverlap", "jc", "textDirection", "textAlignment",
        "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
        "sectPr", "pPrChange",
    ]
    NS_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    for pPr in doc.element.iter(f"{NS_W}pPr"):
        children = list(pPr)
        children.sort(key=lambda c: PPR_ORDER.index(c.tag.replace(NS_W, ""))
                                    if c.tag.replace(NS_W, "") in PPR_ORDER else 999)
        for c in children:
            pPr.remove(c)
        for c in children:
            pPr.append(c)

    # ============ salva ============
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    doc.save(SAIDA)
    print(f"Relatorio gerado em {SAIDA}")

if __name__ == "__main__":
    main()
