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
            'plot_bgcolor': 'rgba(255, 255, 255, 1)',
            'paper_bgcolor': 'rgba(255, 255, 255, 1)',
            'font': {'color': '#1f1f1f', 'family': 'Arial, sans-serif'},
            'title': {'font': {'color': '#1f1f1f'}},
            'xaxis': {
                'gridcolor': '#e0e0e0',
                'linecolor': '#1f1f1f',
                'zerolinecolor': '#e0e0e0',
                'title': {'font': {'color': '#1f1f1f'}},
                'tickfont': {'color': '#1f1f1f'}
            },
            'yaxis': {
                'gridcolor': '#e0e0e0',
                'linecolor': '#1f1f1f',
                'zerolinecolor': '#e0e0e0',
                'title': {'font': {'color': '#1f1f1f'}},
                'tickfont': {'color': '#1f1f1f'}
            },
            'legend': {
                'font': {'color': '#1f1f1f'},
                'bgcolor': 'rgba(255, 255, 255, 0.8)',
                'bordercolor': '#e0e0e0'
            }
        }
    else:  # dark
        return {
            'plot_bgcolor': '#0e1117',  # Mesma cor do fundo da aplicação
            'paper_bgcolor': '#0e1117',  # Mesma cor do fundo da aplicação
            'font': {'color': '#ffffff', 'family': 'Arial, sans-serif'},
            'title': {'font': {'color': '#ffffff'}},
            'xaxis': {
                'gridcolor': '#3a3a3a',
                'linecolor': '#ffffff',
                'zerolinecolor': '#3a3a3a',
                'title': {'font': {'color': '#ffffff'}},
                'tickfont': {'color': '#ffffff'}
            },
            'yaxis': {
                'gridcolor': '#3a3a3a',
                'linecolor': '#ffffff',
                'zerolinecolor': '#3a3a3a',
                'title': {'font': {'color': '#ffffff'}},
                'tickfont': {'color': '#ffffff'}
            },
            'legend': {
                'font': {'color': '#ffffff'},
                'bgcolor': 'rgba(14, 17, 23, 0.9)',  # Mesma cor do fundo da aplicação com transparência
                'bordercolor': '#3a3a3a'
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
            
            /* Texto - não aplicar !important para permitir cores inline */
            p, span, div {
                color: #1f1f1f;
            }
            
            /* Garantir que elementos com style inline mantenham suas cores */
            span[style*="color:"],
            div[style*="color:"] {
                /* Respeitar cor inline - não sobrescrever */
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
            
            /* Botões na área principal - tema claro */
            button[kind="primary"], button[kind="secondary"], 
            .stButton > button, 
            button[data-testid="baseButton-secondary"],
            button[data-testid="baseButton-primary"],
            div[data-testid="stButton"] > button,
            .element-container button {
                background-color: #f0f2f6 !important;
                color: #1f1f1f !important;
                border: 1px solid #d0d0d0 !important;
            }
            
            button[kind="primary"]:hover, button[kind="secondary"]:hover,
            .stButton > button:hover,
            div[data-testid="stButton"] > button:hover,
            .element-container button:hover {
                background-color: #e0e0e0 !important;
                border-color: #b0b0b0 !important;
            }
            
            /* Download buttons */
            .stDownloadButton > button,
            div[data-testid="stDownloadButton"] > button {
                background-color: #f0f2f6 !important;
                color: #1f1f1f !important;
                border: 1px solid #d0d0d0 !important;
            }
            
            .stDownloadButton > button:hover,
            div[data-testid="stDownloadButton"] > button:hover {
                background-color: #e0e0e0 !important;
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
                color: #1f1f1f !important;
            }
            
            /* Tabelas do Streamlit - tema claro */
            table {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            table thead {
                background-color: #f5f5f5 !important;
                color: #1f1f1f !important;
            }
            
            table tbody tr {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            table tbody tr:nth-child(even) {
                background-color: #f9f9f9 !important;
            }
            
            table td, table th {
                color: #1f1f1f !important;
                border-color: #e0e0e0 !important;
            }
            
            /* Tabelas do Streamlit - garantir que fiquem claras */
            div[data-testid="stDataFrame"] table,
            div[data-testid="stDataFrame"] .dataframe,
            .stDataFrame table,
            .stDataFrame .dataframe {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            div[data-testid="stDataFrame"] table thead,
            .stDataFrame table thead {
                background-color: #f5f5f5 !important;
                color: #1f1f1f !important;
            }
            
            div[data-testid="stDataFrame"] table tbody tr,
            .stDataFrame table tbody tr {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            div[data-testid="stDataFrame"] table td,
            div[data-testid="stDataFrame"] table th,
            .stDataFrame table td,
            .stDataFrame table th {
                color: #1f1f1f !important;
                background-color: #ffffff !important;
            }
            
            /* Streamlit widgets - Tema Claro */
            .stSelectbox label, .stMultiselect label, .stSlider label, .stNumberInput label {
                color: #1f1f1f !important;
            }
            
            /* Selectbox e Multiselect */
            .stSelectbox > div > div, .stMultiselect > div > div {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            .stSelectbox [data-baseweb="select"], .stMultiselect [data-baseweb="select"] {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            /* Texto placeholder do selectbox/multiselect - tema claro */
            .stSelectbox [data-baseweb="select"] > div > div > span,
            .stMultiselect [data-baseweb="select"] > div > div > span,
            .stSelectbox [data-baseweb="select"] span,
            .stMultiselect [data-baseweb="select"] span {
                color: #666666 !important;
            }
            
            /* Texto quando não há seleção (placeholder) */
            .stSelectbox [data-baseweb="select"] > div[aria-disabled="false"] > div > div > span,
            .stMultiselect [data-baseweb="select"] > div[aria-disabled="false"] > div > div > span {
                color: #666666 !important;
            }
            
            /* Inputs de texto */
            .stTextInput > div > div > input, .stNumberInput > div > div > input {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            /* Checkbox */
            .stCheckbox label {
                color: #1f1f1f !important;
            }
            
            /* Checkbox input e label - tema claro */
            .stCheckbox > label {
                color: #1f1f1f !important;
            }
            
            .stCheckbox > label > div[data-baseweb="checkbox"] {
                background-color: #ffffff !important;
            }
            
            /* Checkbox input específico */
            .stCheckbox input[type="checkbox"] {
                accent-color: #1f1f1f !important;
            }
            
            /* Checkbox do Streamlit - tema claro */
            div[data-baseweb="checkbox"] {
                background-color: #ffffff !important;
            }
            
            div[data-baseweb="checkbox"] svg {
                color: #1f1f1f !important;
            }
            
            /* Checkbox container completo - tema claro */
            .stCheckbox > div,
            .stCheckbox > div > div,
            .stCheckbox > div > div > div {
                background-color: #ffffff !important;
            }
            
            /* Checkbox label e container */
            .stCheckbox label,
            .stCheckbox label > div {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            /* Checkbox wrapper e elementos internos */
            .stCheckbox [data-baseweb="checkbox"],
            .stCheckbox [data-baseweb="checkbox"] > div {
                background-color: #ffffff !important;
                border-color: #1f1f1f !important;
            }
            
            /* Checkbox quando marcado */
            .stCheckbox [data-baseweb="checkbox"][aria-checked="true"] {
                background-color: #1f1f1f !important;
            }
            
            /* Container do checkbox para garantir fundo branco */
            div[data-testid="stCheckbox"] {
                background-color: #ffffff !important;
            }
            
            div[data-testid="stCheckbox"] > div {
                background-color: #ffffff !important;
            }
            
            /* Linha divisória (hr) - tema claro */
            hr {
                border-color: #e0e0e0 !important;
                background-color: #e0e0e0 !important;
                border-top: 1px solid #e0e0e0 !important;
            }
            
            /* Linhas divisórias do Streamlit */
            .stMarkdown hr, 
            hr[data-testid="stHorizontalBlock"],
            div[data-testid="stMarkdownContainer"] hr,
            .element-container hr {
                border-color: #e0e0e0 !important;
                background-color: #e0e0e0 !important;
                border-top: 1px solid #e0e0e0 !important;
            }
            
            /* Linhas divisórias geradas por st.markdown("---") */
            .stMarkdown hr:before,
            .stMarkdown hr:after {
                border-color: #e0e0e0 !important;
            }
            
            /* Radio buttons */
            .stRadio label {
                color: #1f1f1f !important;
            }
            
            /* Date input */
            .stDateInput label {
                color: #1f1f1f !important;
            }
            
            /* Selectbox dropdown - tema claro */
            div[data-baseweb="select"] > div {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            /* Texto placeholder do selectbox/multiselect - tema claro */
            /* Usar seletores mais abrangentes para capturar o texto placeholder */
            div[data-baseweb="select"] > div > div > div > span,
            div[data-baseweb="select"] > div[aria-disabled="false"] > div > div > span,
            div[data-baseweb="select"] > div[aria-disabled="false"] > div > div > div > span,
            .stSelectbox div[data-baseweb="select"] > div > div > div > span,
            .stMultiselect div[data-baseweb="select"] > div > div > div > span,
            div[data-baseweb="select"] span,
            div[data-baseweb="select"] > div > div > span,
            div[data-baseweb="select"] > div > div > div > span,
            div[data-baseweb="select"] > div > div > div > div > span {
                color: #666666 !important;
            }
            
            /* Texto quando há seleção - usar cor normal (sobrescrever placeholder) */
            div[data-baseweb="select"] > div[aria-disabled="false"][aria-expanded="false"] > div > div > div > span:not(:empty),
            div[data-baseweb="select"] > div > div > div > span:not(:empty) {
                color: #1f1f1f !important;
            }
            
            /* Forçar cor para todos os spans dentro do select quando vazio */
            .stSelectbox div[data-baseweb="select"] > div:not([aria-expanded="true"]) > div > div > span,
            .stMultiselect div[data-baseweb="select"] > div:not([aria-expanded="true"]) > div > div > span {
                color: #666666 !important;
            }
            
            /* JavaScript inline para garantir que o placeholder seja visível */
            /* Nota: Streamlit pode não executar JavaScript, mas tentamos */
            
            /* Multiselect - tema claro */
            div[data-baseweb="select"] ul {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            /* Dropdown menus (portals/popovers) - tema claro */
            div[data-baseweb="popover"],
            div[data-baseweb="popover"] > div,
            div[role="listbox"],
            div[role="option"],
            ul[role="listbox"],
            li[role="option"] {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            /* Opções do dropdown quando hover - tema claro */
            div[role="option"]:hover,
            li[role="option"]:hover {
                background-color: #f0f0f0 !important;
                color: #1f1f1f !important;
            }
            
            /* Selectbox e Multiselect - dropdown aberto */
            div[data-baseweb="select"] div[data-baseweb="popover"],
            div[data-baseweb="select"] div[data-baseweb="popover"] ul,
            div[data-baseweb="select"] div[data-baseweb="popover"] li {
                background-color: #ffffff !important;
                color: #1f1f1f !important;
            }
            
            /* Texto dentro dos dropdowns */
            div[data-baseweb="popover"] span,
            div[role="option"] span,
            li[role="option"] span {
                color: #1f1f1f !important;
            }
            
            /* Container do selectbox/multiselect quando aberto */
            .stSelectbox div[data-baseweb="popover"],
            .stMultiselect div[data-baseweb="popover"] {
                background-color: #ffffff !important;
            }
            
            /* Itens selecionados no multiselect */
            .stMultiselect div[data-baseweb="popover"] li[aria-selected="true"] {
                background-color: #e3f2fd !important;
                color: #1f1f1f !important;
            }
            
            /* Slider */
            .stSlider > div > div {
                color: #1f1f1f !important;
            }
            
            /* Texto geral dos widgets */
            .element-container label, .stMarkdown, .stText {
                color: #1f1f1f !important;
            }
            
            /* Proteger cores da legenda - tema claro */
            /* Forçar cores específicas da legenda com especificidade máxima */
            .stMarkdown span[style*="#4169E1"],
            .stMarkdown span[style*="#79BFD9"],
            .stMarkdown span[style*="#C42C1A"],
            .stMarkdown span[style*="#2E9431"],
            div[data-testid="stMarkdownContainer"] span[style*="#4169E1"],
            div[data-testid="stMarkdownContainer"] span[style*="#79BFD9"],
            div[data-testid="stMarkdownContainer"] span[style*="#C42C1A"],
            div[data-testid="stMarkdownContainer"] span[style*="#2E9431"],
            .element-container span[style*="#4169E1"],
            .element-container span[style*="#79BFD9"],
            .element-container span[style*="#C42C1A"],
            .element-container span[style*="#2E9431"] {
                /* Não aplicar cor global - manter cor inline */
            }
            
            /* Proteger cores usando seletores de atributo mais específicos */
            span[style*="color: #4169E1"],
            span[style*="color: #79BFD9"],
            span[style*="color: #C42C1A"],
            span[style*="color: #2E9431"] {
                color: inherit !important;
            }
        </style>
        <script>
        // Forçar visibilidade do texto placeholder nos filtros - tema claro
        (function() {
            function updatePlaceholderColors() {
                const selects = document.querySelectorAll('div[data-baseweb="select"]');
                selects.forEach(select => {
                    const spans = select.querySelectorAll('span');
                    spans.forEach(span => {
                        const text = span.textContent.trim();
                        const parent = span.closest('div[data-baseweb="select"]');
                        const hasSelection = parent && parent.querySelector('[aria-selected="true"]');
                        
                        // Se não houver seleção e o texto for placeholder ou vazio
                        if (!hasSelection && (text === 'Choose an option' || text === 'Selecione' || text === '')) {
                            span.style.color = '#666666';
                            span.style.opacity = '1';
                        }
                    });
                });
            }
            // Executar imediatamente e após mudanças
            updatePlaceholderColors();
            setTimeout(updatePlaceholderColors, 100);
            setTimeout(updatePlaceholderColors, 500);
            setTimeout(updatePlaceholderColors, 1000);
            // Observar mudanças no DOM
            const observer = new MutationObserver(updatePlaceholderColors);
            observer.observe(document.body, { childList: true, subtree: true });
        })();
        </script>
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
            
            /* Texto - não aplicar !important para permitir cores inline */
            p, span, div {
                color: #ffffff;
            }
            
            /* Garantir que elementos com style inline mantenham suas cores */
            span[style*="color:"],
            div[style*="color:"] {
                /* Respeitar cor inline - não sobrescrever */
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
            
            /* Botões na área principal - tema escuro */
            button[kind="primary"], button[kind="secondary"], 
            .stButton > button, 
            button[data-testid="baseButton-secondary"],
            button[data-testid="baseButton-primary"],
            div[data-testid="stButton"] > button,
            .element-container button {
                background-color: #262730 !important;
                color: #ffffff !important;
                border: 1px solid #3a3a3a !important;
            }
            
            button[kind="primary"]:hover, button[kind="secondary"]:hover,
            .stButton > button:hover,
            div[data-testid="stButton"] > button:hover,
            .element-container button:hover {
                background-color: #34495E !important;
                border-color: #3498DB !important;
            }
            
            /* Download buttons */
            .stDownloadButton > button,
            div[data-testid="stDownloadButton"] > button {
                background-color: #262730 !important;
                color: #ffffff !important;
                border: 1px solid #3a3a3a !important;
            }
            
            .stDownloadButton > button:hover,
            div[data-testid="stDownloadButton"] > button:hover {
                background-color: #34495E !important;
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
                background-color: #0e1117 !important;  # Mesma cor do fundo da aplicação
                color: #ffffff !important;
            }
            
            /* Tabelas do Streamlit - tema escuro */
            table {
                background-color: #0e1117 !important;  # Mesma cor do fundo da aplicação
                color: #ffffff !important;
            }
            
            table thead {
                background-color: #1a1d24 !important;  # Ligeiramente mais claro que o fundo
                color: #ffffff !important;
            }
            
            table tbody tr {
                background-color: #0e1117 !important;  # Mesma cor do fundo da aplicação
                color: #ffffff !important;
            }
            
            table tbody tr:nth-child(even) {
                background-color: #141720 !important;  # Ligeiramente mais claro que o fundo
            }
            
            table td, table th {
                color: #ffffff !important;
                border-color: #3a3a3a !important;
            }
            
            /* Streamlit widgets - Tema Escuro */
            .stSelectbox label, .stMultiselect label, .stSlider label, .stNumberInput label {
                color: #ffffff !important;
            }
            
            /* Selectbox e Multiselect */
            .stSelectbox > div > div, .stMultiselect > div > div {
                background-color: #262730 !important;
                color: #ffffff !important;
            }
            
            .stSelectbox [data-baseweb="select"], .stMultiselect [data-baseweb="select"] {
                background-color: #262730 !important;
                color: #ffffff !important;
            }
            
            /* Inputs de texto */
            .stTextInput > div > div > input, .stNumberInput > div > div > input {
                background-color: #262730 !important;
                color: #ffffff !important;
            }
            
            /* Checkbox */
            .stCheckbox label {
                color: #ffffff !important;
            }
            
            /* Checkbox input e label - tema escuro */
            .stCheckbox > label {
                color: #ffffff !important;
            }
            
            .stCheckbox > label > div[data-baseweb="checkbox"] {
                background-color: #262730 !important;
            }
            
            /* Checkbox input específico */
            .stCheckbox input[type="checkbox"] {
                accent-color: #ffffff !important;
            }
            
            /* Checkbox do Streamlit - tema escuro */
            div[data-baseweb="checkbox"] {
                background-color: #262730 !important;
            }
            
            div[data-baseweb="checkbox"] svg {
                color: #ffffff !important;
            }
            
            /* Linha divisória (hr) - tema escuro */
            hr {
                border-color: #3a3a3a !important;
                background-color: #3a3a3a !important;
                border-top: 1px solid #3a3a3a !important;
            }
            
            /* Linhas divisórias do Streamlit */
            .stMarkdown hr, 
            hr[data-testid="stHorizontalBlock"],
            div[data-testid="stMarkdownContainer"] hr,
            .element-container hr {
                border-color: #3a3a3a !important;
                background-color: #3a3a3a !important;
                border-top: 1px solid #3a3a3a !important;
            }
            
            /* Linhas divisórias geradas por st.markdown("---") */
            .stMarkdown hr:before,
            .stMarkdown hr:after {
                border-color: #3a3a3a !important;
            }
            
            /* Radio buttons */
            .stRadio label {
                color: #ffffff !important;
            }
            
            /* Date input */
            .stDateInput label {
                color: #ffffff !important;
            }
            
            /* Selectbox dropdown */
            div[data-baseweb="select"] > div {
                background-color: #262730 !important;
                color: #ffffff !important;
            }
            
            /* Multiselect */
            div[data-baseweb="select"] ul {
                background-color: #262730 !important;
                color: #ffffff !important;
            }
            
            /* Slider */
            .stSlider > div > div {
                color: #ffffff !important;
            }
            
            /* Texto geral dos widgets */
            .element-container label, .stMarkdown, .stText {
                color: #ffffff !important;
            }
            
            /* Proteger cores da legenda - tema escuro */
            /* Forçar cores específicas da legenda com especificidade máxima */
            .stMarkdown span[style*="#4169E1"],
            .stMarkdown span[style*="#79BFD9"],
            .stMarkdown span[style*="#C42C1A"],
            .stMarkdown span[style*="#2E9431"],
            div[data-testid="stMarkdownContainer"] span[style*="#4169E1"],
            div[data-testid="stMarkdownContainer"] span[style*="#79BFD9"],
            div[data-testid="stMarkdownContainer"] span[style*="#C42C1A"],
            div[data-testid="stMarkdownContainer"] span[style*="#2E9431"],
            .element-container span[style*="#4169E1"],
            .element-container span[style*="#79BFD9"],
            .element-container span[style*="#C42C1A"],
            .element-container span[style*="#2E9431"] {
                /* Não aplicar cor global - manter cor inline */
            }
            
            /* Proteger cores usando seletores de atributo mais específicos */
            span[style*="color: #4169E1"],
            span[style*="color: #79BFD9"],
            span[style*="color: #C42C1A"],
            span[style*="color: #2E9431"] {
                color: inherit !important;
            }
        </style>
        """


def get_info_box_styles():
    """
    Retorna estilos CSS para caixas de informação explicativas baseadas no tema atual.
    
    Returns:
        dict: Dicionário com 'bg_color' e 'text_color' para caixas de informação
    """
    theme = get_theme()
    if theme == 'light':
        return {
            'bg_color': '#f0f2f6',
            'text_color': '#1f1f1f'
        }
    else:  # dark
        return {
            'bg_color': '#1a1d24',  # Ligeiramente mais claro que o fundo da aplicação
            'text_color': '#ffffff'
        }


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

