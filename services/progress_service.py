from database import Database
from typing import List, Dict
from datetime import datetime


class ProgressService:
    """Serviço para gerenciar progresso dos alunos"""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def log_workout_completion(self, student_id: int, workout_id: int, 
                              exercises_completed: str = "", difficulty_rating: int = 5,
                              notes: str = "") -> Dict:
        """Registra conclusão de um treino"""
        history_id = self.db.log_workout_history(
            student_id, workout_id, completed=True,
            exercises_completed=exercises_completed,
            difficulty_rating=difficulty_rating,
            notes=notes
        )
        return {"id": history_id, "status": "registrado"}

    def log_exercise_performance(self, student_id: int, exercise_name: str, 
                                weight: float, reps: int, sets: int,
                                notes: str = "") -> Dict:
        """Registra performance de um exercício específico"""
        progress_id = self.db.log_exercise_progress(
            student_id, exercise_name, weight, reps, sets, notes
        )
        return {"id": progress_id, "status": "registrado"}

    def record_measurements(self, student_id: int, **measurements) -> Dict:
        """Registra medidas do aluno"""
        measurement_id = self.db.add_measurement(student_id, **measurements)
        return {"id": measurement_id, "status": "registrado"}

    def get_exercise_strength_trend(self, student_id: int, exercise_name: str) -> Dict:
        """Analisa tendência de força em um exercício"""
        progress = self.db.get_exercise_progress(student_id, exercise_name, limit=20)
        
        if not progress:
            return {"status": "sem dados"}

        progress_list = [dict(p) for p in progress]
        
        # Análise básica
        weights = [p["weight"] for p in progress_list if p["weight"]]
        reps = [p["reps"] for p in progress_list if p["reps"]]
        
        if not weights or not reps:
            return {"status": "dados insuficientes"}

        # Volume total (peso x reps)
        volumes = [w * r for w, r in zip(weights, reps)]
        
        analysis = {
            "exercise": exercise_name,
            "total_records": len(progress_list),
            "max_weight": max(weights),
            "latest_weight": weights[0] if weights else 0,
            "weight_increase": weights[0] - weights[-1] if len(weights) > 1 else 0,
            "max_volume": max(volumes),
            "latest_volume": volumes[0] if volumes else 0,
            "progress": "em alta 📈" if weights[0] > weights[-1] else "em queda 📉",
            "history": progress_list[:5],  # Últimos 5 registros
        }
        
        return analysis

    def get_measurement_progress(self, student_id: int) -> Dict:
        """Analisa progresso nas medidas corporais"""
        measurements = self.db.get_student_measurements(student_id, limit=10)
        
        if len(measurements) < 2:
            return {"status": "medidas insuficientes"}

        measurements_list = [dict(m) for m in measurements]
        latest = measurements_list[0]
        previous = measurements_list[1]

        progress = {}
        fields = ["weight", "body_fat", "chest", "waist", "hip", "arm", "thigh"]
        
        for field in fields:
            if latest.get(field) and previous.get(field):
                change = latest[field] - previous[field]
                progress[field] = {
                    "latest": latest[field],
                    "previous": previous[field],
                    "change": change,
                    "direction": "↑" if change > 0 else "↓" if change < 0 else "→"
                }

        progress["history"] = measurements_list[:5]
        
        return progress

    def generate_weekly_report(self, student_id: int) -> Dict:
        """Gera relatório semanal de progresso"""
        history = self.db.get_student_workout_history(student_id, limit=7)
        measurements = self.db.get_student_measurements(student_id, limit=1)
        
        history_list = [dict(h) for h in history]
        
        workouts_completed = sum(1 for h in history_list if h["completed"])
        workouts_total = len(history_list)
        avg_difficulty = (
            sum(h["difficulty_rating"] for h in history_list if h["difficulty_rating"]) 
            / len(history_list) if history_list else 0
        )

        report = {
            "week_summary": {
                "total_workouts": workouts_total,
                "completed_workouts": workouts_completed,
                "completion_rate": f"{(workouts_completed/workouts_total*100):.1f}%" if workouts_total > 0 else "0%",
                "average_difficulty": f"{avg_difficulty:.1f}",
            },
            "recent_workouts": history_list[:5],
            "latest_measurements": dict(measurements[0]) if measurements else None,
        }

        return report

    def get_consistency_score(self, student_id: int) -> Dict:
        """Calcula score de consistência do aluno"""
        history = self.db.get_student_workout_history(student_id, limit=30)
        history_list = [dict(h) for h in history]
        
        if not history_list:
            return {"score": 0, "level": "Sem dados"}

        completed = sum(1 for h in history_list if h["completed"])
        total = len(history_list)
        completion_rate = (completed / total) * 100 if total > 0 else 0

        if completion_rate >= 90:
            level = "Excelente 🏆"
        elif completion_rate >= 75:
            level = "Muito Bom 💪"
        elif completion_rate >= 60:
            level = "Bom ✅"
        elif completion_rate >= 40:
            level = "Precisa Melhorar ⚠️"
        else:
            level = "Crítico 🔴"

        return {
            "score": f"{completion_rate:.1f}%",
            "level": level,
            "completed": completed,
            "total": total,
        }
