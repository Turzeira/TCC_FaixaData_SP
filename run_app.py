"""
Arquivo de execução da aplicação FaixaData.
Executa a aplicação principal com a nova estrutura organizada.
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Importar e executar a aplicação
from app.core.app import main

if __name__ == "__main__":
    main()
