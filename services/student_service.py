from database import Database
from typing import List, Dict, Optional


class StudentService:
    """Serviço para gerenciar alunos"""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def create_student(self, name: str, age: int, email: str = "", phone: str = "",
                      objective: str = "", limitations: str = "") -> Dict:
        """Cria um novo aluno"""
        student_id = self.db.add_student(name, age, email, phone, objective, limitations)
        return {"id": student_id, "name": name, "status": "sucesso"}

    def get_student_profile(self, student_id: int) -> Dict:
        """Obtém perfil completo do aluno com todas as informações"""
        student = self.db.get_student(student_id)
        if not student:
            return None

        measurements = self.db.get_student_measurements(student_id, limit=5)
        workouts = self.db.get_student_workouts(student_id)
        recent_history = self.db.get_student_workout_history(student_id, limit=10)

        return {
            "student": dict(student),
            "measurements": [dict(m) for m in measurements],
            "workouts": [dict(w) for w in workouts],
            "recent_workouts": [dict(h) for h in recent_history],
        }

    def list_all_students(self) -> List[Dict]:
        """Lista todos os alunos ativos"""
        students = self.db.get_all_students("ativo")
        return [dict(s) for s in students]

    def update_student_info(self, student_id: int, **kwargs) -> bool:
        """Atualiza informações do aluno"""
        return self.db.update_student(student_id, **kwargs)

    def get_student_progress_summary(self, student_id: int) -> Dict:
        """Gera um resumo de progresso do aluno"""
        measurements = self.db.get_student_measurements(student_id, limit=2)
        history = self.db.get_student_workout_history(student_id, limit=10)

        summary = {
            "total_workouts_completed": sum(1 for h in history if h["completed"]),
            "average_difficulty": 0,
            "latest_measurements": None,
            "weight_change": None,
        }

        if history:
            difficulties = [h["difficulty_rating"] for h in history if h["difficulty_rating"]]
            if difficulties:
                summary["average_difficulty"] = sum(difficulties) / len(difficulties)

        if len(measurements) >= 2:
            latest = measurements[0]
            previous = measurements[1]
            if latest["weight"] and previous["weight"]:
                summary["weight_change"] = latest["weight"] - previous["weight"]
            summary["latest_measurements"] = dict(latest)

        return summary

    def deactivate_student(self, student_id: int) -> bool:
        """Desativa um aluno (soft delete)"""
        return self.db.update_student(student_id, status="inativo")
