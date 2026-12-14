import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import io

def export_sinistros_to_csv(gdf_sinistros, raio_selecionado=None, filtros_aplicados=False):
    """
    Exporta os dados de sinistros para CSV.
    
    Args:
        gdf_sinistros: GeoDataFrame com os dados de sinistros
        raio_selecionado: Raio de atribuição selecionado
        filtros_aplicados: Se há filtros aplicados ou não
    
    Returns:
        bytes: Dados do CSV em bytes
    """
    # Criar uma cópia dos dados para exportação
    df_export = gdf_sinistros.copy()
    
    # Converter geometria para lat/lng se existir
    if 'geometry' in df_export.columns:
        df_export['latitude'] = df_export.geometry.y
        df_export['longitude'] = df_export.geometry.x
        df_export = df_export.drop('geometry', axis=1)
    
    # Converter para CSV
    csv_buffer = io.StringIO()
    df_export.to_csv(csv_buffer, index=False, encoding='utf-8')
    csv_data = csv_buffer.getvalue()
    
    return csv_data.encode('utf-8')

def get_filtered_data_by_faixas(gdf_sinistros, faixas_selecionadas):
    """
    Filtra os dados de sinistros baseado nas faixas selecionadas.
    Retorna os dados filtrados para uso nos filtros dinâmicos.
    
    Esta função é fundamental para implementar filtros interdependentes:
    - Quando o usuário seleciona faixas azuis específicas
    - Os filtros subsequentes (gravidade, tipo de vítima, tipo de análise)
    - São atualizados automaticamente para mostrar apenas opções válidas
    
    Exemplo:
        Se o usuário seleciona "Av. Braz Leme", apenas as gravidades,
        tipos de vítima e tipos de análise que existem para essa faixa
        serão exibidos nos filtros.
    """
    if not faixas_selecionadas or gdf_sinistros.empty:
        return gdf_sinistros
    
    return gdf_sinistros[gdf_sinistros['nome_faixa_azul'].isin(faixas_selecionadas)]

