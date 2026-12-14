import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots    # Criar gráfico de barras
import geopandas as gpd
import folium
from folium import plugins
import tempfile
import os
import uuid
import numpy as np


# --- Função auxiliar para aplicar tema aos gráficos ---
def _apply_theme_to_figure(fig):
    """
    Aplica o tema atual aos gráficos Plotly.
    
    Args:
        fig: Figura do Plotly
    """
    # Lazy import para evitar import circular
    try:
        import sys
        import importlib.util
        
        # Tentar importar diretamente o módulo sem passar pelo __init__.py
        if 'core.theme_manager' not in sys.modules:
            # Importar diretamente o arquivo
            current_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            theme_manager_path = os.path.join(current_dir, 'app', 'core', 'theme_manager.py')
            
            if os.path.exists(theme_manager_path):
                spec = importlib.util.spec_from_file_location("theme_manager", theme_manager_path)
                theme_manager = importlib.util.module_from_spec(spec)
                sys.modules['core.theme_manager'] = theme_manager
                spec.loader.exec_module(theme_manager)
                get_plotly_template = theme_manager.get_plotly_template
                get_plotly_layout_config = theme_manager.get_plotly_layout_config
            else:
                # Fallback: tentar importação normal
                from app.core.theme_manager import get_plotly_template, get_plotly_layout_config
        else:
            from app.core.theme_manager import get_plotly_template, get_plotly_layout_config
    except Exception:
        try:
            # Tentar importação alternativa
            from app.core.theme_manager import get_plotly_template, get_plotly_layout_config
        except Exception:
            # Fallback: retornar figura sem tema se não conseguir importar
            return fig
    
    try:
        template = get_plotly_template()
        layout_config = get_plotly_layout_config()
        
        # Aplicar o template primeiro (define cores base)
        fig.update_layout(template=template)
        
        # Para tema claro, garantir que o fundo seja branco e texto preto
        if template == 'plotly_white':
            fig.update_layout(
                plot_bgcolor='white',
                paper_bgcolor='white',
                font={'color': '#1f1f1f', 'family': 'Arial, sans-serif', 'size': 12},
                title={'font': {'color': '#1f1f1f', 'size': 16}},
                xaxis={
                    'gridcolor': '#e0e0e0',
                    'linecolor': '#1f1f1f',
                    'zerolinecolor': '#e0e0e0',
                    'title': {'font': {'color': '#1f1f1f', 'size': 14}},
                    'tickfont': {'color': '#1f1f1f', 'size': 11}
                },
                yaxis={
                    'gridcolor': '#e0e0e0',
                    'linecolor': '#1f1f1f',
                    'zerolinecolor': '#e0e0e0',
                    'title': {'font': {'color': '#1f1f1f', 'size': 14}},
                    'tickfont': {'color': '#1f1f1f', 'size': 11}
                },
                legend={
                    'font': {'color': '#1f1f1f', 'size': 11},
                    'bgcolor': 'rgba(255, 255, 255, 0.95)',
                    'bordercolor': '#e0e0e0',
                    'borderwidth': 1
                }
            )
            
            # Não atualizar anotações aqui - elas já são criadas com cores corretas baseadas no tema
        else:  # tema escuro
            fig.update_layout(
                plot_bgcolor='#0e1117',  # Mesma cor do fundo da aplicação
                paper_bgcolor='#0e1117',  # Mesma cor do fundo da aplicação
                font={'color': '#ffffff', 'family': 'Arial, sans-serif', 'size': 12},
                title={'font': {'color': '#ffffff', 'size': 16}},
                xaxis={
                    'gridcolor': '#3a3a3a',
                    'linecolor': '#ffffff',
                    'zerolinecolor': '#3a3a3a',
                    'title': {'font': {'color': '#ffffff', 'size': 14}},
                    'tickfont': {'color': '#ffffff', 'size': 11}
                },
                yaxis={
                    'gridcolor': '#3a3a3a',
                    'linecolor': '#ffffff',
                    'zerolinecolor': '#3a3a3a',
                    'title': {'font': {'color': '#ffffff', 'size': 14}},
                    'tickfont': {'color': '#ffffff', 'size': 11}
                },
                legend={
                    'font': {'color': '#ffffff', 'size': 11},
                    'bgcolor': 'rgba(14, 17, 23, 0.95)',  # Mesma cor do fundo da aplicação com transparência
                    'bordercolor': '#3a3a3a',
                    'borderwidth': 1
                }
            )
            
            # Não atualizar anotações aqui - elas já são criadas com cores corretas baseadas no tema
        
    except Exception:
        # Se houver erro ao aplicar tema, tentar aplicar template básico
        try:
            # Fallback: aplicar template básico
            fig.update_layout(template='plotly_white')
        except:
            pass
    
    return fig


# --- Funções utilitárias com cache para reduzir recomputações ---
def _build_simple_key(df: pd.DataFrame | None, cols: list[str] | None = None) -> tuple:
    if df is None or len(getattr(df, 'index', [])) == 0:
        return (0,)
    parts: list = [len(df)]
    if cols:
        for c in cols:
            if c in df.columns:
                try:
                    parts.append(int(df[c].nunique(dropna=True)))
                except Exception:
                    parts.append(None)
            else:
                parts.append(None)
    return tuple(parts)
@st.cache_data(show_spinner=False)
def _compute_gravidade_counts(_df: pd.DataFrame, key: tuple | None = None) -> pd.Series:
    df = _df
    if df is None or df.empty or 'gravidade' not in df.columns:
        return pd.Series(dtype=int)
    return df['gravidade'].value_counts()


@st.cache_data(show_spinner=False)
def _compute_tipo_vitima_counts(_df: pd.DataFrame, key: tuple | None = None) -> pd.Series:
    df = _df
    if df is None or df.empty or 'tipo_vitima' not in df.columns:
        return pd.Series(dtype=int)
    return df['tipo_vitima'].value_counts()


@st.cache_data(show_spinner=False)
def _compute_comparison_pivot(_df: pd.DataFrame, _faixas_existentes: pd.DataFrame | None, key: tuple | None = None) -> pd.DataFrame:
    df = _df
    faixas_existentes = _faixas_existentes
    if df is None or df.empty:
        return pd.DataFrame()
    grouped = df.groupby(['nome_faixa_azul', 'periodo_relativo'], observed=False).size().reset_index(name='quantidade')
    pivot = grouped.pivot(index='nome_faixa_azul', columns='periodo_relativo', values='quantidade').fillna(0)
    if faixas_existentes is not None and not faixas_existentes.empty and 'Principal Base' in faixas_existentes.columns:
        todas_faixas = set(faixas_existentes['Principal Base'].unique())
        faltantes = todas_faixas - set(pivot.index)
        for faixa in faltantes:
            pivot.loc[faixa, 'ANTES'] = 0
            pivot.loc[faixa, 'DEPOIS'] = 0
    if 'ANTES' not in pivot.columns:
        pivot['ANTES'] = 0
    if 'DEPOIS' not in pivot.columns:
        pivot['DEPOIS'] = 0
    return pivot


@st.cache_data(show_spinner=False)
def _compute_heatmap_pivot(_df: pd.DataFrame, key: tuple | None = None) -> pd.DataFrame:
    df = _df
    if df is None or df.empty or 'data_acidente' not in df.columns:
        return pd.DataFrame()
    tmp = df.copy()
    tmp['ano_mes'] = tmp['data_acidente'].dt.to_period('M')
    heatmap_data = tmp.groupby(['nome_faixa_azul', 'ano_mes'], observed=False).size().reset_index(name='quantidade')
    heatmap_data['ano_mes'] = heatmap_data['ano_mes'].astype(str)
    return heatmap_data.pivot(index='nome_faixa_azul', columns='ano_mes', values='quantidade').fillna(0)

