import streamlit as st
import os
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString
import json
import folium
from streamlit_folium import st_folium
from folium.plugins import Draw
import time
import requests
import polyline
from openrouteservice import Client

# Importar funções necessárias
import sys
import os

# Adicionar o diretório pai ao path para importações
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from faixas import load_geodataframes, preprocess_existing_data, preprocess_future_data, aggregate_extensions
from mapa import create_and_display_map

# Configurações da página
st.set_page_config(
    layout="wide",
    initial_sidebar_state=st.session_state.get("sidebar_state", "collapsed"),  # Usar o estado salvo ou "collapsed" por padrão
    menu_items={}  # Remover itens do menu
)

# Estilizar o menu lateral
st.markdown("""
    <style>
        /* Estilo do menu lateral */
        section[data-testid="stSidebar"] {
            background-color: #2C3E50;
        }
        section[data-testid="stSidebar"] button {
            background-color: #34495E !important;
            color: white !important;
            border: none !important;
            border-radius: 5px !important;
            padding: 10px 15px !important;
            margin: 5px 0 !important;
            width: 100% !important;
            text-align: left !important;
            transition: all 0.3s ease !important;
        }
        section[data-testid="stSidebar"] button:hover {
            background-color: #3498DB !important;
        }
        /* Esconder elementos desnecessários */
        div[data-testid="stSidebarNav"] {
            display: none !important;
        }
        div[data-testid="stSidebarContent"] {
            padding: 20px !important;
        }
    </style>
""", unsafe_allow_html=True)

# Caminhos base para os dados geográficos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
GEODATA_DIR = os.path.join(BASE_DIR, 'geodata')

# Inicializar variáveis de estado
if 'mensagem' not in st.session_state:
    st.session_state.mensagem = None
if 'tipo_mensagem' not in st.session_state:
    st.session_state.tipo_mensagem = None
if 'ponto_inicio' not in st.session_state:
    st.session_state.ponto_inicio = None
if 'ponto_fim' not in st.session_state:
    st.session_state.ponto_fim = None
if 'mostrar_mensagem' not in st.session_state:
    st.session_state.mostrar_mensagem = False
if 'tempo_mensagem' not in st.session_state:
    st.session_state.tempo_mensagem = 0

def mostrar_mensagem_temporaria(mensagem, tipo, duracao=2):
    """Mostra uma mensagem temporária que desaparece após o tempo especificado"""
    st.session_state.mensagem = mensagem
    st.session_state.tipo_mensagem = tipo
    st.session_state.mostrar_mensagem = True
    st.session_state.tempo_mensagem = time.time()
    
    # Criar um placeholder para a mensagem
    mensagem_placeholder = st.empty()
    
    # Mostrar a mensagem
    if tipo == "sucesso":
        mensagem_placeholder.success(mensagem)
    else:
        mensagem_placeholder.error(mensagem)
    
    # Aguardar o tempo especificado
    time.sleep(duracao)
    
    # Limpar a mensagem
    mensagem_placeholder.empty()
    st.session_state.mostrar_mensagem = False
    st.session_state.mensagem = None
    st.session_state.tipo_mensagem = None

def verificar_senha():
    """Verifica se a senha está correta"""
    if 'autenticado' not in st.session_state:
        st.session_state.autenticado = False
    
    if not st.session_state.autenticado:
        senha = st.text_input("Digite a senha de administrador:", type="password")
        if senha == "admin123":  # Substitua por uma senha mais segura em produção
            st.session_state.autenticado = True
            st.rerun()
        elif senha != "":
            st.error("Senha incorreta!")
        return False
    return True

def carregar_faixas_admin():
    """Carrega as faixas adicionadas pelo administrador"""
    arquivo_faixas = os.path.join(GEODATA_DIR, 'faixas_adicionadas_admin.geojson')
    if os.path.exists(arquivo_faixas):
        try:
            # Carregar o arquivo GeoJSON
            gdf = gpd.read_file(arquivo_faixas)
            
            # Verificar se o arquivo está vazio
            if gdf.empty:
                return None
            
            # Garantir que o CRS seja WGS84 (EPSG:4326)
            if gdf.crs is None:
                gdf.set_crs(epsg=4326, inplace=True)
            elif gdf.crs != 'EPSG:4326':
                gdf = gdf.to_crs(epsg=4326)
            
            # Adicionar coluna de fonte se não existir
            if 'Fonte' not in gdf.columns:
                gdf['Fonte'] = 'Admin'
            
            # Garantir que as colunas necessárias existam
            if 'Zona' not in gdf.columns:
                gdf['Zona'] = 'Não especificada'
            if 'Rua' not in gdf.columns:
                gdf['Rua'] = gdf['Principal Base']
            if 'Extensao' not in gdf.columns:
                # Calcular extensão em metros
                gdf = gdf.to_crs(epsg=31983)  # SAD69 / UTM zone 23S
                gdf['Extensao'] = gdf.geometry.length
                gdf = gdf.to_crs(epsg=4326)  # Voltar para WGS84
            
            return gdf
            
        except Exception as e:
            st.error(f"Erro ao carregar faixas do admin: {str(e)}")
            return None
    else:
        return None