def setup_sinistros_filters(sinistros_data, faixas_existentes):
    """
    Configura e renderiza os filtros específicos para análise de sinistros com nova estrutura.
    Implementa filtros dinâmicos e interdependentes.
    """
    st.subheader("🚨 Filtros - Sinistros")
    
    # Inicialização do estado dos filtros de sinistros
    for key, default_value in {
        "raio_atribuicao_sinistros": "30m",
        "raio_atribuicao_anterior": "30m",
        "mostrar_aviso_mudanca_raio": False,
        "raio_mudado_de": None,
        "raio_mudado_para": None,
        "faixas_selecionadas_sinistros": [],
        "periodo_relativo_sinistros": [],
        "gravidade_sinistros": [],
        "tipo_vitima_sinistros": [],
        "tipos_analise_periodo_sinistros": [],
        "mostrar_analise_sinistros": False,
        "reset_filtros_sinistros": False,
        "mostrar_sinistros": True
    }.items():
        if key not in st.session_state:
            st.session_state[key] = default_value
    
    # Exibir modal de aviso se necessário
    if st.session_state.get("mostrar_aviso_mudanca_raio", False):
        raio_de = st.session_state.get("raio_mudado_de", "")
        raio_para = st.session_state.get("raio_mudado_para", "")
        
        # Container de aviso destacado (mais compacto)
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #FFF5F5 0%, #FFE5E5 100%);
            border: 3px solid #FF6B6B;
            border-radius: 12px;
            padding: 30px;
            margin: 20px auto;
            box-shadow: 0 8px 30px rgba(255, 107, 107, 0.3);
            max-width: 600px;
        ">
            <div style="
                font-size: 32px;
                font-weight: bold;
                color: #FF6B6B;
                text-align: center;
                margin-bottom: 20px;
            ">⚠️ ATENÇÃO</div>
            <div style="
                font-size: 20px;
                color: #333;
                text-align: center;
                line-height: 1.6;
                margin-bottom: 30px;
            ">
                A alteração do raio de atribuição de <strong style="color: #FF6B6B; font-size: 22px;">{raio_de}</strong> 
                para <strong style="color: #FF6B6B; font-size: 22px;">{raio_para}</strong> afeta todas as análises e estatísticas dos sinistros!
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Botão de confirmação centralizado
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("""
            <style>
            div[data-testid="stButton"] > button {
                width: 100%;
                background-color: #FF6B6B;
                color: white;
                font-size: 18px;
                padding: 12px;
                border-radius: 8px;
                border: none;
                font-weight: bold;
            }
            div[data-testid="stButton"] > button:hover {
                background-color: #FF5252;
            }
            </style>
            """, unsafe_allow_html=True)
            
            if st.button("✅ Ciente da alteração", key="fechar_modal_aviso", use_container_width=True):
                st.session_state["mostrar_aviso_mudanca_raio"] = False
                st.session_state["raio_atribuicao_anterior"] = raio_para
                st.session_state["raio_atribuicao_sinistros"] = raio_para
                st.rerun()
        
        st.markdown("---")
    
    # Verificar se houve reset e limpar todos os filtros
    if st.session_state.get("reset_filtros_sinistros", False):
        st.session_state["faixas_selecionadas_sinistros"] = []
        st.session_state["periodo_relativo_sinistros"] = []
        st.session_state["gravidade_sinistros"] = []
        st.session_state["tipo_vitima_sinistros"] = []
        st.session_state["tipos_analise_periodo_sinistros"] = []
        st.session_state["reset_filtros_sinistros"] = False
        # Incrementar contador para forçar recriação dos componentes
        st.session_state["filtros_reset_counter"] = st.session_state.get("filtros_reset_counter", 0) + 1
    
    # Seleção do raio de atribuição
    st.markdown("**📏 Raio de Atribuição**")
    
    # Armazenar o raio anterior para detectar mudanças
    raio_anterior = st.session_state.get("raio_atribuicao_anterior", st.session_state["raio_atribuicao_sinistros"])
    
    raio_opcoes = {
        "10m": "10 metros",
        "30m": "30 metros", 
        "50m": "50 metros"
    }
    
    raio_selecionado = st.selectbox(
        "Selecione o raio de atribuição dos sinistros:",
        options=list(raio_opcoes.keys()),
        format_func=lambda x: raio_opcoes[x],
        index=list(raio_opcoes.keys()).index(st.session_state["raio_atribuicao_sinistros"]),
        key="raio_select"
    )
    
    # Detectar mudança no raio
    if raio_selecionado != raio_anterior and raio_anterior in raio_opcoes.keys():
        # Só marcar mudança se ainda não estiver com aviso pendente
        if not st.session_state.get("mostrar_aviso_mudanca_raio", False):
            st.session_state["mostrar_aviso_mudanca_raio"] = True
            st.session_state["raio_mudado_de"] = raio_anterior
            st.session_state["raio_mudado_para"] = raio_selecionado
            st.rerun()
    
    # Se não há aviso pendente, atualizar o raio normalmente
    if not st.session_state.get("mostrar_aviso_mudanca_raio", False):
        st.session_state["raio_atribuicao_sinistros"] = raio_selecionado
        # Atualizar o anterior também quando não há aviso
        if raio_selecionado != st.session_state.get("raio_atribuicao_anterior"):
            st.session_state["raio_atribuicao_anterior"] = raio_selecionado
    
    # Espaçamento
    st.markdown("")
    
    # Obter dados do raio selecionado
    gdf_sinistros = sinistros_data.get(raio_selecionado, pd.DataFrame())
    
    if gdf_sinistros.empty:
        st.warning("Não há dados de sinistros disponíveis para o raio selecionado.")
        return None, None, None, None, None, None, None, None
    
    # Filtro por faixas (baseado nas faixas existentes)
    st.markdown("**🛣️ Faixas Azuis**")
    
    # Usar todas as faixas existentes, não apenas as que têm sinistros
    if not faixas_existentes.empty:
        faixas_disponiveis = sorted(faixas_existentes['Principal Base'].unique())
    else:
        # Fallback: usar faixas dos sinistros se não houver faixas existentes
        faixas_disponiveis = sorted(gdf_sinistros['nome_faixa_azul'].unique())
    
    reset_counter = st.session_state.get("filtros_reset_counter", 0)
    
    # Usar chave única para evitar conflitos
    faixas_key = f"faixas_sinistros_select_{reset_counter}"
    
    # Inicializar com valores válidos apenas na primeira vez
    if faixas_key not in st.session_state:
        faixas_selecionadas_atuais = st.session_state.get("faixas_selecionadas_sinistros", [])
        faixas_selecionadas_validas = [f for f in faixas_selecionadas_atuais if f in faixas_disponiveis]
        st.session_state[faixas_key] = faixas_selecionadas_validas
    
    faixas_selecionadas = st.multiselect(
        "Selecione as faixas azuis para análise:",
        options=faixas_disponiveis,
        key=faixas_key
    )
    st.session_state["faixas_selecionadas_sinistros"] = faixas_selecionadas
    
    # Espaçamento
    st.markdown("")
    
    # Filtro por período relativo
    st.markdown("**📅 Período Relativo**")
    periodo_opcoes = ['ANTES', 'DEPOIS']
    periodo_descricoes = ['Antes da Implementação', 'Depois da Implementação']
    
    # Usar chave única para evitar conflitos
    periodo_key = f"periodo_relativo_select_{reset_counter}"
    
    # Inicializar com valores válidos apenas na primeira vez
    if periodo_key not in st.session_state:
        periodo_selecionado_atuais = st.session_state.get("periodo_relativo_sinistros", [])
        periodo_selecionado_validos = [p for p in periodo_selecionado_atuais if p in periodo_opcoes]
        st.session_state[periodo_key] = periodo_selecionado_validos
    
    periodo_selecionado = st.multiselect(
        "Selecione o período:",
        options=periodo_opcoes,
        format_func=lambda x: dict(zip(periodo_opcoes, periodo_descricoes))[x],
        key=periodo_key
    )
    st.session_state["periodo_relativo_sinistros"] = periodo_selecionado
    
    # Espaçamento
    st.markdown("")
    
    # Obter dados filtrados pelas faixas selecionadas para filtros dinâmicos
    gdf_sinistros_filtrados_por_faixas = get_filtered_data_by_faixas(gdf_sinistros, faixas_selecionadas)
    
    
    # Filtro por gravidade (dinâmico baseado nas faixas selecionadas)
    st.markdown("**⚠️ Gravidade dos Acidentes**")
    # Filtrar valores NaN e ordenar baseado nos dados das faixas selecionadas
    gravidades_disponiveis = sorted([g for g in gdf_sinistros_filtrados_por_faixas['gravidade'].unique() if pd.notna(g)])
    
    # Usar chave única para evitar conflitos
    gravidade_key = f"gravidade_select_{reset_counter}"
    
    # Inicializar com valores válidos apenas na primeira vez
    if gravidade_key not in st.session_state:
        gravidades_selecionadas_atuais = st.session_state.get("gravidade_sinistros", [])
        gravidades_selecionadas_validas = [g for g in gravidades_selecionadas_atuais if g in gravidades_disponiveis]
        st.session_state[gravidade_key] = gravidades_selecionadas_validas
    
    gravidades_selecionadas = st.multiselect(
        "Selecione a gravidade dos acidentes:",
        options=gravidades_disponiveis,
        key=gravidade_key
    )
    st.session_state["gravidade_sinistros"] = gravidades_selecionadas
    
    # Espaçamento
    st.markdown("")
    
    # Filtro por tipo de vítima (dinâmico baseado nas faixas selecionadas)
    st.markdown("**👥 Tipo de Vítima**")
    # Filtrar valores NaN e ordenar baseado nos dados das faixas selecionadas
    tipos_vitima_disponiveis = sorted([t for t in gdf_sinistros_filtrados_por_faixas['tipo_vitima'].unique() if pd.notna(t)])
    
    # Usar chave única para evitar conflitos
    tipo_vitima_key = f"tipo_vitima_select_{reset_counter}"
    
    # Inicializar com valores válidos apenas na primeira vez
    if tipo_vitima_key not in st.session_state:
        tipos_vitima_selecionados_atuais = st.session_state.get("tipo_vitima_sinistros", [])
        tipos_vitima_selecionados_validos = [t for t in tipos_vitima_selecionados_atuais if t in tipos_vitima_disponiveis]
        st.session_state[tipo_vitima_key] = tipos_vitima_selecionados_validos
    
    tipos_vitima_selecionados = st.multiselect(
        "Selecione o tipo de vítima:",
        options=tipos_vitima_disponiveis,
        key=tipo_vitima_key
    )
    st.session_state["tipo_vitima_sinistros"] = tipos_vitima_selecionados
    
    # Espaçamento
    st.markdown("")
    
    # Filtro por tipo de análise (período) (dinâmico baseado nas faixas selecionadas)
    st.markdown("**📊 Tipo de Análise (Período)**")
    # Filtrar valores NaN e ordenar baseado nos dados das faixas selecionadas
    tipos_analise_disponiveis = sorted([t for t in gdf_sinistros_filtrados_por_faixas['tipo_analise_periodo'].unique() if pd.notna(t)])
    
    # Usar chave única para evitar conflitos
    tipos_analise_key = f"tipos_analise_periodo_select_{reset_counter}"
    
    # Inicializar com valores válidos apenas na primeira vez
    if tipos_analise_key not in st.session_state:
        tipos_analise_selecionados_atuais = st.session_state.get("tipos_analise_periodo_sinistros", [])
        tipos_analise_selecionados_validos = [t for t in tipos_analise_selecionados_atuais if t in tipos_analise_disponiveis]
        st.session_state[tipos_analise_key] = tipos_analise_selecionados_validos
    
    tipos_analise_selecionados = st.multiselect(
        "Selecione o tipo de análise de período:",
        options=tipos_analise_disponiveis,
        key=tipos_analise_key
    )
    st.session_state["tipos_analise_periodo_sinistros"] = tipos_analise_selecionados


    # Espaçamento
    st.markdown("")
    st.markdown("")




    # Layout com espaçamento igual entre os botões
    col_a, spacer1, col_b, spacer2, col_c, spacer3, col_d = st.columns([1, 0.2, 1, 0.2, 1, 0.2, 1])
    
    with col_a:
        if st.button("🔄 Reset Filtros", key="reset_filtros_sinistros_btn", use_container_width=True):
                # Marcar para reset na próxima execução
                st.session_state["reset_filtros_sinistros"] = True
                st.rerun()
    
    with col_b:
        if st.button("📥 Download Sinistros", key="download_sinistros_btn", use_container_width=True):
                # Marcar para download na próxima execução
                st.session_state["download_sinistros"] = True
                st.rerun()
    
    with col_c:
        if st.session_state.get("mostrar_sinistros", True):
            if st.button("👁️ Ocultar Sinistros", key="toggle_sinistros_btn", use_container_width=True):
                    st.session_state["mostrar_sinistros"] = False
                    st.rerun()
        else:
                if st.button("🙈 Mostrar Sinistros", key="toggle_sinistros_btn", use_container_width=True):
                    st.session_state["mostrar_sinistros"] = True
                    st.rerun()
    
    with col_d:
        # Usar st.components.v1.html para abrir o mapa em nova aba
        import streamlit.components.v1 as components
        import os
        
        # Verificar se o arquivo existe no caminho correto
        mapa_path = "analiseDeDados/Scripts/GeracaoMapas/mapa_sinistros_funcional.html"
        if os.path.exists(mapa_path):
            # Ler o conteúdo do arquivo HTML
            with open(mapa_path, 'rb') as f:
                html_data = f.read()
            
            # Botão para download do mapa
            st.download_button(
                label="🗺️ Download Mapa com Todos os Sinistros",
                data=html_data,
                file_name="mapa_sinistros_funcional.html",
                mime="text/html",
                use_container_width=True,
                help="Clique para baixar o mapa interativo com todos os sinistros"
            )
        else:
            st.error(f"Arquivo não encontrado no caminho: {mapa_path}")
    
    st.markdown("")  # Espaçamento adicional

    
    return (
        raio_selecionado,
        faixas_selecionadas,
        periodo_selecionado,
        gravidades_selecionadas,
        tipos_vitima_selecionados,
        tipos_analise_selecionados,
        gdf_sinistros,
        st.session_state["mostrar_sinistros"]
    )