def create_sinistros_timeline_chart(gdf_sinistros):
    """
    Cria um gráfico de linha temporal dos sinistros.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o gráfico temporal.")
        return
    
    # Agrupar por mês e período relativo
    gdf_sinistros['ano_mes'] = gdf_sinistros['data_acidente'].dt.to_period('M')
    timeline_data = gdf_sinistros.groupby(['ano_mes', 'periodo_relativo'], observed=False).size().reset_index(name='quantidade')
    timeline_data['ano_mes'] = timeline_data['ano_mes'].astype(str)
    
    # Criar o gráfico
    fig = px.line(
        timeline_data, 
        x='ano_mes', 
        y='quantidade',
        color='periodo_relativo',
        title='Evolução Temporal dos Sinistros',
        labels={'quantidade': 'Número de Sinistros', 'ano_mes': 'Período'},
        color_discrete_map={'ANTES': '#FF6B6B', 'DEPOIS': '#4ECDC4'}
    )
    
    fig.update_layout(
        xaxis_title="Período",
        yaxis_title="Número de Sinistros",
        hovermode='x unified',
        height=400
    )
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    st.plotly_chart(fig, width='stretch')

def create_sinistros_gravidade_chart(gdf_sinistros):
    """
    Cria um gráfico de pizza da distribuição por gravidade.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o gráfico de gravidade.")
        return
    
    # Contar por gravidade (com cache)
    gravidade_counts = _compute_gravidade_counts(gdf_sinistros, key=_build_simple_key(gdf_sinistros, ['gravidade']))
    
    # Criar o gráfico de pizza
    fig = px.pie(
        values=gravidade_counts.values,
        names=gravidade_counts.index,
        title='Distribuição por Gravidade dos Acidentes',
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    st.plotly_chart(fig, width='stretch')

def create_sinistros_tipo_vitima_chart(gdf_sinistros):
    """
    Cria um gráfico de barras do tipo de vítima.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o gráfico de tipo de vítima.")
        return
    
    # Contar por tipo de vítima (com cache)
    tipo_vitima_counts = _compute_tipo_vitima_counts(gdf_sinistros, key=_build_simple_key(gdf_sinistros, ['tipo_vitima']))
    
    # Obter tema atual para ajustar cores e textos
    try:
        try:
            from app.core.theme_manager import get_theme
        except ImportError:
            from app.core.theme_manager import get_theme
        theme = get_theme()
    except Exception:
        theme = 'dark'
    
    # Calcular total para porcentagens
    total_sinistros = tipo_vitima_counts.sum()
    
    # Criar escala de azuis do escuro ao claro (visível no tema claro)
    # Do azul escuro (#003366) ao azul médio-claro (#4A90E2)
    n_categories = len(tipo_vitima_counts)
    
    # Gerar escala de azuis personalizada
    # Cores: do azul muito escuro ao azul médio-claro (mas não muito claro para ser visível)
    blue_colors = []
    if n_categories > 1:
        # Interpolar entre azul escuro e azul médio-claro
        start_blue = [0, 51, 102]  # #003366 - azul escuro
        end_blue = [74, 144, 226]  # #4A90E2 - azul médio-claro (visível no tema claro)
        
        for i in range(n_categories):
            ratio = i / (n_categories - 1) if n_categories > 1 else 0
            r = int(start_blue[0] + (end_blue[0] - start_blue[0]) * ratio)
            g = int(start_blue[1] + (end_blue[1] - start_blue[1]) * ratio)
            b = int(start_blue[2] + (end_blue[2] - start_blue[2]) * ratio)
            blue_colors.append(f'rgb({r}, {g}, {b})')
    else:
        blue_colors = ['rgb(0, 51, 102)']  # Azul escuro padrão
    
    # Criar o gráfico de barras com cores discretas em tons de azul
    fig = px.bar(
        x=tipo_vitima_counts.index,
        y=tipo_vitima_counts.values,
        title='Distribuição por Tipo de Vítima',
        labels={'x': 'Tipo de Vítima', 'y': 'Número de Sinistros'},
        color=tipo_vitima_counts.index,
        color_discrete_sequence=blue_colors
    )
    
    # Adicionar anotações com valores absolutos e porcentagens em cima de cada barra
    # Obter cor do texto baseada no tema
    text_color = '#1f1f1f' if theme == 'light' else '#ffffff'
    bg_color = 'rgba(255, 255, 255, 0.9)' if theme == 'light' else 'rgba(14, 17, 23, 0.9)'
    
    for i, (tipo, valor) in enumerate(tipo_vitima_counts.items()):
        porcentagem = (valor / total_sinistros * 100) if total_sinistros > 0 else 0
        texto_anotacao = f'{int(valor)}<br>({porcentagem:.1f}%)'
        
        fig.add_annotation(
            x=tipo,
            y=valor,
            text=texto_anotacao,
            showarrow=False,
            yshift=15,  # Posicionar acima da barra
            font=dict(
                size=11,
                color=text_color,
                family='Arial, sans-serif'
            ),
            bgcolor=bg_color,
            bordercolor=text_color,
            borderwidth=1.5,
            borderpad=5,
            align='center'
        )
    
    fig.update_layout(
        xaxis_title="Tipo de Vítima",
        yaxis_title="Número de Sinistros",
        height=400,
        showlegend=False
    )
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    st.plotly_chart(fig, width='stretch')

def create_sinistros_faixas_comparison_chart(gdf_sinistros, gdf_faixas_existentes=None, raio_selecionado="30m"):
    """
    Cria um gráfico de comparação entre antes e depois por faixa.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o gráfico de comparação.")
        return
    
    # Pivot com cache
    comp_key = _build_simple_key(gdf_sinistros, ['nome_faixa_azul', 'periodo_relativo'])
    faixas_key = _build_simple_key(gdf_faixas_existentes if gdf_faixas_existentes is not None else pd.DataFrame(), ['Principal Base'])
    pivot_data = _compute_comparison_pivot(gdf_sinistros, gdf_faixas_existentes, key=(comp_key, faixas_key))
    
    # Calcular redução percentual com tratamento de casos especiais
    def calculate_percentage_change(antes, depois):
        """
        Calcula a variação percentual com tratamento de casos especiais.
        
        Casos especiais:
        - Se antes = 0 e depois > 0: aumento de 100% (apareceu um novo acidente)
        - Se antes > 0 e depois = 0: redução de 100%
        - Se antes = 0 e depois = 0: variação de 0%
        """
        if antes == 0 and depois > 0:
            # Quando não havia sinistros antes e apareceu pelo menos um, é um aumento
            return 100.0
        elif antes > 0 and depois == 0:
            return -100.0  # Redução de 100% quando não há mais sinistros
        elif antes == 0 and depois == 0:
            return 0.0  # Sem variação quando não há sinistros em ambos os períodos
        else:
            return ((depois - antes) / antes) * 100
    
    pivot_data['reducao_percentual'] = pivot_data.apply(
        lambda row: calculate_percentage_change(row['ANTES'], row['DEPOIS']), axis=1
    )
    
    # Criar o gráfico de barras agrupadas
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Antes',
        x=pivot_data.index,
        y=pivot_data['ANTES'],
        marker_color='#FF6B6B'
    ))
    
    fig.add_trace(go.Bar(
        name='Depois',
        x=pivot_data.index,
        y=pivot_data['DEPOIS'],
        marker_color='#4ECDC4'
    ))
    
    fig.update_layout(
        title='Comparação Antes vs Depois por Faixa Azul',
        xaxis_title='Faixa Azul',
        yaxis_title='Número de Sinistros',
        barmode='group',
        height=500
    )
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    st.plotly_chart(fig, width='stretch')
    
    # Mostrar tabela com redução percentual melhorada
    if not pivot_data.empty:
        st.subheader("📊 Análise de Variação Percentual por Faixa")
        
        # Preparar dados para exibição
        reducao_df = pivot_data[['ANTES', 'DEPOIS', 'reducao_percentual']].copy()
        reducao_df['reducao_percentual'] = reducao_df['reducao_percentual'].round(1)
        
        # Calcular variação absoluta
        reducao_df['variacao_absoluta'] = reducao_df['DEPOIS'] - reducao_df['ANTES']
        
        reducao_df = reducao_df.sort_values('reducao_percentual', ascending=False)
        
        # Adicionar coluna de status da variação
        def get_variation_status(value):
            if value > 0:
                return f"📈 +{value}%"
            elif value < 0:
                return f"📉 {value}%"
            else:
                return "➡️ 0%"
        
        reducao_df['Variação'] = reducao_df['reducao_percentual'].apply(get_variation_status)
        
        # Renomear colunas para melhor visualização
        reducao_df_display = reducao_df.rename(columns={
            'ANTES': 'Antes da Implementação',
            'DEPOIS': 'Depois da Implementação',
            'reducao_percentual': 'Variação (%)',
            'variacao_absoluta': 'Variação Absoluta'
        })
        
        # Reordenar colunas incluindo a variação absoluta
        reducao_df_display = reducao_df_display[['Antes da Implementação', 'Depois da Implementação', 'Variação Absoluta', 'Variação']]
        
        st.dataframe(reducao_df_display, width='stretch')
        
        # Estatísticas resumidas melhoradas
        st.subheader("📊 Resumo das Variações")
        
        # Calcular estatísticas por categoria
        # Valores negativos indicam redução, valores positivos indicam aumento
        faixas_com_reducao = len(reducao_df[reducao_df['reducao_percentual'] < 0])
        faixas_com_aumento = len(reducao_df[reducao_df['reducao_percentual'] > 0])
        faixas_neutras = len(reducao_df[reducao_df['reducao_percentual'] == 0])
        total_faixas = len(reducao_df)
        
        # Calcular porcentagens
        perc_reducao = (faixas_com_reducao / total_faixas * 100) if total_faixas > 0 else 0
        perc_aumento = (faixas_com_aumento / total_faixas * 100) if total_faixas > 0 else 0
        perc_neutras = (faixas_neutras / total_faixas * 100) if total_faixas > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Faixas com Redução", f"{faixas_com_reducao} ({perc_reducao:.0f}%)")
        
        with col2:
            st.metric("Faixas com Aumento", f"{faixas_com_aumento} ({perc_aumento:.0f}%)")
        
        with col3:
            st.metric("Faixas Neutras", f"{faixas_neutras} ({perc_neutras:.0f}%)")
        
        # Mapa comparativo (sempre visível, sem botões)
        st.markdown("---")
        st.subheader("🗺️ Mapa Comparativo de Faixas")
        st.markdown("Visualize a distribuição espacial dos sinistros antes e depois da implementação das faixas azuis.")

        if not gdf_sinistros.empty:
            create_comparative_map(gdf_sinistros, gdf_faixas_existentes, raio_selecionado)
        else:
            st.info("Não há dados suficientes para exibir o mapa de comparação.")
        
        # Botões para controlar análises rigorosas
        st.markdown("---")
        
        # Inicializar estado se não existir
        if 'show_detailed_analysis' not in st.session_state:
            st.session_state.show_detailed_analysis = False
        
        # Botões em colunas
        col1, col2 = st.columns([1, 1])
        
        with col1:
            if not st.session_state.show_detailed_analysis:
                if st.button("🔍 Exibir + Análises dessa Seção", type="secondary", key="exibir_analises_detalhadas"):
                    st.session_state.show_detailed_analysis = True
                    st.rerun()
        
        with col2:
            if st.session_state.show_detailed_analysis:
                if st.button("❌ Fechar Análises Detalhadas", type="secondary", key="fechar_analises_detalhadas"):
                    st.session_state.show_detailed_analysis = False
                    st.rerun()
        
        # Exibir análises se ativadas
        if st.session_state.show_detailed_analysis:
            # Obter cores baseadas no tema
            try:
                try:
                    from app.core.theme_manager import get_info_box_styles
                except ImportError:
                    from app.core.theme_manager import get_info_box_styles
                styles = get_info_box_styles()
                bg_color = styles['bg_color']
                text_color = styles['text_color']
            except Exception:
                # Fallback
                bg_color = '#f0f2f6'
                text_color = '#1f1f1f'
            
            st.markdown("### 📊 Análises Detalhadas com Critérios Rigorosos")
            st.markdown(f"""
            <div style="background-color: {bg_color}; padding: 15px; border-radius: 10px; margin-bottom: 20px;">
                <p style="margin: 0; color: {text_color}; font-size: 14px;">
                    <strong>Análises com critérios mais rigorosos:</strong><br>
                    • <strong>Top 5 Redução:</strong> Apenas faixas com mínimo de 3 acidentes antes<br>
                    • <strong>Top 5 Aumento:</strong> Apenas faixas com mínimo de 2 acidentes antes<br>
                    • <strong>Objetivo:</strong> Garantir comparações mais justas e significativas
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # Análises rigorosas
            create_top5_reduction_rigorous(pivot_data)
            st.markdown("---")
            create_top5_increase_rigorous(pivot_data)

def create_top5_reduction_rigorous(pivot_data):
    """
    Cria gráfico das Top 5 faixas com maior redução (mín. 3 acidentes antes).
    """
    # Filtrar faixas com redução e critérios rigorosos
    faixas_reducao = pivot_data[
        (pivot_data['reducao_percentual'] < 0) & 
        (pivot_data['ANTES'] >= 3)  # Mínimo 3 acidentes antes
    ].copy()
    
    if len(faixas_reducao) == 0:
        st.info("⚠️ Nenhuma faixa com redução significativa encontrada (mín. 3 acidentes antes)")
        return
    
    # Calcular redução absoluta
    faixas_reducao['reducao_absoluta'] = faixas_reducao['ANTES'] - faixas_reducao['DEPOIS']
    
    # Ordenar por redução absoluta (mais robusto que percentual)
    top5_reducao = faixas_reducao.nlargest(5, 'reducao_absoluta')
    
    st.subheader("🏆 Top 5 - Maior Redução (Critérios Rigorosos)")
    st.markdown("*Faixas com mínimo de 3 acidentes antes da implementação*")
    
    # Preparar dados para o gráfico
    faixas_nomes = []
    for idx, faixa in top5_reducao.iterrows():
        nome = idx
        if len(nome) > 30:
            nome = nome[:27] + "..."
        faixas_nomes.append(nome)
    
    # Criar gráfico de barras agrupadas
    fig = go.Figure()
    
    # Barras "Antes"
    fig.add_trace(go.Bar(
        name='Antes da Implementação',
        x=faixas_nomes,
        y=top5_reducao['ANTES'],
        marker_color='#3498DB',
        text=top5_reducao['ANTES'].astype(int),
        textposition='auto',
    ))
    
    # Barras "Depois"
    fig.add_trace(go.Bar(
        name='Depois da Implementação',
        x=faixas_nomes,
        y=top5_reducao['DEPOIS'],
        marker_color='#2ECC71',
        text=top5_reducao['DEPOIS'].astype(int),
        textposition='auto',
    ))
    
    # Obter cores baseadas no tema para anotações
    try:
        try:
            from app.core.theme_manager import get_theme
        except ImportError:
            from app.core.theme_manager import get_theme
        theme = get_theme()
        if theme == 'light':
            annotation_font_color = '#1f1f1f'
            annotation_bg_color = 'rgba(255,255,255,0.95)'
        else:
            annotation_font_color = '#ffffff'
            annotation_bg_color = 'rgba(14, 17, 23, 0.95)'
    except Exception:
        annotation_font_color = '#1f1f1f'
        annotation_bg_color = 'rgba(255,255,255,0.95)'
    
    # Adicionar anotações com métricas
    for i, (idx, faixa) in enumerate(top5_reducao.iterrows()):
        reducao_abs = int(faixa['reducao_absoluta'])
        reducao_perc = round(faixa['reducao_percentual'], 1)
        max_val = max(faixa['ANTES'], faixa['DEPOIS'])
        
        fig.add_annotation(
            x=i,
            y=max_val + 0.5,
            text=f"-{reducao_abs} acidentes<br>({reducao_perc}%)",
            showarrow=False,
            font=dict(size=11, color=annotation_font_color, family='Arial Black'),
            bgcolor=annotation_bg_color,
            bordercolor='#2ECC71',
            borderwidth=2
        )
    
    # Configurar layout
    fig.update_layout(
        title='Top 5 Faixas com Maior Redução de Acidentes',
        xaxis_title='Faixas Azuis',
        yaxis_title='Número de Acidentes',
        barmode='group',
        height=500,
        showlegend=True,
        xaxis=dict(tickangle=-45)
    )
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    st.plotly_chart(fig, width='stretch')

def create_top5_increase_rigorous(pivot_data):
    """
    Cria gráfico das Top 5 faixas com maior aumento (mín. 2 acidentes antes).
    """
    # Filtrar faixas com aumento e critérios rigorosos
    faixas_aumento = pivot_data[
        (pivot_data['reducao_percentual'] > 0) & 
        (pivot_data['ANTES'] >= 2)  # Mínimo 2 acidentes antes
    ].copy()
    
    if len(faixas_aumento) == 0:
        st.info("⚠️ Nenhuma faixa com aumento significativo encontrada (mín. 2 acidentes antes)")
        return
    
    # Calcular aumento absoluto
    faixas_aumento['aumento_absoluto'] = faixas_aumento['DEPOIS'] - faixas_aumento['ANTES']
    
    # Ordenar por aumento absoluto (mais robusto que percentual)
    top5_aumento = faixas_aumento.nlargest(5, 'aumento_absoluto')
    
    st.subheader("📈 Top 5 - Maior Aumento (Critérios Rigorosos)")
    st.markdown("*Faixas com mínimo de 2 acidentes antes da implementação*")
    
    # Criar gráfico de barras
    import plotly.graph_objects as go
    
    # Preparar dados para o gráfico
    faixas_nomes = []
    for idx, faixa in top5_aumento.iterrows():
        nome = idx
        if len(nome) > 30:
            nome = nome[:27] + "..."
        faixas_nomes.append(nome)
    
    # Criar gráfico de barras agrupadas
    fig = go.Figure()
    
    # Barras "Antes"
    fig.add_trace(go.Bar(
        name='Antes da Implementação',
        x=faixas_nomes,
        y=top5_aumento['ANTES'],
        marker_color='#3498DB',
        text=top5_aumento['ANTES'].astype(int),
        textposition='auto',
    ))
    
    # Barras "Depois"
    fig.add_trace(go.Bar(
        name='Depois da Implementação',
        x=faixas_nomes,
        y=top5_aumento['DEPOIS'],
        marker_color='#E74C3C',
        text=top5_aumento['DEPOIS'].astype(int),
        textposition='auto',
    ))
    
    # Obter cores baseadas no tema para anotações
    try:
        try:
            from app.core.theme_manager import get_theme
        except ImportError:
            from app.core.theme_manager import get_theme
        theme = get_theme()
        if theme == 'light':
            annotation_font_color = '#1f1f1f'
            annotation_bg_color = 'rgba(255,255,255,0.95)'
        else:
            annotation_font_color = '#ffffff'
            annotation_bg_color = 'rgba(14, 17, 23, 0.95)'
    except Exception:
        annotation_font_color = '#1f1f1f'
        annotation_bg_color = 'rgba(255,255,255,0.95)'
    
    # Adicionar anotações com métricas
    for i, (idx, faixa) in enumerate(top5_aumento.iterrows()):
        aumento_abs = int(faixa['aumento_absoluto'])
        aumento_perc = round(faixa['reducao_percentual'], 1)
        max_val = max(faixa['ANTES'], faixa['DEPOIS'])
        
        fig.add_annotation(
            x=i,
            y=max_val + 0.5,
            text=f"+{aumento_abs} acidentes<br>(+{aumento_perc}%)",
            showarrow=False,
            font=dict(size=11, color=annotation_font_color, family='Arial Black'),
            bgcolor=annotation_bg_color,
            bordercolor='#E74C3C',
            borderwidth=2
        )
    
    # Configurar layout
    fig.update_layout(
        title='Top 5 Faixas com Maior Aumento de Acidentes',
        xaxis_title='Faixas Azuis',
        yaxis_title='Número de Acidentes',
        barmode='group',
        height=500,
        showlegend=True,
        xaxis=dict(tickangle=-45)
    )
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    st.plotly_chart(fig, width='stretch')

def create_sinistros_heatmap(gdf_sinistros):
    """
    Cria um mapa de calor dos sinistros por faixa e mês.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o mapa de calor.")
        return
    
    # Preparar dados para o mapa de calor (com cache)
    heatmap_key = _build_simple_key(gdf_sinistros, ['nome_faixa_azul'])
    pivot_heatmap = _compute_heatmap_pivot(gdf_sinistros, key=heatmap_key)
    
    # Criar o mapa de calor
    fig = px.imshow(
        pivot_heatmap.values,
        labels=dict(x="Período", y="Faixa Azul", color="Número de Sinistros"),
        x=pivot_heatmap.columns,
        y=pivot_heatmap.index,
        title='Mapa de Calor: Sinistros por Faixa e Período',
        color_continuous_scale='Reds'
    )
    
    fig.update_layout(height=600)
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    st.plotly_chart(fig, width='stretch')

def create_sinistros_geographic_map(gdf_sinistros):
    """
    Cria um mapa geográfico dos sinistros com pontos pequenos, similar ao mapa principal.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o mapa geográfico.")
        return
    
    # Preparar dados para o mapa
    map_data = gdf_sinistros.copy()
    
    # Criar o mapa com pontos pequenos e uniformes
    fig = px.scatter_mapbox(
        map_data,
        lat='latitude',
        lon='longitude',
        color='periodo_relativo',
        size=[9] * len(map_data),  # Tamanho fixo e pequeno para todos os pontos
        hover_data=['nome_faixa_azul', 'gravidade', 'tipo_vitima', 'data_acidente', 'total_vitimas'],
        title='Distribuição Geográfica dos Sinistros',
        color_discrete_map={'ANTES': '#C42C1A', 'DEPOIS': '#2E9431'},  # Cores mais fortes
        zoom=11  # Zoom inicial maior para melhor visualização
    )
    
    # Atualizar o layout para ter pontos pequenos e uniformes
    fig.update_traces(
        marker=dict(
            size=9,  # Tamanho fixo e pequeno
            opacity=0.9  # Opacidade ajustada para melhor visibilidade
        )
    )
    
    # Utilizar mapa base OpenStreetMap sem chave pessoal
    mapbox_style = "open-street-map"
    
    fig.update_layout(
        mapbox_style=mapbox_style,
        height=600,
        showlegend=True,
        mapbox=dict(
            center=dict(lat=-23.5505, lon=-46.6333),  # Centro em São Paulo
            zoom=11,  # Zoom inicial maior
            bearing=0,
            pitch=0
        ),
        plot_bgcolor='rgba(0,0,0,0)',  # Fundo transparente
        paper_bgcolor='rgba(0,0,0,0)'  # Fundo transparente
    )
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    st.plotly_chart(fig, width='stretch')

def display_sinistros_analytics(gdf_sinistros_filtrados, raio_selecionado, gdf_faixas_existentes=None):
    """
    Exibe todas as análises e visualizações dos sinistros.
    """
    if gdf_sinistros_filtrados.empty:
        st.info("Não há dados de sinistros para análise.")
        return
    
    st.header(f"Análise de Sinistros - Raio {raio_selecionado}")
    
    # Resumo dos sinistros (função do módulo de sinistros)
    from .sinistros_filters import display_sinistros_summary
    display_sinistros_summary(gdf_sinistros_filtrados, raio_selecionado)
    
    # Título explicativo para as análises detalhadas
    st.markdown("---")
    st.subheader("📈 Análises Detalhadas")
    
    # Obter cores baseadas no tema
    try:
        try:
            from app.core.theme_manager import get_info_box_styles
        except ImportError:
            from app.core.theme_manager import get_info_box_styles
        styles = get_info_box_styles()
        bg_color = styles['bg_color']
        text_color = styles['text_color']
    except Exception:
        # Fallback
        bg_color = '#f0f2f6'
        text_color = '#1f1f1f'
    
    st.markdown(f"""
    <div style="background-color: {bg_color}; padding: 15px; border-radius: 10px; margin-bottom: 20px;">
        <p style="margin: 0; color: {text_color}; font-size: 14px;">
            <strong>Explore as análises detalhadas dos sinistros:</strong><br>
            • <strong>Gravidade:</strong> Distribuição por severidade dos acidentes<br>
            • <strong>Tipo de Vítima:</strong> Análise por categoria de vítimas<br>
            • <strong>Comparação Faixas:</strong> Efetividade antes vs depois da implementação<br>
            • <strong>Mapa Geográfico:</strong> Localização espacial dos sinistros
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Tabs para organizar as visualizações (removido Timeline)
    tab1, tab2, tab3, tab4 = st.tabs([
        "🥧 Gravidade", 
        "👥 Tipo de Vítima", 
        "🔄 Comparação Faixas", 
        "🗺️ Mapa Geográfico"
    ])
    
    with tab1:
        create_sinistros_gravidade_chart(gdf_sinistros_filtrados)
    
    with tab2:
        create_sinistros_tipo_vitima_chart(gdf_sinistros_filtrados)
    
    with tab3:
        create_sinistros_faixas_comparison_chart(gdf_sinistros_filtrados, gdf_faixas_existentes, raio_selecionado)
    
    with tab4:
        create_sinistros_geographic_map(gdf_sinistros_filtrados)
    
    # Estatísticas extras com toggle
    st.markdown("---")
    st.subheader("📊 Estatísticas Extras")
    
    # Inicializar estado se não existir
    if 'show_extra_stats' not in st.session_state:
        st.session_state.show_extra_stats = False
    
    # Botões para controlar estatísticas extras
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if not st.session_state.show_extra_stats:
            if st.button("📊 Exibir", type="secondary", key="exibir_estatisticas_extras"):
                st.session_state.show_extra_stats = True
                st.rerun()
    
    with col2:
        if st.session_state.show_extra_stats:
            if st.button("❌ Fechar", type="secondary", key="fechar_estatisticas_extras"):
                st.session_state.show_extra_stats = False
                st.rerun()
    
    # Exibir estatísticas extras se ativadas
    if st.session_state.show_extra_stats:
        col1, col2 = st.columns(2)
        
        with col1:
            # Distribuição por mês
            if not gdf_sinistros_filtrados.empty:
                gdf_sinistros_filtrados['mes'] = gdf_sinistros_filtrados['data_acidente'].dt.month_name()
                mes_counts = gdf_sinistros_filtrados['mes'].value_counts()
                st.write("**Distribuição por Mês:**")
                st.dataframe(mes_counts.reset_index().rename(columns={'mes': 'Mês', 'count': 'Quantidade'}))
        
        with col2:
            # Distribuição por dia da semana
            if not gdf_sinistros_filtrados.empty:
                gdf_sinistros_filtrados['dia_semana'] = gdf_sinistros_filtrados['data_acidente'].dt.day_name()
                dia_counts = gdf_sinistros_filtrados['dia_semana'].value_counts()
                st.write("**Distribuição por Dia da Semana:**")
                st.dataframe(dia_counts.reset_index().rename(columns={'dia_semana': 'Dia da Semana', 'count': 'Quantidade'}))
    
    # Análise Ampla com toggle
    st.markdown("---")
    st.subheader("📈 Análise Ampla")
    
    # Inicializar estado se não existir
    if 'show_analise_ampla' not in st.session_state:
        st.session_state.show_analise_ampla = False
    
    # Botões para controlar análise ampla
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if not st.session_state.show_analise_ampla:
            if st.button("📈 Exibir", type="secondary", key="exibir_analise_ampla"):
                st.session_state.show_analise_ampla = True
                st.rerun()
    
    with col2:
        if st.session_state.show_analise_ampla:
            if st.button("❌ Fechar", type="secondary", key="fechar_analise_ampla"):
                st.session_state.show_analise_ampla = False
                st.rerun()
    
    # Exibir análise ampla se ativada
    if st.session_state.show_analise_ampla:
        # Obter cores baseadas no tema
        try:
            try:
                from app.core.theme_manager import get_info_box_styles
            except ImportError:
                from app.core.theme_manager import get_info_box_styles
            styles = get_info_box_styles()
            bg_color = styles['bg_color']
            text_color = styles['text_color']
        except Exception:
            # Fallback
            bg_color = '#f0f2f6'
            text_color = '#1f1f1f'
        
        # Texto explicativo
        st.markdown(f"""
        <div style="background-color: {bg_color}; padding: 15px; border-radius: 10px; margin-bottom: 20px;">
            <p style="margin: 0; color: {text_color}; font-size: 14px;">
                <strong>Informações sobre esta análise:</strong><br>
                • <strong>Período:</strong> Anos de 2019 a 2025<br>
                • <strong>Critério:</strong> Todos os sinistros com pelo menos uma motocicleta envolvida<br>
                • <strong>Observação:</strong> Os anos de 2015 a 2018 foram desconsiderados devido à baixa disponibilidade de dados nesse período<br>
                • <strong>Análise por Ano:</strong> Análise por ano com filtros e comparações, ano de 2025 não foi incluído nas comparações devido a menor disponibilidade de dados <br>
            </p>
        </div>
        """, unsafe_allow_html=True)
         
        # Criar gráficos interativos
        create_analise_ampla_charts()

def create_analise_ampla_charts():
    """
    Cria gráficos interativos para análise ampla dos sinistros com filtros de anos e análises de variação.
    """
    # Dados hardcoded para análise ampla
    dados_anos = {
        'Ano': [2019, 2020, 2021, 2022, 2023, 2024, 2025],
        'Acidentes': [13055, 11757, 13032, 13643, 14219, 14803, 4795]
    }
    
    df_anos = pd.DataFrame(dados_anos)
    
    # Criar tabs para separar as análises
    tab1, tab2 = st.tabs(["📅 Análise por Ano", "🗺️ Análise por Região"])
    
    with tab1:
        # Filtros interativos de anos (apenas para análise por ano)
        st.markdown("#### Filtros de Análise")
        
        # Seleção de anos disponíveis
        anos_disponiveis = df_anos['Ano'].tolist()
        anos_selecionados = st.multiselect(
            "📅 Selecione os anos para análise:",
            options=anos_disponiveis,
            default=anos_disponiveis,
            help="Selecione um ou mais anos para comparar"
        )
        
        if anos_selecionados:
            # Filtrar dados pelos anos selecionados
            df_filtrado = df_anos[df_anos['Ano'].isin(anos_selecionados)].copy()
            df_filtrado = df_filtrado.sort_values('Ano')
            
            # Criar dados para análise (excluindo 2025 apenas para comparação)
            df_analise = df_filtrado[df_filtrado['Ano'] != 2025].copy()
            
            # Gráficos interativos (incluindo 2025 para visualização)
            create_interactive_charts(df_filtrado)
            
            # Estatísticas resumidas (usa df_filtrado para total incluindo 2025, df_analise para comparação)
            if len(df_analise) > 0:
                create_summary_statistics(df_filtrado, df_analise, anos_selecionados)
            elif len(df_filtrado) > 0 and 2025 in anos_selecionados:
                # Se só 2025 está selecionado, mostrar apenas total
                create_summary_statistics(df_filtrado, df_filtrado, anos_selecionados)
            else:
                st.info("ℹ️ Selecione pelo menos um ano para análise estatística.")
        else:
            st.warning("⚠️ Selecione pelo menos um ano para análise.")
    
    with tab2:
        # Análise por região (sem filtros de ano)
        create_sinistros_por_regiao_chart()

def create_variation_analysis(df_filtrado, modo_analise):
    """
    Cria análise de variação entre períodos selecionados.
    """
    st.markdown("#### 📈 Análise de Variação")
    
    if modo_analise == "Variação entre Períodos":
        # Análise entre primeiro e último ano selecionado
        primeiro_ano = df_filtrado['Ano'].min()
        ultimo_ano = df_filtrado['Ano'].max()
        
        primeiro_acidentes = df_filtrado[df_filtrado['Ano'] == primeiro_ano]['Acidentes'].iloc[0]
        ultimo_acidentes = df_filtrado[df_filtrado['Ano'] == ultimo_ano]['Acidentes'].iloc[0]
        
        variacao_absoluta = ultimo_acidentes - primeiro_acidentes
        variacao_percentual = ((ultimo_acidentes - primeiro_acidentes) / primeiro_acidentes * 100) if primeiro_acidentes > 0 else 0
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                f"Acidentes {primeiro_ano}",
                f"{primeiro_acidentes:,}",
                delta=None
            )
        
        with col2:
            st.metric(
                f"Acidentes {ultimo_ano}",
                f"{ultimo_acidentes:,}",
                delta=f"{variacao_absoluta:+,}" if variacao_absoluta != 0 else "0"
            )
        
        with col3:
            st.metric(
                "Variação Absoluta",
                f"{variacao_absoluta:+,}",
                delta=f"{variacao_percentual:+.1f}%" if variacao_percentual != 0 else "0%"
            )
        
        with col4:
            st.metric(
                "Variação Percentual",
                f"{variacao_percentual:+.1f}%",
                delta="Melhoria" if variacao_absoluta < 0 else "Piora" if variacao_absoluta > 0 else "Estável"
            )
        
        # Interpretação da variação
        if variacao_absoluta < 0:
            st.success(f"✅ **Tendência Positiva**: Redução de {abs(variacao_absoluta):,} acidentes ({abs(variacao_percentual):.1f}%) entre {primeiro_ano} e {ultimo_ano}")
        elif variacao_absoluta > 0:
            st.error(f"⚠️ **Tendência Negativa**: Aumento de {variacao_absoluta:,} acidentes ({variacao_percentual:.1f}%) entre {primeiro_ano} e {ultimo_ano}")
        else:
            st.info(f"📊 **Tendência Estável**: Nenhuma variação entre {primeiro_ano} e {ultimo_ano}")
    

