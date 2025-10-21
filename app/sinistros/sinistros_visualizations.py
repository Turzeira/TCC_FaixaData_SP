import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import geopandas as gpd

def create_sinistros_timeline_chart(gdf_sinistros):
    """
    Cria um gráfico de linha temporal dos sinistros.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o gráfico temporal.")
        return
    
    # Agrupar por mês e período relativo
    gdf_sinistros['ano_mes'] = gdf_sinistros['data_acidente'].dt.to_period('M')
    timeline_data = gdf_sinistros.groupby(['ano_mes', 'periodo_relativo']).size().reset_index(name='quantidade')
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
    
    st.plotly_chart(fig, width='stretch')

def create_sinistros_gravidade_chart(gdf_sinistros):
    """
    Cria um gráfico de pizza da distribuição por gravidade.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o gráfico de gravidade.")
        return
    
    # Contar por gravidade
    gravidade_counts = gdf_sinistros['gravidade'].value_counts()
    
    # Criar o gráfico de pizza
    fig = px.pie(
        values=gravidade_counts.values,
        names=gravidade_counts.index,
        title='Distribuição por Gravidade dos Acidentes',
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    
    st.plotly_chart(fig, width='stretch')

def create_sinistros_tipo_vitima_chart(gdf_sinistros):
    """
    Cria um gráfico de barras do tipo de vítima.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o gráfico de tipo de vítima.")
        return
    
    # Contar por tipo de vítima
    tipo_vitima_counts = gdf_sinistros['tipo_vitima'].value_counts()
    
    # Criar o gráfico de barras
    fig = px.bar(
        x=tipo_vitima_counts.index,
        y=tipo_vitima_counts.values,
        title='Distribuição por Tipo de Vítima',
        labels={'x': 'Tipo de Vítima', 'y': 'Número de Sinistros'},
        color=tipo_vitima_counts.values,
        color_continuous_scale='Blues'
    )
    
    fig.update_layout(
        xaxis_title="Tipo de Vítima",
        yaxis_title="Número de Sinistros",
        height=400,
        showlegend=False
    )
    
    st.plotly_chart(fig, width='stretch')

def create_sinistros_faixas_comparison_chart(gdf_sinistros):
    """
    Cria um gráfico de comparação entre antes e depois por faixa.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o gráfico de comparação.")
        return
    
    # Agrupar por faixa e período
    comparison_data = gdf_sinistros.groupby(['nome_faixa_azul', 'periodo_relativo']).size().reset_index(name='quantidade')
    
    # Pivotar para ter antes e depois como colunas
    pivot_data = comparison_data.pivot(index='nome_faixa_azul', columns='periodo_relativo', values='quantidade').fillna(0)
    
    if 'ANTES' not in pivot_data.columns:
        pivot_data['ANTES'] = 0
    if 'DEPOIS' not in pivot_data.columns:
        pivot_data['DEPOIS'] = 0
    
    # Calcular redução percentual com tratamento de casos especiais
    def calculate_percentage_change(antes, depois):
        """
        Calcula a variação percentual com tratamento de casos especiais.
        
        Casos especiais:
        - Se antes = 0 e depois > 0: aumento baseado no valor absoluto
        - Se antes > 0 e depois = 0: redução de 100%
        - Se antes = 0 e depois = 0: variação de 0%
        """
        if antes == 0 and depois > 0:
            # Quando não havia sinistros antes, o aumento é baseado no valor absoluto
            # Exemplo: antes=0, depois=2 → aumento de 200% (dobrou)
            return depois * 100.0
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
    
    st.plotly_chart(fig, width='stretch')
    
    # Mostrar tabela com redução percentual melhorada
    if not pivot_data.empty:
        st.subheader("📊 Análise de Variação Percentual por Faixa")
        
        # Preparar dados para exibição
        reducao_df = pivot_data[['ANTES', 'DEPOIS', 'reducao_percentual']].copy()
        reducao_df['reducao_percentual'] = reducao_df['reducao_percentual'].round(1)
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
            'reducao_percentual': 'Variação (%)'
        })
        
        # Reordenar colunas - removendo a coluna duplicada de variação
        reducao_df_display = reducao_df_display[['Antes da Implementação', 'Depois da Implementação', 'Variação']]
        
        st.dataframe(reducao_df_display, width='stretch')
        
        # Estatísticas resumidas melhoradas
        st.subheader("📊 Resumo das Variações")
        
        # Calcular estatísticas por categoria
        faixas_com_reducao = len(reducao_df[reducao_df['reducao_percentual'] > 0])
        faixas_com_aumento = len(reducao_df[reducao_df['reducao_percentual'] < 0])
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
        
        # Métricas adicionais
        col4, col5 = st.columns(2)
        
        with col4:
            reducao_media = reducao_df['reducao_percentual'].mean()
            st.metric("Variação Média", f"{reducao_media:.1f}%")
        
        with col5:
            maior_reducao = reducao_df['reducao_percentual'].max()
            st.metric("Maior Redução", f"{maior_reducao:.1f}%")
        
        # Top 5 com maior redução
        st.subheader("🏆 Top 5 - Maior Redução")
        top_reducao = reducao_df.nlargest(5, 'reducao_percentual')[['ANTES', 'DEPOIS', 'Variação']]
        if not top_reducao.empty:
            # Renomear colunas para exibição
            top_reducao_display = top_reducao.rename(columns={
                'ANTES': 'Antes da Implementação',
                'DEPOIS': 'Depois da Implementação'
            })
            st.dataframe(top_reducao_display, width='stretch')
        else:
            st.info("Não há dados suficientes para exibir o ranking.")
        
        # Top 5 com menor redução (maior aumento)
        st.subheader("📈 Top 5 - Maior Aumento")
        top_aumento = reducao_df.nsmallest(5, 'reducao_percentual')[['ANTES', 'DEPOIS', 'Variação']]
        if not top_aumento.empty:
            # Renomear colunas para exibição
            top_aumento_display = top_aumento.rename(columns={
                'ANTES': 'Antes da Implementação',
                'DEPOIS': 'Depois da Implementação'
            })
            st.dataframe(top_aumento_display, width='stretch')
        else:
            st.info("Não há dados suficientes para exibir o ranking.")

