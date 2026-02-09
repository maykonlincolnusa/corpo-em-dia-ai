from database import Database
from typing import List, Dict, Optional


class WorkoutService:
    """Serviço para gerenciar treinos"""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def create_workout(self, student_id: int, name: str, day_of_week: str = "",
                      focus: str = "", description: str = "") -> Dict:
        """Cria um novo treino para o aluno"""
        workout_id = self.db.add_workout(student_id, name, day_of_week, focus, description)
        return {"id": workout_id, "name": name, "status": "criado"}

    def add_exercise_to_workout(self, workout_id: int, exercise_name: str, sets: int,
                               reps: str, weight: float = 0, rest_seconds: int = 60,
                               notes: str = "") -> Dict:
        """Adiciona um exercício ao treino"""
        # Pega a ordem do próximo exercício
        exercises = self.db.get_workout_exercises(workout_id)
        order_index = len(exercises)

        exercise_id = self.db.add_workout_exercise(
            workout_id, exercise_name, sets, reps, weight, rest_seconds, notes, order_index
        )
        return {
            "id": exercise_id,
            "exercise": exercise_name,
            "sets": sets,
            "reps": reps,
            "weight": weight,
        }

    def get_workout_details(self, workout_id: int) -> Dict:
        """Obtém detalhes completos de um treino"""
        exercises = self.db.get_workout_exercises(workout_id)
        return {
            "exercises": [dict(e) for e in exercises],
            "total_exercises": len(exercises),
        }

    def get_student_workouts(self, student_id: int) -> List[Dict]:
        """Lista todos os treinos de um aluno"""
        workouts = self.db.get_student_workouts(student_id)
        return [dict(w) for w in workouts]

    def build_workout_for_today(self, student_id: int, day_of_week: str) -> Optional[Dict]:
        """Busca o treino agendado para hoje"""
        workouts = self.db.get_student_workouts(student_id)
        
        # Tenta encontrar treino para o dia específico
        today_workout = next(
            (w for w in workouts if w["day_of_week"].lower() == day_of_week.lower()),
            None
        )

        if not today_workout:
            return None

        exercises = self.db.get_workout_exercises(today_workout["id"])
        
        return {
            "workout": dict(today_workout),
            "exercises": [dict(e) for e in exercises],
        }