def salvar_faixas_admin(gdf):
    """Salva as faixas do administrador no arquivo GeoJSON"""
    try:
        arquivo_faixas = os.path.join(GEODATA_DIR, 'faixas_adicionadas_admin.geojson')
        
        # Garantir que o CRS está correto
        if gdf.crs != 'EPSG:4326':
            gdf = gdf.to_crs(epsg=4326)
        
        # Salvar o arquivo
        gdf.to_file(arquivo_faixas, driver='GeoJSON')
        
        # Verificar se o arquivo foi salvo corretamente
        if os.path.exists(arquivo_faixas):
            return True
        else:
            st.error("Arquivo não foi criado corretamente")
            return False
            
    except Exception as e:
        st.error(f"Erro ao salvar faixas do admin: {str(e)}")
        return False

def obter_rota_ors(origem, destino):
    """Obtém a rota entre dois pontos usando OpenRouteService"""
    try:
        # Inicializa cliente ORS
        client = Client(key='REDACTED_API_KEY')
        
        # Coordenadas no formato que o ORS espera
        coords = (
            [origem['lng'], origem['lat']],
            [destino['lng'], destino['lat']]
        )
        
        # Obter a rota
        rota = client.directions(
            coordinates=coords,
            profile='driving-car',
            format='geojson',
            instructions=False,
            geometry_simplify=False
        )
        
        # Extrair as coordenadas da rota
        if rota and 'features' in rota and len(rota['features']) > 0:
            geometry = rota['features'][0]['geometry']
            if geometry['type'] == 'LineString':
                # O ORS retorna as coordenadas como [longitude, latitude]
                # Precisamos inverter para [latitude, longitude] para o GeoDataFrame
                coordinates = geometry['coordinates']
                return [(coord[1], coord[0]) for coord in coordinates]
            else:
                raise Exception(f"Tipo de geometria inesperado: {geometry['type']}")
        else:
            raise Exception("Não foi possível obter a rota - resposta vazia ou inválida")
            
    except Exception as e:
        st.error(f"Erro ao obter rota: {str(e)}")
        return None

def carregar_todas_faixas():
    """Carrega todas as faixas (existentes, futuras e admin)"""
    try:
        # Carregar faixas existentes e futuras
        gdf_existing, gdf_future = load_geodataframes(GEODATA_DIR)
        
        # Pré-processar os dados
        if gdf_existing is not None:
            gdf_existing = preprocess_existing_data(gdf_existing)
            # Garantir que o CRS seja WGS84
            if gdf_existing.crs is None:
                gdf_existing.set_crs(epsg=4326, inplace=True)
            elif gdf_existing.crs != 'EPSG:4326':
                gdf_existing = gdf_existing.to_crs(epsg=4326)
        
        if gdf_future is not None:
            gdf_future = preprocess_future_data(gdf_future)
            # Garantir que o CRS seja WGS84
            if gdf_future.crs is None:
                gdf_future.set_crs(epsg=4326, inplace=True)
            elif gdf_future.crs != 'EPSG:4326':
                gdf_future = gdf_future.to_crs(epsg=4326)
        
        return gdf_existing, gdf_future
        
    except Exception as e:
        st.error(f"Erro ao carregar faixas: {str(e)}")
        st.write(f"Tipo do erro: {type(e).__name__}")
        st.write(f"Detalhes: {str(e)}")
        return None, None

def atualizar_mapa_apos_exclusao():
    """Atualiza o mapa após a exclusão de uma faixa"""
    st.rerun()

