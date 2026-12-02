Instituto de Ciências Matemáticas e de Computação — USP São Carlos
SCC0252 - Visualização Computacional

Grade do ICMC como rede: exploração visual da estrutura curricular

Entrega 1: Projeto de Exploração e Análise Visual de Dados

Letícia Raddatz Jönck — 14589066
Rodrigo Li Chumpitaz — 18518661
Victor Moreli dos Santos — 14610514
Prof. Jean R. Ponciano
São Carlos, 2026

Apresentação

No JúpiterWeb, cada disciplina da USP tem páginas separadas para dados gerais, requisitos e oferecimento. A grade de cada curso fica em outra página. Essa organização permite consultar uma disciplina por vez, mas não mostra a estrutura do currículo como um todo.
Na prática, perguntas comuns na vida do aluno exigem cruzar dezenas de páginas: quais disciplinas bloqueiam mais outras, qual a sequência mínima até uma optativa, quanto dois cursos compartilham da mesma grade ou quais docentes concentram mais oferecimentos.
O projeto reúne essas informações em um conjunto de dados próprio, com disciplinas, pré-requisitos, grades dos cursos, docentes, turmas, vagas e bibliografia do ICMC. O objetivo é usar visualizações interativas para explorar esses dados e responder a questões sobre a organização do currículo e da oferta de disciplinas. Todo o código, dados e visualizações estão neste repositório do github, enquanto as visualizações podem ser encontradas página.

Introdução
2.1 Conjunto de dados
O conjunto de dados foi criado pelo grupo a partir do JúpiterWeb, sistema acadêmico público da USP. A coleta foi feita em 31/10/2026 e cobre as disciplinas do ICMC (unidade 55) e do curso interunidades de Engenharia de Computação (unidade 97, EESC/ICMC), além de disciplinas de outras unidades citadas como requisito ou presentes nas grades.
Para cada disciplina foram consultadas três páginas: dados gerais (obterDisciplina), requisitos (listarCursosRequisitos) e oferecimento (obterTurma). Também foram consultadas a lista de disciplinas de cada unidade e as grades curriculares dos cursos (listarGradeCurricular). Ao todo, o conjunto reúne 629 disciplinas, 9 cursos/habilitações e 349 docentes.
Os dados estão organizados em 11 tabelas no formato CSV, ligadas por chaves (sigla, codcur, docente_id, turma):

Tabela
Linhas
Colunas
Conteúdo
disciplinas
629
29
uma linha por disciplina
requisitos
1201
8
uma linha por relação requisito → disciplina, por curso
periodo_ideal
914
5
período ideal da disciplina em cada curso
cursos
9
5
cursos e habilitações das unidades
grade_curricular
877
8
vínculo disciplina × curso (obrigatória ou optativa) e semestre ideal
docentes
349
4
docentes únicos
disciplina_docente
1221
4
docentes responsáveis e ministrantes de cada disciplina
oferecimentos
423
7
turmas do semestre corrente
horarios
587
6
dia, horário e professor de cada turma
vagas
1623
8
vagas, inscritos e matriculados por turma e curso
bibliografia
4527
5
referências bibliográficas de cada disciplina


As variáveis são de seis tipos. As categóricas são sigla, departamento, unidade, prefixo, tipo de requisito (requisito, requisito fraco ou indicação de conjunto), tipo de vínculo na grade (obrigatória, optativa eletiva ou optativa livre) e papel do docente (responsável ou ministrante). As quantitativas discretas são os créditos aula e trabalho, a carga horária e os números de turmas, vagas, inscritos e matriculados. As ordinais são o período ideal, o semestre ideal e a profundidade de expansão.
As variáveis temporais são as datas de ativação e desativação, as datas das turmas, o dia da semana e os horários. As textuais são ementa, objetivos, conteúdo programático, critérios de avaliação e referências bibliográficas. Por fim, as tabelas são ligadas pelos identificadores sigla, codcur, codhab, turma e docente_id.
Entre as 1201 relações de requisito, 758 são requisitos fracos, 396 são requisitos e 47 são indicações de conjunto.

2.2 Questões de investigação
	Com base na análise preliminar, definimos as seguintes questões:
Se eu reprovar em uma obrigatória, o quanto isso atrasa minha formação perante a grade ideal do curso.
Quando há aula, e a grade de cada semestre cabe na semana?
A partir de que semestre eu consigo cursar cada optativa do meu curso

Pré-processamento
O pré-processamento transforma as páginas HTML do JúpiterWeb em tabelas CSV, em que cada linha representa um registro (uma disciplina, um requisito, uma turma etc.) e cada coluna guarda um único valor. As tabelas se ligam pelas chaves descritas na seção 2.1. Todo o processo está no notebook 01_criacao_dataset.ipynb.
3.1 Coleta
O parsing das páginas de disciplina usa a biblioteca open-source jupiterweb-scraper (versão 1.1.2, licença MIT). Cada página baixada é salva em disco, em um arquivo nomeado pelo hash SHA-1 da URL. Novas execuções leem esse cache, o que torna o conjunto reprodutível e permite retomar uma coleta interrompida.
A coleta é feita em paralelo, com 4 requisições simultâneas e pausa de 0,3 s após cada uma. Em caso de falha, são feitas até 5 novas tentativas, com espera exponencial de 1 s a 30 s. As páginas são lidas em ISO-8859-1, codificação usada pelo JúpiterWeb.
A biblioteca não cobre as grades curriculares, então o grupo escreveu esse parsing. As linhas da tabela são percorridas em ordem. Cabeçalhos de seção definem o tipo de vínculo (obrigatória, optativa eletiva ou optativa livre), e cabeçalhos como "1º Período Ideal" definem o semestre ideal. Linhas que começam com uma sigla e têm duas colunas numéricas são registradas como disciplinas.
3.2 Expansão para outras unidades
As listagens das unidades 55 e 97 resultaram em 446 disciplinas distintas, chamadas de núcleo. Muitas disciplinas do núcleo têm requisitos de outras unidades (por exemplo, IFSC e EESC), que não aparecem nessas listagens. Sem elas, parte dos requisitos citaria disciplinas sem nome, créditos ou departamento.
Para incluir essas disciplinas, aplicamos uma busca em largura sobre as siglas citadas nos requisitos e nas grades. A cada nível k, a fronteira Fₖ é o conjunto de siglas citadas pelas disciplinas já coletadas que ainda não estão no conjunto. O processo foi limitado a 3 níveis:

