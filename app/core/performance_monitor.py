"""
Sistema de monitoramento de performance para a aplicação.
Acompanha métricas de cache, tempo de processamento e uso de memória.
"""

import streamlit as st
import time
import psutil
import os
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

class PerformanceMonitor:
    """
    Monitor de performance para acompanhar otimizações.
    """
    
    def __init__(self):
        self.start_time = time.time()
        self.metrics = {
            'cache_hits': 0,
            'cache_misses': 0,
            'processing_times': [],
            'memory_usage': [],
            'data_loaded': 0
        }
    
    def log_cache_hit(self):
        """Registra um hit no cache."""
        self.metrics['cache_hits'] += 1
    
    def log_cache_miss(self):
        """Registra um miss no cache."""
        self.metrics['cache_misses'] += 1
    
    def log_processing_time(self, operation: str, duration: float):
        """Registra tempo de processamento de uma operação."""
        self.metrics['processing_times'].append({
            'operation': operation,
            'duration': duration,
            'timestamp': datetime.now()
        })
    
    def log_memory_usage(self):
        """Registra uso atual de memória."""
        process = psutil.Process(os.getpid())
        memory_mb = process.memory_info().rss / 1024 / 1024
        self.metrics['memory_usage'].append({
            'memory_mb': memory_mb,
            'timestamp': datetime.now()
        })
    
    def log_data_loaded(self, size_mb: float):
        """Registra quantidade de dados carregados."""
        self.metrics['data_loaded'] += size_mb
    
    def get_cache_efficiency(self) -> float:
        """Calcula eficiência do cache."""
        total_requests = self.metrics['cache_hits'] + self.metrics['cache_misses']
        if total_requests == 0:
            return 0.0
        return (self.metrics['cache_hits'] / total_requests) * 100
    
    def get_average_processing_time(self) -> float:
        """Calcula tempo médio de processamento."""
        if not self.metrics['processing_times']:
            return 0.0
        return sum(p['duration'] for p in self.metrics['processing_times']) / len(self.metrics['processing_times'])
    
    def get_current_memory_usage(self) -> float:
        """Retorna uso atual de memória em MB."""
        process = psutil.Process(os.getpid())
        return process.memory_info().rss / 1024 / 1024
    
    def get_uptime(self) -> float:
        """Retorna tempo de execução em segundos."""
        return time.time() - self.start_time
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Retorna resumo completo de performance."""
        return {
            'uptime_seconds': self.get_uptime(),
            'cache_efficiency': self.get_cache_efficiency(),
            'cache_hits': self.metrics['cache_hits'],
            'cache_misses': self.metrics['cache_misses'],
            'average_processing_time': self.get_average_processing_time(),
            'current_memory_mb': self.get_current_memory_usage(),
            'total_data_loaded_mb': self.metrics['data_loaded'],
            'total_operations': len(self.metrics['processing_times'])
        }
    
    def display_performance_widget(self):
        """Exibe widget de performance no Streamlit."""
        summary = self.get_performance_summary()
        
        with st.expander("📊 Monitor de Performance", expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "Eficiência do Cache",
                    f"{summary['cache_efficiency']:.1f}%",
                    help="Percentual de requisições atendidas pelo cache"
                )
                
                st.metric(
                    "Tempo Médio",
                    f"{summary['average_processing_time']:.2f}s",
                    help="Tempo médio de processamento das operações"
                )
            
            with col2:
                st.metric(
                    "Cache Hits",
                    summary['cache_hits'],
                    help="Número de vezes que dados foram encontrados no cache"
                )
                
                st.metric(
                    "Cache Misses", 
                    summary['cache_misses'],
                    help="Número de vezes que dados precisaram ser processados"
                )
            
            with col3:
                st.metric(
                    "Uso de Memória",
                    f"{summary['current_memory_mb']:.1f} MB",
                    help="Uso atual de memória RAM"
                )
                
                st.metric(
                    "Dados Carregados",
                    f"{summary['total_data_loaded_mb']:.1f} MB",
                    help="Total de dados processados"
                )
            
            # Gráfico de uso de memória ao longo do tempo
            if len(self.metrics['memory_usage']) > 1:
                memory_data = [m['memory_mb'] for m in self.metrics['memory_usage']]
                st.line_chart(memory_data)
                st.caption("Evolução do uso de memória (MB)")

# Instância global do monitor
@st.cache_resource
def get_performance_monitor():
    """Retorna instância do monitor de performance."""
    return PerformanceMonitor()