def excluir_faixa(faixa_id):
    """Exclui uma faixa do arquivo GeoJSON"""
    try:
        # Carregar faixas existentes
        arquivo_faixas = os.path.join(GEODATA_DIR, 'faixas_adicionadas_admin.geojson')
        if os.path.exists(arquivo_faixas):
            gdf = gpd.read_file(arquivo_faixas)
            
            # Remover a faixa pelo índice
            gdf = gdf.drop(faixa_id)
            
            # Salvar o arquivo atualizado
            gdf.to_file(arquivo_faixas, driver='GeoJSON')
            
            # Atualizar o mapa
            atualizar_mapa_apos_exclusao()
            return True
    except Exception as e:
        st.error(f"Erro ao excluir faixa: {str(e)}")
        return False

def calcular_bounds_geometria(geometria):
    """Calcula os limites (bounds) de uma geometria"""
    if geometria:
        bounds = geometria.bounds  # Retorna (minx, miny, maxx, maxy)
        # Inverter as coordenadas para [latitude, longitude]
        return {
            'southwest': [bounds[1], bounds[0]],  # [lat, lng]
            'northeast': [bounds[3], bounds[2]]   # [lat, lng]
        }
    return None

def limpar_todas_faixas_admin():
    """Limpa todas as faixas adicionadas pelo administrador"""
    try:
        arquivo_faixas = os.path.join(GEODATA_DIR, 'faixas_adicionadas_admin.geojson')
        
        # Se o arquivo existir, removê-lo
        if os.path.exists(arquivo_faixas):
            os.remove(arquivo_faixas)
        
        # Criar um novo arquivo vazio com a estrutura correta
        gdf_vazio = gpd.GeoDataFrame(
            {
                'Zona': [],
                'Rua': [],
                'Extensao': [],
                'Principal Base': [],
                'Fonte': []
            },
            geometry=[],
            crs="EPSG:4326"
        )
        
        # Salvar o GeoDataFrame vazio
        gdf_vazio.to_file(arquivo_faixas, driver='GeoJSON')
        
        # Limpar o cache do Streamlit
        st.cache_data.clear()
        
        return True
    except Exception as e:
        st.error(f"Erro ao limpar faixas do admin: {str(e)}")
        return False

def gerenciar_faixas():
    """Interface para gerenciar faixas existentes"""
    st.subheader("Gerenciar Faixas Existentes")
    
    # Inicializar variáveis de estado se não existirem
    if 'mostrar_confirmacao_senha' not in st.session_state:
        st.session_state.mostrar_confirmacao_senha = False
    if 'faixa_para_excluir' not in st.session_state:
        st.session_state.faixa_para_excluir = None
    
    # Adicionar botão para limpar todas as faixas
    if st.button("Limpar Todas as Faixas", type="primary"):
        if limpar_todas_faixas_admin():
            st.success("Todas as faixas foram removidas com sucesso!")
            st.rerun()
        else:
            st.error("Erro ao limpar as faixas")
    
    try:
        # Carregar faixas do admin
        gdf_admin = carregar_faixas_admin()
        
        if gdf_admin is not None and not gdf_admin.empty:
            # Criar lista de opções para o selectbox com índice único
            opcoes_faixas = []
            for idx, row in gdf_admin.iterrows():
                opcao = f"{row['Principal Base']} ({row['Extensao']:.1f}m)"
                opcoes_faixas.append((idx, opcao))
            
            # Adicionar selectbox para selecionar a faixa
            faixa_selecionada = st.selectbox(
                "Selecione a faixa que deseja excluir:",
                options=[opcao for _, opcao in opcoes_faixas],
                index=None,
                placeholder="Escolha uma faixa...",
                key="selectbox_faixa"
            )
            
            if faixa_selecionada:
                # Encontrar o índice da faixa selecionada
                idx_selecionado = next(idx for idx, opcao in opcoes_faixas if opcao == faixa_selecionada)
                
                # Mostrar detalhes da faixa selecionada
                st.write("Detalhes da faixa selecionada:")
                st.write(f"Zona: {gdf_admin.iloc[idx_selecionado]['Zona']}")
                st.write(f"Rua: {gdf_admin.iloc[idx_selecionado]['Rua']}")
                st.write(f"Extensão: {gdf_admin.iloc[idx_selecionado]['Extensao']:.1f}m")
                
                # Solicitar senha de confirmação
                senha_confirmacao = st.text_input("Digite a senha de administrador para confirmar a exclusão:", type="password", key="senha_exclusao")
                
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("Confirmar", type="primary"):
                        if senha_confirmacao == "admin123":  # Mesma senha usada para login
                            if excluir_faixa(idx_selecionado):
                                st.success("Faixa excluída com sucesso!")
                                st.rerun()
                        else:
                            st.error("Senha incorreta! A exclusão foi cancelada.")
                with col2:
                    if st.button("Cancelar"):
                        st.rerun()
                
                # Retornar o índice selecionado para destacar no mapa
                return idx_selecionado
        else:
            st.info("Nenhuma faixa adicionada pelo admin.")
    except Exception as e:
        st.error(f"Erro ao gerenciar faixas: {str(e)}")
    
    return None

