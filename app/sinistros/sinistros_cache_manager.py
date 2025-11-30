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
        Versão ULTRA-OTIMIZADA com hash mais eficiente e menos processamento.
        
        Args:
            sinistros_data: GeoDataFrame com dados de sinistros
            filters: Dicionário com filtros aplicados
            
        Returns:
            Chave única para o cache
        """
        # OTIMIZAÇÃO: Usar hashlib.sha256 com atualizações mais eficientes
        data_hash = hashlib.sha256()
        
        # OTIMIZAÇÃO: Hash dos dados principais - usar apenas informações essenciais
        if not sinistros_data.empty:
            # Usar shape, número de linhas e hash rápido dos primeiros IDs
            rows, cols = sinistros_data.shape
            data_hash.update(f"{rows}_{cols}".encode())
            
            # OTIMIZAÇÃO: Hash apenas dos primeiros e últimos IDs (mais rápido)
            if 'id_sinistro' in sinistros_data.columns:
                id_series = sinistros_data['id_sinistro']
                # Pegar primeiros 10 e últimos 10 IDs para hash rápido
                sample_ids = pd.concat([id_series.head(10), id_series.tail(10)])
                id_hash = hash(tuple(sample_ids.values))
                data_hash.update(str(id_hash).encode())
        
        # OTIMIZAÇÃO: Hash dos filtros - mais eficiente, evitar ordenação quando possível
        # Converter filtros para formato hashável de forma mais rápida
        filters_data = []
        for k, v in filters.items():
            if v:  # Apenas incluir filtros não vazios
                if isinstance(v, list):
                    # OTIMIZAÇÃO: Usar tuple diretamente sem ordenação quando não necessário
                    filters_data.append((k, tuple(sorted(v) if len(v) < 100 else v)))
                else:
                    filters_data.append((k, v))
        
        # OTIMIZAÇÃO: Criar hash do tuple sem converter para string primeiro
        filters_tuple = tuple(filters_data)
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
        Versão ULTRA-OTIMIZADA com filtros combinados e operações vetorizadas.
        
        Args:
            sinistros_data: GeoDataFrame com dados de sinistros
            filters: Dicionário com filtros aplicados
            
        Returns:
            GeoDataFrame processado
        """
        if sinistros_data.empty:
            return sinistros_data
        
        # OTIMIZAÇÃO: Verificar se há filtros antes de criar máscara
        has_filters = any(filters.values())
        if not has_filters:
            # Se não há filtros, apenas otimizar e retornar
            return self._optimize_dataframe(sinistros_data.copy())
        
        # OTIMIZAÇÃO: Aplicar filtros de forma otimizada - criar máscara combinada
        # Usar numpy array para melhor performance quando possível
        mask = pd.Series(True, index=sinistros_data.index, dtype='bool')
        
        # OTIMIZAÇÃO: Aplicar filtros usando operações vetorizadas com verificação de existência
        if filters.get('faixas_selecionadas') and 'nome_faixa_azul' in sinistros_data.columns:
            faixas_set = set(filters['faixas_selecionadas'])  # Set para busca O(1)
            mask &= sinistros_data['nome_faixa_azul'].isin(faixas_set)
        
        if filters.get('gravidades_selecionadas') and 'gravidade' in sinistros_data.columns:
            gravidades_set = set(filters['gravidades_selecionadas'])
            mask &= sinistros_data['gravidade'].isin(gravidades_set)
        
        if filters.get('tipos_vitima_selecionados') and 'tipo_vitima' in sinistros_data.columns:
            tipos_set = set(filters['tipos_vitima_selecionados'])
            mask &= sinistros_data['tipo_vitima'].isin(tipos_set)
        
        if filters.get('tipos_analise_selecionados') and 'tipo_analise_periodo' in sinistros_data.columns:
            analise_set = set(filters['tipos_analise_selecionados'])
            mask &= sinistros_data['tipo_analise_periodo'].isin(analise_set)
        
        # Aplicar filtro por período se especificado
        if filters.get('periodo_selecionado') and 'periodo_relativo' in sinistros_data.columns:
            periodo_set = set(filters['periodo_selecionado'])
            mask &= sinistros_data['periodo_relativo'].isin(periodo_set)
        
        # OTIMIZAÇÃO: Aplicar máscara combinada de uma vez (mais eficiente)
        # Usar .loc para evitar cópia desnecessária se possível
        if mask.all():
            # Todos os itens passam no filtro, não precisa filtrar
            processed_data = sinistros_data.copy()
        elif not mask.any():
            # Nenhum item passa no filtro, retornar GeoDataFrame vazio
            return gpd.GeoDataFrame(columns=sinistros_data.columns, crs=sinistros_data.crs)
        else:
            # Aplicar filtro usando indexação booleana otimizada
            processed_data = sinistros_data.loc[mask].copy()
        
        # Otimizações de performance
        processed_data = self._optimize_dataframe(processed_data)
        
        return processed_data
    
    def _optimize_dataframe(self, gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        """
        Aplica otimizações ao GeoDataFrame para melhor performance.
        OTIMIZADO: Evita múltiplas cópias e operações redundantes.
        
        Args:
            gdf: GeoDataFrame para otimizar
            
        Returns:
            GeoDataFrame otimizado
        """
        if gdf.empty:
            return gdf
        
        # OTIMIZAÇÃO: Remover colunas desnecessárias apenas se houver colunas extras
        columns_to_keep = [
            'id_sinistro', 'nome_faixa_azul', 'data_acidente', 'periodo_relativo',
            'periodo_descricao', 'gravidade', 'tipo_vitima', 'vitimas_fatais',
            'vitimas_graves', 'vitimas_leves', 'vitimas_nao_disponivel',
            'total_vitimas', 'logradouro', 'latitude', 'longitude', 'geometry'
        ]
        
        # OTIMIZAÇÃO: Verificar se já tem apenas as colunas necessárias
        existing_columns = [col for col in columns_to_keep if col in gdf.columns]
        extra_columns = [col for col in gdf.columns if col not in columns_to_keep]
        
        if extra_columns:
            # Apenas copiar se houver colunas extras para remover
            optimized_gdf = gdf[existing_columns].copy()
        else:
            # Usar view se possível (mais rápido), mas copiar para evitar problemas
            optimized_gdf = gdf.copy()
        
        # OTIMIZAÇÃO: Otimizar tipos de dados em lote para melhor performance
        # Verificar tipos antes de converter para evitar operações desnecessárias
        if 'id_sinistro' in optimized_gdf.columns:
            if optimized_gdf['id_sinistro'].dtype != 'int32':
                optimized_gdf['id_sinistro'] = pd.to_numeric(
                    optimized_gdf['id_sinistro'], errors='coerce'
                ).fillna(-1).astype('int32')
        
        # OTIMIZAÇÃO: Converter colunas numéricas apenas se necessário
        numeric_cols = {
            'vitimas_fatais': 'int8',
            'vitimas_graves': 'int8',
            'vitimas_leves': 'int8',
            'vitimas_nao_disponivel': 'int8',
            'total_vitimas': 'int8'
        }
        
        for col, target_dtype in numeric_cols.items():
            if col in optimized_gdf.columns and optimized_gdf[col].dtype != target_dtype:
                optimized_gdf[col] = optimized_gdf[col].astype(target_dtype)
        
        # OTIMIZAÇÃO: Coordenadas já devem estar otimizadas, apenas verificar
        if 'latitude' in optimized_gdf.columns:
            if optimized_gdf['latitude'].dtype != 'float32':
                optimized_gdf['latitude'] = pd.to_numeric(
                    optimized_gdf['latitude'], errors='coerce', downcast='float'
                ).astype('float32')
        if 'longitude' in optimized_gdf.columns:
            if optimized_gdf['longitude'].dtype != 'float32':
                optimized_gdf['longitude'] = pd.to_numeric(
                    optimized_gdf['longitude'], errors='coerce', downcast='float'
                ).astype('float32')
        
        # OTIMIZAÇÃO: Remover linhas com coordenadas inválidas apenas se necessário
        if 'latitude' in optimized_gdf.columns and 'longitude' in optimized_gdf.columns:
            invalid_coords = optimized_gdf[['latitude', 'longitude']].isna().any(axis=1)
            if invalid_coords.any():
                optimized_gdf = optimized_gdf[~invalid_coords].copy()
        
        # OTIMIZAÇÃO: Otimizar colunas categóricas apenas se não forem já categóricas
        categorical_columns = ['nome_faixa_azul', 'periodo_relativo', 'periodo_descricao', 
                              'gravidade', 'tipo_vitima', 'logradouro']
        for col in categorical_columns:
            if col in optimized_gdf.columns and optimized_gdf[col].dtype.name != 'category':
                # OTIMIZAÇÃO: Converter para string primeiro se necessário
                if optimized_gdf[col].dtype == 'object':
                    optimized_gdf[col] = optimized_gdf[col].astype('string').astype('category')
                else:
                    optimized_gdf[col] = optimized_gdf[col].astype('category')
        
        # OTIMIZAÇÃO: Otimizar data apenas se não for datetime
        if 'data_acidente' in optimized_gdf.columns:
            if not pd.api.types.is_datetime64_any_dtype(optimized_gdf['data_acidente']):
                optimized_gdf['data_acidente'] = pd.to_datetime(optimized_gdf['data_acidente'], errors='coerce')
        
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
