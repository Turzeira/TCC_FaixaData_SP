#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    echo "Ambiente virtual nao encontrado."
    echo "Consulte as instrucoes de instalacao no README."
    exit 1
fi

echo "Iniciando FaixaData..."

exec .venv/bin/python -m streamlit run run_app.py \
    --server.address=127.0.0.1 \
    --browser.gatherUsageStats=false "$@"