def apply_sinistros_filters(gdf_sinistros, faixas_selecionadas, periodo_selecionado, 
                           gravidades_selecionadas, tipos_vitima_selecionados,
                           tipos_analise_selecionados):
    """
    Aplica todos os filtros selecionados aos dados de sinistros.
    """
    if gdf_sinistros.empty:
        return gdf_sinistros
    
    # Filtro por faixas
    if faixas_selecionadas:
        gdf_sinistros = gdf_sinistros[gdf_sinistros['nome_faixa_azul'].isin(faixas_selecionadas)]
    
    # Filtro por período relativo
    if periodo_selecionado:
        gdf_sinistros = gdf_sinistros[gdf_sinistros['periodo_relativo'].isin(periodo_selecionado)]
    
    # Filtro por gravidade
    if gravidades_selecionadas:
        gdf_sinistros = gdf_sinistros[gdf_sinistros['gravidade'].isin(gravidades_selecionadas)]
    
    # Filtro por tipo de vítima
    if tipos_vitima_selecionados:
        gdf_sinistros = gdf_sinistros[gdf_sinistros['tipo_vitima'].isin(tipos_vitima_selecionados)]
    
    # Filtro por tipo de análise (período)
    if tipos_analise_selecionados:
        gdf_sinistros = gdf_sinistros[gdf_sinistros['tipo_analise_periodo'].isin(tipos_analise_selecionados)]
    
    return gdf_sinistros


