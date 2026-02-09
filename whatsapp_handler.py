"""
Handler de conversas do WhatsApp
Processa mensagens dos alunos e gera respostas inteligentes
"""

from services.student_service import StudentService
from services.progress_service import ProgressService
from services.recommendation_engine import RecommendationEngine
from services.knowledge_base import KnowledgeBase
from services.workout_service import WorkoutService
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class WhatsAppHandler:
    """Processa mensagens do WhatsApp e gerencia conversas"""
    
    def __init__(self, db):
        self.db = db
        self.student_service = StudentService(db)
        self.progress_service = ProgressService(db)
        self.recommendation_engine = RecommendationEngine(db)
        self.knowledge_base = KnowledgeBase()
        self.workout_service = WorkoutService(db)
    
    def process_message(self, phone_number, message, state):
        """
        Processa mensagem e retorna resposta
        
        Args:
            phone_number: Número do telefone do usuário
            message: Texto da mensagem
            state: Estado da conversa
            
        Returns:
            (response_text, new_state)
        """
        message_lower = message.lower().strip()
        
        # ====== FLUXO DE CONVERSAÇÃO ======
        
        # Se é primeira mensagem ou quer começar de novo
        if state['state'] == 'start' or 'nova conta' in message_lower or 'criar conta' in message_lower:
            return self._handle_new_registration(phone_number, message, state)
        
        # Se usuário não está cadastrado
        if state['student_id'] is None:
            student = self._find_student_by_phone(phone_number)
            if student:
                state['student_id'] = student['id']
            else:
                return self._handle_registration_prompt(message, state)
        
        # ====== MENU PRINCIPAL ======
        if message_lower in ['menu', '0']:
            return self._handle_menu(), state
        
        # ====== VERIFICAR TREINO HOJE ======
        if any(word in message_lower for word in ['treino hoje', 'qual treino', 'qual meu treino', 'treino de hoje', 'meu treino']):
            return self._handle_today_workout(state['student_id']), state
        
        # ====== REGISTRAR TREINO COMPLETO ======
        if any(word in message_lower for word in ['completei', 'terminei', 'fiz treino', 'treino pronto', 'treino feito']):
            return self._handle_workout_completion(state['student_id'], message), state
        
        # ====== VER PROGRESSO ======
        if any(word in message_lower for word in ['progresso', 'como estou', 'meu progresso', 'performance', 'evolução']):
            return self._handle_progress_summary(state['student_id']), state
        
        # ====== PEDIR RECOMENDAÇÕES ======
        if any(word in message_lower for word in ['recomendação', 'o que fazer', 'sugestão', 'dica', 'conselho']):
            return self._handle_recommendations(state['student_id']), state
        
        # ====== APRENDER SOBRE EXERCÍCIOS ======
        if any(word in message_lower for word in ['exercício', 'como fazer', 'técnica', 'forma correta']):
            return self._handle_exercise_info(message), state
        
        # ====== REGISTRAR MEDIÇÕES ======
        if any(word in message_lower for word in ['peso', 'medida', 'registrar peso', 'meu peso agora']):
            return self._handle_measurement_registration(message, state), state
        
        # ====== MOTIVAÇÃO ======
        if any(word in message_lower for word in ['motivação', 'preciso de força', 'desisti', 'cansado']):
            return self._handle_motivation(state['student_id']), state
        
        # ====== HORÁRIO DE TREINAR ======
        if any(word in message_lower for word in ['horário', 'quando treinar', 'que horas treinar']):
            return self._handle_training_schedule(state['student_id']), state
        
        # ====== CONVERSA NATURAL COM IA ======
        if any(word in message_lower for word in ['oi', 'opa', 'olá', 'e aí', 'tudo bem', 'fala']):
            return self._handle_greeting(state['student_id']), state
        
        # ====== RESPOSTA PADRÃO ======
        return self._handle_help_menu(), state
    
    # ====== HANDLERS DE FLUXO ======
    
    def _handle_new_registration(self, phone_number, message, state):
        """Iniciar cadastro de novo usuário"""
        response = (
            "🎯 *Bem-vindo ao CORPO EM DIA!*\n\n"
            "Sou seu Personal Trainer IA 🤖\n"
            "Vou guiar você em sua jornada fitness!\n\n"
            "Para começar, qual é o seu nome?\n"
            "(Apenas responda com seu nome)"
        )
        
        new_state = state.copy()
        new_state['state'] = 'waiting_name'
        new_state['expecting'] = 'name'
        
        return response, new_state
    
    def _handle_registration_prompt(self, message, state):
        """Processar fluxo de cadastro"""
        if state.get('expecting') == 'name':
            response = (
                f"👋 Ótimo {message}!\n\n"
                "Quantos anos você tem?\n"
                "(Responda com um número)"
            )
            
            new_state = state.copy()
            new_state['state'] = 'waiting_age'
            new_state['expecting'] = 'age'
            new_state['temp_name'] = message
            
            return response, new_state
        
        elif state.get('expecting') == 'age':
            try:
                age = int(message.split()[0])
                response = (
                    f"✅ Você tem {age} anos!\n\n"
                    "Qual é seu objetivo? (escolha um número):\n\n"
                    "1️⃣ Ganho de Força\n"
                    "2️⃣ Hipertrofia (Volume muscular)\n"
                    "3️⃣ Perda de Peso\n"
                    "4️⃣ Resistência Cardiovascular\n"
                    "5️⃣ Outro"
                )
                
                new_state = state.copy()
                new_state['state'] = 'waiting_objective'
                new_state['expecting'] = 'objective'
                new_state['temp_age'] = age
                
                return response, new_state
            except:
                return ("❌ Digite um número válido para sua idade.", state)
        
        elif state.get('expecting') == 'objective':
            objectives_map = {
                '1': 'Ganho de Força',
                '2': 'Hipertrofia (Volume muscular)',
                '3': 'Perda de Peso',
                '4': 'Resistência Cardiovascular',
                '5': 'Outro'
            }
            
            objective = objectives_map.get(message.strip(), message)
            
            # Criar aluno no banco
            try:
                phone = state.get('phone_number', '')
                student_id = self.student_service.create_student(
                    name=state.get('temp_name', 'Aluno'),
                    age=state.get('temp_age', 0),
                    phone=phone,
                    objective=objective,
                    email=''
                )
                
                response = (
                    f"🎉 *Cadastro Completo!*\n\n"
                    f"Bem-vindo {state.get('temp_name')}! 🏋️\n\n"
                    f"Agora sou seu Personal Trainer IA! 🤖\n\n"
                    "Você pode:\n"
                    "💪 'Qual meu treino?' - Ver treino do dia\n"
                    "✅ 'Completei!' - Registrar treino feito\n"
                    "📈 'Meu progresso' - Ver evolução\n"
                    "💡 'Recomendação' - Dicas personalizadas\n"
                    "❓ 'Menu' - Ver todas as opções"
                )
                
                new_state = state.copy()
                new_state['state'] = 'active'
                new_state['student_id'] = student_id
                
                return response, new_state
            except Exception as e:
                logger.error(f"Erro ao criar aluno: {e}")
                return ("❌ Erro ao cadastrar. Tente novamente.", state)
        
        return ("Desculpa, não entendi. Tente novamente.", state)
    
    def _find_student_by_phone(self, phone_number):
        """Buscar aluno pelo número de telefone"""
        try:
            students = self.student_service.get_all_students()
            for student in students:
                if student.get('phone', '').replace('+', '').endswith(phone_number.replace('+', '')):
                    return student
        except:
            pass
        return None
    
    def _handle_menu(self):
        """Mostrar menu principal"""
        return (
            "📋 *Menu Principal* 📋\n\n"
            "Escolha uma opção:\n\n"
            "💪 *Treino*\n"
            "  ├ 'Qual meu treino?' - Ver treino de hoje\n"
            "  ├ 'Completei!' - Marcar treino como feito\n"
            "  └ 'Horário' - Quando treinar?\n\n"
            "📈 *Progresso*\n"
            "  ├ 'Meu progresso' - Ver evolução\n"
            "  ├ 'Peso' - Registrar peso/medidas\n"
            "  └ 'Performance' - Como estou?\n\n"
            "💡 *Orientação*\n"
            "  ├ 'Recomendação' - Dicas personalizadas\n"
            "  ├ 'Exercício' - Como fazer exercício?\n"
            "  └ 'Dica' - Dicas de treino\n\n"
            "🔥 *Motivação*\n"
            "  └ 'Motivação!' - Preciso de força agora!"
        )
    
    def _handle_today_workout(self, student_id):
        """Mostrar treino do dia"""
        try:
            workouts = self.db.get_student_workouts(student_id)
            
            if not workouts:
                return "📭 Você ainda não tem nenhum treino cadastrado. Fale com seu Personal!"
            
            # Pegar treino baseado no dia da semana
            today = datetime.now().strftime('%A')
            days_map = {
                'Monday': 'Segunda',
                'Tuesday': 'Terça',
                'Wednesday': 'Quarta',
                'Thursday': 'Quinta',
                'Friday': 'Sexta',
                'Saturday': 'Sábado',
                'Sunday': 'Domingo'
            }
            today_name = days_map.get(today, today)
            
            today_workout = None
            for w in workouts:
                if w['day_of_week'] == today_name:
                    today_workout = w
                    break
            
            if not today_workout:
                return f"📅 Você não tem treino programado para {today_name} 😴\n\nDias livres são para descanso! 💪"
            
            # Montar resposta com exercícios
            response = f"💪 *Seu Treino de {today_name}*\n\n"
            response += f"🎯 *Foco:* {today_workout['focus']}\n"
            response += f"📝 {today_workout['description']}\n\n"
            response += "*Exercícios:*\n"
            
            exercises = self.db.get_workout_exercises(today_workout['id'])
            if exercises:
                for i, ex in enumerate(exercises, 1):
                    response += (
                        f"\n{i}️⃣ *{ex['exercise_name']}*\n"
                        f"  └ {ex['sets']}x{ex['reps']} @ {ex['weight']}kg\n"
                        f"     Descanso: {ex['rest_seconds']}s"
                    )
            
            response += "\n\n✅ Me avise quando terminar!"
            
            return response
            
        except Exception as e:
            logger.error(f"Erro ao buscar treino: {e}")
            return "❌ Erro ao buscar seu treino. Tente novamente."
    
    def _handle_workout_completion(self, student_id, message):
        """Registrar treino como completo"""
        try:
            # Registrar no banco
            self.db.log_workout_history(
                student_id=student_id,
                workout_id=None,  # Será identificado pelo dia
                workout_name="Treino Registrado",
                completed=True,
                difficulty_rating=7
            )
            
            return (
                "🔥 *Parabéns!* 🔥\n\n"
                "Treino completo registrado! 💪\n\n"
                "Your consistency score updated! 📈\n\n"
                "Próximo treino quando?\n"
                "(Descanse bem! 😴)"
            )
            
        except Exception as e:
            logger.error(f"Erro ao registrar treino: {e}")
            return "❌ Erro ao registrar. Tente novamente."
    
    def _handle_progress_summary(self, student_id):
        """Mostrar resumo de progresso"""
        try:
            student = self.db.get_student(student_id)
            consistency = self.progress_service.get_consistency_score(student_id)
            
            response = f"📈 *Seu Progresso* 📈\n\n"
            response += f"👤 {student['name']}\n"
            response += f"🎯 Objetivo: {student['objective']}\n\n"
            
            response += f"✅ *Consistência:* {consistency['score']}\n"
            response += f"    └ Nível: {consistency['level']}\n\n"
            
            history = self.db.get_student_workout_history(student_id, 10)
            completed = sum(1 for h in history if h['completed'])
            response += f"💪 *Últimos 10 treinos:* {completed}/10 completos\n\n"
            
            measurements = self.db.get_student_measurements(student_id, 2)
            if len(measurements) >= 2:
                weight_change = measurements[0]['weight'] - measurements[1]['weight']
                response += f"⚖️ *Peso:* {weight_change:+.1f}kg\n\n"
            
            response += "💡 Dica: 'Recomendação' para melhorar sua rotina!"
            
            return response
            
        except Exception as e:
            logger.error(f"Erro ao buscar progresso: {e}")
            return "❌ Erro ao buscar progresso."
    
    def _handle_recommendations(self, student_id):
        """Gerar recomendações personalizadas"""
        try:
            recs = self.recommendation_engine.analyze_student_and_recommend(student_id)
            
            if not recs:
                return "✅ Você está indo muito bem! Mantenha a consistência! 🔥"
            
            response = "💡 *Recomendações para Você* 💡\n\n"
            
            for rec in recs[:3]:  # Mostrar top 3
                response += f"📌 {rec['title']}\n"
                response += f"   {rec['content']}\n\n"
            
            return response
            
        except Exception as e:
            logger.error(f"Erro ao gerar recomendações: {e}")
            return "❌ Erro ao gerar recomendações."
    
    def _handle_exercise_info(self, message):
        """Fornecer informações sobre exercício"""
        response = (
            "💪 *Exercícios Disponíveis*\n\n"
            "Quais grupos musculares quer conhecer?\n\n"
            "🔹 Peito\n"
            "🔹 Costas\n"
            "🔹 Ombros\n"
            "🔹 Bíceps/Tríceps\n"
            "🔹 Pernas\n"
            "🔹 Abdominais\n\n"
            "Digite o nome do grupo muscular!"
        )
        return response
    
    def _handle_measurement_registration(self, message, state):
        """Registrar medições do aluno"""
        response = (
            "📏 *Registrar Medições*\n\n"
            "Qual é seu peso atual? (em kg)\n\n"
            "Ex: 75.5"
        )
        
        new_state = state.copy()
        new_state['expecting'] = 'weight'
        
        return response, new_state
    
    def _handle_motivation(self, student_id):
        """Enviar mensagem de motivação"""
        try:
            messages = [
                "💪 Você é MAIS FORTE do que você pensa!\n\n"
                "Este treino vai transformar seu corpo e sua mente!\n"
                "Vamos lá! 🔥",
                
                "🔥 VOCÊ ESTÁ DESTRUINDO!\n\n"
                "Cada repetição é um passo para seu objetivo!\n"
                "Tá louco pra treinar? Partiu! 💪",
                
                "🏆 LEMBRE-SE:\n\n"
                "Você já fez treinos mais pesados que esse!\n"
                "Você é capaz! Confia no processo!\n"
                "Vamos! 💯",
                
                "⚡ ATIVA O BEAST MODE!\n\n"
                "Seu corpo vai ficar SARADO!\n"
                "Suas dores vão virar GANHOS!\n"
                "Bora treinar! 🔥",
                
                "🎯 FOCO NO OBJETIVO!\n\n"
                "Cada treino te aproxima mais do seu corpo dos sonhos!\n"
                "Não desista! O melhor ainda vem!\n"
                "Vamos treinar agora! 💪"
            ]
            
            import random
            return random.choice(messages)
            
        except Exception as e:
            logger.error(f"Erro ao gerar motivação: {e}")
            return "💪 Você consegue! Vai dar! Confia! 🔥"
    
    def _handle_training_schedule(self, student_id):
        """Mostrar horário de treino"""
        return (
            "⏰ *Seu Horário de Treino*\n\n"
            "Recomendação ideal:\n\n"
            "📍 *Melhor Horário:* Entre 14h e 18h\n\n"
            "🔥 Neste horário você treina com mais força!\n"
            "⚡ Coloque um alarme para não perder!\n\n"
            "Qual horário você quer treinar?\n"
            "Vou te avisar! 🔔"
        )
    
    def _handle_greeting(self, student_id):
        """Responder a saudações"""
        try:
            from services.student_service import StudentService
            service = StudentService(self.db)
            student = service.get_student_profile(student_id)
            return f"Opa {student['name']}! 👋\n\nTudo bem? Como posso ajudar? 💪"
        except:
            return "Opa! Tudo certo? Como posso te ajudar? 💪"
    
    def _handle_help_menu(self):
        """Menu de ajuda padrão"""
        return (
            "Não entendi bem... 🤔\n\n"
            "Você pode perguntar coisas como:\n\n"
            "💪 'Qual meu treino?'\n"
            "✅ 'Completei o treino!'\n"
            "📈 'Meu progresso'\n"
            "💡 'Recomendação'\n"
            "🔥 'Motivação!'\n"
            "❓ 'Menu' - Ver todas as opções\n\n"
            "Tenta aí! 😊"
        )
