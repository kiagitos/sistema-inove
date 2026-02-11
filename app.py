import streamlit as st
import pandas as pd
from datetime import date, datetime

# --- CONFIGURAÇÃO DA PÁGINA E ESTILO ---
st.set_page_config(page_title="Gestão de Posts - Inove", layout="wide")

# Cores e Estilo Customizado (CSS)
st.markdown("""
    <style>
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #f1f1f1;
        color: #333;
        text-align: center;
        padding: 10px;
        font-size: 14px;
        border-top: 2px solid #ddd;
    }
    .main-header {
        font-size: 24px;
        font-weight: bold;
        color: #2E86C1;
    }
    </style>
    """, unsafe_allow_html=True)

# --- SIMULAÇÃO DE BANCO DE DADOS (Em produção, usar SQL ou Google Sheets) ---
if 'data_posts' not in st.session_state:
    st.session_state['data_posts'] = pd.DataFrame(columns=[
        'Data', 'Cliente', 'Categoria', 'Descrição', 'Status', 'Responsavel'
    ])

if 'data_clientes' not in st.session_state:
    st.session_state['data_clientes'] = []

# --- CONTROLE DE SESSÃO E LOGIN SIMULADO ---
# Para simplificar, selecione o usuário na barra lateral
roles = ["CEO", "Diretor", "Copywriter", "Designer", "Programador"]

with st.sidebar:
    st.image("https://placehold.co/200x100?text=LOGO+AGENCIA", caption="Sua Marca Aqui")
    st.header("Login Simulado")
    user_role = st.selectbox("Quem é você?", roles)
    st.divider()
    st.info(f"Logado como: **{user_role}**")

# --- FUNÇÕES AUXILIARES ---
def check_permission(role, action):
    permissions = {
        "CEO": ["all"],
        "Diretor": ["view_all", "edit_content", "edit_client", "calendar_full"],
        "Copywriter": ["view_calendar", "add_content", "view_client_partial"],
        "Designer": ["view_calendar", "status_layout"],
        "Programador": ["view_calendar", "status_prog"]
    }
    
    user_perms = permissions.get(role, [])
    if "all" in user_perms: return True
    return action in user_perms

# --- ABA: CALENDÁRIO MENSAL (B) ---
def tab_calendario():
    st.subheader("📅 Calendário Mensal de Publicações")
    
    # 1. Filtros e Adição de Eventos
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### Adicionar Evento/Data")
        if user_role in ["CEO", "Diretor", "Copywriter"]:
            with st.form("novo_evento"):
                data_evento = st.date_input("Data")
                categoria = st.selectbox("Categoria", [
                    "1.2 - Data Comemorativa", 
                    "1.3 - Feriado Nacional/Est/Mun", 
                    "1.4 - Setor do Cliente",
                    "1.5 - Outros"
                ])
                desc = st.text_input("Descrição do Evento")
                
                # Seletor de clientes (se houver)
                lista_clientes = [c['nome'] for c in st.session_state['data_clientes']] if st.session_state['data_clientes'] else ["Geral"]
                cliente_sel = st.selectbox("Vincular a Cliente", lista_clientes)
                
                submitted = st.form_submit_button("Adicionar ao Calendário")
                if submitted:
                    novo_post = {
                        'Data': data_evento, 'Cliente': cliente_sel, 'Categoria': categoria,
                        'Descrição': desc, 'Status': '3.1 - Post a ser produzido', 'Responsavel': user_role
                    }
                    st.session_state['data_posts'] = pd.concat([st.session_state['data_posts'], pd.DataFrame([novo_post])], ignore_index=True)
                    st.success("Evento adicionado!")
        else:
            st.warning("Seu perfil apenas visualiza esta seção de entrada.")

    with col2:
        st.markdown("### Visão Geral")
        if not st.session_state['data_posts'].empty:
            df = st.session_state['data_posts']
            
            # Edição de Status baseada no Cargo
            for index, row in df.iterrows():
                with st.expander(f"{row['Data']} - {row['Cliente']} ({row['Status']})"):
                    st.write(f"**Evento:** {row['Descrição']}")
                    
                    # Lógica de Permissão de Status
                    opcoes_status = []
                    if user_role in ["CEO", "Diretor"]:
                        opcoes_status = [
                            "3.1 - Post a ser produzido", "3.2 - Conteúdo produzido", 
                            "3.3 - Layout Produzida", "3.4 - Post Programado", 
                            "3.5 - Link enviado", "3.6 - Não publicado", "3.7 - Atrasado"
                        ]
                    elif user_role == "Copywriter":
                        opcoes_status = ["3.2 - Conteúdo produzido", "3.3 - Layout Produzida"]
                    elif user_role == "Designer":
                        opcoes_status = ["3.3 - Layout Produzida"]
                    elif user_role == "Programador":
                        opcoes_status = ["3.4 - Post Programado", "3.5 - Link enviado", "3.6 - Não publicado"]
                    
                    if opcoes_status:
                        novo_status = st.selectbox(
                            "Atualizar Status", 
                            opcoes_status, 
                            index=opcoes_status.index(row['Status']) if row['Status'] in opcoes_status else 0,
                            key=f"status_{index}"
                        )
                        if st.button("Salvar Status", key=f"btn_{index}"):
                            st.session_state['data_posts'].at[index, 'Status'] = novo_status
                            st.rerun()
        else:
            st.info("Nenhum evento no calendário.")

