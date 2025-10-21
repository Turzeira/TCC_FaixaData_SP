# -*- coding: utf-8 -*-
"""
Análise de Gráficos do CSV Híbrido das Faixas Azuis - Buffer 30m
==================================================

Este script gera gráficos analíticos utilizando o CSV gerado pelo código
gerar_csv_acidentes_atribuidos_inclusivo_hibrido.py, baseado nas análises
do código analise_efetividade_faixas_azuis_V2.py.

PRINCIPAIS ANÁLISES:
- Distribuição de acidentes por período (antes/depois)
- Efetividade por faixa azul (Aumento, Redução, Neutro)
- Análise por tipo de vítima
- Análise por gravidade dos acidentes
- Variação percentual por faixa azul
- Top 5 faixas com maior redução de acidentes (mín. 3 acidentes antes)
- Top 5 faixas com maior aumento de acidentes (mín. 2 acidentes antes)
"""

import pandas as pd
import matplotlib
matplotlib.use('TkAgg')  # Usar backend TkAgg para gráficos interativos no Windows
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from datetime import datetime, timedelta
import warnings
import os
from scipy import stats
warnings.filterwarnings('ignore')

# Configuração para exibir gráficos em português
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

class AnaliseGraficosCSVHibrido:
    """Classe para análise de gráficos do CSV híbrido das faixas azuis - buffer 30m"""
    
    def __init__(self, arquivo_csv="../GeracaoCSV/acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_30m.csv"):
        """Inicializa a análise com o arquivo CSV"""
        self.arquivo_csv = arquivo_csv
        self.df_acidentes = None
        self.resultados_analise = None
        
        # Configurações de cores
        self.cores = {
            'antes': '#3498DB',      # Azul
            'depois': '#E74C3C',     # Vermelho
            'reducao': '#2ECC71',    # Verde
            'aumento': '#E74C3C',    # Vermelho
            'neutro': '#F39C12',     # Laranja
            'logradouro': '#9B59B6', # Roxo
            'buffer': '#1ABC9C'      # Turquesa
        }
        
    def carregar_dados(self):
        """Carrega os dados do CSV"""
        print("🔄 Carregando dados do CSV híbrido...")
        print(f"📁 Arquivo: {self.arquivo_csv}")
        
        try:
            self.df_acidentes = pd.read_csv(self.arquivo_csv)
            
            # Processar datas
            self.df_acidentes['data_acidente'] = pd.to_datetime(
                self.df_acidentes['data_acidente'], 
                errors='coerce'
            )
            self.df_acidentes['data_implementacao_faixa'] = pd.to_datetime(
                self.df_acidentes['data_implementacao_faixa'], 
                format='%d/%m/%Y', 
                errors='coerce'
            )
            
            # Processar campos numéricos
            self.df_acidentes['vitimas_fatais'] = pd.to_numeric(
                self.df_acidentes['vitimas_fatais'].astype(str).str.replace(',', '.'), 
                errors='coerce'
            ).fillna(0)
            self.df_acidentes['vitimas_graves'] = pd.to_numeric(
                self.df_acidentes['vitimas_graves'].astype(str).str.replace(',', '.'), 
                errors='coerce'
            ).fillna(0)
            self.df_acidentes['vitimas_leves'] = pd.to_numeric(
                self.df_acidentes['vitimas_leves'].astype(str).str.replace(',', '.'), 
                errors='coerce'
            ).fillna(0)
            self.df_acidentes['vitimas_nao_disponivel'] = pd.to_numeric(
                self.df_acidentes['vitimas_nao_disponivel'].astype(str).str.replace(',', '.'), 
                errors='coerce'
            ).fillna(0)
            
            print(f"✅ {len(self.df_acidentes)} acidentes carregados")
            print(f"📊 {self.df_acidentes['nome_faixa_azul'].nunique()} faixas únicas")
            print(f"📅 Período: {self.df_acidentes['data_acidente'].min().strftime('%d/%m/%Y')} a {self.df_acidentes['data_acidente'].max().strftime('%d/%m/%Y')}")
            
        except Exception as e:
            print(f"❌ Erro ao carregar dados: {e}")
            raise
    
    def calcular_estatisticas_efetividade(self):
        """Calcula estatísticas de efetividade por faixa"""
        print("📊 Calculando estatísticas de efetividade...")
        
        resultados = []
        
        for nome_faixa in self.df_acidentes['nome_faixa_azul'].unique():
            df_faixa = self.df_acidentes[self.df_acidentes['nome_faixa_azul'] == nome_faixa]
            
            # Separar períodos
            acidentes_antes = df_faixa[df_faixa['periodo_relativo'] == 'ANTES']
            acidentes_depois = df_faixa[df_faixa['periodo_relativo'] == 'DEPOIS']
            
            # Calcular estatísticas básicas
            total_antes = len(acidentes_antes)
            total_depois = len(acidentes_depois)
            
            # Calcular vítimas
            vitimas_fatais_antes = acidentes_antes['vitimas_fatais'].sum()
            vitimas_fatais_depois = acidentes_depois['vitimas_fatais'].sum()
            vitimas_graves_antes = acidentes_antes['vitimas_graves'].sum()
            vitimas_graves_depois = acidentes_depois['vitimas_graves'].sum()
            vitimas_leves_antes = acidentes_antes['vitimas_leves'].sum()
            vitimas_leves_depois = acidentes_depois['vitimas_leves'].sum()
            vitimas_nao_disponivel_antes = acidentes_antes['vitimas_nao_disponivel'].sum()
            vitimas_nao_disponivel_depois = acidentes_depois['vitimas_nao_disponivel'].sum()
            
            # Calcular variação percentual
            def calcular_variacao(antes, depois):
                if antes == 0:
                    return 100 if depois > 0 else 0
                return ((depois - antes) / antes) * 100
            
            variacao_total = calcular_variacao(total_antes, total_depois)
            variacao_fatais = calcular_variacao(vitimas_fatais_antes, vitimas_fatais_depois)
            variacao_graves = calcular_variacao(vitimas_graves_antes, vitimas_graves_depois)
            variacao_leves = calcular_variacao(vitimas_leves_antes, vitimas_leves_depois)
            variacao_nao_disponivel = calcular_variacao(vitimas_nao_disponivel_antes, vitimas_nao_disponivel_depois)
            
            # Classificar efetividade (simplificado)
            if variacao_total < 0:
                efetividade = "Redução"
            elif variacao_total > 0:
                efetividade = "Aumento"
            else:
                efetividade = "Neutro"
            
            # Obter informações do período
            tipo_analise = df_faixa['tipo_analise_periodo'].iloc[0] if len(df_faixa) > 0 else "N/A"
            periodo_antes_dias = df_faixa['periodo_antes_dias'].iloc[0] if len(df_faixa) > 0 else 0
            periodo_depois_dias = df_faixa['periodo_depois_dias'].iloc[0] if len(df_faixa) > 0 else 0
            
            resultado = {
                'nome_faixa': nome_faixa,
                'tipo_analise': tipo_analise,
                'periodo_antes_dias': periodo_antes_dias,
                'periodo_depois_dias': periodo_depois_dias,
                'total_antes': total_antes,
                'total_depois': total_depois,
                'vitimas_fatais_antes': vitimas_fatais_antes,
                'vitimas_fatais_depois': vitimas_fatais_depois,
                'vitimas_graves_antes': vitimas_graves_antes,
                'vitimas_graves_depois': vitimas_graves_depois,
                'vitimas_leves_antes': vitimas_leves_antes,
                'vitimas_leves_depois': vitimas_leves_depois,
                'vitimas_nao_disponivel_antes': vitimas_nao_disponivel_antes,
                'vitimas_nao_disponivel_depois': vitimas_nao_disponivel_depois,
                'variacao_total': variacao_total,
                'variacao_fatais': variacao_fatais,
                'variacao_graves': variacao_graves,
                'variacao_leves': variacao_leves,
                'variacao_nao_disponivel': variacao_nao_disponivel,
                'efetividade': efetividade
            }
            
            resultados.append(resultado)
        
        self.resultados_analise = pd.DataFrame(resultados)
        print(f"✅ Estatísticas calculadas para {len(self.resultados_analise)} faixas")
        
        return self.resultados_analise
    
    def gerar_grafico_distribuicao_periodos(self):
        """Gera gráfico da distribuição de faixas por período de análise"""
        print("📊 Gerando gráfico de distribuição de faixas por período de análise...")
        
        # Contar faixas únicas por tipo de análise de período
        faixas_por_tipo = self.df_acidentes.groupby('nome_faixa_azul')['tipo_analise_periodo'].first().value_counts()
        
        # Simplificar os textos dos tipos de análise para melhor visualização
        def simplificar_texto_periodo(texto):
            if pd.isna(texto):
                return "Não Disponível"
            
            texto_str = str(texto).lower()
            
            # Casos específicos para períodos
            if "1 ano completo" in texto_str or "12 meses" in texto_str:
                return "12 meses"
            elif "11 meses" in texto_str:
                return "11 meses"
            elif "8 meses" in texto_str:
                return "8 meses"
            elif "adaptativo" in texto_str:
                # Extrair número de meses do texto adaptativo
                import re
                match = re.search(r'(\d+)\s*meses', texto_str)
                if match:
                    return f"{match.group(1)} meses"
                return "Adaptativo"
            elif "recente" in texto_str:
                # Extrair números de meses do texto recente
                import re
                matches = re.findall(r'(\d+)\s*meses', texto_str)
                if len(matches) >= 2:
                    return f"{matches[0]}-{matches[1]} meses"
                elif len(matches) == 1:
                    return f"{matches[0]} meses"
                return "Recente"
            elif "insuficiente" in texto_str:
                return "Insuficiente"
            else:
                return texto
        
        # Aplicar simplificação
        tipos_simplificados = faixas_por_tipo.index.map(simplificar_texto_periodo)
        
        # Criar DataFrame com tipos simplificados
        df_tipos = pd.DataFrame({
            'tipo_original': faixas_por_tipo.index,
            'tipo_simplificado': tipos_simplificados,
            'quantidade': faixas_por_tipo.values
        })
        
        # Agrupar por tipo simplificado
        contagem_final = df_tipos.groupby('tipo_simplificado')['quantidade'].sum().sort_values(ascending=False)
        
        plt.figure(figsize=(14, 8))
        
        # Definir cores para diferentes períodos
        cores_periodos = {
            '12 meses': '#2ECC71',      # Verde
            '11 meses': '#3498DB',      # Azul
            '8 meses': '#E74C3C',       # Vermelho
            'Adaptativo': '#F39C12',    # Laranja
            'Recente': '#9B59B6',       # Roxo
            'Insuficiente': '#95A5A6',  # Cinza
            'Não Disponível': '#34495E' # Cinza escuro
        }
        
        # Criar lista de cores baseada nos tipos
        cores_barras = []
        for tipo in contagem_final.index:
            if tipo in cores_periodos:
                cores_barras.append(cores_periodos[tipo])
            else:
                cores_barras.append('#BDC3C7')  # Cor padrão
        
        bars = plt.bar(range(len(contagem_final)), contagem_final.values, 
                      color=cores_barras, alpha=0.8)
        
        plt.title('Distribuição de Faixas por Período de Análise\n(Buffer 30m)', 
                 fontsize=16, fontweight='bold')
        plt.ylabel('Número de Faixas', fontsize=14, fontweight='bold')
        plt.xlabel('Período de Análise', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        
        # Configurar labels do eixo X
        plt.xticks(range(len(contagem_final)), contagem_final.index, rotation=45, ha='right')
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars, contagem_final.values):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                    str(valor), ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        # Adicionar porcentagens
        total_faixas = contagem_final.sum()
        for i, (periodo, valor) in enumerate(contagem_final.items()):
            porcentagem = (valor / total_faixas) * 100
            plt.text(i, valor/2, f'{porcentagem:.1f}%', ha='center', va='center', 
                    fontweight='bold', fontsize=12, color='white')
        
        # Adicionar legenda com total de faixas abaixo do gráfico
        plt.text(0.98, -0.15, f'Total de Faixas: {total_faixas}', 
                transform=plt.gca().transAxes, fontsize=12, fontweight='bold',
                ha='right', va='top', 
                bbox=dict(boxstyle="round,pad=0.5", facecolor='lightgreen', alpha=0.8))
        
        plt.tight_layout()
        plt.subplots_adjust(bottom=0.2)  # Deixar espaço para a legenda abaixo do gráfico
        plt.show()
    
    def gerar_grafico_efetividade_faixas(self):
        """Gera gráfico de efetividade por faixa"""
        print("📊 Gerando gráfico de efetividade por faixas...")
        
        if self.resultados_analise is None:
            self.calcular_estatisticas_efetividade()
        
        # Contar efetividade
        efetividade_counts = self.resultados_analise['efetividade'].value_counts()
        
        plt.figure(figsize=(12, 8))
        
        # Definir cores para cada tipo de efetividade
        cores_efetividade = []
        for efetividade in efetividade_counts.index:
            if 'Redução' in efetividade:
                cores_efetividade.append(self.cores['reducao'])
            elif 'Aumento' in efetividade:
                cores_efetividade.append(self.cores['aumento'])
            else:
                cores_efetividade.append(self.cores['neutro'])
        
        bars = plt.bar(efetividade_counts.index, efetividade_counts.values, 
                      color=cores_efetividade, alpha=0.8)
        
        plt.title('Distribuição de Efetividade das Faixas Azuis\n(Buffer 30m)', 
                 fontsize=16, fontweight='bold')
        plt.ylabel('Número de Faixas', fontsize=14, fontweight='bold')
        plt.xlabel('Tipo de Efetividade', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        
        # Adicionar valores nas barras (valores absolutos e porcentagem em branco dentro das barras)
        total_faixas = len(self.resultados_analise)
        for bar, valor in zip(bars, efetividade_counts.values):
            porcentagem = (valor / total_faixas) * 100
            # Posicionar o texto no centro da barra para melhor legibilidade
            altura_barra = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2, altura_barra/2, 
                    f'{valor}\n({porcentagem:.1f}%)', ha='center', va='center', 
                    fontweight='bold', fontsize=12, color='white',
                    bbox=dict(boxstyle="round,pad=0.3", facecolor='black', alpha=0.7))
        
        plt.tight_layout()
        plt.show()
    
    
    
    def gerar_grafico_tipo_vitima(self):
        """Gera gráfico de análise por tipo de vítima"""
        print("📊 Gerando gráfico de análise por tipo de vítima...")
        
        # Contar por tipo de vítima e período
        contagem_vitimas = self.df_acidentes.groupby(['tipo_vitima', 'periodo_relativo']).size().unstack(fill_value=0)
        
        plt.figure(figsize=(14, 8))
        
        # Plotar barras agrupadas
        x = np.arange(len(contagem_vitimas.index))
        width = 0.35
        
        bars1 = None
        bars2 = None
        
        if 'ANTES' in contagem_vitimas.columns:
            bars1 = plt.bar(x - width/2, contagem_vitimas['ANTES'], width, 
                           label='Antes da Implementação', color=self.cores['antes'], alpha=0.8)
        
        if 'DEPOIS' in contagem_vitimas.columns:
            bars2 = plt.bar(x + width/2, contagem_vitimas['DEPOIS'], width, 
                           label='Depois da Implementação', color=self.cores['depois'], alpha=0.8)
        
        plt.title('Distribuição por Tipo de Vítima\n(Buffer 30m)', 
                 fontsize=16, fontweight='bold')
        plt.ylabel('Número de Acidentes', fontsize=14, fontweight='bold')
        plt.xlabel('Tipo de Vítima', fontsize=14, fontweight='bold')
        plt.xticks(x, contagem_vitimas.index, rotation=45, ha='right')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Adicionar valores absolutos nas barras
        if bars1 is not None:
            for bar, valor in zip(bars1, contagem_vitimas['ANTES']):
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                        str(int(valor)), ha='center', va='bottom', 
                        fontweight='bold', fontsize=10, color='black')
        
        if bars2 is not None:
            for bar, valor in zip(bars2, contagem_vitimas['DEPOIS']):
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                        str(int(valor)), ha='center', va='bottom', 
                        fontweight='bold', fontsize=10, color='black')
        
        plt.tight_layout()
        plt.show()
    
    def gerar_grafico_gravidade_acidentes(self):
        """Gera gráfico de análise por gravidade dos acidentes"""
        print("📊 Gerando gráfico de análise por gravidade...")
        
        # Calcular totais por período
        gravidade_antes = self.df_acidentes[self.df_acidentes['periodo_relativo'] == 'ANTES']
        gravidade_depois = self.df_acidentes[self.df_acidentes['periodo_relativo'] == 'DEPOIS']
        
        vitimas_fatais_antes = gravidade_antes['vitimas_fatais'].sum()
        vitimas_fatais_depois = gravidade_depois['vitimas_fatais'].sum()
        vitimas_graves_antes = gravidade_antes['vitimas_graves'].sum()
        vitimas_graves_depois = gravidade_depois['vitimas_graves'].sum()
        vitimas_leves_antes = gravidade_antes['vitimas_leves'].sum()
        vitimas_leves_depois = gravidade_depois['vitimas_leves'].sum()
        vitimas_nao_disponivel_antes = gravidade_antes['vitimas_nao_disponivel'].sum()
        vitimas_nao_disponivel_depois = gravidade_depois['vitimas_nao_disponivel'].sum()
        
        # Criar dados para o gráfico
        categorias = ['Vítimas Fatais', 'Vítimas Graves', 'Vítimas Leves', 'Vítimas Não Disponíveis']
        antes = [vitimas_fatais_antes, vitimas_graves_antes, vitimas_leves_antes, vitimas_nao_disponivel_antes]
        depois = [vitimas_fatais_depois, vitimas_graves_depois, vitimas_leves_depois, vitimas_nao_disponivel_depois]
        
        plt.figure(figsize=(12, 8))
        
        x = np.arange(len(categorias))
        width = 0.35
        
        bars1 = plt.bar(x - width/2, antes, width, label='Antes da Implementação', 
                       color=self.cores['antes'], alpha=0.8)
        bars2 = plt.bar(x + width/2, depois, width, label='Depois da Implementação', 
                       color=self.cores['depois'], alpha=0.8)
        
        plt.title('Análise por Gravidade dos Acidentes\n(Buffer 30m)', 
                 fontsize=16, fontweight='bold')
        plt.ylabel('Número de Vítimas', fontsize=14, fontweight='bold')
        plt.xlabel('Tipo de Gravidade', fontsize=14, fontweight='bold')
        plt.xticks(x, categorias)
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars1, antes):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold')
        
        for bar, valor in zip(bars2, depois):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.show()
    
    def gerar_grafico_variacao_percentual(self):
        """Gera gráfico de variação percentual por faixa"""
        print("📊 Gerando gráfico de variação percentual por faixa...")
        
        if self.resultados_analise is None:
            self.calcular_estatisticas_efetividade()
        
        plt.figure(figsize=(16, 8))
        
        # Ordenar por variação
        df_sorted = self.resultados_analise.sort_values('variacao_total')
        
        x_pos = range(len(df_sorted))
        variacoes = df_sorted['variacao_total']
        cores = []
        for x in variacoes:
            if x < 0:
                cores.append(self.cores['reducao'])
            elif x > 0:
                cores.append(self.cores['aumento'])
            else:
                cores.append(self.cores['neutro'])
        
        bars = plt.bar(x_pos, variacoes, color=cores, alpha=0.8)
        plt.title('Variação Percentual de Acidentes por Faixa Azul\n(Buffer 30m)', fontsize=16, fontweight='bold')
        plt.ylabel('Variação (%)', fontsize=14, fontweight='bold')
        plt.xlabel('Faixas (ordenadas por variação)', fontsize=14, fontweight='bold')
        
        # Linha de referência
        plt.axhline(y=0, color='black', linestyle='-', alpha=0.5, linewidth=1)
        
        # Configurar eixos
        nomes_faixas = []
        for idx, faixa in df_sorted.iterrows():
            nome = faixa.get('nome_faixa', f'Faixa {idx}')
            if len(nome) > 35:
                nome = nome[:32] + "..."
            nomes_faixas.append(nome)
        
        plt.xticks(x_pos, nomes_faixas, rotation=45, ha='right')
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars, variacoes):
            valor_arredondado = round(valor)
            plt.text(bar.get_x() + bar.get_width()/2, 
                    bar.get_height() + (1 if valor >= 0 else -1), 
                    f'{valor_arredondado}%', ha='center', va='bottom' if valor >= 0 else 'top', 
                    fontweight='bold', fontsize=9)
        
        # Adicionar legenda explicando as cores no canto superior esquerdo
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor=self.cores['reducao'], alpha=0.8, label='Diminuição de Acidentes'),
            Patch(facecolor=self.cores['aumento'], alpha=0.8, label='Aumento de Acidentes'),
            Patch(facecolor=self.cores['neutro'], alpha=0.8, label='Sem Alteração')
        ]
        plt.legend(handles=legend_elements, loc='upper left', fontsize=10, 
                  bbox_to_anchor=(0.02, 0.98))
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def gerar_grafico_top5_reducao(self):
        """Gera gráfico das 5 faixas com maior redução de acidentes"""
        print("📊 Gerando gráfico das top 5 faixas com maior redução...")
        
        if self.resultados_analise is None:
            self.calcular_estatisticas_efetividade()
        
        # Filtrar faixas com redução e critérios robustos
        faixas_reducao = self.resultados_analise[
            (self.resultados_analise['variacao_total'] < 0) & 
            (self.resultados_analise['total_antes'] >= 3)  # Mínimo 3 acidentes antes
        ].copy()
        
        if len(faixas_reducao) == 0:
            print("   ⚠️ Nenhuma faixa com redução significativa encontrada (mín. 3 acidentes antes)")
            return
        
        # Ordenar por redução absoluta (mais robusto que percentual)
        faixas_reducao['reducao_absoluta'] = faixas_reducao['total_antes'] - faixas_reducao['total_depois']
        top5_reducao = faixas_reducao.nlargest(5, 'reducao_absoluta')
        
        plt.figure(figsize=(14, 8))
        
        x = np.arange(len(top5_reducao))
        width = 0.35
        
        antes = top5_reducao['total_antes']
        depois = top5_reducao['total_depois']
        
        # Obter nomes das faixas consolidadas (apenas nome, sem segmentos)
        nomes_faixas = []
        for idx, faixa in top5_reducao.iterrows():
            nome = faixa.get('nome_faixa', f'Faixa {idx}')
            # Truncar nome se for muito longo
            if len(nome) > 40:
                nome = nome[:37] + "..."
            nomes_faixas.append(nome)
        
        bars1 = plt.bar(x - width/2, antes, width, label='Antes da Implementação', 
                       color=self.cores['antes'], alpha=0.8)
        bars2 = plt.bar(x + width/2, depois, width, label='Depois da Implementação', 
                       color=self.cores['reducao'], alpha=0.8)
        
        plt.title('Top 5 Faixas com Maior Redução de Acidentes\n(Buffer 30m - Mín. 3 acidentes antes)', fontsize=14, fontweight='bold')
        plt.ylabel('Número de Acidentes')
        plt.xlabel('Faixas Azuis')
        plt.xticks(x, nomes_faixas, rotation=45, ha='right')
        plt.legend()
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars1, antes):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        for bar, valor in zip(bars2, depois):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        # Adicionar métricas combinadas (absoluta + percentual)
        for i, (idx, faixa) in enumerate(top5_reducao.iterrows()):
            variacao_percentual = round(faixa['variacao_total'])
            reducao_absoluta = int(faixa['reducao_absoluta'])
            plt.text(i, max(antes.iloc[i], depois.iloc[i]) + 0.5, 
                    f'-{reducao_absoluta} acidentes\n({variacao_percentual}%)', 
                    ha='center', va='bottom', 
                    fontweight='bold', fontsize=9, color=self.cores['reducao'])
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def gerar_grafico_top5_aumento(self):
        """Gera gráfico das 5 faixas com maior aumento de acidentes"""
        print("📊 Gerando gráfico das top 5 faixas com maior aumento...")
        
        if self.resultados_analise is None:
            self.calcular_estatisticas_efetividade()
        
        # Filtrar faixas com aumento e critérios robustos
        faixas_aumento = self.resultados_analise[
            (self.resultados_analise['variacao_total'] > 0) & 
            (self.resultados_analise['total_antes'] >= 2)  # Mínimo 2 acidentes antes
        ].copy()
        
        if len(faixas_aumento) == 0:
            print("   ⚠️ Nenhuma faixa com aumento significativo encontrada (mín. 2 acidentes antes)")
            return
        
        # Ordenar por aumento absoluto (mais robusto que percentual)
        faixas_aumento['aumento_absoluto'] = faixas_aumento['total_depois'] - faixas_aumento['total_antes']
        top5_aumento = faixas_aumento.nlargest(5, 'aumento_absoluto')
        
        plt.figure(figsize=(14, 8))
        
        x = np.arange(len(top5_aumento))
        width = 0.35
        
        antes = top5_aumento['total_antes']
        depois = top5_aumento['total_depois']
        
        # Obter nomes das faixas consolidadas (apenas nome, sem segmentos)
        nomes_faixas = []
        for idx, faixa in top5_aumento.iterrows():
            nome = faixa.get('nome_faixa', f'Faixa {idx}')
            # Truncar nome se for muito longo
            if len(nome) > 40:
                nome = nome[:37] + "..."
            nomes_faixas.append(nome)
        
        bars1 = plt.bar(x - width/2, antes, width, label='Antes da Implementação', 
                       color=self.cores['antes'], alpha=0.8)
        bars2 = plt.bar(x + width/2, depois, width, label='Depois da Implementação', 
                       color=self.cores['aumento'], alpha=0.8)
        
        plt.title('Top 5 Faixas com Maior Aumento de Acidentes\n(Buffer 30m - Mín. 2 acidentes antes)', fontsize=14, fontweight='bold')
        plt.ylabel('Número de Acidentes')
        plt.xlabel('Faixas Azuis')
        plt.xticks(x, nomes_faixas, rotation=45, ha='right')
        plt.legend()
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars1, antes):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        for bar, valor in zip(bars2, depois):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        # Adicionar métricas combinadas (absoluta + percentual)
        for i, (idx, faixa) in enumerate(top5_aumento.iterrows()):
            variacao_percentual = round(faixa['variacao_total'])
            aumento_absoluto = int(faixa['aumento_absoluto'])
            plt.text(i, max(antes.iloc[i], depois.iloc[i]) + 0.5, 
                    f'+{aumento_absoluto} acidentes\n(+{variacao_percentual}%)', 
                    ha='center', va='bottom', 
                    fontweight='bold', fontsize=9, color=self.cores['aumento'])
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    
    def gerar_todos_graficos(self):
        """Gera todos os gráficos de análise"""
        print("🚀 Iniciando geração de todos os gráficos...")
        
        try:
            # 1. Distribuição por períodos
            self.gerar_grafico_distribuicao_periodos()
            
            # 2. Efetividade por faixas
            self.gerar_grafico_efetividade_faixas()
            
            # 3. Tipo de vítima
            self.gerar_grafico_tipo_vitima()
            
            # 4. Gravidade dos acidentes
            self.gerar_grafico_gravidade_acidentes()
            
            # 5. Variação percentual por faixa
            self.gerar_grafico_variacao_percentual()
            
            # 6. Top 5 faixas com maior redução
            self.gerar_grafico_top5_reducao()
            
            # 7. Top 5 faixas com maior aumento
            self.gerar_grafico_top5_aumento()
            
            
            print("✅ Todos os gráficos foram gerados com sucesso!")
            
        except Exception as e:
            print(f"❌ Erro ao gerar gráficos: {e}")
            import traceback
            traceback.print_exc()
    
    def imprimir_comparacao_faixas(self):
        """Imprime comparação detalhada das faixas com números de acidentes antes e depois"""
        if self.resultados_analise is None:
            print("❌ Execute a análise primeiro!")
            return
            
        print(f"\n📊 COMPARAÇÃO DAS FAIXAS - ANTES vs DEPOIS:")
        print("="*80)
        
        # Ordenar por total de acidentes (decrescente)
        df_ordenado = self.resultados_analise.sort_values('total_antes', ascending=False)
        
        # Imprimir cabeçalho
        print(f"{'FAIXA AZUL':<50} {'ANTES':<8} {'DEPOIS':<8} {'DIFERENÇA':<10} {'% MUDANÇA':<12}")
        print("-" * 80)
        
        # Imprimir cada faixa
        for idx, faixa in df_ordenado.iterrows():
            nome_faixa = faixa['nome_faixa']
            antes = faixa['total_antes']
            depois = faixa['total_depois']
            diferenca = depois - antes
            percentual = faixa['variacao_total']
            
            # Determinar símbolo da mudança
            if diferenca > 0:
                simbolo = "📈"  # Aumento
            elif diferenca < 0:
                simbolo = "📉"  # Diminuição
            else:
                simbolo = "➡️"  # Sem mudança
            
            # Truncar nome da faixa se muito longo
            nome_faixa_truncado = nome_faixa[:47] + "..." if len(nome_faixa) > 50 else nome_faixa
            
            print(f"{nome_faixa_truncado:<50} {antes:<8} {depois:<8} {diferenca:>+8} {percentual:>+10.1f}% {simbolo}")
        
        print("-" * 80)
        
        # Estatísticas gerais
        total_antes = df_ordenado['total_antes'].sum()
        total_depois = df_ordenado['total_depois'].sum()
        diferenca_total = total_depois - total_antes
        percentual_total = (diferenca_total / total_antes * 100) if total_antes > 0 else 0
        
        print(f"{'TOTAL GERAL':<50} {total_antes:<8} {total_depois:<8} {diferenca_total:>+8} {percentual_total:>+10.1f}%")
        
        # Análise de tendências
        faixas_com_aumento = len(df_ordenado[df_ordenado['variacao_total'] > 0])
        faixas_com_diminuicao = len(df_ordenado[df_ordenado['variacao_total'] < 0])
        faixas_sem_mudanca = len(df_ordenado[df_ordenado['variacao_total'] == 0])
        
        print(f"\n📈 ANÁLISE DE TENDÊNCIAS:")
        print(f"   • Faixas com AUMENTO de acidentes: {faixas_com_aumento}")
        print(f"   • Faixas com DIMINUIÇÃO de acidentes: {faixas_com_diminuicao}")
        print(f"   • Faixas SEM MUDANÇA: {faixas_sem_mudanca}")
        
        # Top 5 maiores aumentos
        maiores_aumentos = df_ordenado[df_ordenado['variacao_total'] > 0].nlargest(5, 'variacao_total')
        if len(maiores_aumentos) > 0:
            print(f"\n📈 TOP 5 MAIORES AUMENTOS:")
            for i, (idx, faixa) in enumerate(maiores_aumentos.iterrows(), 1):
                diferenca = faixa['total_depois'] - faixa['total_antes']
                print(f"   {i}. {faixa['nome_faixa']}: +{diferenca} acidentes ({faixa['variacao_total']:+.1f}%)")
        
        # Top 5 maiores diminuições
        maiores_diminuicoes = df_ordenado[df_ordenado['variacao_total'] < 0].nsmallest(5, 'variacao_total')
        if len(maiores_diminuicoes) > 0:
            print(f"\n📉 TOP 5 MAIORES DIMINUIÇÕES:")
            for i, (idx, faixa) in enumerate(maiores_diminuicoes.iterrows(), 1):
                diferenca = faixa['total_depois'] - faixa['total_antes']
                print(f"   {i}. {faixa['nome_faixa']}: {diferenca} acidentes ({faixa['variacao_total']:+.1f}%)")
        
        print("="*80)

    def salvar_estatisticas(self, arquivo_saida="estatisticas_csv_hibrido_30m.csv"):
        """Salva as estatísticas calculadas em arquivo CSV"""
        if self.resultados_analise is None:
            print("❌ Execute a análise primeiro!")
            return
        
        try:
            self.resultados_analise.to_csv(arquivo_saida, index=False, encoding='utf-8-sig')
            print(f"✅ Estatísticas salvas em: {arquivo_saida}")
        except Exception as e:
            print(f"❌ Erro ao salvar estatísticas: {e}")

def main():
    """Função principal para executar a análise de gráficos"""
    print("🚀 Análise de Gráficos do CSV Híbrido das Faixas Azuis (Buffer 30m)")
    print("="*60)
    
    # Criar instância da análise
    analise = AnaliseGraficosCSVHibrido()
    
    try:
        # 1. Carregar dados
        analise.carregar_dados()
        
        # 2. Calcular estatísticas
        analise.calcular_estatisticas_efetividade()
        
        # 3. Imprimir comparação das faixas
        analise.imprimir_comparacao_faixas()
        
        # 4. Gerar todos os gráficos
        analise.gerar_todos_graficos()
        
        # 5. Salvar estatísticas
        analise.salvar_estatisticas()
        
        print("\n🎉 Análise de gráficos concluída com sucesso!")
        
    except Exception as e:
        print(f"\n❌ Erro durante a análise: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
