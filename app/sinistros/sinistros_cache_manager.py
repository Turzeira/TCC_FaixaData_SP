"""
Gerenciador de cache inteligente para dados de sinistros.
Otimiza o processamento e melhora a performance do mapa.
"""

import streamlit as st
import pandas as pd
import geopandas as gpd
import hashlib
import pickle
import os
import time
from typing import Optional, Dict, Any


class SinistrosCacheManager:
    """
    Gerenciador de cache para otimizar o processamento de dados de sinistros.
    """
    
    def __init__(self, cache_dir: str = "cache"):
        """
        Inicializa o gerenciador de cache.
        
        Args:
            cache_dir: Diretório para armazenar arquivos de cache
        """
        self.cache_dir = cache_dir
        self.ensure_cache_dir()
        
    def ensure_cache_dir(self):
        """Garante que o diretório de cache existe."""
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
    
    def generate_cache_key(self, sinistros_data: gpd.GeoDataFrame, 
                          filters: Dict[str, Any]) -> str:
        """
        Gera uma chave única para o cache baseada nos dados e filtros.
        Versão otimizada com hash mais eficiente.
        
        Args:
            sinistros_data: GeoDataFrame com dados de sinistros
            filters: Dicionário com filtros aplicados
            
        Returns:
            Chave única para o cache
        """
        # Criar string com dados relevantes para o cache - OTIMIZADO
        data_hash = hashlib.md5()
        
        # Hash dos dados principais - mais eficiente
        if not sinistros_data.empty:
            # Usar shape e hash dos IDs em uma única operação
            data_hash.update(f"{sinistros_data.shape[0]}_{sinistros_data.shape[1]}".encode())
            
            # Hash dos IDs de forma mais eficiente (usar hash do numpy array)
            if 'id_sinistro' in sinistros_data.columns:
                id_hash = hash(tuple(sinistros_data['id_sinistro'].head(50).values))
                data_hash.update(str(id_hash).encode())
        
        # Hash dos filtros - mais eficiente usando tuple
        filters_tuple = tuple(sorted((k, tuple(v) if isinstance(v, list) else v) 
                                     for k, v in filters.items() if v))
        data_hash.update(str(filters_tuple).encode())
        
        return data_hash.hexdigest()
    
    def get_cached_data(self, cache_key: str) -> Optional[gpd.GeoDataFrame]:
        """
        Recupera dados do cache com otimização para resposta rápida.
        
        Args:
            cache_key: Chave do cache
            
        Returns:
            GeoDataFrame em cache ou None se não encontrado
        """
        cache_file = os.path.join(self.cache_dir, f"sinistros_{cache_key}.pkl")
        
        if os.path.exists(cache_file):
            try:
                # Verificar se o arquivo não está muito antigo (max 2 horas)
                file_age = time.time() - os.path.getmtime(cache_file)
                if file_age > 7200:  # 2 horas para melhor performance
                    # Cache muito antigo, remover para forçar atualização
                    os.remove(cache_file)
                    self._log_cache_miss()
                    return None
                
                with open(cache_file, 'rb') as f:
                    cached_data = pickle.load(f)
                    self._log_cache_hit()
                    return cached_data
            except Exception as e:
                # Em caso de erro, remover cache corrompido
                try:
                    os.remove(cache_file)
                except:
                    pass
                self._log_cache_miss()
                return None
        else:
            self._log_cache_miss()
            return None
    
    def _log_cache_hit(self):
        """Registra hit no cache."""
        try:
            from ..core.performance_monitor import get_performance_monitor
            monitor = get_performance_monitor()
            monitor.log_cache_hit()
        except:
            pass  # Falha silenciosa
    
    def _log_cache_miss(self):
        """Registra miss no cache."""
        try:
            from ..core.performance_monitor import get_performance_monitor
            monitor = get_performance_monitor()
            monitor.log_cache_miss()
        except:
            pass  # Falha silenciosa
    
    def save_to_cache(self, cache_key: str, data: gpd.GeoDataFrame):
        """
        Salva dados no cache.
        
        Args:
            cache_key: Chave do cache
            data: GeoDataFrame para salvar
        """
        cache_file = os.path.join(self.cache_dir, f"sinistros_{cache_key}.pkl")
        
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(data, f)
        except Exception as e:
            st.warning(f"⚠️ Erro ao salvar cache: {str(e)}")
    
    def process_sinistros_with_cache(self, sinistros_data: gpd.GeoDataFrame, 
                                   filters: Dict[str, Any]) -> gpd.GeoDataFrame:
        """
        Processa dados de sinistros com cache inteligente.
        
        Args:
            sinistros_data: GeoDataFrame com dados de sinistros
            filters: Dicionário com filtros aplicados
            
        Returns:
            GeoDataFrame processado
        """
        # Gerar chave do cache
        cache_key = self.generate_cache_key(sinistros_data, filters)
        
        # Tentar recuperar do cache
        cached_data = self.get_cached_data(cache_key)
        if cached_data is not None:
            return cached_data
        
        # Se não estiver em cache, processar
        start_time = time.time()
        
        # Processar dados (aplicar filtros, etc.)
        processed_data = self._process_sinistros_data(sinistros_data, filters)
        
        # Salvar no cache
        self.save_to_cache(cache_key, processed_data)
        
        processing_time = time.time() - start_time
        # Mensagem de processamento removida para interface mais limpa
        
        return processed_data
    
    def _process_sinistros_data(self, sinistros_data: gpd.GeoDataFrame, 
                               filters: Dict[str, Any]) -> gpd.GeoDataFrame:
        """
        Processa os dados de sinistros aplicando filtros e otimizações.
        Versão otimizada com filtros combinados e operações vetorizadas.
        
        Args:
            sinistros_data: GeoDataFrame com dados de sinistros
            filters: Dicionário com filtros aplicados
            
        Returns:
            GeoDataFrame processado
        """
        if sinistros_data.empty:
            return sinistros_data
        
        # Aplicar filtros de forma otimizada - combinando múltiplos filtros em uma única operação
        # Em vez de múltiplas operações sequenciais, criar máscara combinada
        mask = pd.Series(True, index=sinistros_data.index)
        
        # Aplicar filtros usando operações vetorizadas
        if filters.get('faixas_selecionadas'):
            mask &= sinistros_data['nome_faixa_azul'].isin(filters['faixas_selecionadas'])
        
        if filters.get('gravidades_selecionadas'):
            mask &= sinistros_data['gravidade'].isin(filters['gravidades_selecionadas'])
        
        if filters.get('tipos_vitima_selecionados'):
            mask &= sinistros_data['tipo_vitima'].isin(filters['tipos_vitima_selecionados'])
        
        if filters.get('tipos_analise_selecionados'):
            mask &= sinistros_data['tipo_analise_periodo'].isin(filters['tipos_analise_selecionados'])
        
        # Aplicar filtro por período se especificado
        if filters.get('periodo_selecionado'):
            mask &= sinistros_data['periodo_relativo'].isin(filters['periodo_selecionado'])
        
        # Aplicar máscara combinada de uma vez (mais eficiente que múltiplas filtragens)
        processed_data = sinistros_data[mask].copy()
        
        # Otimizações de performance
        processed_data = self._optimize_dataframe(processed_data)
        
        return processed_data
    
    def _optimize_dataframe(self, gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        """
        Aplica otimizações ao GeoDataFrame para melhor performance.
        
        Args:
            gdf: GeoDataFrame para otimizar
            
        Returns:
            GeoDataFrame otimizado
        """
        if gdf.empty:
            return gdf
        
        # Remover colunas desnecessárias se existirem
        columns_to_keep = [
            'id_sinistro', 'nome_faixa_azul', 'data_acidente', 'periodo_relativo',
            'periodo_descricao', 'gravidade', 'tipo_vitima', 'vitimas_fatais',
            'vitimas_graves', 'vitimas_leves', 'vitimas_nao_disponivel',
            'total_vitimas', 'logradouro', 'latitude', 'longitude', 'geometry'
        ]
        
        existing_columns = [col for col in columns_to_keep if col in gdf.columns]
        optimized_gdf = gdf[existing_columns].copy()
        
        # Otimizar tipos de dados para reduzir uso de memória (com tolerância a NaN)
        if 'id_sinistro' in optimized_gdf.columns:
            optimized_gdf['id_sinistro'] = pd.to_numeric(optimized_gdf['id_sinistro'], errors='coerce').fillna(-1).astype('int32')
        optimized_gdf['vitimas_fatais'] = optimized_gdf['vitimas_fatais'].astype('int8')
        optimized_gdf['vitimas_graves'] = optimized_gdf['vitimas_graves'].astype('int8')
        optimized_gdf['vitimas_leves'] = optimized_gdf['vitimas_leves'].astype('int8')
        optimized_gdf['total_vitimas'] = optimized_gdf['total_vitimas'].astype('int8')
        
        # Otimizar coordenadas - tratar valores NaN primeiro
        if 'latitude' in optimized_gdf.columns:
            optimized_gdf['latitude'] = pd.to_numeric(optimized_gdf['latitude'], errors='coerce').astype('float32')
        if 'longitude' in optimized_gdf.columns:
            optimized_gdf['longitude'] = pd.to_numeric(optimized_gdf['longitude'], errors='coerce').astype('float32')
        
        # Remover linhas com coordenadas inválidas (NaN)
        if 'latitude' in optimized_gdf.columns and 'longitude' in optimized_gdf.columns:
            optimized_gdf = optimized_gdf.dropna(subset=['latitude', 'longitude'])
        
        # Otimizar colunas categóricas
        categorical_columns = ['nome_faixa_azul', 'periodo_relativo', 'periodo_descricao', 
                              'gravidade', 'tipo_vitima', 'logradouro']
        for col in categorical_columns:
            if col in optimized_gdf.columns:
                optimized_gdf[col] = optimized_gdf[col].astype('category')
        
        # Otimizar data
        if 'data_acidente' in optimized_gdf.columns:
            optimized_gdf['data_acidente'] = pd.to_datetime(optimized_gdf['data_acidente'])
        
        return optimized_gdf
    
    def clear_cache(self):
        """Limpa todos os arquivos de cache."""
        if os.path.exists(self.cache_dir):
            for file in os.listdir(self.cache_dir):
                if file.startswith('sinistros_') and file.endswith('.pkl'):
                    os.remove(os.path.join(self.cache_dir, file))
            st.success("🗑️ Cache limpo com sucesso!")
    
    def get_cache_info(self) -> Dict[str, Any]:
        """
        Retorna informações sobre o cache.
        
        Returns:
            Dicionário com informações do cache
        """
        if not os.path.exists(self.cache_dir):
            return {'cache_files': 0, 'total_size_mb': 0}
        
        cache_files = [f for f in os.listdir(self.cache_dir) 
                      if f.startswith('sinistros_') and f.endswith('.pkl')]
        
        total_size = 0
        for file in cache_files:
            file_path = os.path.join(self.cache_dir, file)
            total_size += os.path.getsize(file_path)
        
        return {
            'cache_files': len(cache_files),
            'total_size_mb': round(total_size / (1024 * 1024), 2)
        }


# Instância global do gerenciador de cache
@st.cache_resource
def get_cache_manager():
    """Retorna instância do gerenciador de cache."""
    return SinistrosCacheManager()
