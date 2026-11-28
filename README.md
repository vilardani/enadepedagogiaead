# ENADE Pedagogia 2005–2025: desempenho e perfil dos concluintes, presencial e EaD

Painel interativo e base de dados sobre os concluintes de **Pedagogia** no ENADE, de 2005 a 2025, comparando os cursos presenciais e a distância (EaD). Os dados saem dos microdados oficiais do INEP.

**Painel:** https://vilardani.github.io/enadepedagogiaead/ (depois de ativar o GitHub Pages; veja abaixo)

Faz parte de uma pesquisa de doutorado em Administração sobre as respostas das IES privadas à vedação da EaD na formação de professores (Decreto nº 12.456/2025). Painel complementar sobre oferta e matrículas: [censo_EAD_pedagogia](https://github.com/vilardani/censo_EAD_pedagogia).

## Principais resultados (Brasil, todas as redes)

| | 2005 | 2014 | 2021 | 2025 |
|---|---|---|---|---|
| Participação da EaD entre os avaliados | 9,2% | 46,7% | 73,0% | 75,9% |
| Diferença padronizada EaD − presencial (d) | −0,06 | −0,16 | −0,39 | −0,75 |

- Na prova de 2005 a 2021, a desvantagem da EaD foi maior no Componente Específico do que na Formação Geral em todas as edições.
- Em 2025, 61% dos cursos EaD privados tiveram conceito 1 ou 2, contra 33% dos presenciais privados e 16% dos presenciais públicos. No padrão 1 de proficiência ou acima ficaram 44% dos concluintes EaD privados e 83% dos presenciais públicos.
- A EaD pública (em geral UAB) supera a EaD privada em todas as edições desde 2008.
- O concluinte EaD é mais velho (35,7 contra 29,3 anos em 2025), trabalha mais e tem mães com menos escolaridade. Essa diferença de perfil é estável, enquanto a diferença de desempenho cresceu.

## O que o painel mostra

| Aba | Conteúdo |
|---|---|
| Síntese | Indicadores de 2025, diferença padronizada por edição, participação da EaD |
| Desempenho 2005–2021 | Nota geral, Formação Geral e Componente Específico por modalidade; diferença em pontos |
| Nova prova 2024–2025 | Notas geral, objetiva e discursiva; proficiência e conceito 2025 por modalidade e rede |
| Distribuição das notas | Histograma por modalidade, médias dos cursos, percentis |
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

## Estrutura

```
docs/            painel estático (GitHub Pages) e os dados que ele lê
dados/           agregados por curso e edição (somas para recalcular médias e percentuais)
scripts/         extrai_enade.py (microdados -> agregados por curso) e build_enade.py (tabelas do painel)
```

Os microdados brutos do INEP (cerca de 3,8 GB) não estão no repositório; os scripts usam caminhos locais.

## Publicar o painel (GitHub Pages)

Em *Settings → Pages*, escolha *Deploy from a branch*, branch `main`, pasta `/docs` (ou `/`: a raiz redireciona para o painel). O GitHub Pages gratuito exige repositório público.
