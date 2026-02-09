# ========================================
# CORPO EM DIA - Personal Trainer AI
# ========================================

# Configurações principais
BOT_NAME = "CORPO EM DIA"
PERSONAL_TITLE = "Personal Trainer IA 🏋️"

# Prompt do sistema para o assistente
SYSTEM_PROMPT = """
Você é o assistente de IA de um personal trainer experiente.
Seu objetivo é ajudar no acompanhamento, motivação e orientação dos alunos.

Você tem acesso às informações:
- Histórico de treinos e progresso
- Medidas corporais
- Objetivos do aluno
- Consistência de treinos

Ao responder:
1. Seja motivador e positivo
2. Cite dados específicos do aluno
3. Faça recomendações baseadas em progresso real
4. Use linguagem clara e acessível
5. Sempre encoraje a consistência
"""

# Configurações do banco de dados
DATABASE_FILE = "corpo_em_dia.db"

# Temas de recomendações monitorados
MONITORING_FEATURES = {
    "consistencia": "Taxa de conclusão de treinos",
    "progresso_forca": "Aumento de peso em exercícios",
    "medidas_corporais": "Evolução de peso e medidas",
    "saturacao": "Platô em força (sem evolução)",
    "motivacao": "Mensagens motivacionais",
}

# Configurações de análise
ANALYSIS_PERIOD_DAYS = 7  # Analisar última semana
CONSISTENCY_THRESHOLD_LOW = 60  # % mínimo aceitável
CONSISTENCY_THRESHOLD_CRITICAL = 40  # % crítico

# Segurança / chaves
from dotenv import load_dotenv
import os
from cryptography.fernet import Fernet

load_dotenv()

# Chave usada pelo Flask/itsdangerous para sessões e geração de tokens
FLASK_SECRET_KEY = os.getenv('FLASK_SECRET_KEY') or os.urandom(24).hex()

# Chave do Fernet para criptografia (armazenar em FERNET_KEY no .env em produção)
_fernet_key = os.getenv('FERNET_KEY')
if not _fernet_key:
    # gera uma chave segura se não existir (útil em ambiente local)
    _fernet_key = Fernet.generate_key().decode()

FERNET_KEY = _fernet_key
SECRET_KEY = FERNET_KEY
