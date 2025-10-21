# -*- coding: utf-8 -*-
"""
Gerador de Todos os Mapas - Faixas Azuis
=========================================

Este script executa todos os 9 mapas solicitados de uma vez:
- 3 mapas de acidentes ANTES (10m, 30m, 50m)
- 3 mapas de acidentes DEPOIS (10m, 30m, 50m)  
- 3 mapas comparativos (10m, 30m, 50m)

ESPECIFICAÇÕES:
- Mapas ANTES: Faixas azuis com intensidade variando (5 classes)
- Mapas DEPOIS: Faixas vermelhas com intensidade variando (5 classes)
- Mapas Comparativos: Verde (diminuição), Laranja (neutra), Vermelho (aumento)
"""

import sys
import os
from datetime import datetime

def executar_script(script_name, description):
    """Executa um script e captura o resultado"""
    print(f"\n{'='*80}")
    print(f"🚀 Executando: {description}")
    print(f"📁 Script: {script_name}")
    print(f"{'='*80}")
    
    try:
        # Importar e executar o módulo
        module_name = script_name.replace('.py', '')
        module = __import__(module_name)
        
        # Executar a função main se existir
        if hasattr(module, 'main'):
            module.main()
            print(f"✅ {description} - CONCLUÍDO COM SUCESSO!")
            return True
        else:
            print(f"❌ {description} - ERRO: Função main não encontrada!")
            return False
            
    except Exception as e:
        print(f"❌ {description} - ERRO: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Função principal para executar todos os mapas"""
    print("🚀 GERADOR DE TODOS OS MAPAS - FAIXAS AZUIS")
    print("="*80)
    print("📋 Este script irá gerar todos os 9 mapas solicitados:")
    print("   • 3 mapas de acidentes ANTES (10m, 30m, 50m)")
    print("   • 3 mapas de acidentes DEPOIS (10m, 30m, 50m)")
    print("   • 3 mapas comparativos (10m, 30m, 50m)")
    print("="*80)
    
    # Lista de scripts para executar
    scripts = [
        # Mapas ANTES
        ("gerar_mapa_acidentes_antes_10m.py", "Mapa - Acidentes ANTES (Buffer 10m)"),
        ("gerar_mapa_acidentes_antes_30m.py", "Mapa - Acidentes ANTES (Buffer 30m)"),
        ("gerar_mapa_acidentes_antes_50m.py", "Mapa - Acidentes ANTES (Buffer 50m)"),
        
        # Mapas DEPOIS
        ("gerar_mapa_acidentes_depois_10m.py", "Mapa - Acidentes DEPOIS (Buffer 10m)"),
        ("gerar_mapa_acidentes_depois_30m.py", "Mapa - Acidentes DEPOIS (Buffer 30m)"),
        ("gerar_mapa_acidentes_depois_50m.py", "Mapa - Acidentes DEPOIS (Buffer 50m)"),
        
        # Mapas Comparativos
        ("gerar_mapa_comparativo_10m.py", "Mapa - Comparativo (Buffer 10m)"),
        ("gerar_mapa_comparativo_30m.py", "Mapa - Comparativo (Buffer 30m)"),
        ("gerar_mapa_comparativo_50m.py", "Mapa - Comparativo (Buffer 50m)")
    ]
    
    # Contadores
    sucessos = 0
    erros = 0
    inicio_total = datetime.now()
    
    # Executar cada script
    for i, (script_name, description) in enumerate(scripts, 1):
        print(f"\n📊 Progresso: {i}/{len(scripts)}")
        
        # Verificar se o arquivo existe
        if not os.path.exists(script_name):
            print(f"❌ {description} - ERRO: Arquivo {script_name} não encontrado!")
            erros += 1
            continue
        
        # Executar o script
        if executar_script(script_name, description):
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
        print(f"\n🎉 TODOS OS MAPAS FORAM GERADOS COM SUCESSO!")
        print("\n📁 Arquivos gerados:")
        print("   • mapa_acidentes_antes_10m.html")
        print("   • mapa_acidentes_antes_30m.html")
        print("   • mapa_acidentes_antes_50m.html")
        print("   • mapa_acidentes_depois_10m.html")
        print("   • mapa_acidentes_depois_30m.html")
        print("   • mapa_acidentes_depois_50m.html")
        print("   • mapa_comparativo_10m.html")
        print("   • mapa_comparativo_30m.html")
        print("   • mapa_comparativo_50m.html")
        
        print("\n🔍 Descrição dos mapas:")
        print("   📘 Mapas ANTES: Faixas azuis com intensidade variando (5 classes)")
        print("   📕 Mapas DEPOIS: Faixas vermelhas com intensidade variando (5 classes)")
        print("   📊 Mapas Comparativos:")
        print("      • Verde: diminuição de acidentes")
        print("      • Laranja: neutra (sem alteração)")
        print("      • Vermelho: aumento de acidentes")
        
    elif sucessos > 0:
        print(f"\n⚠️ {sucessos} mapas foram gerados com sucesso, {erros} falharam.")
        print("Verifique os erros acima para corrigir os problemas.")
    else:
        print(f"\n❌ NENHUM MAPA FOI GERADO COM SUCESSO!")
        print("Verifique os erros acima e corrija os problemas antes de tentar novamente.")

if __name__ == "__main__":
    main()