# --- ABA: CONTROLE DE CLIENTES (C) ---
def tab_clientes():
    st.subheader("👥 Controle de Clientes")
    
    # Restrição de visualização
    if user_role not in ["CEO", "Diretor"]:
        st.error("Acesso Negado. Apenas CEO e Diretor podem ver esta área.")
        return

    with st.expander("➕ Cadastrar Novo Cliente"):
        with st.form("form_cliente"):
            col_a, col_b = st.columns(2)
            with col_a:
                c_nome = st.text_input("2.1 - Nome do Cliente")
                c_resp = st.text_input("2.1.2 - Responsável")
                c_whats = st.text_input("2.1.3 - WhatsApp")
                c_area = st.text_input("2.1.4 - Área de Atuação")
            with col_b:
                c_insta = st.text_input("2.1.5 - Instagram")
                c_fb = st.text_input("2.1.6 - Facebook")
                c_posts = st.number_input("2.2 - Total Posts Mensais", min_value=0)
                c_reels = st.number_input("2.2.4 - Qtd Reels", min_value=0)
            
            submit_client = st.form_submit_button("Salvar Cliente")
            if submit_client:
                novo_cliente = {
                    "nome": c_nome, "responsavel": c_resp, "whats": c_whats,
                    "posts_total": c_posts
                }
                st.session_state['data_clientes'].append(novo_cliente)
                st.success(f"Cliente {c_nome} cadastrado!")

    st.markdown("### Lista de Clientes")
    if st.session_state['data_clientes']:
        df_cli = pd.DataFrame(st.session_state['data_clientes'])
        st.dataframe(df_cli)
    else:
        st.info("Nenhum cliente cadastrado.")

# --- ABA: USUÁRIOS (A) ---
def tab_usuarios():
    st.subheader("🔐 Gestão de Usuários")
    if user_role != "CEO":
        st.warning("Apenas o CEO tem controle pleno desta aba.")
        st.write(f"Você está logado como: {user_role}")
        return
    
    st.write("Aqui o CEO pode adicionar/remover membros da equipe.")
    st.info("Funcionalidade de gestão de credenciais seria implementada aqui.")

# --- NAVEGAÇÃO PRINCIPAL ---
st.title("Inove Propaganda - Controle Social Media")

aba1, aba2, aba3 = st.tabs(["Calendário", "Clientes", "Usuários"])

with aba1:
    tab_calendario()
with aba2:
    tab_clientes()
with aba3:
    tab_usuarios()

# --- RODAPÉ ---
st.markdown("""
    <div class="footer">
        Sistema desenvolvido pela Inove Propaganda - 74 99996-1327 - @inovepropaganda
    </div>
    """, unsafe_allow_html=True)