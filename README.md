# ENADE Pedagogia 2005–2025: desempenho e perfil dos concluintes, presencial e EaD

Painel interativo e base de dados sobre os concluintes de **Pedagogia** no ENADE, de 2005 a 2025, comparando os cursos presenciais e a distância (EaD). Os dados saem dos microdados oficiais do INEP.

**Painel:** https://vilardani.github.io/enadepedagogiaead/ (depois de ativar o GitHub Pages; veja abaixo)

Faz parte de uma pesquisa de doutorado em Administração sobre as respostas das IES privadas à vedação da EaD na formação de professores (Decreto nº 12.456/2025). Painel complementar sobre oferta e matrículas: [censo_EAD_pedagogia](https://github.com/vilardani/censo_EAD_pedagogia).

## Principais resultados (Brasil, todas as redes)

| | 2011 | 2014 | 2021 | 2025 |
|---|---|---|---|---|
| Participação da EaD entre os avaliados | 46,3% | 46,7% | 73,0% | 75,9% |
| Diferença EaD − presencial (pontos) | −3,5 | −2,4 | −5,4 | −12,7 |
| Diferença padronizada (d) | −0,24 | −0,16 | −0,39 | −0,75 |
| Limites de Lee para a ausência desigual | −8,0 a +0,3 | −4,6 a −0,3 | −7,8 a −2,5 | −19,1 a −6,7 |

2005 e 2008 ficam fora da tabela: o ENADE avaliou poucos cursos EaD (4 e 22), a amostra não é comparável com o Censo e, em 2005, a diferença não é estatisticamente distinta de zero.

- Na prova de 2005 a 2021, a desvantagem da EaD foi maior no Componente Específico do que na Formação Geral em todas as edições.
- Em 2025, 62% dos cursos EaD privados tiveram conceito 1 ou 2, contra 33% dos presenciais privados e 17% dos presenciais públicos. No padrão 1 de proficiência ou acima ficaram 44% dos concluintes EaD privados, 64% dos presenciais privados e 82% dos presenciais públicos. A categoria "Especial" conta como rede pública, como no Censo.
- Parte da distância é composição de rede: só na rede privada, a diferença em 2025 é de −7,6 pontos (−12,7 no total), ainda robusta à ausência.
- A EaD pública (em geral UAB) supera a EaD privada em todas as edições desde 2008. A vantagem sobre o presencial privado é robusta em 2017 e 2021, mas não em 2024–2025, quando 41% dos inscritos da EaD pública ficaram sem nota válida.
- O concluinte EaD é mais velho (35,7 contra 29,3 anos em 2025), trabalha mais e tem mães com menos escolaridade. Essa diferença de perfil é estável, enquanto a diferença de desempenho cresceu.

## O que o painel mostra

| Aba | Conteúdo |
|---|---|
| Síntese | Indicadores de 2025, diferença padronizada por edição, participação da EaD |
| Desempenho 2005–2021 | Nota geral, Formação Geral e Componente Específico por modalidade; diferença em pontos |
| Nova prova 2024–2025 | Notas geral, objetiva e discursiva; proficiência e conceito 2025 por modalidade e rede |
| Distribuição das notas | Histograma por modalidade, médias dos cursos, percentis |
| Geografia | Mapa por UF e resumo por região: nota, diferença EaD − presencial, concluintes (ENADE e Censo) e proficiência 2025; EaD pela UF de origem do aluno (2008–2021) |
| Perfil do aluno | 13 indicadores harmonizados entre edições, por modalidade |
| Instituições e grupos | Grupos econômicos e cursos com mais concluintes; conceito 2025 por grupo |
| Análises estratégicas | Leituras e implicações para a pesquisa |
| Método | Bases, tratamento e comparabilidade |

Filtros: rede (pública ou privada) e região do curso.

## Fontes

- Microdados do ENADE (INEP): 2005, 2008, 2011, 2014, 2017 e 2021 (versões LGPD) e Enade das Licenciaturas 2024 e 2025.
- Conceito Enade das Licenciaturas 2025 (arquivo oficial do INEP).
- Relatórios de síntese da área de Pedagogia (2008, 2014 e 2021), usados para validação.
- Grupos econômicos: base societária (CVM e QSA da Receita Federal) do repositório [censo_EAD_pedagogia](https://github.com/vilardani/censo_EAD_pedagogia).

## Método em resumo

- **Recorte:** área Pedagogia (código 20 em 2005–2008; 2001 depois), só concluintes. Em 2005 e 2008 o ENADE era amostral: médias ponderadas pelo peso amostral.
- **Ligação dos arquivos:** nos microdados LGPD, cada arquivo tem as linhas embaralhadas de forma independente e a única chave comum é o código do curso. Por isso tudo é agregado por curso e depois somado. Não é possível cruzar nota e perfil do mesmo estudante.
- **Nota válida:** presença com resultado válido (código 555).
- **Modalidade:** variável oficial desde 2011. Em 2005 e 2008, inferida pelo código do curso em edições posteriores e no Censo da Educação Superior 2009 (78% e 90% dos presentes identificados).
- **Validação:** FG 2021 = 29,0, CE 2008 (concluintes) = 49,1 e FG 2014 = 49,2, iguais aos relatórios de síntese do INEP.
- **Comparabilidade:**
  - De 2005 a 2021, a prova somava Formação Geral (25%) e Componente Específico (75%), em escala de 0 a 100, e mudava a cada edição.
  - 2024 foi uma edição experimental, com TRI e sem conceito. Em 2025 a prova passou a ser a da Prova Nacional Docente, também com TRI.
  - Para comparar as duas fases, o painel usa a diferença padronizada (d de Cohen).
- **Perfil:** os itens do questionário mudam entre edições. Cada indicador usa a pergunta equivalente de cada ano; o mapeamento está em `scripts/extrai_enade.py` e os textos das perguntas em `dados/questionario_itens_por_edicao.txt`.

## Auditoria estatística

- **Ausência desigual:** a EaD tem de 17% a 38% de faltosos, contra 11% a 17% no presencial. O painel testa o sinal das diferenças com limites de Lee (aparar o grupo com menos faltosos até igualar a taxa de presença).
- **Incerteza:** IC 95% com o curso como conglomerado (variância linearizada da razão).
- **Cobertura por grupo:** inscritos no ENADE ÷ concluintes EaD do Censo variam de 0,23 (Cogna, com 56% de ausência em 2025) a 3,4 (Yduqs). Resultados por grupo dependem de quem é inscrito e comparece.
- **Questionário:** "não quero declarar" (cor/raça) e "não sei" (escolaridade da mãe) ficam fora do denominador; a taxa de resposta é menor na EaD.
- **Geografia da EaD:** o ENADE registra o curso EaD na sede da IES (só 32% a 46% dos concluintes EaD fizeram o ensino médio na UF da sede, contra 94% no presencial). De 2008 a 2021, o painel distribui os concluintes de cada curso pela UF onde terminaram o ensino médio e atribui a nota média do curso (estimativa ecológica, que suaviza as diferenças entre UFs).
- **Falácia ecológica:** só o curso liga os arquivos; relações entre perfil e nota entre cursos não valem para o estudante.

## Estrutura

```
docs/            painel estático (GitHub Pages) e os dados que ele lê
dados/           agregados por curso e edição (somas para recalcular médias e percentuais)
scripts/         extrai_enade.py (microdados -> agregados por curso) e build_enade.py (tabelas do painel)
```

Os microdados brutos do INEP (cerca de 3,8 GB) não estão no repositório; os scripts usam caminhos locais.

## Publicar o painel (GitHub Pages)

Em *Settings → Pages*, escolha *Deploy from a branch*, branch `main`, pasta `/docs` (ou `/`: a raiz redireciona para o painel). O GitHub Pages gratuito exige repositório público.
