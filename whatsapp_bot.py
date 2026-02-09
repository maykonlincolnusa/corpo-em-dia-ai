"""
Bot de WhatsApp - Personal Trainer IA
Recebe mensagens do WhatsApp via Twilio e responde com recomendações de treino
"""

from flask import Flask, request, session
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
from dotenv import load_dotenv
import os
import logging
from database import Database
from whatsapp_handler import WhatsAppHandler
from scheduler_alerts import SchedulerAlerts
from chat_frontend import HTML_TEMPLATE
from flask import render_template_string

# Configurar logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Carregar variáveis de ambiente
load_dotenv()

# Inicializar Flask
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'sua-chave-secreta-aqui')

# Inicializar Twilio
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER', 'whatsapp:+14155238886')  # Número de sandbox

twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# Inicializar banco de dados e handler
db = Database()
handler = WhatsAppHandler(db)
scheduler = SchedulerAlerts(db, twilio_client, TWILIO_WHATSAPP_NUMBER)

# Dicionário para rastrear estado de conversas (em produção, usar Redis ou banco de dados)
conversation_state = {}

# ============ ROTAS DO SERVIDOR ============

@app.route('/', methods=['GET'])
def home():
    """Página principal - Chat interativo"""
    return render_template_string(HTML_TEMPLATE)


@app.route('/health', methods=['GET'])
def health():
    """Verificar se o servidor está rodando"""
    return {'status': 'online', 'message': 'Bot de WhatsApp está ativo'}, 200


@app.route('/chat', methods=['POST'])
def chat_api():
    """
    API para conversa via web (Demo/Teste)
    Processa mensagens do chat frontend
    """
    try:
        data = request.json
        message = data.get('message', '').strip()
        state = data.get('state', {'state': 'start', 'student_id': None})
        phone = data.get('phone', 'demo')
        
        logger.info(f"Chat web recebido: {message}")
        
        # Processar a mensagem
        response_text, new_state = handler.process_message(
            phone,
            message,
            state
        )
        
        # Obter sugestões baseadas no estado
        suggestions = _get_suggestions(new_state)
        
        return {
            'response': response_text,
            'new_state': new_state,
            'suggestions': suggestions
        }, 200
        
    except Exception as e:
        logger.error(f"Erro ao processar chat: {e}")
        return {'error': str(e)}, 500


def _get_suggestions(state):
    """Gerar sugestões de próximas mensagens"""
    suggestions = []
    
    if state.get('state') == 'active' and state.get('student_id'):
        suggestions = [
            '💪 Qual meu treino?',
            '✅ Completei!',
            '📈 Meu progresso',
            '💡 Recomendação',
            '❓ Menu'
        ]
    elif state.get('expecting') == 'age':
        suggestions = ['25', '28', '30', '35']
    elif state.get('expecting') == 'objective':
        suggestions = ['1️⃣ Ganho de Força', '2️⃣ Hipertrofia', '3️⃣ Perda de Peso']
    
    return suggestions


@app.route('/webhook', methods=['POST'])
def webhook():
    """
    Webhook que recebe mensagens do WhatsApp via Twilio
    """
    try:
        # Extrair informações da mensagem
        incoming_msg = request.form.get('Body', '').strip()
        from_number = request.form.get('From', '')
        to_number = request.form.get('To', '')
        
        logger.info(f"Mensagem recebida de {from_number}: {incoming_msg}")
        
        # Extrair apenas o número de telefone
        phone_number = from_number.replace('whatsapp:', '')
        
        # Inicializar estado da conversa se não existir
        if phone_number not in conversation_state:
            conversation_state[phone_number] = {
                'state': 'start',
                'student_id': None,
                'expecting': None
            }
        
        # Processar a mensagem
        response_text, new_state = handler.process_message(
            phone_number,
            incoming_msg,
            conversation_state[phone_number]
        )
        
        # Atualizar estado
        conversation_state[phone_number] = new_state
        
        # Preparar resposta do Twilio
        resp = MessagingResponse()
        resp.message(response_text)
        
        # Enviar resposta via Twilio
        twilio_client.messages.create(
            body=response_text,
            from_=to_number,
            to=from_number
        )
        
        logger.info(f"Resposta enviada para {from_number}")
        
        return str(resp), 200
        
    except Exception as e:
        logger.error(f"Erro ao processar webhook: {e}")
        return {'error': str(e)}, 500


@app.route('/send-message', methods=['POST'])
def send_message():
    """
    Enviar mensagem diretamente para um aluno
    POST: {
        "phone_number": "+5585999999999",
        "message": "Opa! É hora de treinar! 💪"
    }
    """
    try:
        data = request.json
        phone_number = data.get('phone_number')
        message = data.get('message')
        
        if not phone_number or not message:
            return {'error': 'phone_number e message são obrigatórios'}, 400
        
        # Enviar mensagem via Twilio
        msg = twilio_client.messages.create(
            body=message,
            from_=TWILIO_WHATSAPP_NUMBER,
            to=f'whatsapp:{phone_number}'
        )
        
        logger.info(f"Mensagem enviada para {phone_number}: {msg.sid}")
        
        return {
            'status': 'sent',
            'message_id': msg.sid,
            'to': phone_number
        }, 200
        
    except Exception as e:
        logger.error(f"Erro ao enviar mensagem: {e}")
        return {'error': str(e)}, 500


