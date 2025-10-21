#!/usr/bin/env python3
"""
Script de teste para verificar se o caminho do arquivo está correto
"""

import pandas as pd
import os

def test_file_path():
    """Testa se o arquivo pode ser carregado"""
    arquivo = '../../base_motocicleta_filtrada (5).csv'
    
    print(f"🔍 Testando caminho: {arquivo}")
    print(f"📁 Caminho absoluto: {os.path.abspath(arquivo)}")
    print(f"✅ Arquivo existe: {os.path.exists(arquivo)}")
    
    if os.path.exists(arquivo):
        try:
            # Tentar carregar apenas as primeiras linhas
            df = pd.read_csv(arquivo, sep=';', low_memory=False, nrows=5)
            print(f"📊 Primeiras 5 linhas carregadas com sucesso!")
            print(f"📋 Colunas: {list(df.columns)[:5]}...")
            print(f"📏 Shape: {df.shape}")
            return True
        except Exception as e:
            print(f"❌ Erro ao carregar arquivo: {e}")
            return False
    else:
        print("❌ Arquivo não encontrado!")
        return False

if __name__ == "__main__":
    test_file_path()