Nível
Disciplinas adicionadas
0 (núcleo)
446
1
146
2
26
3
14


Das 632 siglas coletadas, 629 têm registro no JúpiterWeb e formam a tabela disciplinas. A coluna profundidade registra o nível em que cada disciplina entrou.
3.3 Normalização em tabelas
Os dados brutos de cada disciplina são dicionários aninhados, com chaves que variam conforme as seções exibidas na página. Esses campos foram convertidos em chaves simples (por exemplo, de avaliação para critério). Cada coluna é lida do campo correspondente da página pelo nome exato da seção (por exemplo, “Ementa” ou “Conteúdo Programático”). Créditos e carga horária são convertidos em inteiros a partir do texto (ex.: de "75 h" para 75).
No JúpiterWeb, os requisitos são definidos por curso e organizados em grupos alternativos: basta cumprir um dos grupos, e cada grupo exige todos os seus requisitos. Cada requisito de cada grupo vira uma linha da tabela requisitos, com as colunas grupo_alternativa (índice do grupo) e n_grupos (número de grupos no curso). Quando n_grupos = 1, o requisito é obrigatório. Os códigos do curso e da habilitação são extraídos do nome do curso exibido na página.
Quando uma turma tem mais de um professor no mesmo horário, o JúpiterWeb deixa dia e hora em branco nas linhas seguintes. Esses valores são preenchidos com os da linha anterior (forward fill). Turmas de estágio e TCC não têm horário de aula: nelas, o JúpiterWeb mostra uma tabela com as atividades de cada professor, que não entra na tabela de horários, e os professores dessa tabela são registrados como ministrantes da turma. Os nomes dos docentes são normalizados (sem acentos, em maiúsculas, sem a marca “(R)” que o JúpiterWeb usa) para unificar a mesma pessoa nas funções de responsável e ministrante. O Nº USP vem da página da disciplina, quando disponível. Em algumas turmas, a biblioteca lê a tabela errada (a de professores ou a de atividades didáticas) no lugar da tabela de vagas; nesses casos, as vagas são lidas diretamente da página de oferecimento. 
A bibliografia é texto livre. Cada linha com mais de 15 caracteres é tratada como uma referência, sem a numeração inicial; referências escritas na mesma linha também são separadas, e títulos de seção como “Bibliografia básica:” são descartados. O autor principal é o texto até a primeira vírgula, ponto e vírgula, parêntese ou ponto final, e o ano é o último número entre 1900 e 2099. O resultado são 4527 referências de 615 disciplinas. Por fim, foram removidas as linhas repetidas da grade (mesmo curso, habilitação e sigla). 
3.4 Novas variáveis
Foram criadas as variáveis creditos_total (soma dos créditos aula e trabalho), ano_ativacao (extraído da data de ativação), profundidade, no_nucleo, n_turmas_oferecidas e n_cursos_com_requisitos.
3.5 Valores faltantes
Campos ausentes em uma disciplina ficam vazios na tabela, pois cada página mostra apenas as seções que se aplicam a ela. No cálculo de creditos_total, créditos ausentes são tratados como zero.
3.6 Validação
A validação verificou três pontos. O primeiro é a integridade referencial: 6 siglas citadas em requisitos ou grades não têm registro em disciplinas (7600008, 7600016, SLC0601, SSC0112, SSC0114, SSC0143). São disciplinas desativadas que ainda constam como requisito ou que estão além do limite de expansão. O segundo é a ausência de requisitos circulares, ou seja, nenhuma disciplina depende de si mesma, direta ou indiretamente. O terceiro é uma comparação automática de todas as tabelas com as páginas HTML das 629 disciplinas: requisitos, períodos ideais, grades, turmas, horários e vagas coincidem com o que o JúpiterWeb exibia na data da coleta. 

Questões
4.1 Questão 1: se eu reprovar em uma obrigatória, quanto isso me atrasa?
4.1.1 A questão
A primeira questão investiga o efeito de uma reprovação no percurso do aluno: ao reprovar em uma disciplina obrigatória, quantas outras disciplinas do curso são adiadas por causa dos pré-requisitos, e a formatura atrasa? A reprovação é uma situação comum na graduação, mas as suas consequências não aparecem de forma direta no JúpiterWeb, que mostra os requisitos de uma disciplina por vez. O efeito em cadeia fica oculto: se A é requisito de B e B é requisito de C, reprovar em A também adia C.
Conhecer esse efeito ajuda o aluno a decidir onde concentrar esforço, quando trancar uma disciplina e como replanejar os semestres seguintes. Para a coordenação, ele revela as disciplinas que funcionam como gargalo da grade, nas quais ações como monitoria e turmas extras teriam mais retorno.
A análise considera os cursos dos alunos matriculados na turma de 2026/2 de SCC0252 (Visualização Computacional), identificados pela tabela vagas. São quatro cursos: Bach. Ciências de Computação, Bach. Ciência de Dados (SCC0252 é obrigatória), Bach. Sistemas de Informação e Engenharia de Computação.
   Para responder à pergunta, simulamos, em cada curso, o percurso de um aluno que segue o semestre ideal da grade. Quando ele reprova, refaz a disciplina na próxima oferta, e toda disciplina que depende dela, direta ou indiretamente, é adiada. O atraso na formatura é a diferença entre o último semestre desse percurso e o do percurso ideal. Entram na simulação apenas as disciplinas obrigatórias, e os grupos alternativos de requisitos são respeitados: basta cumprir um dos grupos, desde que todos os seus requisitos sejam cumpridos.