def create_interactive_charts(df_filtrado):
    """
    Cria gráfico de barras comparativo.
    """
    st.markdown("#### 📊 Visualização Interativas")
    
    # Gráfico de barras comparativo
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=df_filtrado['Ano'],
        y=df_filtrado['Acidentes'],
        marker_color='#2E86AB',  # Cor única para todas as barras
        text=df_filtrado['Acidentes'],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Acidentes: %{y:,}<extra></extra>'
    ))
    
    fig.update_layout(
        title="Comparação de Acidentes por Ano",
        xaxis_title="Ano",
        yaxis_title="Número de Acidentes",
        height=500,
        showlegend=False
    )
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    st.plotly_chart(fig, use_container_width=True)
    

def create_summary_statistics(df_filtrado_completo, df_analise, anos_selecionados):
    """
    Cria estatísticas resumidas comparando primeiro e último ano.
    
    Args:
        df_filtrado_completo: DataFrame com todos os anos selecionados (incluindo 2025)
        df_analise: DataFrame excluindo 2025 para comparação
        anos_selecionados: Lista de anos selecionados pelo usuário
    """
    st.markdown("#### 📊 Análise Comparativa")
    
    # Calcular total de sinistros usando todos os anos selecionados (incluindo 2025)
    total_sinistros = df_filtrado_completo['Acidentes'].sum()
    primeiro_ano_filtrado = df_filtrado_completo['Ano'].min()
    ultimo_ano_filtrado = df_filtrado_completo['Ano'].max()
    
    # Para comparação, usar apenas df_analise (sem 2025)
    if len(df_analise) >= 2:
        # Análise entre primeiro e último ano (excluindo 2025 da comparação)
        primeiro_ano = df_analise['Ano'].min()
        ultimo_ano = df_analise['Ano'].max()
        
        primeiro_acidentes = df_analise[df_analise['Ano'] == primeiro_ano]['Acidentes'].iloc[0]
        ultimo_acidentes = df_analise[df_analise['Ano'] == ultimo_ano]['Acidentes'].iloc[0]
        
        variacao_absoluta = ultimo_acidentes - primeiro_acidentes
        variacao_percentual = ((ultimo_acidentes - primeiro_acidentes) / primeiro_acidentes * 100) if primeiro_acidentes > 0 else 0
        
        # Determinar cores apenas para porcentagem e status
        cor_percentual = "#000000"  # Preto normal
        cor_status = "#000000"  # Preto normal
        
        if variacao_absoluta > 0:
            cor_percentual = "#FF4444"  # Vermelho para piora
            cor_status = "#FF4444"  # Vermelho para piora
        elif variacao_absoluta < 0:
            cor_percentual = "#44AA44"  # Verde para melhoria
            cor_status = "#44AA44"  # Verde para melhoria
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.markdown(f"**Acidentes {primeiro_ano}**")
            st.markdown(f"<h3>{primeiro_acidentes:,}</h3>", unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"**Acidentes {ultimo_ano}**")
            st.markdown(f"<h3>{ultimo_acidentes:,}</h3>", unsafe_allow_html=True)
            if variacao_absoluta != 0:
                st.markdown(f"<p>{variacao_absoluta:+,}</p>", unsafe_allow_html=True)
        
        with col3:
            st.markdown("**Variação Absoluta**")
            st.markdown(f"<h3>{variacao_absoluta:+,}</h3>", unsafe_allow_html=True)
            st.markdown(f"<p>{variacao_percentual:+.1f}%</p>", unsafe_allow_html=True)
        
        with col4:
            st.markdown("**Variação Percentual**")
            st.markdown(f"<h3 style='color: {cor_percentual};'>{variacao_percentual:+.1f}%</h3>", unsafe_allow_html=True)
            if variacao_absoluta > 0:
                st.markdown(f"<p style='color: {cor_status}; font-weight: bold;'>Piora</p>", unsafe_allow_html=True)
            elif variacao_absoluta < 0:
                st.markdown(f"<p style='color: {cor_status}; font-weight: bold;'>Melhoria</p>", unsafe_allow_html=True)
            else:
                st.markdown("<p style='color: #666666; font-weight: bold;'>Estável</p>", unsafe_allow_html=True)
        
        with col5:
            st.markdown("**Total de Sinistros**")
            st.markdown(f"<h3>{total_sinistros:,}</h3>", unsafe_allow_html=True)
            # Mostrar período baseado nos anos filtrados
            if primeiro_ano_filtrado == ultimo_ano_filtrado:
                periodo = str(primeiro_ano_filtrado)
            else:
                periodo = f"{primeiro_ano_filtrado}-{ultimo_ano_filtrado}"
            st.markdown(f"<p>Período: {periodo}</p>", unsafe_allow_html=True)
        
        # Interpretação da variação com cores
        if variacao_absoluta < 0:
            st.success(f"✅ **Tendência Positiva**: Redução de {abs(variacao_absoluta):,} acidentes ({abs(variacao_percentual):.1f}%) entre {primeiro_ano} e {ultimo_ano}")
        elif variacao_absoluta > 0:
            st.error(f"⚠️ **Tendência Negativa**: Aumento de {variacao_absoluta:,} acidentes ({variacao_percentual:.1f}%) entre {primeiro_ano} e {ultimo_ano}")
        else:
            st.info(f"📊 **Tendência Estável**: Nenhuma variação entre {primeiro_ano} e {ultimo_ano}")
    elif len(df_analise) == 1 or len(df_filtrado_completo) == 1:
        # Apenas um ano selecionado ou apenas 2025
        ano = df_filtrado_completo['Ano'].iloc[0]
        acidentes = df_filtrado_completo['Acidentes'].iloc[0]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Acidentes {ano}**")
            st.markdown(f"<h3>{acidentes:,}</h3>", unsafe_allow_html=True)
        
        with col2:
            st.markdown("**Total de Sinistros**")
            st.markdown(f"<h3>{total_sinistros:,}</h3>", unsafe_allow_html=True)
            st.markdown(f"<p>Período: {ano}</p>", unsafe_allow_html=True)
        
        st.info("ℹ️ Selecione pelo menos 2 anos (excluindo 2025) para análise comparativa.")
    else:
        st.info("ℹ️ Selecione pelo menos 2 anos para análise comparativa.")

