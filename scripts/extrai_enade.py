# Extrai concluintes de Pedagogia do ENADE 2005–2025, agregados POR CURSO.
# Nos microdados LGPD, cada arquivo tem as linhas embaralhadas de forma independente: a única chave comum é CO_CURSO.
# Por isso cada arquivo é agregado por curso e os agregados são unidos pelo código do curso.
import pandas as pd, numpy as np, os, sys
B = r'C:\Users\Vilar\Desktop\ENADE'
OUT = B + r'\_painel_enade\dados'; os.makedirs(OUT, exist_ok=True)
DIRS = {2005: r'microdados_Enade_2005_LGPD\2.DADOS', 2008: r'microdados_Enade_2008_LGPD\2.DADOS',
        2011: r'microdados_Enade_2011_LGPD\2.DADOS', 2014: r'microdados_Enade_2014_LGPD\2.DADOS',
        2017: r'microdados_Enade_2017_LGPD\2.DADOS', 2021: r'microdados_Enade_2021_LGPD\2.DADOS',
        2024: r'Microdados_Enade_Licenciaturas_2024\2. DADOS', 2025: r'Microdados_Enade_Licenciaturas_2025\2.DADOS'}
Q = {
 'ppi':        {2005: ('QE_I04', 'BCE'), 2008: ('QE_I05', 'BCE'), 2011: ('QE_I02', 'BCE'), 2014: ('QE_I02', 'BCE'), 2017: ('QE_I02', 'BDE'), 2021: ('QE_I02', 'BDE'), 2024: ('QE_I03', 'BDE'), 2025: ('QE_I03', 'BDE')},
 'mae_fund':   {2005: ('QE_I12', 'ABC'), 2008: ('QE_I14', 'ABC'), 2011: ('QE_I14', 'ABC'), 2014: ('QE_I05', 'ABC'), 2017: ('QE_I05', 'ABC'), 2021: ('QE_I05', 'ABC'), 2024: ('QE_I06', 'ABC'), 2025: ('QE_I06', 'ABC')},
 'em_publica': {2005: ('QE_I13', 'A'), 2008: ('QE_I17', 'A'), 2011: ('QE_I17', 'A'), 2014: ('QE_I17', 'A'), 2017: ('QE_I17', 'A'), 2021: ('QE_I17', 'A')},
 'renda_3sm':  {2005: ('QE_I06', 'A'), 2008: ('QE_I07', 'A'), 2011: ('QE_I05', 'ABC'), 2014: ('QE_I08', 'AB'), 2017: ('QE_I08', 'AB'), 2021: ('QE_I08', 'AB'), 2024: ('QE_I09', 'AB'), 2025: ('QE_I09', 'AB')},
 'trabalha':   {2005: ('QE_I09', 'BCDEF'), 2008: ('QE_I10', 'BCDEF'), 2011: ('QE_I07', 'BCDE'), 2014: ('QE_I10', 'BCDE'), 2017: ('QE_I10', 'BCDE'), 2021: ('QE_I10', 'BCDE'), 2024: ('QE_I10', 'BCDEF'), 2025: ('QE_I10', 'BCDEF')},
 'estudo_pouco': {2005: ('QE_I24', 'AB'), 2008: ('QE_I28', 'AB'), 2011: ('QE_I20', 'AB'), 2014: ('QE_I23', 'AB'), 2017: ('QE_I23', 'AB'), 2021: ('QE_I23', 'AB'), 2024: ('QE_I17', 'AB'), 2025: ('QE_I17', 'AB')},
 'em_normal':  {2005: ('QE_I14', 'C'), 2008: ('QE_I18', 'C'), 2011: ('QE_I18', 'C'), 2014: ('QE_I18', 'C'), 2017: ('QE_I18', 'C'), 2021: ('QE_I18', 'C')},
 'escolha_ead': {2014: ('QE_I25', 'F'), 2017: ('QE_I25', 'F'), 2021: ('QE_I25', 'F')},
 'magisterio': {2024: ('QE_I18', 'A'), 2025: ('QE_I18', 'A')},
}
VALID = list('ABCDEFGH')
BINS = list(range(0, 101, 5))

def files_with(d):
    m = {}
    for f in sorted(os.listdir(d)):
        if f.endswith('.txt') and '_arq' in f:
            h = open(os.path.join(d, f), encoding='latin1').readline().replace('"', '').strip().split(';')
            for c in h: m.setdefault(c, []).append(f)
    return m

def load(d, f, cols, cursos):
    base = ['CO_CURSO'] + [c for c in ['PESO_AMOSTRA', 'TP_INSCRICAO'] if c in open(os.path.join(d, f), encoding='latin1').readline()]
    t = pd.read_csv(os.path.join(d, f), sep=';', encoding='latin1', usecols=list(dict.fromkeys(base + cols)), dtype=str, low_memory=False)
    t['CO_CURSO'] = pd.to_numeric(t.CO_CURSO, errors='coerce')
    t = t[t.CO_CURSO.isin(cursos)]
    if 'TP_INSCRICAO' in t: t = t[t.TP_INSCRICAO.str.strip() == '0']
    t['w'] = pd.to_numeric(t.PESO_AMOSTRA.str.replace(',', '.'), errors='coerce').fillna(0) if 'PESO_AMOSTRA' in t else 1.0
    return t