Duas premissas podem ser alternadas na própria visualização. A primeira é a oferta das disciplinas, que pode ser anual, quando cada obrigatória só é oferecida no semestre de mesma paridade do seu semestre ideal, ou semestral. Os estágios supervisionados, oferecidos todo semestre, seguem a oferta semestral nos dois cenários. A segunda é o tipo de reprovação: na forte, com nota menor que 3 ou frequência menor que 70%, tanto o requisito quanto o requisito fraco bloqueiam a disciplina seguinte; na branda, apenas o requisito bloqueia. A indicação de conjunto nunca bloqueia, e não há limite de créditos por semestre.
Como o conjunto de dados traz apenas o oferecimento do semestre corrente, a regra real de oferta de cada disciplina não é conhecida. Por isso, os dois cenários de oferta funcionam como limites superior e inferior do efeito.
4.1.2 Visualizações
A questão é explorada com duas visualizações coordenadas, lado a lado, que mostram sempre o mesmo curso. O curso é escolhido em um menu e não comparado com os outros na mesma tela: um aluno pertence a um único curso, e a pergunta é feita do ponto de vista dele. A primeira visão dá o panorama do curso; a segunda mostra o detalhe de uma reprovação escolhida na primeira. A versão interativa das visualizações está disponível neste link. O código que gera os dados e as visualizações está no notebook 02_q1_atraso_reprovacao.ipynb, que pode ser lido no nbviewer.