def create_sinistros_por_ano_chart():
    """
    Cria gráfico interativo de sinistros por ano baseado nos dados da imagem.
    """
    import plotly.graph_objects as go
    
    # Dados baseados na imagem fornecida
    anos = [2019, 2020, 2021, 2022, 2023, 2024, 2025]
    acidentes = [13055, 11757, 13032, 13643, 14219, 14803, 4795]
    
    # Criar gráfico de barras
    fig = go.Figure()
    
    # Adicionar barras
    fig.add_trace(go.Bar(
        x=anos,
        y=acidentes,
        marker_color='#3498DB',
        text=acidentes,
        textposition='auto',
        hovertemplate='<b>Ano:</b> %{x}<br><b>Acidentes:</b> %{y:,}<extra></extra>'
    ))
    
    # Configurar layout
    fig.update_layout(
        title='Quantidade de Acidentes por Ano - São Paulo (2019-2025)',
        xaxis_title='Ano',
        yaxis_title='Quantidade de Acidentes',
        height=500,
        showlegend=False,
        xaxis=dict(tickmode='linear', dtick=1)
    )
    
    # Aplicar tema
    fig = _apply_theme_to_figure(fig)
    
    # Adicionar anotação com total
    total_acidentes = sum(acidentes)
    
    st.plotly_chart(fig, width='stretch')
    
    # Nota sobre 2025 abaixo do gráfico
    st.markdown("* Dados de 2025 registrados apenas até maio")
    
    # Mostrar apenas total de acidentes
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total de Acidentes", f"{total_acidentes:,}")
    with col2:
        st.metric("Período Analisado", "2019-2025*")


