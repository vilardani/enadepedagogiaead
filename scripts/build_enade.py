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
cc['rede'] = np.where(cc['Categoria Administrativa ²'].astype(str).str.startswith(('Pública', 'Especial')), 'Pública', 'Privada')  # Especial = pública, como nos microdados e no Censo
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

# ---------- auditoria: IC por conglomerado (curso) e limites de Lee para a ausência diferencial ----------
MID = np.arange(20) * 5 + 2.5
HC = [f'h{i:02d}' for i in range(20)]
def ratio_var(d):
    W = d.pres.sum(); m = d.s_nt_ger.sum() / W; z = (d.s_nt_ger - m * d.pres) / W; n = len(d)
    return m, (n / (n - 1)) * (z ** 2).sum() if n > 1 else np.nan
def trim(h, q, top):
    h = np.array(h, float); rem = q * h.sum(); h2 = h.copy()
    for i in (range(19, -1, -1) if top else range(20)):
        t = min(rem, h2[i]); h2[i] -= t; rem -= t
        if rem <= 0: break
    return (h2 * MID).sum() / h2.sum()
CMP = {'EaD × presencial': (lambda d: d.modl == 'EaD', lambda d: d.modl == 'Presencial'),
       'EaD privada × presencial privada': (lambda d: (d.modl == 'EaD') & (d.rede == 'Privada'), lambda d: (d.modl == 'Presencial') & (d.rede == 'Privada')),
       'EaD pública × presencial privada': (lambda d: (d.modl == 'EaD') & (d.rede == 'Pública'), lambda d: (d.modl == 'Presencial') & (d.rede == 'Privada')),
       'EaD pública × presencial pública': (lambda d: (d.modl == 'EaD') & (d.rede == 'Pública'), lambda d: (d.modl == 'Presencial') & (d.rede == 'Pública'))}
LM = []
Cp = C[C.pres > 0]
for nome, (fa, fb) in CMP.items():
    for y in sorted(C.ano.unique()):
        a = Cp[(Cp.ano == y) & fa(Cp)]; b = Cp[(Cp.ano == y) & fb(Cp)]
        if len(a) < 2 or len(b) < 2: continue
        ma, va = ratio_var(a); mb, vb = ratio_var(b); gap = ma - mb; se = np.sqrt(va + vb)
        row = {'comparacao': nome, 'ano': y, 'gap': round(gap, 2), 'ic_inf': round(gap - 1.96 * se, 2), 'ic_sup': round(gap + 1.96 * se, 2),
               'valido_a': None, 'valido_b': None, 'lee_inf': None, 'lee_sup': None, 'cursos_a': len(a), 'cursos_b': len(b)}
        if y >= 2011:
            A2 = C[(C.ano == y) & fa(C)]; B2 = C[(C.ano == y) & fb(C)]
            pa = A2.pres.sum() / A2.insc.sum(); pb = B2.pres.sum() / B2.insc.sum(); ha = a[HC].sum().values; hb = b[HC].sum().values
            mha = (ha * MID).sum() / ha.sum(); mhb = (hb * MID).sum() / hb.sum()
            if pb > pa: q = (pb - pa) / pb; lo, hi = mha - trim(hb, q, False), mha - trim(hb, q, True)
            else: q = (pa - pb) / pa; lo, hi = trim(ha, q, True) - mhb, trim(ha, q, False) - mhb
            row.update(valido_a=round(100 * pa, 1), valido_b=round(100 * pb, 1), lee_inf=round(lo, 2), lee_sup=round(hi, 2))
        LM.append(row)
LM = pd.DataFrame(LM); LM.to_csv(A + r'\limites.csv', index=False); print(LM.to_string(index=False))

