"""
Módulo de gerenciamento de tema claro/escuro para a aplicação.
Gerencia o estado do tema e fornece configurações para gráficos Plotly.
"""

import streamlit as st


def init_theme():
    """
    Inicializa o tema na sessão se não existir.
    Retorna o tema atual (padrão: 'dark').
    """
    if 'theme' not in st.session_state:
        st.session_state.theme = 'dark'  # Tema padrão: escuro
    return st.session_state.theme


def get_theme():
    """
    Retorna o tema atual.
    """
    return st.session_state.get('theme', 'dark')


def set_theme(theme: str):
    """
    Define o tema da aplicação.
    
    Args:
        theme: 'light' ou 'dark'
    """
    if theme in ['light', 'dark']:
        st.session_state.theme = theme
    else:
        st.session_state.theme = 'dark'  # Padrão


def get_plotly_template():
    """
    Retorna o template do Plotly baseado no tema atual.
    
    Returns:
        str: Nome do template ('plotly_white' para tema claro, 'plotly_dark' para tema escuro)
    """
    theme = get_theme()
    if theme == 'light':
        return 'plotly_white'
    else:
        return 'plotly_dark'


def get_plotly_layout_config():
    """
    Retorna configurações de layout do Plotly baseadas no tema atual.
    
    Returns:
        dict: Configurações de layout (cores de fundo, texto, etc.)
    """
    theme = get_theme()
    
    if theme == 'light':
        return {
            'plot_bgcolor': 'white',
            'paper_bgcolor': 'white',
            'font': {'color': '#1f1f1f'},
            'xaxis': {
                'gridcolor': '#e0e0e0',
                'linecolor': '#1f1f1f',
                'zerolinecolor': '#e0e0e0'
            },
            'yaxis': {
                'gridcolor': '#e0e0e0',
                'linecolor': '#1f1f1f',
                'zerolinecolor': '#e0e0e0'
            }
        }
    else:  # dark
        return {
            'plot_bgcolor': '#1e1e1e',
            'paper_bgcolor': '#1e1e1e',
            'font': {'color': '#ffffff'},
            'xaxis': {
                'gridcolor': '#3a3a3a',
                'linecolor': '#ffffff',
                'zerolinecolor': '#3a3a3a'
            },
            'yaxis': {
                'gridcolor': '#3a3a3a',
                'linecolor': '#ffffff',
                'zerolinecolor': '#3a3a3a'
            }
        }


def get_css_styles():
    """
    Retorna estilos CSS baseados no tema atual.
    
    Returns:
        str: CSS customizado para o tema
    """
    theme = get_theme()
    
    if theme == 'light':
        return """
        <style>
            /* Tema Claro */
            .stApp {
                background-color: #ffffff;
            }
            
            /* Título principal */
            h1 {
                color: #1f1f1f !important;
            }
            
            h2, h3, h4, h5, h6 {
                color: #1f1f1f !important;
            }
            
            /* Texto */
            p, span, div {
                color: #1f1f1f !important;
            }
            
            /* Sidebar - tema claro */
            section[data-testid="stSidebar"] {
                background-color: #f5f5f5 !important;
            }
            
            section[data-testid="stSidebar"] button {
                background-color: #e0e0e0 !important;
                color: #1f1f1f !important;
                border: 1px solid #d0d0d0 !important;
            }
            
            section[data-testid="stSidebar"] button:hover {
                background-color: #d0d0d0 !important;
            }
            
            /* Métricas */
            [data-testid="stMetricValue"] {
                color: #1f1f1f !important;
            }
            
            [data-testid="stMetricLabel"] {
                color: #666666 !important;
            }
            
            /* Tabelas */
            .dataframe {
                background-color: #ffffff !important;
            }
            
            /* Streamlit widgets */
            .stSelectbox label, .stMultiselect label, .stSlider label {
                color: #1f1f1f !important;
            }
        </style>
        """
    else:  # dark
        return """
        <style>
            /* Tema Escuro */
            .stApp {
                background-color: #0e1117;
            }
            
            /* Título principal */
            h1 {
                color: #ffffff !important;
            }
            
            h2, h3, h4, h5, h6 {
                color: #ffffff !important;
            }
            
            /* Texto */
            p, span, div {
                color: #ffffff !important;
            }
            
            /* Sidebar - tema escuro */
            section[data-testid="stSidebar"] {
                background-color: #2C3E50 !important;
            }
            
            section[data-testid="stSidebar"] button {
                background-color: #34495E !important;
                color: white !important;
                border: none !important;
            }
            
            section[data-testid="stSidebar"] button:hover {
                background-color: #3498DB !important;
            }
            
            /* Métricas */
            [data-testid="stMetricValue"] {
                color: #ffffff !important;
            }
            
            [data-testid="stMetricLabel"] {
                color: #cccccc !important;
            }
            
            /* Tabelas */
            .dataframe {
                background-color: #1e1e1e !important;
            }
            
            /* Streamlit widgets */
            .stSelectbox label, .stMultiselect label, .stSlider label {
                color: #ffffff !important;
            }
        </style>
        """


def render_theme_selector():
    """
    Renderiza o seletor de tema na sidebar.
    """
    theme = get_theme()
    
    st.markdown("---")
    st.subheader("🎨 Tema")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("☀️ Claro", use_container_width=True, 
                    type="primary" if theme == 'light' else "secondary"):
            set_theme('light')
            st.rerun()
    
    with col2:
        if st.button("🌙 Escuro", use_container_width=True,
                    type="primary" if theme == 'dark' else "secondary"):
            set_theme('dark')
            st.rerun()