def create_sinistros_por_regiao_chart():
    """
    Cria análises visuais completas de sinistros por região com múltiplas visualizações e métricas.
    """
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    
    # Dados baseados na imagem fornecida
    regioes = ['Centro', 'Oeste', 'Sul', 'Leste', 'Norte']
    acidentes = [5818, 13298, 30567, 23053, 13272]
    taxas = [137.4, 129.1, 76.6, 61.7, 60.1]
    populacoes = [424000, 1029000, 3990000, 3735000, 2205000]  # População estimada por região
    
    # Calcular métricas adicionais
    total_acidentes = sum(acidentes)
    total_populacao = sum(populacoes)
    taxa_geral = (total_acidentes / total_populacao) * 10000
    
    # 1. GRÁFICO COMPARATIVO: Acidentes vs População
    st.markdown("#### 📈 Comparação: Acidentes vs População por Região")
    
    fig1 = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Número de Acidentes', 'População (milhões)'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Gráfico de acidentes
    fig1.add_trace(
        go.Bar(x=regioes, y=acidentes, name='Acidentes', marker_color='#FF6B6B'),
        row=1, col=1
    )
    
    # Gráfico de população (em milhões)
    populacao_milhoes = [p/1000000 for p in populacoes]
    fig1.add_trace(
        go.Bar(x=regioes, y=populacao_milhoes, name='População (milhões)', marker_color='#4ECDC4'),
        row=1, col=2
    )
    
    fig1.update_layout(
        title='Comparação: Acidentes vs População por Região',
        height=400,
        showlegend=False
    )
    
    fig1.update_xaxes(title_text="Região", row=1, col=1)
    fig1.update_xaxes(title_text="Região", row=1, col=2)
    fig1.update_yaxes(title_text="Número de Acidentes", row=1, col=1)
    fig1.update_yaxes(title_text="População (milhões)", row=1, col=2)
    
    # Aplicar tema
    fig1 = _apply_theme_to_figure(fig1)
    
    st.plotly_chart(fig1, width='stretch')
    
    # 2. GRÁFICO PRINCIPAL: Taxa por 10k habitantes
    st.markdown("#### 📊 Taxa de Acidentes por 10.000 Habitantes")
    
    fig2 = go.Figure()
    
    # Cor única para todas as barras
    fig2.add_trace(go.Bar(
        x=regioes,
        y=taxas,
        marker_color='#2E86AB',  # Cor única azul
        text=[f'{taxa:.1f} por 10k<br>({acidente:,} acidentes)' for taxa, acidente in zip(taxas, acidentes)],
        textposition='auto',
        hovertemplate='<b>Região:</b> %{x}<br><b>Taxa:</b> %{y} por 10k<br><b>Acidentes:</b> %{customdata}<extra></extra>',
        customdata=acidentes
    ))
    
    fig2.update_layout(
        title='Taxa de Acidentes por 10.000 Habitantes por Região - São Paulo',
        xaxis_title='Região',
        yaxis_title='Acidentes por 10.000 habitantes',
        height=500,
        showlegend=False,
        xaxis=dict(tickangle=-45)
    )
    
    # Aplicar tema
    fig2 = _apply_theme_to_figure(fig2)
    
    st.plotly_chart(fig2, width='stretch')
    
    # 3. MÉTRICAS RESUMIDAS
    st.markdown("#### 📊 Estatísticas Resumidas")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total de Acidentes", f"{total_acidentes:,}")
    
    with col2:
        st.metric("Total de População", f"{total_populacao:,}")
    
    with col3:
        st.metric("Taxa Geral", f"{taxa_geral:.1f} por 10k")
    
    with col4:
        # Região com maior taxa
        regiao_maior_taxa = regioes[taxas.index(max(taxas))]
        st.metric("Maior Taxa", f"{regiao_maior_taxa}")
    
    # 6. ANÁLISE COMPARATIVA
    st.markdown("#### 🔍 Análise Comparativa")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📈 Região com Maior Taxa:**")
        idx_maior = taxas.index(max(taxas))
        st.info(f"**{regioes[idx_maior]}**: {max(taxas):.1f} acidentes por 10k habitantes ({acidentes[idx_maior]:,} acidentes)")
        
        st.markdown("**📉 Região com Menor Taxa:**")
        idx_menor = taxas.index(min(taxas))
        st.success(f"**{regioes[idx_menor]}**: {min(taxas):.1f} acidentes por 10k habitantes ({acidentes[idx_menor]:,} acidentes)")
    
    with col2:
        st.markdown("**📊 Diferença entre Maior e Menor:**")
        diferenca_taxa = max(taxas) - min(taxas)
        diferenca_acidentes = max(acidentes) - min(acidentes)
        st.warning(f"**Diferença de Taxa**: {diferenca_taxa:.1f} pontos por 10k")
        st.warning(f"**Diferença de Acidentes**: {diferenca_acidentes:,} acidentes")
        
        # Calcular proporção
        proporcao = max(taxas) / min(taxas)
        st.info(f"**Proporção**: A região com maior taxa tem {proporcao:.1f}x mais acidentes por habitante")
    
    # 7. INSIGHTS E RECOMENDAÇÕES
    st.markdown("#### 💡 Insights e Recomendações")
    
    # Identificar padrões
    regiao_centro_idx = regioes.index('Centro')
    regiao_sul_idx = regioes.index('Sul')
    
    insights = []
    
    if taxas[regiao_centro_idx] > 100:
        insights.append("🏙️ **Centro**: Alta concentração de acidentes por habitante - possível necessidade de medidas específicas")
    
    if acidentes[regiao_sul_idx] == max(acidentes):
        insights.append("🌆 **Sul**: Maior número absoluto de acidentes - região com maior população e maior volume de acidentes")
    
    if max(taxas) / min(taxas) > 2:
        insights.append("⚠️ **Desigualdade Regional**: Grande diferença entre regiões - políticas específicas podem ser necessárias")
    
    for insight in insights:
        st.markdown(insight)