Figura 1 – Painel da Questão 1 para o Bach. em Ciências de Computação, com a reprovação em SCC0202 (Algoritmos e Estruturas de Dados I) selecionada. À esquerda, as reprovações ordenadas pelo número de disciplinas adiadas; à direita, a cascata da reprovação selecionada no grafo de pré-requisitos. 
Visão 1: quais reprovações custam mais?
A primeira visão é um gráfico de barras horizontais ordenado, em que cada barra é uma obrigatória e o seu comprimento é o número de disciplinas adiadas quando o aluno reprova nela. O gráfico de barras é a técnica indicada para relacionar um valor quantitativo, as disciplinas adiadas, a um categórico, a disciplina reprovada, e a ordenação da maior para a menor permite ler o ranking de cima para baixo. A orientação horizontal comporta os rótulos longos, no formato "sigla · nome (semestre ideal)". Aparecem apenas as disciplinas cuja reprovação tem algum efeito, e ao lado de cada barra ficam o número de disciplinas adiadas e, quando a formatura atrasa, o texto "formatura +k", com k em semestres.
Visão 2: por onde a cascata se propaga?
A segunda visão é um diagrama de nós e arestas com layout em camadas, no qual os nós são as obrigatórias que têm pré-requisito no curso e as arestas são os pré-requisitos. Uma cascata de reprovação é um conjunto de caminhos nesse grafo, e o diagrama de nós e arestas é a representação mais adequada para analisar caminhos em redes pequenas, enquanto a matriz de adjacência se sai melhor com vizinhanças e redes grandes.
O posicionamento dos nós segue critérios de legibilidade. O eixo x é o semestre ideal, de modo que toda aresta vai da esquerda para a direita e a direção do requisito fica implícita. Dentro de cada coluna, a ordem dos nós é escolhida pela heurística do baricentro, do método de Sugiyama, que reduz o cruzamento de arestas. Disciplinas sem nenhum requisito no curso ficam de fora, o que diminui a poluição visual, e a posição de cada nó é a mesma em todos os cenários, para preservar o mapa mental do usuário ao trocar de cenário.
Todo o grafo aparece em cinza claro, como contexto, e apenas a cascata selecionada recebe cor e destaque. Os nós exibem somente a sigla; o deslocamento de cada disciplina adiada, como "adiada: 5º → 7º", aparece ao passar o mouse.
4.1.3 Legenda e cores
Na visão 1, as barras cinza (#a9a8a0) representam reprovações que adiam disciplinas sem atrasar a formatura, e as barras azuis (#2a78d6), acompanhadas do texto azul "formatura +k", indicam que a formatura atrasa k semestres. A disciplina selecionada recebe um contorno grosso e um ▶ no rótulo. Na visão 2, o losango vermelho (#d03b3b) marca a disciplina reprovada, os círculos laranja (#ec835a) com a sigla em negrito marcam as adiadas e os círculos cinza-claro, com a sigla em cinza, as disciplinas sem efeito, que servem de contexto. As arestas contínuas representam requisito e as pontilhadas, requisito fraco; as escuras pertencem à cascata selecionada e as claras, ao restante do grafo.
A paleta foi escolhida para separar destaque de contexto. O cinza, sem saturação, marca o que não é o foco. Na visão 1, o azul é a única cor saturada e chama a atenção só para o que responde à segunda parte da pergunta (a formatura atrasa). Na visão 2, a reprovada e as adiadas usam a mesma família de tons quentes, porque fazem parte do mesmo evento, e o vermelho, mais intenso, distingue a causa das consequências.
Nenhuma informação depende só da cor. A reprovada se distingue das adiadas também pela forma (losango contra círculo) e pelo tamanho; o atraso na formatura também está no texto "formatura +k"; o tipo de requisito está no tipo de traço.
4.1.4 Mecanismos de interação
A interação segue o mantra de Shneiderman: overview first, zoom and filter, then details on demand. A visão 1 é o panorama, os controles filtram e mudam o cenário, e a visão 2 e as dicas ao passar o mouse são os detalhes sob demanda.
O menu de curso funciona como filtro: mostra a grade de um curso por vez, e as duas visões e o resumo acima delas se atualizam juntos. Os botões "Oferta anual / semestral" e "Reprovação forte / branda" são consultas dinâmicas, que trocam as premissas da simulação e mostram a resposta na hora, sem que seja preciso editar código. O resumo apresenta o total de obrigatórias, quantas adiam outra disciplina e as siglas das que atrasam a formatura, inclusive daquelas que não adiam nenhuma outra disciplina e, por isso, têm barra de comprimento zero.
As duas visões são coordenadas. Ao clicar numa barra da visão 1, o usuário escolhe a reprovação no panorama e vê a sua cascata na visão 2. No sentido inverso, passar o mouse sobre um nó da visão 2 coloca em foco a barra da mesma disciplina e esmaece as demais; esse realce é propositalmente diferente do da seleção, que é o contorno grosso com ▶. Também é possível clicar diretamente num nó para selecioná-lo. Por fim, as dicas ao passar o mouse oferecem detalhes sob demanda: nas barras, o nome completo e o efeito da reprovação; nos nós, o deslocamento "semestre ideal → semestre novo".
O destaque da cascata sobre o grafo cinza funciona como foco mais contexto: o aluno vê os caminhos afetados sem perder a estrutura do curso. A seletividade dos rótulos (sigla visível, semestre novo só ao passar o mouse) também reduz a poluição visual nas cascatas maiores. As visualizações foram implementadas em Plotly com JavaScript, em uma única página HTML gerada pelo notebook, o que permite usá-las no Colab e em um navegador comum.
4.1.5 Leitura
Nos quatro cursos, uma reprovação em obrigatória adia de 8 a 21 outras disciplinas no pior caso, sobretudo quando acontece no primeiro ano, mas quase nunca atrasa a formatura. Quando há atraso na formatura, ele vem das disciplinas do fim da grade ou, em Engenharia de Computação, da cadeia de Circuitos. Os valores a seguir usam o cenário padrão, com oferta anual e reprovação forte, e podem ser reproduzidos escolhendo o curso no menu e clicando na disciplina indicada.
As reprovações mais custosas concentram-se no primeiro ano. Em todos os cursos, o topo da visão 1 é ocupado por disciplinas do 1º e do 2º semestre, como Introdução à Ciência de Computação, Algoritmos e Estruturas de Dados I e Cálculo I. Em média, uma reprovação nesses semestres adia 4,3 disciplinas em Sistemas de Informação, 2,6 em Ciência de Dados e 2,5 em Ciências de Computação, contra 0,1 a 0,3 a partir do 5º semestre. O caso extremo é Sistemas de Informação, em que reprovar em SSC0501 (Introdução à Ciência de Computação I) adia 21 disciplinas e em SCC0502 (AED I), 17. A visão 2 mostra o motivo: essas cascatas partem do início do curso e se abrem em leque pelos semestres seguintes, porque as disciplinas iniciais têm mais caminhos saindo delas.
Apesar dessas cascatas, a formatura raramente atrasa, porque o fim das grades tem folga. Na cascata da reprovação mais custosa de cada curso, os novos semestres das disciplinas adiadas ficam antes do último. Em Ciências de Computação, por exemplo, reprovar em SCC0202 (AED I, 2º semestre) adia 13 disciplinas em dois semestres cada, e as últimas, SSC0900 e SSC0904, passam do 7º para o 9º. Mesmo assim, a formatura se mantém, já que o 8º semestre não tem obrigatórias e o 9º e o 10º têm apenas os estágios. O custo real recai sobre a carga dos semestres seguintes, que o modelo não mede por não limitar créditos.
Coerentemente, as barras azuis da visão 1 são raras em Ciências de Computação, Sistemas de Informação e Ciência de Dados: apenas 2 a 5 obrigatórias atrasam a formatura, todas do 6º semestre em diante. Entre elas está o Estágio Supervisionado I, cuja reprovação atrasa a formatura em um semestre, pois, mesmo com os estágios oferecidos todo semestre, o II depende do I e ambos ficam no fim do curso. Já a própria SCC0252, obrigatória do 6º semestre em Ciência de Dados, nem aparece na visão 1, porque não é requisito de outra obrigatória e pode ser refeita no 8º semestre.
Engenharia de Computação é a exceção. É o único curso com barras azuis no topo da visão 1, com 11 obrigatórias que atrasam a formatura. Na visão 2, reprovar em SEL0637 (Circuitos Elétricos Lineares, 2º semestre) adia 9 disciplinas ao longo de uma cadeia de Circuitos da Elétrica que chega a SEL0621, deslocada do 8º para o 10º semestre. Como essa cadeia se estende até o fim do curso, não há folga para absorver o atraso.


Figura 2 – Painel para Engenharia de Computação, com a reprovação em SEL0637 (Circuitos Elétricos Lineares) selecionada. As barras azuis indicam reprovações que atrasam a formatura; a cascata percorre a cadeia de disciplinas de Circuitos até o 8º semestre. 

O tipo de reprovação, por sua vez, decide se a cascata existe. Na visão 2, as arestas de Ciências de Computação, Sistemas de Informação e Engenharia de Computação são quase todas pontilhadas, pois esses cursos usam quase só requisito fraco. Com a reprovação branda, em que o aluno tem nota de pelo menos 3 e frequência de pelo menos 70%, as cascatas praticamente desaparecem: em Sistemas de Informação nenhuma reprovação adia outra disciplina, em Ciências de Computação e Engenharia de Computação apenas uma, e em Ciência de Dados, que tem alguns requisitos fortes, apenas duas.
A oferta das disciplinas também pesa. Com a oferta semestral, as maiores cascatas diminuem de 21 para 13 disciplinas em Sistemas de Informação, de 13 para 7 em Ciências de Computação, de 9 para 5 em Engenharia de Computação e de 8 para 6 em Ciência de Dados, e o atraso máximo na formatura cai para um semestre em todos os cursos.
Esses resultados devem ser lidos à luz das limitações do modelo, que não considera limite de créditos por semestre, choque de horários nem optativas, e supõe a regra de oferta de cada disciplina. Por isso, o número de disciplinas adiadas é o indicador mais confiável do custo de uma reprovação, e o atraso na formatura deve ser entendido como um valor mínimo.

4.2 Questão 2: quando há aula, e a grade de cada semestre cabe na semana?
4.2.1 A questão
A segunda questão investiga como as aulas se distribuem ao longo da semana: em que dias e horários se concentram as aulas de 2026/2 e, para um curso e um semestre ideal, como fica a semana do aluno que segue a grade. Ela também pergunta se há choques de horário entre as obrigatórias de um mesmo semestre e o que acontece quando o aluno precisa refazer uma obrigatória em que reprovou. No JúpiterWeb, os horários aparecem turma por turma, na página de oferecimento de cada disciplina. Para montar a semana de um semestre, é preciso abrir cada uma dessas páginas e cruzar os horários à mão.
Conhecer essa resposta ajuda o aluno a planejar a matrícula, sobretudo quando precisa encaixar uma disciplina refeita. Para a coordenação, a análise mostra a ocupação das aulas ao longo da semana e os semestres em que a grade não tem folga de horário. A questão também completa a Questão 1, cujo modelo supõe que o aluno sempre consegue refazer a reprovada sem conflito de horário.
A análise usa as tabelas horarios (dia, início, fim e docente de cada encontro semanal de uma turma), grade_curricular (semestre ideal e tipo de cada disciplina em cada curso) e vagas (para quais cursos cada turma reserva vagas e quantos alunos de cada curso se matricularam nela), além de oferecimentos, de onde vêm a sala e o tipo da turma. A base de 2026/2 tem 564 encontros semanais de 378 turmas, de 237 disciplinas. Como na Questão 3, consideramos oito cursos e habilitações; o Núcleo Geral da Matemática fica de fora.
O tempo é dividido em faixas de uma hora, em que 8h vai de 8:00 a 8:59. Um encontro ocupa a faixa se passar pelo menos 20 minutos nela: 08:10–09:50 ocupa 8h e 9h. Com essa regra, duas aulas que não se sobrepõem nunca caem na mesma faixa, mesmo quando uma termina e a outra começa dentro da mesma hora: 19:00–20:40 ocupa 19h e 20h, e 20:50–22:30 ocupa 21h e 22h. O notebook verifica isso para os 50 intervalos de horário distintos da base. A coleta repete alguns encontros, que foram mantidos uma vez só.
Uma disciplina pode ter várias turmas, como as turmas A e B de Ciências de Computação ou os vários laboratórios de Engenharia de Computação. Para cada curso, valem as turmas que reservam vagas para ele; se nenhuma reserva, o que é comum em optativas, vale qualquer turma da disciplina. Como o aluno cursa uma só, a disciplina aparece em todos os horários das suas turmas. Na maioria das disciplinas, as aulas teóricas e práticas são encontros da mesma turma e já entram juntas. Turmas práticas sem teórica, como os laboratórios, são alternativas. Só quando o JúpiterWeb marca as turmas como teórica vinculada e prática vinculada o aluno cursa as duas: a teórica e uma das práticas ligadas a ela. Nesse caso, cada opção do aluno é o par de turmas. Na base, isso só acontece em SSC0301 e SEM0388, que não estão na grade de nenhum dos oito cursos.
Duas medidas podem ser alternadas na visualização. A primeira, alunos em aula, soma os matriculados do curso nas turmas que têm aula naquela hora; na visão geral, soma todos os matriculados. Como o JúpiterWeb não aceita matrícula em turmas com conflito de horário, cada aluno está em uma turma só por célula, e o valor da célula é de alunos distintos. A segunda medida, disciplinas com aula, conta as disciplinas com alguma turma naquela hora.
Para os choques, usamos os horários exatos, minuto a minuto, e não as faixas. Um choque é inevitável quando duas obrigatórias colidem em toda combinação possível de turmas, ou seja, quando não há como cursar as duas no mesmo semestre. Testamos dois casos. O primeiro são as obrigatórias de um mesmo semestre ideal. O segundo simula uma reprovação: uma obrigatória do semestre n - 2 contra as do semestre n. Com a oferta anual, que os próprios dados confirmam (seção 4.2.5), quem reprova no semestre n - 2 só refaz a disciplina um ano depois, quando já está no semestre n.
4.2.2 Visualizações
A questão é explorada com um mapa de calor dia × hora, com barras de totais nas margens, e um painel de detalhes ao lado. A versão interativa das visualizações está disponível neste link. O código que gera os dados e as visualizações está no notebook 03_q2_horarios.ipynb, que pode ser lido no nbviewer.


Figura 3 – Painel da Questão 2 na visão geral, com todas as turmas de 2026/2 e a medida em alunos. Cada célula soma os matriculados das turmas com aula naquela hora; as barras cinza mostram os totais por dia (em cima) e por hora (à direita).
Visão principal: quando há aula?
A visão principal é um mapa de calor em que as colunas são os dias da semana, de segunda a sábado, as linhas são as faixas de hora, das 7h às 22h, e a cor de cada célula é a medida escolhida. O mapa de calor é a técnica indicada para dois atributos ordinais, o dia e a hora, com uma quantidade em cada combinação. A semana inteira cabe em uma tela, na mesma disposição de uma grade de horários, e padrões como manhãs cheias, almoço vazio e a noite dos cursos noturnos aparecem como blocos de cor. O valor de cada célula também vem escrito nela.
Comparar totais pela cor exigiria somar tons de cabeça. Por isso, nas margens, barras mostram o total por dia (em cima) e por hora (à direita), alinhadas às colunas e linhas do mapa. Em alunos em aula, esses totais são alunos-hora, pois um aluno conta uma vez por hora de aula.
Painel de detalhes: quais turmas estão nessa hora?
Ao clicar numa célula, o painel ao lado lista as turmas daquele horário, com disciplina, semestre ideal, tipo, turma, horário, docente, sala e matriculados (do curso e da turma inteira). Aqui a tarefa é ler nomes e atributos, e não comparar quantidades, então uma lista atende melhor que um gráfico. Acima do mapa, um resumo em texto diz quantas disciplinas do filtro estão na grade e quantas têm turma em 2026/2, quais têm mais de uma opção de turma e se há choque inevitável. As que não têm turma aparecem numa lista que pode ser expandida.
4.2.3 Legenda e cores
O mapa usa uma escala sequencial de um só matiz, do azul claro (#dce8f7) ao azul escuro (#0b2f63), passando pelo azul do projeto (#2a78d6). As células sem aula ficam em um cinza quase branco (#f1f0ea), próximo do fundo, para que o vazio se destaque como ausência e não como um valor baixo. As barras das margens são cinza (#c3c2b7), porque são contexto e não devem competir com o mapa.
Uma escala de um só matiz é lida pela luminosidade, que cresce do claro para o escuro sem ambiguidade, e por isso funciona para os três tipos comuns de daltonismo. Escalas de arco-íris ou que passam do verde para o vermelho foram evitadas, porque perdem a ordem para quem não distingue esses tons. O número escrito em cada célula muda de preto para branco nas células escuras, para manter o contraste.
Nenhuma informação depende só da cor. O valor está escrito em cada célula, os choques inevitáveis são marcados por um contorno preto grosso e pelo símbolo "!" antes do número, e a disciplina refeita na simulação aparece com o símbolo ↺ nas dicas e no painel de detalhes. A célula selecionada recebe um contorno azul pontilhado, diferente do contorno dos choques.
4.2.4 Mecanismos de interação
A interação segue o mantra de Shneiderman: overview first, zoom and filter, then details on demand. O painel abre na visão geral, com todas as turmas da base, os controles filtram por curso, semestre e tipo, e as dicas e o painel lateral trazem os detalhes sob demanda.
O menu de curso, o menu de semestre ideal, os botões de tipo (obrigatórias, optativas ou todas) e os botões de medida (alunos em aula ou disciplinas com aula) são consultas dinâmicas: o mapa, as barras e o resumo se atualizam na hora. Cada semestre no menu já informa quantas das suas obrigatórias têm turma em 2026/2, o que mostra a alternância entre semestres pares e ímpares antes mesmo de o usuário escolher.
Com um semestre n escolhido, o menu "Simular reprovação" acrescenta ao mapa uma obrigatória do semestre n - 2, refeita um ano depois. O próprio menu indica, ao lado de cada disciplina, com quantas obrigatórias do semestre atual ela choca, e o resumo lista os pares em choque inevitável. Assim, o aluno pode testar, antes da matrícula, se consegue encaixar uma disciplina refeita.
Ao passar o mouse numa célula, a dica mostra as disciplinas daquela hora e as suas turmas; ao clicar, o painel lateral mostra os detalhes de cada turma, e um novo clique na mesma célula desfaz a seleção. As visualizações foram implementadas em Plotly com JavaScript, em uma única página HTML gerada pelo notebook, como nas demais questões.
4.2.5 Leitura
As aulas se concentram nas manhãs de segunda a quinta, com o almoço vazio e a sexta mais leve. Em 2026/2 só são oferecidas as obrigatórias dos semestres pares, e a grade de cada semestre não tem nenhum choque. O problema aparece quando o aluno reprova: refazer a disciplina um ano depois choca com o semestre seguinte com frequência, e quase sempre nos cursos noturnos. Os valores a seguir podem ser reproduzidos escolhendo o curso e o semestre indicados nos menus.
Na visão geral (Figura 3), 48% dos alunos-hora estão de manhã, 36% à tarde e 16% à noite. Os picos são quarta das 10h às 12h, com 1.640 alunos em aula, e segunda das 8h às 10h, com 1.584. A faixa das 12h não tem nenhuma aula, e a das 18h tem no máximo 177 alunos. A sexta soma 7.054 alunos-hora, contra 10.332 a 12.413 dos outros dias úteis, e a tarde de sexta tem metade da de segunda (2.140 contra 4.325). O sábado é residual, com 116.
O menu de semestre revela que, em 2026/2, só são oferecidas as obrigatórias dos semestres pares. Somando os oito cursos, 130 das 136 obrigatórias de semestres pares (96%) têm turma, contra 15 das 165 de semestres ímpares (9%). Ao escolher um semestre ímpar, o mapa fica quase vazio. É a oferta anual que a Questão 1 usa como cenário padrão: quem reprova só refaz a disciplina um ano depois.
A grade de cada semestre cabe na semana. Nenhum dos oito cursos tem choque inevitável entre obrigatórias do mesmo semestre ideal, e o resumo informa "Nenhum choque inevitável" em todos os semestres pares. Em Ciências de Computação, isso depende das turmas A e B: no 2º semestre, 5 das 6 obrigatórias têm mais de uma opção de turma, e a medida disciplinas com aula mostra mais de uma disciplina em várias células, mas existe uma combinação de turmas sem choque.
Refazer uma reprovada, por outro lado, choca com frequência, sobretudo à noite. Simulando a reprovação, contamos, em cada curso, quantas obrigatórias refeitas chocam de forma inevitável com pelo menos uma obrigatória do semestre seguinte:

Curso
Obrigatórias refeitas que chocam
Bach. Sistemas de Informação
12 de 12
Bach. Estatística e Ciência de Dados
10 de 14
Engenharia de Computação
14 de 26
Bach. Matemática Aplicada e Computação Científica
5 de 13
Bach. Ciência de Dados
3 de 8
Bach. Matemática
2 de 9
Bach. Ciências de Computação
2 de 14
Lic. Matemática
1 de 10


A diferença acompanha o período das aulas. Em Sistemas de Informação, todas as obrigatórias estão entre 19h e 22h40, e as do 4º semestre ocupam as 20 faixas da noite, das 19h às 22h, de segunda a sexta. Em Estatística e Ciência de Dados, 88% das horas de obrigatórias são à noite. Nos dois cursos, não sobra horário para encaixar uma disciplina refeita. Nos cursos diurnos, há mais folga: em Ciências de Computação, só duas obrigatórias refeitas chocam (SMA0354 com SSC0140 e SCC0219 com SCC0250). Engenharia de Computação é a exceção entre os diurnos, com 14 de 26: as obrigatórias do 2º e do 4º semestres ocupam 31 e 30 faixas de hora por semana, quase o dobro das 16 de Ciência de Dados.


Figura 4 – Painel para Sistemas de Informação no 4º semestre, com a medida disciplinas com aula e a reprovação em SCC0502 (Algoritmos e Estruturas de Dados I, 2º semestre) simulada. As células com contorno preto e "!" marcam os choques inevitáveis com SCC0505 e SSC0524.
A Figura 4 mostra o caso mais claro. Ao refazer SCC0502 (AED I) no 4º semestre de Sistemas de Informação, as células de segunda das 21h às 22h e de quinta das 19h às 20h recebem o contorno de choque, e o resumo indica choque inevitável com SCC0505 e SSC0524. Para refazer AED I, o aluno precisa adiar uma dessas disciplinas do semestre atual.
Esse resultado muda a leitura da Questão 1. Lá, o modelo supõe que o aluno refaz a reprovada sem conflito de horário. Nos cursos noturnos, isso quase nunca é possível: o aluno precisa adiar também uma disciplina do semestre atual, e o atraso real tende a ser maior que o estimado na Questão 1.
Esses resultados devem ser lidos à luz das limitações da análise. A base é uma foto de 2026/2: a oferta dos semestres ímpares, em 2027/1, não está nela, e a simulação de reprovação supõe que a disciplina refeita terá, no ano seguinte, o mesmo horário de agora. A medida alunos em aula conta matrículas, e não presença, e as matrículas em vagas genéricas, como "qualquer unidade", não são atribuídas a nenhum curso. Na simulação, essa medida soma os matriculados atuais da disciplina refeita, que são outros alunos; para ler o choque, é melhor usar disciplinas com aula. Nessa medida, uma célula com 2 não indica que alguém tenha duas aulas ao mesmo tempo, já que pode ser a turma A de uma disciplina e a turma B de outra; só o contorno com "!" indica choque. Quando nenhuma turma reserva vagas para o curso, todas contam como opção, mesmo que alguma seja, na prática, destinada a outro curso. Por fim, a sala vem do texto livre das observações da turma e nem sempre está preenchida.


4.3 Questão 3: a partir de que semestre eu consigo cursar cada optativa?
4.3.1 A questão
A terceira questão investiga quando as optativas ficam disponíveis para o aluno. Em cada semestre, quantas e quais ele já pode cursar, e qual é a sequência mínima de disciplinas até cada uma. No JúpiterWeb, os requisitos aparecem por disciplina. Para saber quando uma optativa é liberada, o aluno precisa seguir os requisitos dos requisitos, página por página.
Conhecer essa resposta ajuda o aluno a planejar a formação, por exemplo, ao decidir o que cursar antes de uma optativa de seu interesse. Para a coordenação, a análise revela optativas com sequências longas e casos que merecem revisão na grade.
A análise usa as tabelas grade_curricular, requisitos, disciplinas e oferecimentos e considera oito cursos e habilitações. O Núcleo Geral da Matemática fica de fora porque suas obrigatórias já estão nas grades do bacharelado e da licenciatura.
Consideramos o aluno que segue a grade ideal e não reprova. Uma obrigatória é concluída no seu semestre ideal, e uma optativa é liberada no semestre seguinte à conclusão dos seus requisitos. Sem requisito no curso, está liberada desde o 1º semestre. Valem o requisito e o requisito fraco. A indicação de conjunto não precisa vir antes, porque é cursada junto. Quando há grupos alternativos, usamos o que libera a optativa mais cedo, e uma optativa exigida por outra é cursada no primeiro semestre possível.
4.3.2 Visualizações
A questão é explorada com três visões coordenadas. A versão interativa das visualizações está disponível neste link. O código que gera os dados e as visualizações está no notebook 04_q3_optativas.ipynb, que pode ser lido no nbviewer.

Figura 5 – Painel da Questão 3 para Ciências de Computação no 3º semestre, com a optativa SCC0270 selecionada. A curva mostra as optativas disponíveis a cada semestre, a lista traz as que ainda não foram liberadas e a tabela mostra a sequência mínima até a selecionada.
Visão 1: quantas optativas ficam disponíveis?
A primeira visão é uma curva acumulada em degraus. O semestre é uma variável ordenada, e a contagem só cresce, pois uma optativa liberada continua liberada. Por isso, a curva é adequada para mostrar quando as opções se abrem. A linha azul conta o que as obrigatórias liberam, e a pontilhada inclui as optativas que exigem outra optativa antes.
Visão 2: quais são essas optativas?
A segunda visão é uma lista filtrável, separada entre as que o aluno já pode cursar e as que ainda não pode. A tarefa aqui é procurar nomes, e não comparar quantidades, então uma lista atende melhor que um gráfico.
Visão 3: o que preciso cursar antes?
A terceira visão é uma tabela com a sequência mínima, em ordem de semestre e com os requisitos diretos marcados.
4.3.3 Legenda e cores
As duas curvas usam azul, para as optativas liberadas só com obrigatórias, e laranja, para o total que inclui outra optativa antes. Essa combinação foi conferida com um validador de paleta e se mantém distinta nos tipos comuns de daltonismo. O semestre escolhido e a optativa selecionada usam preto, para não se confundirem com as curvas.
Nenhuma informação depende só da cor. As curvas se distinguem também pelo traço (contínuo e pontilhado), o semestre escolhido é marcado por um círculo e por uma linha vertical, a optativa selecionada é um losango, e a lista e a tabela trazem os dados em texto.
4.3.4 Mecanismos de interação
A interação segue o mantra de Shneiderman, então a curva dá o panorama, os controles filtram e a tabela traz os detalhes sob demanda.
O menu de curso, o controle deslizante de semestre, o filtro de optativas com turma em 2026/2 e a busca por nome ou sigla são consultas dinâmicas. Ao clicar em um semestre da curva, o controle e a lista acompanham; ao clicar em uma optativa, a tabela mostra sua sequência mínima, e um losango marca na curva o semestre em que ela é liberada. As dicas ao passar o mouse mostram o total acumulado e as optativas liberadas naquele semestre.
4.3.5 Leitura
A maior parte das optativas fica disponível antes do semestre indicado na grade. Da metade do curso em diante, os requisitos já não limitam a maioria das escolhas, mas em alguns cursos é preciso planejar uma optativa antes da outra.
No 1º semestre, de 21% a 41% das optativas já não têm requisito. Até o 5º, são 66% em Engenharia de Computação (96 de 145), 74% em Ciências de Computação (70 de 95), 82% em Sistemas de Informação (33 de 40), 86% em Ciência de Dados (67 de 78) e 98% no bacharelado em Matemática (60 de 61).
A grade também indica as optativas mais tarde do que os requisitos exigem. Em cada curso, a optativa típica é liberada de 1 a 4 semestres antes do semestre ideal: 4 em Sistemas de Informação e 3 em Ciências de Computação. Como o semestre ideal é uma sugestão, o aluno interessado em uma área pode antecipá-la.

Figura 6 – Painel para Ciência de Dados no 5º semestre. O aluno já pode cursar 67 das 78 optativas, e a distância entre as curvas mostra as que exigem outra optativa antes.
Em alguns cursos, uma optativa abre caminho para outra. No bacharelado em Matemática, 19 das 61 optativas (31%) não são liberadas só pelas obrigatórias, e em Ciência de Dados são 18 das 78 (23%). Já em Ciências de Computação são 7 de 95, e em Estatística e Ciência de Dados, 2 de 45.
As sequências mínimas costumam ser curtas, com mediana de 1 a 3 disciplinas, mas há exceções. Em Engenharia de Computação, optativas como SEL0461 (Fundamentos de Mecânica Quântica para Engenharia 2) exigem 12 disciplinas antes e só são liberadas no 7º semestre.
A análise também revelou casos que merecem revisão. Em Ciências de Computação, SSC0159 só pode ser cursada com SSC0143, que não tem registro na tabela disciplinas. Na licenciatura em Matemática, SMA0193 exige SMA0305 (Álgebra I), que não está na grade do curso, e SMA0343 aparece no 2º semestre ideal, mas pelos requisitos só é liberada no 5º.
Por fim, estar liberada não garante que a optativa seja oferecida: em 2026/2, de 29% (licenciatura em Matemática) a 53% (Sistemas de Informação) das optativas têm turma.
Esses resultados devem ser lidos à luz das limitações do modelo, que supõe um aluno que segue a grade ideal e não reprova. Como a base só traz as turmas de 2026/2, não é possível dizer com que frequência cada optativa é oferecida. O modelo também não considera vagas, choques de horário, limite de créditos ou outras restrições que não aparecem nos requisitos.

