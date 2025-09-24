#!/bin/bash

echo "🚀 Iniciando deploy do Betting Analysis API..."

# Parar serviços existentes
echo "Parando serviços existentes..."
pkill -f gunicorn || true
pkill -f python || true

# Aguardar parada
sleep 3

# Atualizar código
echo "Atualizando código..."
git pull origin main

# Instalar/atualizar dependências
echo "Instalando dependências..."
pip install -r requirements.txt

# Criar diretórios necessários
mkdir -p logs
mkdir -p cache

# Validar configuração
echo "Validando configuração..."
python -c "
from config import Config
issues = Config.validate_config()
if issues:
    print('AVISOS:')
    for issue in issues:
        print(f'  - {issue}')
else:
    print('✅ Configuração OK')
"

# Iniciar aplicação
echo "Iniciando aplicação..."
nohup gunicorn --bind=0.0.0.0:8000 --workers=2 --timeout=600 app:app > logs/app.log 2>&1 &

echo "✅ Deploy concluído!"
echo "📊 Logs: tail -f logs/app.log"
echo "🌐 API: http://localhost:8000"