def converter_geodataframe_para_exibicao(gdf):
    """Converte um GeoDataFrame para um formato que pode ser exibido pelo Streamlit"""
    if gdf is None or gdf.empty:
        return None
    
    # Criar uma cópia do GeoDataFrame
    gdf_copy = gdf.copy()
    
    # Converter a coluna de geometria para string
    gdf_copy['geometry'] = gdf_copy['geometry'].astype(str)
    
    return gdf_copy

def adicionar_nova_faixa():
    """Interface para adicionar uma nova faixa"""
    st.subheader("Adicionar Nova Faixa")
    
    # Campos para entrada de dados
    zona = st.text_input("Zona:")
    rua = st.text_input("Rua:")
    extensao = st.number_input("Extensão (metros):", min_value=0.0, step=0.1)
    
    # Status dos pontos selecionados
    st.write("Status dos pontos:")
    
    # Ponto Inicial
    st.write("Ponto Inicial:")
    col_status1, col_btn1 = st.columns([3, 1])
    with col_status1:
        if st.session_state.ponto_inicio:
            st.markdown("""
                <div style='background-color: #4CAF50; color: white; padding: 10px; border-radius: 5px;'>
                    ✅ Ponto inicial selecionado
                </div>
            """, unsafe_allow_html=True)
        else:
            st.info("⏳ Aguardando seleção do ponto inicial")
    with col_btn1:
        if st.button("Limpar Ponto Inicial"):
            st.session_state.ponto_inicio = None
            st.rerun()
    
    # Ponto Final
    st.write("Ponto Final:")
    col_status2, col_btn2 = st.columns([3, 1])
    with col_status2:
        if st.session_state.ponto_fim:
            st.markdown("""
                <div style='background-color: #2196F3; color: white; padding: 10px; border-radius: 5px;'>
                    ✅ Ponto final selecionado
                </div>
            """, unsafe_allow_html=True)
        else:
            st.info("⏳ Aguardando seleção do ponto final")
    with col_btn2:
        if st.button("Limpar Ponto Final"):
            st.session_state.ponto_fim = None
            st.rerun()
    
    # Botão para limpar todos os pontos
    if st.button("Limpar Todos os Pontos"):
        st.session_state.ponto_inicio = None
        st.session_state.ponto_fim = None
        st.rerun()
    
    # Exibir mensagem se houver
    if st.session_state.mostrar_mensagem:
        if time.time() - st.session_state.tempo_mensagem < 2:
            if st.session_state.tipo_mensagem == "sucesso":
                st.success(st.session_state.mensagem)
            else:
                st.error(st.session_state.mensagem)
        else:
            st.session_state.mostrar_mensagem = False
            st.session_state.mensagem = None
            st.session_state.tipo_mensagem = None
    
    # Criar um botão de adicionar faixa
    if st.button("Adicionar Faixa"):
        try:
            # Validar entradas
            if not zona or not rua or extensao <= 0:
                mostrar_mensagem_temporaria("Por favor, preencha todos os campos corretamente.", "erro")
                return
            
            # Validar coordenadas
            if not st.session_state.ponto_inicio or not st.session_state.ponto_fim:
                mostrar_mensagem_temporaria("Por favor, selecione os pontos inicial e final no mapa.", "erro")
                return
            
            # Obter a rota que segue as ruas
            coordenadas_rota = obter_rota_ors(st.session_state.ponto_inicio, st.session_state.ponto_fim)
            
            if not coordenadas_rota:
                mostrar_mensagem_temporaria("Não foi possível gerar a rota. Tente selecionar outros pontos.", "erro")
                return
            
            # Criar geometria da linha usando as coordenadas da rota
            linha = LineString(coordenadas_rota)
            
            # Criar dicionário com os dados
            dados = {
                'Zona': [zona],
                'Rua': [rua],
                'Extensao': [extensao],
                'Principal Base': [f"{zona} - {rua}"],
                'Fonte': ['Admin']
            }
            
            # Criar GeoDataFrame com a geometria
            nova_faixa = gpd.GeoDataFrame(
                dados,
                geometry=[linha],
                crs="EPSG:4326"
            )
            
            # Carregar faixas existentes
            faixas_existentes = carregar_faixas_admin()
            
            if faixas_existentes is not None:
                # Garantir que o CRS seja o mesmo
                if faixas_existentes.crs != nova_faixa.crs:
                    faixas_existentes = faixas_existentes.to_crs(nova_faixa.crs)
                
                # Concatenar os GeoDataFrames
                faixas_atualizadas = pd.concat([faixas_existentes, nova_faixa], ignore_index=True)
            else:
                faixas_atualizadas = nova_faixa
            
            # Salvar as faixas atualizadas
            if salvar_faixas_admin(faixas_atualizadas):
                # Mostrar mensagem de sucesso temporária
                mostrar_mensagem_temporaria("Faixa adicionada com sucesso!", "sucesso")
                
                # Limpar pontos selecionados
                st.session_state.ponto_inicio = None
                st.session_state.ponto_fim = None
                
                # Forçar atualização do mapa
                st.rerun()
            else:
                mostrar_mensagem_temporaria("Erro ao salvar a faixa.", "erro")
            
        except Exception as e:
            mostrar_mensagem_temporaria(f"Erro ao adicionar faixa: {str(e)}", "erro")