def create_comparative_map(gdf_sinistros, gdf_faixas_existentes, raio_selecionado="30m"):
    """
    Cria um mapa comparativo interativo das faixas azuis com cores baseadas na evolução dos sinistros.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros filtrados
        gdf_faixas_existentes: GeoDataFrame com faixas existentes
        raio_selecionado: Raio de atribuição selecionado (10m, 30m, 50m)
    """
    if gdf_sinistros.empty or gdf_faixas_existentes.empty:
        st.info("Não há dados suficientes para criar o mapa comparativo.")
        return
    
    try:
        # Calcular estatísticas comparativas por faixa
        stats_comparativas = _calculate_comparative_stats(gdf_sinistros, gdf_faixas_existentes, raio_selecionado)
        
        # Centro de São Paulo para melhor visualização de todas as faixas
        lat_center = -23.7455  # Latitude do centro de São Paulo (mais preciso)
        lon_center = -46.6333  # Longitude do centro de São Paulo (mais preciso)
        
        # Criar mapa base
        mapa = folium.Map(
            location=[lat_center, lon_center],
            zoom_start=11,
            tiles='OpenStreetMap'
        )
        
        # Adicionar faixas coloridas por evolução
        _add_colored_faixas_to_map(mapa, gdf_faixas_existentes, stats_comparativas)
        
        # Adicionar legenda
        _add_comparative_legend(mapa, raio_selecionado)
        
        # Adicionar controles
        _add_map_controls(mapa)
        
        # Adicionar informações estatísticas
        _add_comparative_statistics(mapa, stats_comparativas, raio_selecionado)
        
        # Exibir mapa
        _display_map(mapa)
        
    except Exception as e:
        st.error(f"Erro ao criar mapa comparativo: {str(e)}")

