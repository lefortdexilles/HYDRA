from pathlib import Path
import json
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title='HYDRA', layout='wide')
html = Path(__file__).with_name('hydra.html').read_text(encoding='utf-8')

d3_js = Path(__file__).with_name(
    'd3.min.js'
).read_text(encoding='utf-8')

html = html.replace(
    '<script src="d3.min.js"></script>',
    '<script>' + d3_js + '</script>'
)

file = st.file_uploader('Données locales facultatives (Excel ou CSV)', type=['xlsx','csv'])
if file is not None:
    try:
        df = pd.read_excel(file) if file.name.lower().endswith('.xlsx') else pd.read_csv(file)
        cols = ['annee','zone','programme','nature','montant']
        df = df[cols].copy()
        if df.empty or df.isna().any().any():
            raise ValueError('Tableau vide ou valeurs manquantes.')
        import numpy as np
        df['montant'] = pd.to_numeric(df['montant'], errors='raise')
        if not np.isfinite(df['montant']).all() or (df['montant'] < 0).any():
            raise ValueError('Les montants doivent être finis et positifs ou nuls.')
        years = pd.to_numeric(df['annee'], errors='raise')
        if not np.isfinite(years).all() or (years % 1 != 0).any():
            raise ValueError('Les exercices doivent être des années entières.')
        df['annee'] = years.astype(int)
        for col in ['zone','programme','nature']:
            df[col] = df[col].astype(str).str.strip()
            if df[col].eq('').any():
                raise ValueError(f'Libellé vide : {col}')
        payload = df.to_json(orient='records', force_ascii=False).replace('<', '\\u003c')
        html = html.replace('<script id="budget-data" type="application/json">null</script>', '<script id="budget-data" type="application/json">'+payload+'</script>')
        html = html.replace('DONNÉES FICTIVES', 'DONNÉES IMPORTÉES')
    except Exception as exc:
        st.error(f'Import impossible : {exc}')
        st.stop()
components.html(html, height=1500, scrolling=True)
