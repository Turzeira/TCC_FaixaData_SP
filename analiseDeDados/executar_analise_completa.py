# -*- coding: utf-8 -*-
"""
Script Principal - Análise Completa das Faixas Azuis
====================================================

Este script executa toda a análise das faixas azuis de São Paulo:
1. Gera CSVs com acidentes atribuídos (10m, 30m, 50m)
2. Executa análises e gráficos para cada buffer
3. Gera todos os mapas de visualização

Execute este script da pasta raiz do projeto analiseDeDados.
"""

import os
import sys
import subprocess
from datetime import datetime

def executar_script(caminho_script, descricao):
    """Executa um script Python e captura o resultado"""
    print(f"\n{'='*80}")
    print(f"🚀 Executando: {descricao}")
    print(f"📁 Script: {caminho_script}")
    print(f"{'='*80}")
    
    try:
        # Executar o script
        resultado = subprocess.run([sys.executable, caminho_script], 
                                 capture_output=True, text=True, encoding='utf-8')
        
        if resultado.returncode == 0:
            print(f"✅ {descricao} - CONCLUÍDO COM SUCESSO!")
            if resultado.stdout:
                print("📋 Saída:")
                print(resultado.stdout[-500:])  # Últimas 500 caracteres
            return True
        else:
            print(f"❌ {descricao} - ERRO!")
            if resultado.stderr:
                print("🚨 Erro:")
                print(resultado.stderr[-500:])  # Últimas 500 caracteres
            return False
            
    except Exception as e:
        print(f"❌ {descricao} - EXCEÇÃO: {e}")
        return False

def main():
    """Função principal para executar toda a análise"""
    print("🚀 ANÁLISE COMPLETA DAS FAIXAS AZUIS DE SÃO PAULO")
    print("="*80)
    print("📋 Este script irá executar toda a análise:")
    print("   1. Gerar CSVs com acidentes atribuídos (10m, 30m, 50m)")
    print("   2. Executar análises e gráficos para cada buffer")
    print("   3. Gerar todos os mapas de visualização")
    print("="*80)
    
    # Verificar se estamos na pasta correta
    if not os.path.exists("Scripts"):
        print("❌ ERRO: Execute este script da pasta raiz do projeto analiseDeDados!")
        return
    
    # Lista de scripts para executar
    scripts = [
        # 1. Gerar CSVs
        ("Scripts/GeracaoCSV/gerar_csv_acidentes_atribuidos_inclusivo_hibrido_10m.py", 
         "Geração CSV - Acidentes Atribuídos (Buffer 10m)"),
        ("Scripts/GeracaoCSV/gerar_csv_acidentes_atribuidos_inclusivo_hibrido_30m.py", 
         "Geração CSV - Acidentes Atribuídos (Buffer 30m)"),
        ("Scripts/GeracaoCSV/gerar_csv_acidentes_atribuidos_inclusivo_hibrido_50m.py", 
         "Geração CSV - Acidentes Atribuídos (Buffer 50m)"),
        
        # 2. Análises e Gráficos
        ("Scripts/Analise/analise_graficos_csv_hibrido_10m.py", 
         "Análise e Gráficos (Buffer 10m)"),
        ("Scripts/Analise/analise_graficos_csv_hibrido_30m.py", 
         "Análise e Gráficos (Buffer 30m)"),
        ("Scripts/Analise/analise_graficos_csv_hibrido_50m.py", 
         "Análise e Gráficos (Buffer 50m)"),
        
        # 3. Mapas
        ("Scripts/GeracaoMapas/gerar_todos_os_mapas.py", 
         "Geração de Todos os Mapas")
    ]
    
    # Contadores
    sucessos = 0
    erros = 0
    inicio_total = datetime.now()
    
    # Executar cada script
    for i, (script_path, description) in enumerate(scripts, 1):
        print(f"\n📊 Progresso: {i}/{len(scripts)}")
        
        # Verificar se o arquivo existe
        if not os.path.exists(script_path):
            print(f"❌ {description} - ERRO: Arquivo {script_path} não encontrado!")
            erros += 1
            continue
        
        # Executar o script
        if executar_script(script_path, description):
            sucessos += 1
        else:
            erros += 1
    
    # Calcular tempo total
    fim_total = datetime.now()
    tempo_total = fim_total - inicio_total
    
    # Relatório final
    print(f"\n{'='*80}")
    print("📊 RELATÓRIO FINAL")
    print(f"{'='*80}")
    print(f"✅ Sucessos: {sucessos}")
    print(f"❌ Erros: {erros}")
    print(f"📊 Total: {sucessos + erros}")
    print(f"⏱️ Tempo total: {tempo_total}")
    
    if sucessos == len(scripts):
        print(f"\n🎉 ANÁLISE COMPLETA CONCLUÍDA COM SUCESSO!")
        print("\n📁 Arquivos gerados:")
        print("   📊 CSVs de acidentes atribuídos:")
        print("      • acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_10m.csv")
        print("      • acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_30m.csv")
        print("      • acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_50m.csv")
        print("   📈 Estatísticas:")
        print("      • estatisticas_csv_hibrido_10m.csv")
        print("      • estatisticas_csv_hibrido_30m.csv")
        print("      • estatisticas_csv_hibrido_50m.csv")
        print("   🗺️ Mapas HTML:")
        print("      • mapa_acidentes_antes_10m.html")
        print("      • mapa_acidentes_antes_30m.html")
        print("      • mapa_acidentes_antes_50m.html")
        print("      • mapa_acidentes_depois_10m.html")
        print("      • mapa_acidentes_depois_30m.html")
        print("      • mapa_acidentes_depois_50m.html")
        print("      • mapa_comparativo_10m.html")
        print("      • mapa_comparativo_30m.html")
        print("      • mapa_comparativo_50m.html")
        
        print("\n🔍 Próximos passos:")
        print("   1. Abra os mapas HTML no navegador para visualização")
        print("   2. Analise os CSVs para dados detalhados")
        print("   3. Consulte as estatísticas para resumos quantitativos")
        
    elif sucessos > 0:
        print(f"\n⚠️ {sucessos} etapas foram concluídas com sucesso, {erros} falharam.")
        print("Verifique os erros acima para corrigir os problemas.")
    else:
        print(f"\n❌ NENHUMA ETAPA FOI CONCLUÍDA COM SUCESSO!")
        print("Verifique os erros acima e corrija os problemas antes de tentar novamente.")

if __name__ == "__main__":
    main()