def _calculate_comparative_stats(gdf_sinistros, gdf_faixas_existentes, raio_selecionado):
    """Calcula estatísticas comparativas por faixa"""
    # Separar períodos
    sinistros_antes = gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'ANTES']
    sinistros_depois = gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'DEPOIS']
    
    # Agrupar por faixa e contar sinistros ANTES
    stats_antes = sinistros_antes.groupby('nome_faixa_azul', observed=False).agg({
        'id_sinistro': 'count',
        'vitimas_fatais': 'sum',
        'vitimas_graves': 'sum',
        'vitimas_leves': 'sum',
        'vitimas_nao_disponivel': 'sum'
    }).reset_index()
    
    stats_antes.columns = ['nome_faixa', 'acidentes_antes', 'vitimas_fatais_antes', 
                          'vitimas_graves_antes', 'vitimas_leves_antes', 'vitimas_nao_disponivel_antes']
    
    # Agrupar por faixa e contar sinistros DEPOIS
    stats_depois = sinistros_depois.groupby('nome_faixa_azul', observed=False).agg({
        'id_sinistro': 'count',
        'vitimas_fatais': 'sum',
        'vitimas_graves': 'sum',
        'vitimas_leves': 'sum',
        'vitimas_nao_disponivel': 'sum'
    }).reset_index()
    
    stats_depois.columns = ['nome_faixa', 'acidentes_depois', 'vitimas_fatais_depois', 
                           'vitimas_graves_depois', 'vitimas_leves_depois', 'vitimas_nao_disponivel_depois']
    
    # Criar lista de todas as faixas existentes
    todas_faixas = gdf_faixas_existentes['Principal Base'].unique()
    
    # Criar DataFrame com todas as faixas
    todas_faixas_df = pd.DataFrame({'nome_faixa': todas_faixas})
    
    # Fazer merge das estatísticas com todas as faixas
    stats_comparativas = pd.merge(todas_faixas_df, stats_antes, on='nome_faixa', how='left')
    stats_comparativas = pd.merge(stats_comparativas, stats_depois, on='nome_faixa', how='left')
    
    # Preencher valores NaN com 0
    stats_comparativas = stats_comparativas.fillna(0)
    
    # Calcular variações
    stats_comparativas['variacao_absoluta'] = (
        stats_comparativas['acidentes_depois'] - 
        stats_comparativas['acidentes_antes']
    )
    
    # Calcular variação percentual
    def calcular_variacao_percentual(antes, depois):
        if antes == 0:
            return 100 if depois > 0 else 0
        return ((depois - antes) / antes) * 100
    
    stats_comparativas['variacao_percentual'] = stats_comparativas.apply(
        lambda row: calcular_variacao_percentual(row['acidentes_antes'], row['acidentes_depois']), 
        axis=1
    )
    
    # Classificar evolução
    def classificar_evolucao(variacao_absoluta, variacao_percentual):
        if variacao_absoluta < 0:
            return "Diminuição"
        elif variacao_absoluta > 0:
            return "Aumento"
        else:
            return "Neutro"
    
    stats_comparativas['evolucao'] = stats_comparativas.apply(
        lambda row: classificar_evolucao(row['variacao_absoluta'], row['variacao_percentual']), 
        axis=1
    )
    
    # Calcular totais de vítimas
    stats_comparativas['total_vitimas_antes'] = (
        stats_comparativas['vitimas_fatais_antes'] + 
        stats_comparativas['vitimas_graves_antes'] + 
        stats_comparativas['vitimas_leves_antes'] + 
        stats_comparativas['vitimas_nao_disponivel_antes']
    )
    
    stats_comparativas['total_vitimas_depois'] = (
        stats_comparativas['vitimas_fatais_depois'] + 
        stats_comparativas['vitimas_graves_depois'] + 
        stats_comparativas['vitimas_leves_depois'] + 
        stats_comparativas['vitimas_nao_disponivel_depois']
    )
    
    return stats_comparativas