def run(y):
    d = os.path.join(B, DIRS[y]); where = files_with(d)
    f1 = where['CO_GRUPO'][0]
    a1 = pd.read_csv(os.path.join(d, f1), sep=';', encoding='latin1', dtype=str, low_memory=False)
    a1 = a1[a1.CO_GRUPO.str.strip().isin(['20', '2001'])]
    cols = ['CO_IES', 'CO_CATEGAD', 'CO_ORGACAD', 'CO_UF_CURSO', 'CO_REGIAO_CURSO', 'CO_MUNIC_CURSO'] + (['CO_MODALIDADE'] if 'CO_MODALIDADE' in a1 else [])
    C = a1.groupby(a1.CO_CURSO.astype(int))[cols].first().apply(pd.to_numeric, errors='coerce')
    C.columns = ['ies', 'cat', 'org', 'uf', 'reg', 'mun'] + (['mod'] if 'CO_MODALIDADE' in a1 else [])
    if 'mod' not in C: C['mod'] = np.nan
    cursos = set(C.index)
    # inscritos (arq1 tem TP_INSCRICAO em 2005/2008; em 2024 também)
    t = load(d, f1, [], cursos)
    C['insc'] = t.groupby('CO_CURSO').w.sum()
    # notas
    sc = [c for c in ['TP_PRES', 'NT_GER', 'NT_FG', 'NT_CE', 'NT_OBJ', 'NT_DIS', 'PROFICIENCIA'] if c in where]
    t = load(d, where['TP_PRES'][0], sc, cursos)
    for c in sc[1:]: t[c] = pd.to_numeric(t[c].str.replace(',', '.'), errors='coerce')
    t['TP_PRES'] = pd.to_numeric(t.TP_PRES, errors='coerce')
    C['aus'] = t[t.TP_PRES == 222].groupby('CO_CURSO').w.sum()
    p = t[(t.TP_PRES == 555) & t.NT_GER.notna()].copy()
    g = p.groupby('CO_CURSO')
    C['pres'] = g.w.sum()
    for c in sc[1:]:
        k = c.lower().replace('proficiencia', 'prof')
        p['_x'] = p[c] * p.w; p['_x2'] = p[c] ** 2 * p.w
        g = p.groupby('CO_CURSO'); C[f's_{k}'] = g._x.sum(); C[f'q_{k}'] = g._x2.sum()
    p['bin'] = np.clip((p.NT_GER // 5).astype(int), 0, 19)
    h = p.pivot_table(index='CO_CURSO', columns='bin', values='w', aggfunc='sum').reindex(columns=range(20)).fillna(0)
    h.columns = [f'h{i:02d}' for i in range(20)]
    C = C.join(h)
    # perfil: sexo e idade
    t = load(d, where['TP_SEXO'][0], ['TP_SEXO'], cursos); s = t.TP_SEXO.str.strip()
    t['v'] = s.isin(['F', 'M']) * t.w; t['f'] = (s == 'F') * t.w
    g = t.groupby('CO_CURSO'); C['fem_n'] = g.v.sum(); C['fem_s'] = g.f.sum()
    t = load(d, where['NU_IDADE'][0], ['NU_IDADE'], cursos); a = pd.to_numeric(t.NU_IDADE, errors='coerce')
    ok = a.between(15, 90)
    t['n'] = ok * t.w; t['a'] = a.where(ok, 0) * t.w; t['a30'] = (ok & (a >= 30)) * t.w
    g = t.groupby('CO_CURSO'); C['idade_n'] = g.n.sum(); C['idade_s'] = g.a.sum(); C['idade30_s'] = g.a30.sum()
    for k, m in Q.items():
        if y not in m: continue
        v, yes = m[y]
        t = load(d, where[v][0], [v], cursos); s = t[v].str.strip().str.replace('"', '')
        excl = {'ppi': ['F'], 'mae_fund': ['H']}.get(k, [])  # 'não quero declarar' e 'não sei' não entram no denominador
        t['n'] = (s.isin(VALID) & ~s.isin(excl)) * t.w; t['s'] = s.isin(list(yes)) * t.w
        g = t.groupby('CO_CURSO'); C[f'{k}_n'] = g.n.sum(); C[f'{k}_s'] = g.s.sum()
    if y in (2014, 2017, 2021):
        cs = [f'QE_I{i}' for i in range(27, 69)]
        t = load(d, where['QE_I27'][0], cs, cursos)
        x = t[cs].apply(pd.to_numeric, errors='coerce'); x = x.where((x >= 1) & (x <= 6))
        t['m'] = x.mean(axis=1); t['n'] = t.m.notna() * t.w; t['s'] = t.m.fillna(0) * t.w
        g = t.groupby('CO_CURSO'); C['aval_n'] = g.n.sum(); C['aval_s'] = g.s.sum()
    C['ano'] = y
    C = C.reset_index().rename(columns={'CO_CURSO': 'curso'})
    C.to_csv(f'{OUT}/enade_ped_cursos_{y}.csv', index=False)
    print(y, 'cursos', len(C), 'inscritos', round(C.insc.sum()), 'presentes', round(C.pres.sum()),
          'NT_GER', round(C.s_nt_ger.sum() / C.pres.sum(), 2), 'mod', C['mod'].value_counts(dropna=False).to_dict(), flush=True)

if __name__ == '__main__':
    for y in [int(a) for a in sys.argv[1:]] or DIRS:
        run(y)