def display_sinistros_summary(gdf_sinistros_filtrados, raio_selecionado):
    """
    Exibe um resumo dos sinistros filtrados com percentuais.
    Esta função mantém a compatibilidade com o código existente.
    """
    if gdf_sinistros_filtrados.empty:
        st.info("Nenhum sinistro encontrado com os filtros aplicados.")
        return
    
    st.subheader(f"📈 Resumo dos Sinistros (Raio: {raio_selecionado})")
    
    # Calcular totais
    total_sinistros = len(gdf_sinistros_filtrados)
    
    # Estatísticas gerais - apenas total de sinistros
    st.metric("Total de Sinistros", total_sinistros)
    
    # Distribuição por período com diferença e percentual
    st.subheader("📊 Distribuição por Período")
    
    # Calcular valores
    antes = len(gdf_sinistros_filtrados[gdf_sinistros_filtrados['periodo_relativo'] == 'ANTES'])
    depois = len(gdf_sinistros_filtrados[gdf_sinistros_filtrados['periodo_relativo'] == 'DEPOIS'])
    
    # Calcular diferença e percentual de variação
    diferenca = depois - antes
    percentual_variacao = (diferenca / antes * 100) if antes > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Antes da Implementação", antes)
    
    with col2:
        st.metric("Depois da Implementação", depois)
    
    with col3:
        # Determinar cor baseada no resultado
        # Redução (diferenca < 0) = verde (positivo)
        # Aumento (diferenca > 0) = vermelho (negativo)
        if diferenca < 0:
            cor_css = "color: #00C851;"  # Verde para redução (positivo)
        elif diferenca > 0:
            cor_css = "color: #FF4444;"  # Vermelho para aumento (negativo)
        else:
            cor_css = "color: #666666;"  # Cinza para sem alteração
        
        # Usar HTML para aplicar a cor
        st.markdown(f"""
        <div style="text-align: center;">
            <div style="font-size: 14px; color: #666666; margin-bottom: 4px;">Variação</div>
            <div style="font-size: 24px; font-weight: bold; {cor_css}">
                {diferenca} ({percentual_variacao:+.1f}%)
            </div>
        </div>
        """, unsafe_allow_html=True)