def _add_colored_faixas_to_map(mapa, gdf_faixas_existentes, stats_comparativas):
    """Adiciona faixas coloridas por evolução dos sinistros"""
    grupo_faixas = folium.FeatureGroup(name="🛣️ Faixas Azuis (Evolução)", show=True)
    
    for idx, faixa_shapefile in gdf_faixas_existentes.iterrows():
        nome_faixa = faixa_shapefile.get('Principal Base', f'Faixa {idx}')
        
        # Buscar estatísticas da faixa
        stats_faixa = stats_comparativas[
            stats_comparativas['nome_faixa'] == nome_faixa
        ]
        
        if len(stats_faixa) > 0:
            stats = stats_faixa.iloc[0]
            evolucao = stats['evolucao']
            acidentes_antes = int(stats['acidentes_antes'])
            acidentes_depois = int(stats['acidentes_depois'])
            variacao_absoluta = int(stats['variacao_absoluta'])
            variacao_percentual = round(stats['variacao_percentual'], 1)
            
            # Obter cor baseada na evolução
            cor = _get_evolution_color(evolucao)
            
            # Criar popup com informações detalhadas
            popup_text = f"""
            <div style="font-family: Arial; width: 280px;">
                <h4 style="color: {cor}; margin: 0 0 10px 0;">{nome_faixa}</h4>
                <p style="margin: 5px 0;"><strong>Evolução:</strong> {evolucao}</p>
                <hr style="margin: 8px 0;">
                <p style="margin: 5px 0;"><strong>Acidentes ANTES:</strong> {acidentes_antes}</p>
                <p style="margin: 5px 0;"><strong>Acidentes DEPOIS:</strong> {acidentes_depois}</p>
                <p style="margin: 5px 0;"><strong>Variação Absoluta:</strong> {variacao_absoluta:+d}</p>
                <p style="margin: 5px 0;"><strong>Variação Percentual:</strong> {variacao_percentual:+.1f}%</p>
                <hr style="margin: 8px 0;">
                <p style="margin: 5px 0;"><strong>Total Vítimas ANTES:</strong> {int(stats['total_vitimas_antes'])}</p>
                <p style="margin: 5px 0;"><strong>Total Vítimas DEPOIS:</strong> {int(stats['total_vitimas_depois'])}</p>
            </div>
            """
        else:
            # Faixa sem dados
            cor = '#9E9E9E'  # Cinza
            evolucao = "Sem dados"
            
            popup_text = f"""
            <div style="font-family: Arial; width: 250px;">
                <h4 style="color: #666; margin: 0 0 10px 0;">{nome_faixa}</h4>
                <p style="margin: 5px 0;"><strong>Evolução:</strong> Sem dados</p>
            </div>
            """
        
        # Adicionar geometria da faixa
        if faixa_shapefile.geometry.geom_type == 'LineString':
            coords = [[point[1], point[0]] for point in faixa_shapefile.geometry.coords]
            folium.PolyLine(
                coords,
                color=cor,
                weight=6,
                opacity=0.8,
                popup=folium.Popup(popup_text, max_width=350)
            ).add_to(grupo_faixas)
    
    grupo_faixas.add_to(mapa)

def _get_evolution_color(evolucao):
    """Retorna a cor baseada na evolução dos sinistros"""
    cores = {
        'Diminuição': '#4CAF50',  # Verde
        'Neutro': '#FF9800',      # Laranja
        'Aumento': '#F44336'      # Vermelho
    }
    return cores.get(evolucao, '#9E9E9E')  # Cinza como padrão

def _add_comparative_legend(mapa, raio_selecionado):
    """Adiciona legenda explicando as cores de evolução"""
    # Criar texto da legenda
    legenda_html = f"""
    <div style="position: fixed; 
                bottom: 50px; 
                left: 50px; 
                width: 220px; 
                background-color: white; 
                border: 2px solid #ccc; 
                border-radius: 5px; 
                padding: 10px; 
                font-family: Arial; 
                font-size: 12px; 
                z-index: 1000;
                box-shadow: 0 0 10px rgba(0,0,0,0.3);">
        <h4 style="margin: 0 0 10px 0; color: #333;">📊 Evolução dos Acidentes ({raio_selecionado})</h4>
    """
    
    # Adicionar cores de evolução
    evolucoes = [
        ('Diminuição', '#4CAF50'),
        ('Neutro', '#FF9800'),
        ('Aumento', '#F44336')
    ]
    
    for evolucao, cor in evolucoes:
        legenda_html += f"""
        <div style="margin: 5px 0;">
            <span style="display: inline-block; width: 20px; height: 15px; background-color: {cor}; border: 1px solid #333; margin-right: 8px;"></span>
            <span>{evolucao}</span>
        </div>
        """
    
    legenda_html += """
        <hr style="margin: 10px 0;">
        <p style="margin: 5px 0; font-size: 10px; color: #666;">
            🛣️ Comparação ANTES vs DEPOIS da implementação
        </p>
    </div>
    """
    
    # Adicionar ao mapa
    mapa.get_root().html.add_child(folium.Element(legenda_html))

def _add_map_controls(mapa):
    """Adiciona controles ao mapa"""
    # Adicionar controle de camadas posicionado à esquerda
    layer_control = folium.LayerControl(collapsed=False)
    
    # CSS personalizado para posicionar o controle à esquerda
    layer_control_css = """
    <style>
    .leaflet-control-layers {
        position: fixed !important;
        top: 10px !important;
        left: 10px !important;
        right: auto !important;
        z-index: 1000 !important;
    }
    .leaflet-control-layers-toggle {
        background-color: white !important;
        border: 2px solid #ccc !important;
        border-radius: 5px !important;
        box-shadow: 0 0 10px rgba(0,0,0,0.3) !important;
    }
    </style>
    """
    mapa.get_root().html.add_child(folium.Element(layer_control_css))
    
    layer_control.add_to(mapa)
    
    # Adicionar plugin de medição
    plugins.MeasureControl().add_to(mapa)

def _add_comparative_statistics(mapa, stats_comparativas, raio_selecionado):
    """Adiciona informações estatísticas ao mapa"""
    total_antes = stats_comparativas['acidentes_antes'].sum()
    total_depois = stats_comparativas['acidentes_depois'].sum()
    variacao_total = total_depois - total_antes
    variacao_percentual_total = ((total_depois - total_antes) / total_antes * 100) if total_antes > 0 else 0
    
    evolucao_counts = stats_comparativas['evolucao'].value_counts()
    
    stats_text = f"""
    <div style="position: fixed; 
                top: 10px; 
                right: 10px; 
                width: 320px; 
                height: 280px; 
                background-color: white; 
                border: 2px solid #ccc; 
                border-radius: 5px; 
                padding: 15px; 
                font-family: Arial; 
                font-size: 12px; 
                z-index: 1000;
                box-shadow: 0 0 10px rgba(0,0,0,0.3);
                overflow-y: auto;">
        <h4 style="margin: 0 0 15px 0; color: #333;">📊 Estatísticas Comparativas ({raio_selecionado})</h4>
        <p style="margin: 8px 0;"><strong>Total ANTES:</strong> {int(total_antes)}</p>
        <p style="margin: 8px 0;"><strong>Total DEPOIS:</strong> {int(total_depois)}</p>
        <p style="margin: 8px 0;"><strong>Variação Total:</strong> {int(variacao_total):+d}</p>
        <p style="margin: 8px 0;"><strong>Variação %:</strong> {variacao_percentual_total:+.1f}%</p>
        <hr style="margin: 12px 0;">
        <p style="margin: 8px 0;"><strong>Distribuição por Evolução:</strong></p>
        <p style="margin: 5px 0; font-size: 11px;">🟢 Diminuição: {evolucao_counts.get('Diminuição', 0)} faixas</p>
        <p style="margin: 5px 0; font-size: 11px;">🟠 Neutro: {evolucao_counts.get('Neutro', 0)} faixas</p>
        <p style="margin: 5px 0; font-size: 11px;">🔴 Aumento: {evolucao_counts.get('Aumento', 0)} faixas</p>
    </div>
    """
    
    # Adicionar ao mapa
    mapa.get_root().html.add_child(folium.Element(stats_text))

def _display_map(mapa):
    """Exibe o mapa no Streamlit"""
    try:
        # Obter o HTML do mapa diretamente
        mapa_html = mapa._repr_html_()
        
        # Exibir mapa
        st.components.v1.html(mapa_html, height=600)
        
    except Exception as e:
        # Fallback: usar arquivo temporário com nome único
        temp_filename = f"mapa_{uuid.uuid4().hex}.html"
        temp_path = os.path.join(tempfile.gettempdir(), temp_filename)
        
        try:
            # Salvar mapa
            mapa.save(temp_path)
            
            # Ler conteúdo
            with open(temp_path, 'r', encoding='utf-8') as f:
                mapa_html = f.read()
            
            # Exibir mapa
            st.components.v1.html(mapa_html, height=600)
            
        except Exception as e2:
            st.error(f"Erro ao criar mapa: {str(e2)}")
        finally:
            # Limpar arquivo temporário
            if os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except OSError:
                    pass
