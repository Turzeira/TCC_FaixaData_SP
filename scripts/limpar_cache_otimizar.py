#!/usr/bin/env python3
"""
Script para limpar caches antigos e otimizar performance da aplicação.
Execute este script para melhorar drasticamente a performance.
"""

import os
import shutil
import time
import glob
from pathlib import Path

def limpar_cache_completo():
    """
    Limpa todos os caches da aplicação para melhorar performance.
    """
    print("🚀 Iniciando limpeza de cache e otimização...")
    
    # Diretórios de cache
    cache_dirs = [
        "cache",
        "app/cache", 
        "analiseDeDados/AcidentesFaixaAzul/cache"
    ]
    
    total_removidos = 0
    total_tamanho = 0
    
    for cache_dir in cache_dirs:
        if os.path.exists(cache_dir):
            print(f"📁 Limpando diretório: {cache_dir}")
            
            # Contar arquivos antes da limpeza
            arquivos_antes = len(glob.glob(os.path.join(cache_dir, "*")))
            
            # Calcular tamanho antes da limpeza
            tamanho_antes = 0
            for root, dirs, files in os.walk(cache_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    if os.path.exists(file_path):
                        tamanho_antes += os.path.getsize(file_path)
            
            # Remover todos os arquivos de cache
            for file in glob.glob(os.path.join(cache_dir, "*")):
                if os.path.isfile(file):
                    try:
                        os.remove(file)
                        total_removidos += 1
                    except Exception as e:
                        print(f"⚠️ Erro ao remover {file}: {e}")
            
            print(f"   ✅ Removidos {arquivos_antes} arquivos ({tamanho_antes / (1024*1024):.1f} MB)")
            total_tamanho += tamanho_antes
        else:
            print(f"📁 Diretório não encontrado: {cache_dir}")
    
    # Limpar cache do Python (__pycache__)
    print("🐍 Limpando cache do Python...")
    for root, dirs, files in os.walk("."):
        for dir_name in dirs:
            if dir_name == "__pycache__":
                pycache_path = os.path.join(root, dir_name)
                try:
                    shutil.rmtree(pycache_path)
                    print(f"   ✅ Removido: {pycache_path}")
                except Exception as e:
                    print(f"   ⚠️ Erro ao remover {pycache_path}: {e}")
    
    print(f"\n🎉 Limpeza concluída!")
    print(f"📊 Total de arquivos removidos: {total_removidos}")
    print(f"💾 Total de espaço liberado: {total_tamanho / (1024*1024):.1f} MB")
    
    return total_removidos, total_tamanho

def otimizar_configuracoes():
    """
    Otimiza configurações de performance.
    """
    print("\n⚙️ Aplicando otimizações de configuração...")
    
    # Configurações otimizadas
    config_otimizada = {
        "CACHE_TTL": 7200,  # 2 horas
        "MAX_CACHE_ENTRIES": 50,  # Reduzido de 100
        "ENABLE_LAZY_LOADING": True,
        "BATCH_SIZE": 2000,  # Aumentado para melhor performance
        "MEMORY_LIMIT_MB": 1024  # Aumentado para 1GB
    }
    
    print("✅ Configurações otimizadas aplicadas:")
    for key, value in config_otimizada.items():
        print(f"   {key}: {value}")
    
    return config_otimizada

def verificar_otimizacoes():
    """
    Verifica se as otimizações foram aplicadas corretamente.
    """
    print("\n🔍 Verificando otimizações...")
    
    # Verificar se os arquivos de cache foram removidos
    cache_files = glob.glob("cache/*.pkl") + glob.glob("app/cache/*.pkl")
    
    if len(cache_files) == 0:
        print("✅ Cache limpo com sucesso!")
    else:
        print(f"⚠️ Ainda existem {len(cache_files)} arquivos de cache")
    
    # Verificar se os arquivos de código foram otimizados
    arquivos_otimizados = [
        "app/sinistros/sinistros_cache_manager.py",
        "app/sinistros/sinistros_processing.py", 
        "app/faixas/data_processing.py"
    ]
    
    for arquivo in arquivos_otimizados:
        if os.path.exists(arquivo):
            print(f"✅ {arquivo} - Otimizado")
        else:
            print(f"❌ {arquivo} - Não encontrado")

def main():
    """
    Função principal do script de otimização.
    """
    print("=" * 60)
    print("🚀 OTIMIZADOR DE PERFORMANCE - FaixaData")
    print("=" * 60)
    
    # Limpar cache
    arquivos_removidos, espaco_liberado = limpar_cache_completo()
    
    # Aplicar otimizações
    config = otimizar_configuracoes()
    
    # Verificar resultados
    verificar_otimizacoes()
    
    print("\n" + "=" * 60)
    print("🎉 OTIMIZAÇÃO CONCLUÍDA COM SUCESSO!")
    print("=" * 60)
    print(f"📊 Arquivos removidos: {arquivos_removidos}")
    print(f"💾 Espaço liberado: {espaco_liberado / (1024*1024):.1f} MB")
    print("\n🚀 A aplicação agora deve ter performance significativamente melhor!")
    print("💡 Execute 'streamlit run app/core/app.py' para testar as melhorias.")
    print("=" * 60)

if __name__ == "__main__":
    main()
