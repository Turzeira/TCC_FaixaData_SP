#!/usr/bin/env python3
"""
Script para testar a performance da aplicação após otimizações.
"""

import time
import sys
import os
import psutil
from pathlib import Path

# Adicionar o diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

def testar_carregamento_dados():
    """Testa o carregamento de dados de sinistros."""
    print("🧪 Testando carregamento de dados de sinistros...")
    
    try:
        from app.sinistros.sinistros_processing import load_sinistros_data
        
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 / 1024
        
        # Carregar dados
        sinistros_data = load_sinistros_data()
        
        end_time = time.time()
        end_memory = psutil.Process().memory_info().rss / 1024 / 1024
        
        processing_time = end_time - start_time
        memory_used = end_memory - start_memory
        
        print(f"✅ Dados carregados em {processing_time:.2f} segundos")
        print(f"💾 Memória utilizada: {memory_used:.1f} MB")
        
        # Verificar dados carregados
        total_sinistros = sum(len(gdf) for gdf in sinistros_data.values() if not gdf.empty)
        print(f"📊 Total de sinistros carregados: {total_sinistros}")
        
        return {
            'processing_time': processing_time,
            'memory_used': memory_used,
            'total_sinistros': total_sinistros,
            'success': True
        }
        
    except Exception as e:
        print(f"❌ Erro no carregamento: {e}")
        return {'success': False, 'error': str(e)}

def testar_cache_performance():
    """Testa a performance do sistema de cache."""
    print("\n🧪 Testando sistema de cache...")
    
    try:
        from app.sinistros.sinistros_cache_manager import get_cache_manager
        
        cache_manager = get_cache_manager()
        
        # Testar cache info
        cache_info = cache_manager.get_cache_info()
        print(f"📁 Arquivos em cache: {cache_info['cache_files']}")
        print(f"💾 Tamanho do cache: {cache_info['total_size_mb']} MB")
        
        return {
            'cache_files': cache_info['cache_files'],
            'cache_size_mb': cache_info['total_size_mb'],
            'success': True
        }
        
    except Exception as e:
        print(f"❌ Erro no teste de cache: {e}")
        return {'success': False, 'error': str(e)}

def testar_carregamento_faixas():
    """Testa o carregamento de dados de faixas."""
    print("\n🧪 Testando carregamento de dados de faixas...")
    
    try:
        from app.faixas.data_processing import load_geodataframes
        
        geodata_dir = "geodata"
        if not os.path.exists(geodata_dir):
            print(f"⚠️ Diretório {geodata_dir} não encontrado")
            return {'success': False, 'error': 'Diretório geodata não encontrado'}
        
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 / 1024
        
        # Carregar dados
        gdf_existing, gdf_future = load_geodataframes(geodata_dir)
        
        end_time = time.time()
        end_memory = psutil.Process().memory_info().rss / 1024 / 1024
        
        processing_time = end_time - start_time
        memory_used = end_memory - start_memory
        
        print(f"✅ Faixas carregadas em {processing_time:.2f} segundos")
        print(f"💾 Memória utilizada: {memory_used:.1f} MB")
        print(f"📊 Faixas existentes: {len(gdf_existing)}")
        print(f"📊 Faixas futuras: {len(gdf_future)}")
        
        return {
            'processing_time': processing_time,
            'memory_used': memory_used,
            'existing_count': len(gdf_existing),
            'future_count': len(gdf_future),
            'success': True
        }
        
    except Exception as e:
        print(f"❌ Erro no carregamento de faixas: {e}")
        return {'success': False, 'error': str(e)}

def testar_otimizacoes_memoria():
    """Testa as otimizações de memória."""
    print("\n🧪 Testando otimizações de memória...")
    
    try:
        import pandas as pd
        import geopandas as gpd
        
        # Criar dados de teste
        data = {
            'id': range(1000),
            'texto': ['teste'] * 1000,
            'numero': [1.5] * 1000,
            'categoria': ['A', 'B', 'C'] * 333 + ['A']
        }
        
        # Teste sem otimização
        df_normal = pd.DataFrame(data)
        memory_normal = df_normal.memory_usage(deep=True).sum() / 1024
        
        # Teste com otimização
        df_optimized = df_normal.copy()
        df_optimized['id'] = df_optimized['id'].astype('int32')
        df_optimized['texto'] = df_optimized['texto'].astype('category')
        df_optimized['numero'] = df_optimized['numero'].astype('float32')
        df_optimized['categoria'] = df_optimized['categoria'].astype('category')
        
        memory_optimized = df_optimized.memory_usage(deep=True).sum() / 1024
        
        reduction = ((memory_normal - memory_optimized) / memory_normal) * 100
        
        print(f"📊 Memória normal: {memory_normal:.1f} KB")
        print(f"📊 Memória otimizada: {memory_optimized:.1f} KB")
        print(f"📈 Redução: {reduction:.1f}%")
        
        return {
            'memory_normal_kb': memory_normal,
            'memory_optimized_kb': memory_optimized,
            'reduction_percent': reduction,
            'success': True
        }
        
    except Exception as e:
        print(f"❌ Erro no teste de memória: {e}")
        return {'success': False, 'error': str(e)}

def main():
    """Função principal do teste de performance."""
    print("=" * 60)
    print("🚀 TESTE DE PERFORMANCE - FaixaData")
    print("=" * 60)
    
    resultados = {}
    
    # Teste 1: Carregamento de dados de sinistros
    resultados['sinistros'] = testar_carregamento_dados()
    
    # Teste 2: Sistema de cache
    resultados['cache'] = testar_cache_performance()
    
    # Teste 3: Carregamento de faixas
    resultados['faixas'] = testar_carregamento_faixas()
    
    # Teste 4: Otimizações de memória
    resultados['memoria'] = testar_otimizacoes_memoria()
    
    # Resumo dos resultados
    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES")
    print("=" * 60)
    
    sucessos = sum(1 for r in resultados.values() if r.get('success', False))
    total = len(resultados)
    
    print(f"✅ Testes bem-sucedidos: {sucessos}/{total}")
    
    if resultados['sinistros'].get('success'):
        print(f"⚡ Carregamento de sinistros: {resultados['sinistros']['processing_time']:.2f}s")
        print(f"💾 Memória sinistros: {resultados['sinistros']['memory_used']:.1f} MB")
    
    if resultados['faixas'].get('success'):
        print(f"⚡ Carregamento de faixas: {resultados['faixas']['processing_time']:.2f}s")
        print(f"💾 Memória faixas: {resultados['faixas']['memory_used']:.1f} MB")
    
    if resultados['memoria'].get('success'):
        print(f"📈 Redução de memória: {resultados['memoria']['reduction_percent']:.1f}%")
    
    if resultados['cache'].get('success'):
        print(f"📁 Arquivos em cache: {resultados['cache']['cache_files']}")
        print(f"💾 Tamanho do cache: {resultados['cache']['cache_size_mb']} MB")
    
    print("\n🎉 Teste de performance concluído!")
    print("💡 Execute 'streamlit run app/core/app.py' para testar a aplicação.")
    print("=" * 60)

if __name__ == "__main__":
    main()
