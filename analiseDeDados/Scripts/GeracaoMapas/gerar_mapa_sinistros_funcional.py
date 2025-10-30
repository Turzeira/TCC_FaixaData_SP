#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar mapa de sinistros únicos - Versão funcional
"""

import pandas as pd
import folium
from folium.plugins import MarkerCluster, HeatMap
import os

def main():
    print("🚀 Gerando mapa de sinistros únicos...")
    
    # Determinar o caminho do arquivo CSV
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # O arquivo está em analiseDeDados/base_motocicleta_filtrada (5).csv
    csv_path = os.path.join(script_dir, '../../base_motocicleta_filtrada (5).csv')
    csv_path = os.path.normpath(csv_path)  # Normalizar o caminho
    
    print(f"📂 Procurando arquivo em: {csv_path}")
    
    if not os.path.exists(csv_path):
        print(f"❌ Arquivo não encontrado em: {csv_path}")
        # Tentar caminho alternativo
        csv_path = os.path.join(script_dir, '../../../analiseDeDados/base_motocicleta_filtrada (5).csv')
        csv_path = os.path.normpath(csv_path)
        print(f"📂 Tentando caminho alternativo: {csv_path}")
    
    if not os.path.exists(csv_path):
        print(f"❌ Arquivo não encontrado em: {csv_path}")
        return None
    
    print(f"✅ Arquivo encontrado!")
    
    # Carregar dados
    df = pd.read_csv(csv_path, sep=';', low_memory=False)
    print(f"📊 Total de registros: {len(df):,}")
    
    # Remover duplicatas por id_sinistro
    df_unique = df.drop_duplicates(subset=['id_sinistro'], keep='first')
    print(f"📊 Registros únicos: {len(df_unique):,}")
    
    # Filtrar coordenadas válidas
    df_unique = df_unique.dropna(subset=['latitude', 'longitude'])
    df_unique = df_unique[(df_unique['latitude'] != 0) & (df_unique['longitude'] != 0)]
    df_unique['latitude'] = pd.to_numeric(df_unique['latitude'], errors='coerce')
    df_unique['longitude'] = pd.to_numeric(df_unique['longitude'], errors='coerce')
    df_unique = df_unique.dropna(subset=['latitude', 'longitude'])
    
    print(f"📍 Com coordenadas válidas: {len(df_unique):,}")
    
    # Processar tipos de veículo de forma otimizada
    print("🚗 Processando tipos de veículo...")
    
    def processar_tipos_veiculo(row):
        tipos = []
        if pd.notna(row['tp_veiculo_motocicleta']) and row['tp_veiculo_motocicleta'] == 1.0:
            tipos.append('Motocicleta')
        if pd.notna(row['tp_veiculo_automovel']) and row['tp_veiculo_automovel'] == 1.0:
            tipos.append('Automóvel')
        if pd.notna(row['tp_veiculo_onibus']) and row['tp_veiculo_onibus'] == 1.0:
            tipos.append('Ônibus')
        if pd.notna(row['tp_veiculo_caminhao']) and row['tp_veiculo_caminhao'] == 1.0:
            tipos.append('Caminhão')
        if pd.notna(row['tp_veiculo_bicicleta']) and row['tp_veiculo_bicicleta'] == 1.0:
            tipos.append('Bicicleta')
        
        return ', '.join(tipos) if tipos else 'Não informado'
    
    df_unique['tipos_veiculo'] = df_unique.apply(processar_tipos_veiculo, axis=1)
    print("✅ Tipos de veículo processados")
    
    # Estatísticas
    print(f"\n📈 ESTATÍSTICAS:")
    print(f"Total de sinistros únicos: {len(df_unique):,}")
    
    print(f"\n🏥 Por gravidade:")
    for gravidade, count in df_unique['gravidade_lesao'].value_counts().items():
        percentual = (count / len(df_unique)) * 100
        print(f"  {gravidade}: {count:,} ({percentual:.1f}%)")
    
    print(f"\n🚗 Por tipo de veículo (top 5):")
    for tipo, count in df_unique['tipos_veiculo'].value_counts().head(5).items():
        percentual = (count / len(df_unique)) * 100
        print(f"  {tipo}: {count:,} ({percentual:.1f}%)")
    
    # Criar mapa
    print(f"\n🗺️ Criando mapa...")
    mapa = folium.Map(
        location=[-23.5505, -46.6333],  # Centro de São Paulo
        zoom_start=10,
        tiles='CartoDB positron'  # Base OSM em tom cinza
    )
    
    # Cores por gravidade
    cores_gravidade = {
        'FATAL': 'red',
        'GRAVE': 'orange', 
        'LEVE': 'yellow',
        'ILESO': 'green',
        'NAO DISPONIVEL': '#654321'  # Marrom em vez de cinza
    }
    
    # Usar amostra para melhor performance
    df_sample = df_unique.sample(n=min(8000, len(df_unique)), random_state=42)
    
    # Adicionar filtros interligados (ano + tipo de veículo)
    print("🔗 Adicionando filtros interligados...")
    
    anos_unicos = sorted(df_unique['ano_sinistro'].dropna().unique())
    tipos_unicos = sorted(df_unique['tipos_veiculo'].unique())
    
    print(f"  Anos encontrados: {anos_unicos}")
    print(f"  Tipos de veículo únicos: {len(tipos_unicos)}")
    
    # Criar grupos interligados
    grupos_interligados = {}
    
    # Criar grupos combinados: Ano + Tipo de Veículo (otimizado)
    print("🔗 Criando grupos combinados ano + tipo...")
    
    # Usar apenas os anos e tipos mais relevantes para melhor performance
    anos_principais = anos_unicos[-5:] if len(anos_unicos) > 5 else anos_unicos  # Últimos 5 anos
    tipos_principais = df_unique['tipos_veiculo'].value_counts().head(8).index.tolist()
    
    print(f"  Processando {len(anos_principais)} anos principais")
    print(f"  Processando {len(tipos_principais)} tipos principais")
    
    for ano in anos_principais:
        df_ano = df_unique[df_unique['ano_sinistro'] == ano]
        
        for tipo in tipos_principais:
            if pd.notna(tipo) and tipo != 'Não informado':
                nome_grupo = f'📅 {ano} + 🚗 {tipo}'
                grupos_interligados[nome_grupo] = folium.FeatureGroup(name=nome_grupo)
                
                # Filtrar dados para este ano + tipo específico
                df_filtrado = df_ano[df_ano['tipos_veiculo'] == tipo]
                
                if len(df_filtrado) > 0:
                    print(f"    Criando grupo: {nome_grupo} ({len(df_filtrado)} sinistros)")
                    
                    # Usar amostra para melhor performance
                    df_sample = df_filtrado.sample(n=min(500, len(df_filtrado)), random_state=42)
                    
                    for idx, row in df_sample.iterrows():
                        cor = cores_gravidade.get(row['gravidade_lesao'], 'gray')
                        
                        popup_text = f"""
                        <div style="font-family: Arial; font-size: 12px; width: 250px;">
                            <h4 style="margin: 0 0 10px 0; color: #2c3e50;">Sinistro #{row['id_sinistro']}</h4>
                            
                            <p><strong>📅 Data:</strong> {row['data_sinistro'] if pd.notna(row['data_sinistro']) else 'N/A'}</p>
                            <p><strong>📍 Endereço:</strong> {row['logradouro'] if pd.notna(row['logradouro']) else 'N/A'}</p>
                            
                            <p><strong>🚗 Veículos:</strong><br>{row['tipos_veiculo']}</p>
                            
                            <p><strong>⚠️ Tipo:</strong> {row['tipo_acidente_primario'] if pd.notna(row['tipo_acidente_primario']) else 'N/A'}</p>
                            
                            <p><strong>🏥 Gravidade:</strong> {row['gravidade_lesao'] if pd.notna(row['gravidade_lesao']) else 'N/A'}</p>
                        </div>
                        """
                        
                        folium.CircleMarker(
                            location=[row['latitude'], row['longitude']],
                            radius=3,
                            popup=folium.Popup(popup_text, max_width=300),
                            color='black',
                            weight=1,
                            fillColor=cor,
                            fillOpacity=0.7,
                            tooltip=f"{ano} - {tipo} - {row['gravidade_lesao']}"
                        ).add_to(grupos_interligados[nome_grupo])
    
    # Adicionar grupos individuais para facilitar navegação
    print("🔗 Adicionando grupos individuais para navegação...")
    
    # Grupos por ano (todos os tipos) - otimizado
    for ano in anos_principais:
        nome_grupo = f'📅 {ano} (Todos os tipos)'
        grupos_interligados[nome_grupo] = folium.FeatureGroup(name=nome_grupo)
        
        df_ano = df_unique[df_unique['ano_sinistro'] == ano]
        if len(df_ano) > 0:
            df_sample = df_ano.sample(n=min(1000, len(df_ano)), random_state=42)
            
            for idx, row in df_sample.iterrows():
                cor = cores_gravidade.get(row['gravidade_lesao'], 'gray')
                
                popup_text = f"""
                <div style="font-family: Arial; font-size: 12px; width: 250px;">
                    <h4 style="margin: 0 0 10px 0; color: #2c3e50;">Sinistro #{row['id_sinistro']}</h4>
                    
                    <p><strong>📅 Data:</strong> {row['data_sinistro'] if pd.notna(row['data_sinistro']) else 'N/A'}</p>
                    <p><strong>📍 Endereço:</strong> {row['logradouro'] if pd.notna(row['logradouro']) else 'N/A'}</p>
                    
                    <p><strong>🚗 Veículos:</strong><br>{row['tipos_veiculo']}</p>
                    
                    <p><strong>⚠️ Tipo:</strong> {row['tipo_acidente_primario'] if pd.notna(row['tipo_acidente_primario']) else 'N/A'}</p>
                    
                    <p><strong>🏥 Gravidade:</strong> {row['gravidade_lesao'] if pd.notna(row['gravidade_lesao']) else 'N/A'}</p>
                </div>
                """
                
                folium.CircleMarker(
                    location=[row['latitude'], row['longitude']],
                    radius=3,
                    popup=folium.Popup(popup_text, max_width=300),
                    color='black',
                    weight=1,
                    fillColor=cor,
                    fillOpacity=0.7,
                    tooltip=f"{ano} - {row['gravidade_lesao']}"
                ).add_to(grupos_interligados[nome_grupo])
    
    # Grupos por tipo de veículo (todos os anos) - otimizado
    for tipo in tipos_principais:
        if pd.notna(tipo) and tipo != 'Não informado':
            nome_grupo = f'🚗 {tipo} (Todos os anos)'
            grupos_interligados[nome_grupo] = folium.FeatureGroup(name=nome_grupo)
            
            df_tipo = df_unique[df_unique['tipos_veiculo'] == tipo]
            if len(df_tipo) > 0:
                df_sample = df_tipo.sample(n=min(800, len(df_tipo)), random_state=42)
                
                for idx, row in df_sample.iterrows():
                    cor = cores_gravidade.get(row['gravidade_lesao'], 'gray')
                    
                    popup_text = f"""
                    <div style="font-family: Arial; font-size: 12px; width: 250px;">
                        <h4 style="margin: 0 0 10px 0; color: #2c3e50;">Sinistro #{row['id_sinistro']}</h4>
                        
                        <p><strong>📅 Data:</strong> {row['data_sinistro'] if pd.notna(row['data_sinistro']) else 'N/A'}</p>
                        <p><strong>📍 Endereço:</strong> {row['logradouro'] if pd.notna(row['logradouro']) else 'N/A'}</p>
                        
                        <p><strong>🚗 Veículos:</strong><br>{row['tipos_veiculo']}</p>
                        
                        <p><strong>⚠️ Tipo:</strong> {row['tipo_acidente_primario'] if pd.notna(row['tipo_acidente_primario']) else 'N/A'}</p>
                        
                        <p><strong>🏥 Gravidade:</strong> {row['gravidade_lesao'] if pd.notna(row['gravidade_lesao']) else 'N/A'}</p>
                    </div>
                    """
                    
                    folium.CircleMarker(
                        location=[row['latitude'], row['longitude']],
                        radius=3,
                        popup=folium.Popup(popup_text, max_width=300),
                        color='black',
                        weight=1,
                        fillColor=cor,
                        fillOpacity=0.7,
                        tooltip=f"{tipo} - {row['gravidade_lesao']}"
                    ).add_to(grupos_interligados[nome_grupo])
    
    # Adicionar todos os grupos ao mapa
    for grupo in grupos_interligados.values():
        grupo.add_to(mapa)
        print(f"  Grupo adicionado ao mapa")
    
    # Heatmap removido para simplificar o mapa
    
    # Controle de camadas
    folium.LayerControl().add_to(mapa)
    
    # Adicionar quadro de estatísticas com filtros interativos
    estatisticas_html = f'''
    <div style="position: fixed; 
                top: 10px; left: 50px; width: 350px; height: auto; 
                background-color: white; border:2px solid #3498db; z-index:9999; 
                font-size:14px; padding: 15px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
    <h4 style="margin: 0 0 15px 0; color: #2c3e50;">🗺️ Mapa de Sinistros Únicos</h4>
    
    <div>
        <p style="margin: 5px 0;"><strong>📊 Total:</strong> {len(df_unique):,} sinistros únicos</p>
        <p style="margin: 5px 0;"><strong>📅 Período:</strong> {df_unique['ano_sinistro'].min()} - {df_unique['ano_sinistro'].max()}</p>
        <p style="margin: 5px 0;"><strong>🏥 Fatais:</strong> {len(df_unique[df_unique['gravidade_lesao'] == 'FATAL']):,} ({len(df_unique[df_unique['gravidade_lesao'] == 'FATAL'])/len(df_unique)*100:.1f}%)</p>
    </div>
    
    <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid #eee;">
        <h5 style="margin: 0 0 10px 0; color: #2c3e50;">🎨 Legenda de Cores:</h5>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <span style="display: inline-block; width: 20px; height: 20px; background-color: red; border-radius: 50%; margin-right: 10px; border: 2px solid black;"></span>
            <span style="font-size: 12px;"><strong>Vermelho:</strong> FATAL</span>
        </div>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <span style="display: inline-block; width: 20px; height: 20px; background-color: orange; border-radius: 50%; margin-right: 10px; border: 2px solid black;"></span>
            <span style="font-size: 12px;"><strong>Laranja:</strong> GRAVE</span>
        </div>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <span style="display: inline-block; width: 20px; height: 20px; background-color: yellow; border-radius: 50%; margin-right: 10px; border: 2px solid black;"></span>
            <span style="font-size: 12px;"><strong>Amarelo:</strong> LEVE</span>
        </div>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <span style="display: inline-block; width: 20px; height: 20px; background-color: #654321; border-radius: 50%; margin-right: 10px; border: 2px solid black;"></span>
            <span style="font-size: 12px;"><strong>Marrom:</strong> NÃO DISPONÍVEL</span>
        </div>
    </div>
    
    <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid #eee;">
        <h5 style="margin: 0 0 10px 0; color: #2c3e50;">🎛️ Como usar os filtros:</h5>
        <ul style="margin: 0; padding-left: 20px; font-size: 12px;">
            <li><strong>📅 Ano (Todos os tipos):</strong> Mostra todos os sinistros do ano</li>
            <li><strong>🚗 Tipo (Todos os anos):</strong> Mostra todos os sinistros do tipo</li>
            <li><strong>📅 Ano + 🚗 Tipo:</strong> Combinação específica ano+tipo</li>
        </ul>
        <p style="margin: 10px 0 0 0; font-size: 11px; color: #666;">
            💡 <strong>Dica:</strong> Use o controle de camadas (canto superior direito) para alternar entre os filtros!
        </p>
    </div>
    </div>
    '''
    
    mapa.get_root().html.add_child(folium.Element(estatisticas_html))
    
    # Salvar mapa
    nome_arquivo = "mapa_sinistros_funcional.html"
    caminho_completo = os.path.join(script_dir, nome_arquivo)
    print(f"\n💾 Salvando mapa como: {caminho_completo}")
    
    try:
        mapa.save(caminho_completo)
        print(f"✅ Mapa salvo com sucesso!")
        
        # Verificar se o arquivo foi criado
        if os.path.exists(caminho_completo):
            tamanho = os.path.getsize(caminho_completo)
            print(f"📁 Arquivo criado: {caminho_completo} ({tamanho:,} bytes)")
        else:
            print(f"❌ Arquivo não foi criado!")
            
    except Exception as e:
        print(f"❌ Erro ao salvar: {e}")
        return None
    
    print("🎯 Funcionalidades do mapa:")
    print("- 🎨 Marcadores coloridos por gravidade da lesão")
    print("- 🔗 Filtros interligados: ano + tipo de veículo")
    print("- 📅 Grupos por ano (todos os tipos de veículo)")
    print("- 🚗 Grupos por tipo de veículo (todos os anos)")
    print("- 🎯 Grupos combinados específicos (ano + tipo)")
    print("- 📋 Popups informativos com detalhes de cada sinistro")
    print("- 🗺️ Interface limpa com fundo cinza")
    print("- 🎛️ Controle de camadas para alternar visualizações")
    print("- 📊 Painel informativo com instruções de uso e legenda de cores")
    
    return caminho_completo

if __name__ == "__main__":
    arquivo_gerado = main()
    if arquivo_gerado:
        print(f"\n🎉 Processo concluído! Arquivo gerado: {arquivo_gerado}")
    else:
        print(f"\n💥 Processo falhou!")