def criar_mapa_interativo(key_suffix="", faixa_selecionada=None):
    """Cria um mapa interativo com ferramentas de desenho"""
    # Criar mapa base
    m = folium.Map(location=[-23.5505, -46.6333], zoom_start=12)
    
    try:
        # Carregar todas as faixas
        gdf_existing, gdf_future = carregar_todas_faixas()
        # Carregar faixas do admin separadamente
        gdf_admin = carregar_faixas_admin()

        # Exibir todas as faixas existentes (azul)
        if gdf_existing is not None and not gdf_existing.empty:
            for idx, row in gdf_existing.iterrows():
                try:
                    if hasattr(row.geometry, 'coords'):
                        coords = list(row.geometry.coords)
                        folium.PolyLine(
                            locations=[[coord[1], coord[0]] for coord in coords],  # Corrigido para [lat, lng]
                            color='blue',
                            weight=2,
                            opacity=0.8
                        ).add_to(m)
                except Exception as e:
                    st.error(f"Erro ao adicionar faixa existente {idx} ao mapa: {str(e)}")

        # Exibir faixas do admin (azul claro)
        if gdf_admin is not None and not gdf_admin.empty:
            for idx, row in gdf_admin.iterrows():
                try:
                    if hasattr(row.geometry, 'coords'):
                        coords = list(row.geometry.coords)
                        is_selected = faixa_selecionada is not None and idx == faixa_selecionada
                        color = 'red' if is_selected else '#4682B4'  # Azul claro (Steel Blue)
                        weight = 5 if is_selected else 3
                        opacity = 1.0 if is_selected else 0.8
                        folium.PolyLine(
                            locations=[[coord[0], coord[1]] for coord in coords],
                            color=color,
                            weight=weight,
                            opacity=opacity,
                            popup=f"Faixa do admin: {row['Principal Base'] if 'Principal Base' in row else 'Sem nome'}"
                        ).add_to(m)
                except Exception as e:
                    st.error(f"Erro ao adicionar faixa do admin {idx} ao mapa: {str(e)}")

        # Exibir faixas futuras (verde)
        if gdf_future is not None and not gdf_future.empty:
            for idx, row in gdf_future.iterrows():
                try:
                    if hasattr(row.geometry, 'coords'):
                        coords = list(row.geometry.coords)
                        folium.PolyLine(
                            locations=[[coord[1], coord[0]] for coord in coords],  # Corrigido para [lat, lng]
                            color='green',
                            weight=2,
                            opacity=0.8
                        ).add_to(m)
                except Exception as e:
                    st.error(f"Erro ao adicionar faixa futura {idx} ao mapa: {str(e)}")

    except Exception as e:
        st.error(f"Erro ao carregar faixas: {str(e)}")
        st.write(f"Tipo do erro: {type(e).__name__}")
        st.write(f"Detalhes: {str(e)}")

    # Adicionar ferramentas de desenho
    draw = Draw(
        draw_options={
            'polyline': False,
            'polygon': False,
            'circle': False,
            'rectangle': False,
            'marker': True,
            'circlemarker': False
        },
        edit_options={
            'edit': True,
            'remove': True
        }
    )
    draw.add_to(m)

    # Adicionar legenda acima do mapa
    st.markdown("""
        <div style='display: flex; justify-content: center; gap: 20px; margin-bottom: 10px;'>
            <div style='display: flex; align-items: center; gap: 5px;'>
                <div style='width: 15px; height: 2px; background-color: blue;'></div>
                <span style='font-size: 14px;'>Faixas Existentes</span>
            </div>
            <div style='display: flex; align-items: center; gap: 5px;'>
                <div style='width: 15px; height: 2px; background-color: green;'></div>
                <span style='font-size: 14px;'>Faixas Futuras</span>
            </div>
            <div style='display: flex; align-items: center; gap: 5px;'>
                <div style='width: 15px; height: 2px; background-color: #4682B4;'></div>
                <span style='font-size: 14px;'>Faixas do Admin</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Adicionar marcadores existentes se houver
    if st.session_state.ponto_inicio:
        folium.Marker(
            location=[st.session_state.ponto_inicio['lat'], st.session_state.ponto_inicio['lng']],
            popup='Ponto Início',
            icon=folium.DivIcon(
                html=f'<div style="background-color: #4CAF50; color: white; width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold;">I</div>'
            )
        ).add_to(m)

    if st.session_state.ponto_fim:
        folium.Marker(
            location=[st.session_state.ponto_fim['lat'], st.session_state.ponto_fim['lng']],
            popup='Ponto Fim',
            icon=folium.DivIcon(
                html=f'<div style="background-color: #2196F3; color: white; width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold;">F</div>'
            )
        ).add_to(m)
        # Se tiver ambos os pontos, mostrar a rota
        if st.session_state.ponto_inicio and st.session_state.ponto_fim:
            try:
                coordenadas_rota = obter_rota_ors(st.session_state.ponto_inicio, st.session_state.ponto_fim)
                if coordenadas_rota:
                    folium.PolyLine(
                        locations=[[coord[0], coord[1]] for coord in coordenadas_rota],  # Aqui já está [lat, lng]
                        color='green',
                        weight=3,
                        opacity=0.8,
                        popup='Rota selecionada'
                    ).add_to(m)
            except Exception as e:
                st.error(f"Erro ao mostrar rota: {str(e)}")

    # Exibir o mapa usando st_folium e capturar eventos
    map_data = st_folium(m, width=800, height=600, returned_objects=["last_clicked"], key=f"mapa_{key_suffix}")
    
    # Processar clique no mapa
    if map_data and map_data["last_clicked"]:
        lat = map_data["last_clicked"]["lat"]
        lng = map_data["last_clicked"]["lng"]
        if not st.session_state.ponto_inicio:
            st.session_state.ponto_inicio = {"lat": lat, "lng": lng}
            st.rerun()
        elif not st.session_state.ponto_fim:
            st.session_state.ponto_fim = {"lat": lat, "lng": lng}
            st.rerun()

# Menu lateral
with st.sidebar:
    st.title("Menu")
    if st.button("🏠 Página Principal"):
        st.session_state.sidebar_state = "collapsed"
        st.switch_page("app.py")
    if st.button("🔒 Área do Administrador"):
        st.session_state.sidebar_state = "collapsed"
        st.switch_page("pages/1_Admin.py")

# Título da página
st.title("Área do Administrador")

if verificar_senha():
    # Criar abas para diferentes funcionalidades
    tab1, tab2 = st.tabs(["📝 Adicionar Faixa", "⚙️ Gerenciar Faixas"])
    
    with tab1:
        # Layout das colunas com espaçador
        col1, col_spacer, col2 = st.columns([1.8, 0.4, 2])
        
        with col1:
            adicionar_nova_faixa()
        
        with col2:
            try:
                # Criar mapa interativo com chave única
                criar_mapa_interativo("adicionar")
            except Exception as e:
                st.error(f"Erro ao carregar o mapa: {str(e)}")
    
    with tab2:
        # Layout das colunas com espaçador
        col1, col_spacer, col2 = st.columns([1.8, 0.4, 2])
        
        with col1:
            # Obter o índice da faixa selecionada
            faixa_selecionada = gerenciar_faixas()
        
        with col2:
            try:
                # Criar mapa interativo com chave única e faixa selecionada
                criar_mapa_interativo("gerenciar", faixa_selecionada)
            except Exception as e:
                st.error(f"Erro ao carregar o mapa: {str(e)}")
    
    # Botão de sair no final da página
    if st.button("Sair"):
        st.session_state.autenticado = False
        st.rerun() 