def create_sinistros_heatmap(gdf_sinistros):
    """
    Cria um mapa de calor dos sinistros por faixa e mês.
    """
    if gdf_sinistros.empty:
        st.info("Não há dados suficientes para criar o mapa de calor.")
        return
    
    # Preparar dados para o mapa de calor
    gdf_sinistros['ano_mes'] = gdf_sinistros['data_acidente'].dt.to_period('M')
    heatmap_data = gdf_sinistros.groupby(['nome_faixa_azul', 'ano_mes']).size().reset_index(name='quantidade')
    heatmap_data['ano_mes'] = heatmap_data['ano_mes'].astype(str)
    
    # Pivotar os dados
    pivot_heatmap = heatmap_data.pivot(index='nome_faixa_azul', columns='ano_mes', values='quantidade').fillna(0)
    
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
    
    fig.update_layout(
        mapbox_style="open-street-map",  # Estilo que não requer token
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
    
    st.plotly_chart(fig, width='stretch')

def display_sinistros_analytics(gdf_sinistros_filtrados, raio_selecionado):
    """
    Exibe todas as análises e visualizações dos sinistros.
    """
    if gdf_sinistros_filtrados.empty:
        st.info("Não há dados de sinistros para análise.")
        return
    
    st.header(f"📊 Análise de Sinistros - Raio {raio_selecionado}")
    
    # Resumo dos sinistros (função do módulo de sinistros)
    from .sinistros_filters import display_sinistros_summary
    display_sinistros_summary(gdf_sinistros_filtrados, raio_selecionado)
    
    # Título explicativo para as análises detalhadas
    st.markdown("---")
    st.subheader("📈 Análises Detalhadas")
    st.markdown("""
    <div style="background-color: #f0f2f6; padding: 15px; border-radius: 10px; margin-bottom: 20px;">
        <p style="margin: 0; color: #333; font-size: 14px;">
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
        create_sinistros_faixas_comparison_chart(gdf_sinistros_filtrados)
    
    with tab4:
        create_sinistros_geographic_map(gdf_sinistros_filtrados)
    
    # Estatísticas adicionais
    st.markdown("---")
    st.subheader("📋 Estatísticas Detalhadas")
    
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
