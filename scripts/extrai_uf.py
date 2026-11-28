# UF onde o concluinte terminou o ensino médio, contada por curso (proxy da origem do aluno), ENADE 2008–2021.
import pandas as pd, numpy as np, os
B = r'C:\Users\Vilar\Desktop\ENADE'
OUT = B + r'\_painel_enade\dados'
ITEM = {2008: ('microdados_Enade_2008_LGPD', 'QE_I16'), 2011: ('microdados_Enade_2011_LGPD', 'QE_I15'),
        2014: ('microdados_Enade_2014_LGPD', 'QE_I16'), 2017: ('microdados_Enade_2017_LGPD', 'QE_I16'), 2021: ('microdados_Enade_2021_LGPD', 'QE_I16')}
UFS = [11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53]
rows = []
for y, (dd, v) in ITEM.items():
    d = os.path.join(B, dd, '2.DADOS')
    cur = set(pd.read_csv(os.path.join(OUT, f'enade_ped_cursos_{y}.csv'), usecols=['curso']).curso)
    f = [x for x in os.listdir(d) if x.endswith('.txt') and v in open(os.path.join(d, x), encoding='latin1').readline().replace('"', '').strip().split(';')][0]
    h = open(os.path.join(d, f), encoding='latin1').readline()
    cols = ['CO_CURSO', v] + [c for c in ['PESO_AMOSTRA', 'TP_INSCRICAO'] if c in h]
    t = pd.read_csv(os.path.join(d, f), sep=';', encoding='latin1', usecols=cols, dtype=str)
    t['curso'] = pd.to_numeric(t.CO_CURSO, errors='coerce'); t = t[t.curso.isin(cur)]
    if 'TP_INSCRICAO' in t: t = t[t.TP_INSCRICAO.str.strip() == '0']
    t['w'] = pd.to_numeric(t.PESO_AMOSTRA.str.replace(',', '.'), errors='coerce').fillna(0) if 'PESO_AMOSTRA' in t else 1.0
    t['uf'] = pd.to_numeric(t[v].str.strip(), errors='coerce')
    t = t[t.uf.isin(UFS)]
    g = t.groupby(['curso', 'uf']).w.sum().reset_index(); g['ano'] = y
    rows.append(g)
    print(y, f, 'respostas válidas', round(t.w.sum()), 'cursos', g.curso.nunique(), flush=True)
pd.concat(rows).to_csv(os.path.join(OUT, 'enade_ped_uf_origem.csv'), index=False)