# ---------- cobertura do ENADE frente ao Censo, por grupo (EaD privada) ----------
IU = pd.read_csv(r'C:\Users\Vilar\Desktop\Microdados\_painel\assets\ies_uf.csv')
gmap = ies.set_index('id').grupo
CB = []
for y in (2021, 2025):
    cz = IU[(IU.ano == y) & (IU['mod'] == 2) & (IU.rc != 'PUB')].groupby('ies').conc.sum()
    cz = cz.groupby(cz.index.map(lambda i: gmap.get(i, 'IES ' + str(i)))).sum()
    en = C[(C.ano == y) & (C.modl == 'EaD') & (C.rede == 'Privada')].groupby('grupo').agg(insc=('insc', 'sum'), pres=('pres', 'sum'))
    t = pd.DataFrame({'conc_censo': cz}).join(en, how='outer').fillna(0); t.index.name = 'grupo'; t = t.reset_index()
    t['ano'] = y; CB.append(t)
CB = pd.concat(CB); CB = CB[(CB.conc_censo > 0) | (CB.insc > 0)]
CB['grupo'] = CB.grupo.astype(str).str.replace(',', ' ')
CB.to_csv(A + r'\cobertura_grupos.csv', index=False)
print(CB[CB.ano == 2025].sort_values('conc_censo', ascending=False).head(8).to_string(index=False))

# ---------- geografia ----------
UFC = {11: 'RO', 12: 'AC', 13: 'AM', 14: 'RR', 15: 'PA', 16: 'AP', 17: 'TO', 21: 'MA', 22: 'PI', 23: 'CE', 24: 'RN', 25: 'PB', 26: 'PE', 27: 'AL', 28: 'SE', 29: 'BA',
       31: 'MG', 32: 'ES', 33: 'RJ', 35: 'SP', 41: 'PR', 42: 'SC', 43: 'RS', 50: 'MS', 51: 'MT', 52: 'GO', 53: 'DF'}
G = []
# (a) local do curso: válido para o presencial; para a EaD é a sede
x = C[(C.pres > 0) & C.modl.isin(['EaD', 'Presencial'])].copy(); x['sg'] = x.uf.map(UFC)
a = x.groupby(['ano', 'sg', 'modl', 'rede']).agg(n=('pres', 'sum'), s=('s_nt_ger', 'sum'), q=('q_nt_ger', 'sum'), cursos=('curso', 'nunique')).reset_index(); a['base'] = 'curso'
G.append(a)
# (b) UF de origem (ensino médio): concluintes de cada curso distribuídos pelas UFs de origem, com a nota média do curso
U = pd.read_csv(P + r'\dados\enade_ped_uf_origem.csv')
cm = C[(C.pres > 0) & C.modl.isin(['EaD', 'Presencial'])][['ano', 'curso', 'modl', 'rede', 'pres', 's_nt_ger']].copy(); cm['m'] = cm.s_nt_ger / cm.pres
u = U.merge(cm, on=['ano', 'curso']); u['sg'] = u.uf.map(UFC)
u['share'] = u.w / u.groupby(['ano', 'curso']).w.transform('sum'); u['n'] = u.share * u.pres; u['s'] = u.n * u.m
b = u.groupby(['ano', 'sg', 'modl', 'rede']).agg(n=('n', 'sum'), s=('s', 'sum'), cursos=('curso', 'nunique')).reset_index(); b['q'] = np.nan; b['base'] = 'origem'
G.append(b)
GE = pd.concat(G); GE[['n', 's', 'q']] = GE[['n', 's', 'q']].round(2)
GE.to_csv(A + r'\geo.csv', index=False)
# (c) concluintes no Censo por UF do local de oferta (polo, na EaD)
cz = IU[IU.ano.isin([2011, 2014, 2017, 2021, 2024, 2025]) & IU.uf.isin(list(UFC.values()))].copy()
cz['modl'] = cz['mod'].map({1: 'Presencial', 2: 'EaD', 3: 'Semipresencial'}); cz['rede'] = np.where(cz.rc == 'PUB', 'Pública', 'Privada')
cz.groupby(['ano', 'uf', 'modl', 'rede']).conc.sum().reset_index().rename(columns={'uf': 'sg'}).to_csv(A + r'\censo_conc_uf.csv', index=False)
print('geo', GE.shape, GE.groupby(['base', 'ano']).n.sum().round().to_dict())
