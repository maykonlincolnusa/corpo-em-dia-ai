from database import Database
from services.student_service import StudentService
from services.progress_service import ProgressService
from services.knowledge_base import KnowledgeBase
from datetime import datetime, timedelta
from typing import List, Dict


class RecommendationEngine:
    """Motor inteligente de recomendações para personal trainer"""

    def __init__(self, db: Database = None):
        self.db = db or Database()
        self.student_service = StudentService(db)
        self.progress_service = ProgressService(db)
        self.knowledge_base = KnowledgeBase()

    def analyze_student_and_recommend(self, student_id: int) -> List[Dict]:
        """Analisa aluno completo e gera recomendações"""
        recommendations = []

        # Obtém dados do aluno
        student = self.db.get_student(student_id)
        if not student:
            return []

        # 1. Verificar consistência
        consistency = self.progress_service.get_consistency_score(student_id)
        consistency_score = float(consistency["score"].rstrip("%"))
        
        if consistency_score < 60:
            rec = self._create_recommendation(
                student_id, "consistency",
                f"⚠️ Consistência Baixa: {consistency['level']}",
                f"Você completou apenas {consistency['completed']} de {consistency['total']} "
                f"treinos. A consistência é a base do progresso! Vamos reagendar?"
            )
            recommendations.append(rec)

        # 2. Verificar progresso em exercícios
        workouts = self.db.get_student_workouts(student_id)
        for workout in workouts:
            exercises = self.db.get_workout_exercises(workout["id"])
            for exercise in exercises:
                trend = self.progress_service.get_exercise_strength_trend(
                    student_id, exercise["exercise_name"]
                )
                
                if trend.get("status") == "em alta 📈":
                    rec = self._create_recommendation(
                        student_id, "exercise_progress",
                        f"✅ {exercise['exercise_name']} em evolução!",
                        f"Seu peso aumentou {trend['weight_increase']:.1f}kg em {exercise['exercise_name']}. "
                        f"Continue assim! 💪"
                    )
                    recommendations.append(rec)

        # 3. Verificar medidas corporais
        measurements = self.progress_service.get_measurement_progress(student_id)
        if measurements.get("status") != "medidas insuficientes":
            if measurements.get("weight"):
                weight_info = measurements["weight"]
                if weight_info["change"] > 0:
                    rec = self._create_recommendation(
                        student_id, "weight_gain",
                        f"📊 Ganho de Peso: +{weight_info['change']:.1f}kg",
                        f"Seu peso aumentou. Verifiquemos se é músculo ou gordura. "
                        f"Vamos revisar as medidas corporais?"
                    )
                    recommendations.append(rec)

        # 4. Sugerir novo treino se tudo está bem
        if len(recommendations) == 0:
            rec = self._create_recommendation(
                student_id, "encouragement",
                "🏆 Você está no caminho certo!",
                "Sua consistência e progresso estão ótimos! Vamos aumentar a intensidade?"
            )
            recommendations.append(rec)

        return recommendations

    def suggest_exercise_variation(self, student_id: int, exercise_name: str) -> Dict:
        """Sugere variações de um exercício para quebrar platô"""
        exercise_info = self.knowledge_base.get_exercise_info(exercise_name)
        
        if not exercise_info:
            return {"error": "Exercício não encontrado na base de conhecimento"}

        muscle_group = exercise_info.get("muscle_group")
        all_exercises = self.knowledge_base.get_all_exercises_by_muscle(muscle_group)
        
        # Pega exercícios alternativos
        alternative_exercises = [
            name for category, exercises in all_exercises.items()
            for name in exercises.keys()
            if name.lower() != exercise_name.lower()
        ]

        return {
            "current_exercise": exercise_name,
            "muscle_group": muscle_group,
            "alternatives": alternative_exercises,
            "recommendation": f"Está em platô em {exercise_name}? Tente: {', '.join(alternative_exercises[:3])}",
        }

    def generate_weekly_coaching(self, student_id: int) -> Dict:
        """Gera análise semanal de coaching"""
        report = self.progress_service.generate_weekly_report(student_id)
        student = self.db.get_student(student_id)
        consistency = self.progress_service.get_consistency_score(student_id)

        coaching = {
            "student_name": student["name"],
            "week_summary": report["week_summary"],
            "consistency_level": consistency["level"],
            "feedback": self._generate_coaching_feedback(student_id, report, consistency),
            "action_items": self._generate_action_items(student_id, report),
            "motivation": self.knowledge_base.get_random_motivation(),
        }

        return coaching

    def _create_recommendation(self, student_id: int, rec_type: str, 
                              title: str, content: str) -> Dict:
        """Cria e armazena uma recomendação"""
        full_content = f"{title}\n\n{content}"
        rec_id = self.db.add_recommendation(student_id, rec_type, full_content)
        
        return {
            "id": rec_id,
            "type": rec_type,
            "title": title,
            "content": content,
        }

    def _generate_coaching_feedback(self, student_id: int, report: Dict, 
                                   consistency: Dict) -> str:
        """Gera feedback de coaching baseado em dados"""
        feedback = []
        
        completion_rate = float(
            report["week_summary"]["completion_rate"].rstrip("%")
        )
        
        if completion_rate >= 90:
            feedback.append("🏆 Consistência excelente! Você é uma inspiração!")
        elif completion_rate >= 75:
            feedback.append("💪 Muito bom! Mantém a disciplina que o resultado vem!")
        elif completion_rate >= 60:
            feedback.append("✅ Bom esforço! Vamos melhorar a consistência próximas semanas.")
        else:
            feedback.append(f"⚠️ Precisa melhorar a frequência. Apenas {completion_rate}% dos treinos.")

        avg_difficulty = float(report["week_summary"]["average_difficulty"])
        if avg_difficulty >= 8:
            feedback.append("🔥 Está pegando pesado! Respeito!")
        elif avg_difficulty >= 6:
            feedback.append("Intensidade boa. Mantenha o ritmo!")

        return " ".join(feedback)

    def _generate_action_items(self, student_id: int, report: Dict) -> List[str]:
        """Gera itens de ação para a próxima semana"""
        actions = []
        
        completion_rate = float(
            report["week_summary"]["completion_rate"].rstrip("%")
        )
        
        if completion_rate < 75:
            actions.append("📅 Agendar 4 treinos para próxima semana")
        
        actions.append("📊 Registrar medidas corporais")
        actions.append("💪 Aumentar intensidade em 1 exercício")
        actions.append("🎯 Estabelecer meta para próxima semana")
        
        return actions

    def get_instant_coach_response(self, student_id: int, question: str) -> str:
        """Gera resposta de coaching para perguntas rápidas do aluno"""
        question_lower = question.lower()
        
        # Respostas contextualizadas baseadas em padrões
        if any(word in question_lower for word in ["como treinar", "qual exercício", "qual treino"]):
            workouts = self.db.get_student_workouts(student_id)
            if workouts:
                return f"Você tem {len(workouts)} treine de acordo com seu plano. Qual dia da semana é hoje?"
            else:
                return "Vamos criar seu plano de treino? Qual seu objetivo principal?"

        elif any(word in question_lower for word in ["peso", "medida", "progresso", "evolução"]):
            consistency = self.progress_service.get_consistency_score(student_id)
            return f"Seu nível atual: {consistency['level']}. Vamos revisar as medidas corporais?"

        elif any(word in question_lower for word in ["motivação", "desânimo", "cansado", "desmotivado"]):
            return self.knowledge_base.get_random_motivation() + "\n\nVamos treinar?"

        else:
            return "Interesse em revisar seu progresso? Que tal logando seu último treino?"

