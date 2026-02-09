"""
Scheduler de alertas e notificações
Envia alertas de treino nos horários configurados
"""

import schedule
import threading
import logging
from datetime import datetime
import pytz

logger = logging.getLogger(__name__)


class SchedulerAlerts:
    """Gerencia agendamento de notificações via WhatsApp"""
    
    def __init__(self, db, twilio_client, whatsapp_number):
        self.db = db
        self.twilio_client = twilio_client
        self.whatsapp_number = whatsapp_number
        self.running = False
        self.thread = None
    
    def start(self):
        """Inicia o agendador de notificações"""
        if self.running:
            logger.warning("Scheduler já está rodando")
            return
        
        self.running = True
        
        # Agendar tarefas
        # Avisar sobre treino às 6h da manhã
        schedule.every().day.at("06:00").do(self._send_morning_alert)
        
        # Avisar melhor horário de treino às 14h
        schedule.every().day.at("14:00").do(self._send_training_time_alert)
        
        # Lembrete de hidratação a cada 2 horas durante dia
        schedule.every().hours.do(self._send_hydration_reminder)
        
        # Limpeza de tarefas antigas a cada dia
        schedule.every().day.at("23:00").do(self._cleanup_old_data)
        
        logger.info("✅ Scheduler iniciado!")
    
    def start_background(self):
        """Inicia o scheduler em thread de background"""
        self.start()
        
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()
        logger.info("📌 Scheduler rodando em background")
    
    def _run_scheduler(self):
        """Loop do scheduler (roda em thread separada)"""
        while self.running:
            schedule.run_pending()
            # Verificar a cada 60 segundos
            import time
            time.sleep(60)
    
    def stop(self):
        """Para o agendador"""
        self.running = False
        if self.thread:
            self.thread.join()
        logger.info("⏹️ Scheduler parado")
    
    # ====== TAREFAS AGENDADAS ======
    
    def _send_morning_alert(self):
        """Enviar alerta matinal para todos os alunos"""
        try:
            students = self.db.get_all_students()
            
            for student in students:
                if not student.get('phone'):
                    continue
                
                message = self._generate_morning_message(student['id'])
                
                self.twilio_client.messages.create(
                    body=message,
                    from_=self.whatsapp_number,
                    to=f"whatsapp:{student['phone']}"
                )
                
                logger.info(f"✅ Alerta matinal enviado para {student['name']}")
        
        except Exception as e:
            logger.error(f"❌ Erro ao enviar alerta matinal: {e}")
    
    def _send_training_time_alert(self):
        """Enviar alerta do melhor horário para treinar"""
        try:
            students = self.db.get_all_students()
            
            for student in students:
                if not student.get('phone'):
                    continue
                
                workouts = self.db.get_student_workouts(student['id'])
                if not workouts:
                    continue
                
                message = (
                    f"💪 {student['name']}!\n\n"
                    "Chegou a hora! 🔥\n\n"
                    "Entre 14h-18h é o melhor horário para treinar!\n"
                    "Seu corpo está no pico de performance!\n\n"
                    "'Qual meu treino?' para ver sua sessão de hoje!"
                )
                
                self.twilio_client.messages.create(
                    body=message,
                    from_=self.whatsapp_number,
                    to=f"whatsapp:{student['phone']}"
                )
                
                logger.info(f"✅ Alerta de horário enviado para {student['name']}")
        
        except Exception as e:
            logger.error(f"❌ Erro ao enviar alerta de horário: {e}")
    
    def _send_hydration_reminder(self):
        """Enviar lembrete de hidratação"""
        try:
            # Apenas durante horário de treino (14h-20h)
            now = datetime.now().hour
            if now < 14 or now > 20:
                return
            
            students = self.db.get_all_students()
            
            for student in students:
                if not student.get('phone'):
                    continue
                
                history = self.db.get_student_workout_history(student['id'], 1)
                
                # Apenas se o aluno está treinando hoje
                if history and not history[0]['completed']:
                    message = (
                        f"💧 {student['name']}!\n\n"
                        "Beba água! 💪\n\n"
                        "Hidratação é fundamental para o desempenho!\n"
                        "Continue arrasando! 🔥"
                    )
                    
                    self.twilio_client.messages.create(
                        body=message,
                        from_=self.whatsapp_number,
                        to=f"whatsapp:{student['phone']}"
                    )
        
        except Exception as e:
            logger.warning(f"⚠️ Erro ao enviar lembrete de hidratação: {e}")
    
    def _cleanup_old_data(self):
        """Limpar dados antigos do banco"""
        try:
            # Manter histórico de últimos 90 dias
            logger.info("🧹 Limpando dados antigos...")
            # Esta função seria implementada no banco de dados
        except Exception as e:
            logger.error(f"❌ Erro ao limpar dados: {e}")
    
    # ====== GERADORES DE MENSAGENS ======
    
    def _generate_morning_message(self, student_id):
        """Gerar mensagem matinal personalizada"""
        try:
            from services.progress_service import ProgressService
            
            student = self.db.get_student(student_id)
            progress_service = ProgressService(self.db)
            
            consistency = progress_service.get_consistency_score(student_id)
            
            messages = {
                'Excelente': (
                    f"🌅 Bom dia {student['name']}!\n\n"
                    "Você está sendo INCRÍVELMENTE consistente! 🔥\n"
                    "Hoje já é dia de treinar? 💪\n\n"
                    "Digite 'Qual meu treino?' para ver!"
                ),
                'Bom': (
                    f"🌅 Opa {student['name']}!\n\n"
                    "Tá indo muito bem! Continue assim! 💪\n"
                    "Vamos treinar hoje? 🔥\n\n"
                    "Digite 'Qual meu treino?'"
                ),
                'Aceitável': (
                    f"🌅 Bom dia {student['name']}!\n\n"
                    "Vez de colocar a consistência em dia! 💪\n"
                    "Hoje tem treino? Bora! 🔥\n\n"
                    "Digite 'Qual meu treino?'"
                ),
                'Insuficiente': (
                    f"🌅 Bom dia {student['name']}!\n\n"
                    "Faz tempo que não treina, né? 😅\n"
                    "Volta pra carcela! Vamos treinar! 💪\n\n"
                    "Digite 'Qual meu treino?'"
                )
            }
            
            level = consistency.get('level', 'Aceitável')
            return messages.get(level, messages['Aceitável'])
        
        except Exception as e:
            logger.warning(f"Erro ao gerar mensagem matinal: {e}")
            return (
                f"🌅 Bom dia!\n\n"
                "Vamos treinar hoje? 💪\n\n"
                "Digite 'Qual meu treino?'"
            )
    
    def generate_alert_message(self, student_id, alert_type, custom_message=None):
        """Gerar mensagem de alerta específica"""
        try:
            student = self.db.get_student(student_id)
            
            if custom_message:
                return custom_message
            
            messages_map = {
                'workout': (
                    f"💪 {student['name']}!\n\n"
                    "É hora de treinar! 🔥\n"
                    "Seu corpo está pronto!\n\n"
                    "'Qual meu treino?' para ver!"
                ),
                'measurement': (
                    f"📏 {student['name']}!\n\n"
                    "Que tal registrar suas medidas?\n"
                    "É importante acompanhar seu progresso! 📈\n\n"
                    "Responda com seu peso atual!"
                ),
                'motivation': (
                    f"🔥 {student['name']}!\n\n"
                    "Você está destruindo! Continue assim! 💪\n"
                    "Seu corpo vai ficar sarado! 💯"
                ),
                'rest': (
                    f"😴 {student['name']}!\n\n"
                    "Dia de descanso hoje!\n"
                    "Repouso também é treino! 🏥\n"
                    "Cuide bem de você! 💪"
                ),
                'congratulations': (
                    f"🎉 {student['name']}!\n\n"
                    "PARABÉNS pelo treino! 🔥\n"
                    "Você é um GUERREIRO! 💪\n\n"
                    "Consistency +1 ✅"
                )
            }
            
            return messages_map.get(alert_type, "Tá indo bem! 💪")
        
        except Exception as e:
            logger.error(f"Erro ao gerar mensagem de alerta: {e}")
            return "Tá indo bem! 💪"
    
    def send_immediate_alert(self, student_id, alert_type, custom_message=None):
        """Enviar alerta imediatamente (não agendado)"""
        try:
            student = self.db.get_student(student_id)
            
            if not student.get('phone'):
                logger.warning(f"Aluno {student_id} não tem telefone cadastrado")
                return False
            
            message = self.generate_alert_message(student_id, alert_type, custom_message)
            
            self.twilio_client.messages.create(
                body=message,
                from_=self.whatsapp_number,
                to=f"whatsapp:{student['phone']}"
            )
            
            logger.info(f"✅ Alerta enviado para {student['name']}")
            return True
        
        except Exception as e:
            logger.error(f"❌ Erro ao enviar alerta imediato: {e}")
            return False
