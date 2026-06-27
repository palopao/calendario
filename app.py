import calendar
import os
from datetime import datetime
import pandas as pd
import streamlit as st

# 1. Importar o componente de autorefresh
from streamlit_autorefresh import st_autorefresh

# Configuração da página
st.set_page_config(layout="wide", page_title="Calendário Completo")

# --- CONFIGURAÇÃO DO REFRESH AUTOMÁTICO (1 segundo = 1000ms) ---
# O contador previne que o Streamlit fique em loop eterno sem salvar estados
count = st_autorefresh(interval=3000, limit=None, key="fresher")

st.title("📅 Calendário de Disponibilidade Inteligente")

st.markdown(
    "Se o calendário parecer desformatado, peço que experimente aumentar a largura da janela, ou apenas virar o telemóvel na horizontal."
)

st.markdown(
    """
    <style>
    div.stButton > button {
        font-size: clamp(0.72rem, 1.2vw, 1rem) !important;
        white-space: normal !important;
        line-height: 1.2 !important;
        padding: 0.45rem 0.7rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

CSV_FILE = "disponibilidade.csv"


def carregar_dados_do_csv():
    if os.path.exists(CSV_FILE):
        try:
            return pd.read_csv(CSV_FILE)
        except Exception:
            return pd.DataFrame(columns=["data", "utilizador"])
    return pd.DataFrame(columns=["data", "utilizador"])


def guardar_dados_no_csv(df):
    df.to_csv(CSV_FILE, index=False)


# CORREÇÃO CRÍTICA: Lemos SEMPRE o CSV a cada segundo/refresh para apanhar mudanças de outros utilizadores
st.session_state.dados_df = carregar_dados_do_csv()

# 2. Lógica para o dia atual e navegação de meses
hoje = datetime.now()

if "mes_visualizado" not in st.session_state:
    st.session_state.mes_visualizado = hoje.month
if "ano_visualizado" not in st.session_state:
    st.session_state.ano_visualizado = hoje.year

# 3. Espaço para o utilizador preencher o nome
st.markdown("### Quem és tu?")
nome_utilizador = st.text_input("Preenche o teu nome antes de clicar nos dias:").strip()

st.divider()

# 4. Controlos de Navegação dos Meses
col_esq, col_centro, col_dir = st.columns([1, 2, 1])

with col_esq:
    if st.button("⬅️ Mês Anterior", use_container_width=True):
        if st.session_state.mes_visualizado == 1:
            st.session_state.mes_visualizado = 12
            st.session_state.ano_visualizado -= 1
        else:
            st.session_state.mes_visualizado -= 1
        st.rerun()

with col_centro:
    meses_pt = {
        1: "Janeiro",
        2: "Fevereiro",
        3: "Março",
        4: "Abril",
        5: "Maio",
        6: "Junho",
        7: "Julho",
        8: "Agosto",
        9: "Setembro",
        10: "Outubro",
        11: "Novembro",
        12: "Dezembro",
    }
    st.markdown(
        f"<h3 style='text-align: center; margin: 0;'>{meses_pt[st.session_state.mes_visualizado]} {st.session_state.ano_visualizado}</h3>",
        unsafe_allow_html=True,
    )

with col_dir:
    if st.button("Mês Seguinte ➡️", use_container_width=True):
        if st.session_state.mes_visualizado == 12:
            st.session_state.mes_visualizado = 1
            st.session_state.ano_visualizado += 1
        else:
            st.session_state.mes_visualizado += 1
        st.rerun()

st.write("")

# 5. Gerar a matriz do calendário
cal = calendar.monthcalendar(
    st.session_state.ano_visualizado, st.session_state.mes_visualizado
)

st.markdown(
    "<div style='overflow-x: auto;'><div style='min-width: 2000px;'>",
    unsafe_allow_html=True,
)

dias_semana = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
cols_header = st.columns(7)
for i, dia_nome in enumerate(dias_semana):
    cols_header[i].markdown(
        f"<div style='text-align: center; font-weight: bold;'>{dia_nome}</div>",
        unsafe_allow_html=True,
    )

for semana in cal:
    cols = st.columns(7)
    for i, dia in enumerate(semana):
        if dia != 0:
            data_str = f"{st.session_state.ano_visualizado}-{st.session_state.mes_visualizado:02d}-{dia:02d}"

            df_dia = st.session_state.dados_df[
                st.session_state.dados_df["data"] == data_str
            ]
            utilizadores = df_dia["utilizador"].tolist()
            num_cliques = len(utilizadores)

            if num_cliques == 0:
                cor_fundo = "#f0f2f6"
            elif num_cliques == 1:
                cor_fundo = "#FFD700"
            elif num_cliques == 2:
                cor_fundo = "#FFA500"
            elif num_cliques == 3:
                cor_fundo = "#FF4500"
            else:
                cor_fundo = "#FF0000"

            e_hoje = (
                dia == hoje.day
                and st.session_state.mes_visualizado == hoje.month
                and st.session_state.ano_visualizado == hoje.year
            )

            estilo_borda = (
                "border: 3px solid #007bff; box-shadow: 0 0 8px rgba(0,123,255,0.5);"
                if e_hoje
                else "border: 1px solid #dee2e6;"
            )
            etiqueta_hoje = (
                "<span style='background-color: #007bff; color: white; padding: 2px 6px; border-radius: 4px; font-size: 0.7em; font-weight: bold;'>HOJE</span>"
                if e_hoje
                else ""
            )

            nomes_html = (
                "".join(
                    [
                        f"<span style='background-color: rgba(0,0,0,0.05); padding: 2px 6px; margin: 2px; border-radius: 4px; white-space: nowrap;'>• {nome}</span>"
                        for nome in utilizadores
                    ]
                )
                if utilizadores
                else "&nbsp;"
            )

            html_dia = f"""
                <div style="background-color: {cor_fundo}; padding: 8px; border-radius: 8px; 
                    height: 110px; color: black; overflow-y: auto; {estilo_borda} display: flex; flex-direction: column; position: relative;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 2px; min-height: 18px;">
                        <div style="margin: 0; line-height: 1;">{etiqueta_hoje}</div>
                        <h5 style="margin: 0; color: black; font-weight: bold; line-height: 1;">{dia}</h5>
                    </div>
                    <div style="font-size: 0.8em; display: flex; flex-wrap: wrap; gap: 2px; align-content: flex-start; justify-content: center; flex-grow: 1; padding-top: 2px; text-align: center;">
                        {nomes_html}
                    </div>
                </div>
            """
            cols[i].markdown(html_dia, unsafe_allow_html=True)

            botao_label = (
                "Desmarcar"
                if nome_utilizador and nome_utilizador in utilizadores
                else "Marcar"
            )

            if cols[i].button(
                botao_label, key=f"btn_{data_str}", use_container_width=True
            ):
                if not nome_utilizador:
                    st.error("⚠️ Escreve o teu nome no campo acima antes de marcar!")
                elif nome_utilizador in utilizadores:
                    mascara_remocao = st.session_state.dados_df["data"].eq(
                        data_str
                    ) & st.session_state.dados_df["utilizador"].eq(nome_utilizador)
                    st.session_state.dados_df = st.session_state.dados_df.loc[
                        ~mascara_remocao
                    ].copy()
                    guardar_dados_no_csv(st.session_state.dados_df)
                    st.rerun()
                else:
                    nova_linha = pd.DataFrame(
                        [{"data": data_str, "utilizador": nome_utilizador}]
                    )
                    st.session_state.dados_df = pd.concat(
                        [st.session_state.dados_df, nova_linha],
                        ignore_index=True,
                    )
                    guardar_dados_no_csv(st.session_state.dados_df)
                    st.rerun()

with st.expander("Memória permanente"):
    st.markdown("### 📥 Descarregar Backup")
    st.markdown("Guarda o estado atual do calendário para o teu computador.")

    # Converter o DataFrame atual para CSV
    csv_data = st.session_state.dados_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Descarregar dados atuais (CSV)",
        data=csv_data,
        file_name="disponibilidade_backup.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.divider()

    st.markdown("### 📤 Carregar Backup(s)")
    st.markdown(
        "Faz upload de um ou mais ficheiros CSV. Os dados serão acrescentados aos já existentes (sem criar duplicados)."
    )

    # A adição do accept_multiple_files=True transforma o input numa lista
    ficheiros_upload = st.file_uploader(
        "Escolhe um ou mais ficheiros CSV", type=["csv"], accept_multiple_files=True
    )

    # Se a lista de ficheiros não estiver vazia
    if ficheiros_upload:
        if st.button("Juntar ficheiro(s) aos dados atuais", use_container_width=True):
            try:
                # Criamos uma lista de DataFrames, começando com os dados que já temos em memória
                dfs_para_juntar = [st.session_state.dados_df]

                # Vamos ler cada ficheiro que o utilizador fez upload
                for ficheiro in ficheiros_upload:
                    df_novo = pd.read_csv(ficheiro)

                    # Verificamos se cada ficheiro individual tem as colunas corretas
                    if "data" in df_novo.columns and "utilizador" in df_novo.columns:
                        dfs_para_juntar.append(df_novo)
                    else:
                        st.warning(
                            f"⚠️ O ficheiro '{ficheiro.name}' foi ignorado porque não tem a estrutura correta ('data' e 'utilizador')."
                        )

                # Juntar todos os DataFrames da lista num só
                df_combinado = pd.concat(dfs_para_juntar, ignore_index=True)

                # Remover possíveis duplicados (mesma pessoa, mesmo dia)
                df_combinado = df_combinado.drop_duplicates()

                # Guardar os dados consolidados
                st.session_state.dados_df = df_combinado
                guardar_dados_no_csv(df_combinado)

                st.success(
                    f"✅ {len(ficheiros_upload)} ficheiro(s) processado(s) e fundido(s) com sucesso!"
                )
                st.rerun()

            except Exception as e:
                st.error(f"❌ Ocorreu um erro ao processar os ficheiros: {e}")

st.markdown("</div></div>", unsafe_allow_html=True)
