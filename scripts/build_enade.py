# Consolida os agregados por curso do ENADE (Pedagogia) em tabelas para o painel.
import pandas as pd, numpy as np, glob, os, json
B = r'C:\Users\Vilar\Desktop\ENADE'
P = B + r'\_painel_enade'
A = P + r'\assets'; os.makedirs(A, exist_ok=True)
C = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(P + r'\dados\enade_ped_cursos_*.csv'))], ignore_index=True)

# ---------- modalidade de 2005/2008: pelo código do curso em edições posteriores e no Censo 2009 ----------
mp = {}
for y in (2025, 2024, 2021, 2017, 2014, 2011):
    f = glob.glob(B + rf'\*{y}*\2*DADOS*\microdados{y}_arq1.txt')[0]
    t = pd.read_csv(f, sep=';', usecols=['CO_CURSO', 'CO_MODALIDADE'], dtype=str).drop_duplicates()
    for c, m in zip(pd.to_numeric(t.CO_CURSO, errors='coerce'), pd.to_numeric(t.CO_MODALIDADE, errors='coerce')):
        if pd.notna(c) and pd.notna(m): mp[int(c)] = int(m)
cz = pd.read_csv(r'C:\Users\Vilar\Desktop\Microdados\_painel\dados\ped_2009.csv', usecols=['CO_CURSO', 'TP_MODALIDADE_ENSINO']).drop_duplicates('CO_CURSO')
for c, m in zip(cz.CO_CURSO, cz.TP_MODALIDADE_ENSINO): mp.setdefault(int(c), 0 if m == 2 else 1)
miss = C['mod'].isna()
C.loc[miss, 'mod'] = C.loc[miss, 'curso'].map(mp)
cov = C[C.ano.isin([2005, 2008])].assign(ok=lambda d: d['mod'].notna()).groupby('ano').apply(lambda d: pd.Series({'cursos_ok': d.ok.mean(), 'pres_ok': d.pres[d.ok].sum() / d.pres.sum()}))
print('cobertura da modalidade 2005/2008\n', cov)
C.loc[C.ano < 2011, ['trabalha_n', 'trabalha_s']] = 0  # 2005/2008: pergunta inclui 'trabalhou alguma vez', não comparável
C['modl'] = C['mod'].map({0: 'EaD', 1: 'Presencial'}).fillna('Não identificada')
C['rede'] = np.where(C.cat.isin([1, 2, 3, 7]), 'Pública', 'Privada')
REG = {1: 'Norte', 2: 'Nordeste', 3: 'Sudeste', 4: 'Sul', 5: 'Centro-Oeste'}
C['regiao'] = C.reg.map(REG).fillna('—')

# ---------- grupos econômicos (base do painel do Censo) ----------
ies = pd.read_csv(r'C:\Users\Vilar\Desktop\Microdados\_painel\assets\ies.csv', dtype={'id': int})
C = C.merge(ies[['id', 'nome', 'grupo', 'tipo']].rename(columns={'id': 'ies', 'nome': 'ies_nome'}), on='ies', how='left')
C['grupo'] = np.where(C.rede == 'Pública', 'Pública', C.grupo.fillna(C.ies_nome).fillna('IES ' + C.ies.astype(str)))

# ---------- tabela agregada (somas: o painel divide) ----------
num = [c for c in C.columns if c.startswith(('s_', 'q_', 'h')) or c.endswith(('_n', '_s')) or c in ('insc', 'aus', 'pres')]
num = [c for c in num if c not in ('fem_s',) or True]
C[num] = C[num].fillna(0)
AG = C.groupby(['ano', 'modl', 'rede', 'regiao'])[num].sum().reset_index()
AG['ncursos'] = C.groupby(['ano', 'modl', 'rede', 'regiao']).curso.nunique().values
AG.round(3).to_csv(A + r'\agregado.csv', index=False)

# ---------- cursos (média do curso) ----------
K = C[C.pres > 0].copy()
for k in ('nt_ger', 'nt_fg', 'nt_ce', 'prof'):
    if f's_{k}' in K: K[k] = (K[f's_{k}'] / K.pres).round(2)
K = K[['ano', 'curso', 'modl', 'rede', 'regiao', 'uf', 'ies', 'ies_nome', 'grupo', 'tipo', 'insc', 'pres', 'nt_ger', 'nt_fg', 'nt_ce', 'prof']]
# conceito 2025
cc = pd.read_excel(B + r'\conceito_enade_licenciaturas.xlsx')
cc.columns = [str(x).strip() for x in cc.columns]
cc = cc[pd.to_numeric(cc['Código da Área'], errors='coerce') == 2001]
ccol = [x for x in cc.columns if x.startswith('Conceito')][0]
pcol = [x for x in cc.columns if x.startswith('Percentual')][0]
tcol = [x for x in cc.columns if x.startswith('Total de Concluinte')][0]
cc = cc.rename(columns={'Código do Curso': 'curso', ccol: 'conceito', pcol: 'pct_padrao1', tcol: 'n_padrao1'})
cc['curso'] = cc.curso.astype(int)
K = K.merge(cc[['curso', 'conceito', 'pct_padrao1', 'n_padrao1']].assign(ano=2025), on=['ano', 'curso'], how='left')
K['ies_nome'] = K.ies_nome.fillna('').str.replace(',', ' ')
K['grupo'] = K.grupo.fillna('').str.replace(',', ' ')
K['tipo'] = K.tipo.fillna('')
K.to_csv(A + r'\cursos.csv', index=False)

# ---------- conceito 2025 (arquivo oficial, todos os cursos) ----------
cc['modl'] = cc['Modalidade de Ensino'].str.strip()
cc['rede'] = np.where(cc['Categoria Administrativa ²'].astype(str).str.startswith('Pública'), 'Pública', 'Privada')
cc['n_part'] = pd.to_numeric(cc['Nº  de Concluintes Participantes'], errors='coerce')
cc = cc.merge(ies[['id', 'grupo']].rename(columns={'id': 'Código da IES'}), on='Código da IES', how='left')
cc['grupo'] = np.where(cc.rede == 'Pública', 'Pública', cc.grupo.fillna(cc['Nome da IES¹'].astype(str).str.title()))
CC = cc[['curso', 'modl', 'rede', 'Sigla da UF', 'grupo', 'conceito', 'n_part', 'n_padrao1', 'pct_padrao1']].rename(columns={'Sigla da UF': 'uf'})
CC['conceito'] = CC.conceito.astype(str)
CC['grupo'] = CC.grupo.astype(str).str.replace(',', ' ')
CC.to_csv(A + r'\conceito_2025.csv', index=False)

# ---------- validação rápida ----------
v = AG.groupby(['ano', 'modl']).agg(pres=('pres', 'sum'), s=('s_nt_ger', 'sum'), fg=('s_nt_fg', 'sum'), ce=('s_nt_ce', 'sum'))
v['ger'] = (v.s / v.pres).round(2); v['fg'] = (v.fg / v.pres).round(2); v['ce'] = (v.ce / v.pres).round(2)
print(v[['pres', 'ger', 'fg', 'ce']])
print('conceito 2025:\n', pd.crosstab([CC.modl, CC.rede], CC.conceito))
for f in os.listdir(A): print(f, os.path.getsize(os.path.join(A, f)) // 1024, 'KB')