@app.route('/start-scheduler', methods=['POST'])
def start_scheduler():
    """
    Iniciar o agendador de notificações
    Envia alertas de treino nos horários configurados
    """
    try:
        scheduler.start()
        return {'status': 'scheduler started'}, 200
    except Exception as e:
        logger.error(f"Erro ao iniciar scheduler: {e}")
        return {'error': str(e)}, 500


@app.route('/students', methods=['GET'])
def get_students():
    """Listar todos os alunos cadastrados"""
    try:
        students = db.get_all_students()
        return {
            'total': len(students),
            'students': [
                {
                    'id': s['id'],
                    'name': s['name'],
                    'phone': s['phone'],
                    'objective': s['objective']
                }
                for s in students
            ]
        }, 200
    except Exception as e:
        return {'error': str(e)}, 500


@app.route('/students/<student_id>/progress', methods=['GET'])
def get_student_progress(student_id):
    """Obter progresso de um aluno específico"""
    try:
        student = db.get_student(student_id)
        
        if not student:
            return {'error': 'Aluno não encontrado'}, 404
        
        # Obter dados de progresso
        from services.progress_service import ProgressService
        progress_service = ProgressService(db)
        
        consistency = progress_service.get_consistency_score(student_id)
        
        workouts = db.get_student_workouts(student_id)
        history = db.get_student_workout_history(student_id, 10)
        measurements = db.get_student_measurements(student_id, 5)
        
        return {
            'student': student['name'],
            'consistency': consistency,
            'total_workouts': len(workouts),
            'recent_workouts': [
                {
                    'date': h['date'],
                    'workout': h['workout_name'],
                    'completed': h['completed']
                }
                for h in history
            ],
            'measurements': [
                {
                    'date': m['date'],
                    'weight': m['weight'],
                    'body_fat': m['body_fat']
                }
                for m in measurements
            ]
        }, 200
        
    except Exception as e:
        return {'error': str(e)}, 500


@app.route('/alert/<student_id>', methods=['POST'])
def send_alert(student_id):
    """
    Enviar um alerta específico para um aluno
    POST: {
        "alert_type": "workout", "measurement", "motivation"
        "message": "Mensagem customizada opcional"
    }
    """
    try:
        student = db.get_student(student_id)
        if not student:
            return {'error': 'Aluno não encontrado'}, 404
        
        data = request.json
        alert_type = data.get('alert_type')
        custom_message = data.get('message')
        
        # Gerar mensagem de alerta
        message = scheduler.generate_alert_message(student_id, alert_type, custom_message)
        
        # Enviar via WhatsApp
        phone = student.get('phone')
        if phone:
            twilio_client.messages.create(
                body=message,
                from_=TWILIO_WHATSAPP_NUMBER,
                to=f'whatsapp:{phone}'
            )
            
            return {
                'status': 'alert sent',
                'student': student['name'],
                'type': alert_type,
                'message': message
            }, 200
        else:
            return {'error': 'Aluno não tem telefone registrado'}, 400
            
    except Exception as e:
        return {'error': str(e)}, 500


# ============ ROTAS DE GERENCIAMENTO ============

@app.route('/add-student', methods=['POST'])
def add_student_api():
    """
    Cadastrar novo aluno via API
    POST: {
        "name": "João Silva",
        "age": 28,
        "phone": "85999999999",
        "objective": "Ganho de Força",
        "limitations": ""
    }
    """
    try:
        data = request.json
        
        from services.student_service import StudentService
        student_service = StudentService(db)
        
        student = student_service.create_student(
            name=data.get('name'),
            age=data.get('age'),
            email=data.get('email', ''),
            phone=data.get('phone'),
            objective=data.get('objective'),
            limitations=data.get('limitations', '')
        )
        
        return {
            'status': 'created',
            'student_id': student,
            'message': f"Aluno {data.get('name')} cadastrado com sucesso!"
        }, 201
        
    except Exception as e:
        return {'error': str(e)}, 400


if __name__ == '__main__':
    logger.info("🚀 Bot de WhatsApp iniciando...")
    print("\n" + "="*60)
    print("🤖 CORPO EM DIA - Bot de WhatsApp (Personal Trainer IA)")
    print("="*60)
    print("✅ Servidor rodando em http://localhost:5000")
    print("\n📋 Endpoints disponíveis:")
    print("  • POST /webhook - Receber mensagens do WhatsApp")
    print("  • GET /health - Verificar status")
    print("  • POST /send-message - Enviar mensagem direta")
    print("  • GET /students - Listar alunos")
    print("  • GET /students/<id>/progress - Ver progresso")
    print("  • POST /alert/<id> - Enviar alerta")
    print("\n💬 Configure o webhook no Twilio para:")
    print("  https://seu-dominio.com/webhook")
    print("="*60 + "\n")
    
    # Iniciar scheduler de notificações em background
    scheduler.start_background()
    
    # Rodar servidor Flask
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('FLASK_PORT', 5000)),
        debug=True
    )
