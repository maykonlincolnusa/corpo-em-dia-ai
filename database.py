import sqlite3
from datetime import datetime
from typing import List, Dict, Optional

DATABASE_PATH = "corpo_em_dia.db"


class Database:
    """Gerenciador de banco de dados SQLite para Personal Trainer AI"""

    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        """Retorna conexão com banco de dados"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Inicializa as tabelas do banco de dados"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Tabela de Alunos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                age INTEGER,
                email TEXT,
                phone TEXT,
                objective TEXT,
                limitations TEXT,
                start_date TEXT DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'ativo'
            )
        """)

        # Tabela de Medidas (Altura, Peso, Percentual de Gordura, etc)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS measurements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                date TEXT DEFAULT CURRENT_TIMESTAMP,
                weight REAL,
                height REAL,
                body_fat REAL,
                chest REAL,
                waist REAL,
                hip REAL,
                arm REAL,
                thigh REAL,
                notes TEXT,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            )
        """)

        # Tabela de Treinos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                day_of_week TEXT,
                focus TEXT,
                description TEXT,
                created_date TEXT DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'ativo',
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            )
        """)

        # Tabela de Exercícios do Treino
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS workout_exercises (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                workout_id INTEGER NOT NULL,
                exercise_name TEXT NOT NULL,
                sets INTEGER,
                reps TEXT,
                weight REAL,
                rest_seconds INTEGER,
                notes TEXT,
                order_index INTEGER,
                FOREIGN KEY (workout_id) REFERENCES workouts(id) ON DELETE CASCADE
            )
        """)

        # Tabela de Execução de Treinos (Histórico)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS workout_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                workout_id INTEGER NOT NULL,
                date TEXT DEFAULT CURRENT_TIMESTAMP,
                completed INTEGER DEFAULT 0,
                exercises_completed TEXT,
                difficulty_rating INTEGER,
                notes TEXT,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (workout_id) REFERENCES workouts(id) ON DELETE CASCADE
            )
        """)

        # Tabela de Progresso de Exercícios
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exercise_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                exercise_name TEXT NOT NULL,
                date TEXT DEFAULT CURRENT_TIMESTAMP,
                weight REAL,
                reps INTEGER,
                sets INTEGER,
                notes TEXT,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            )
        """)

        # Tabela de Recomendações
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                type TEXT,
                content TEXT,
                date TEXT DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'novo',
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            )
        """)

        conn.commit()
        conn.close()

    def add_student(self, name: str, age: int, email: str = "", phone: str = "", 
                    objective: str = "", limitations: str = "") -> int:
        """Adiciona um novo aluno"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO students (name, age, email, phone, objective, limitations)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, age, email, phone, objective, limitations))
            conn.commit()
            student_id = cursor.lastrowid
            return student_id
        except sqlite3.IntegrityError:
            raise ValueError(f"Aluno '{name}' já existe no banco de dados")
        finally:
            conn.close()

    def get_student(self, student_id: int) -> Optional[Dict]:
        """Obtém dados de um aluno específico"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None

    def get_all_students(self, status: str = "ativo") -> List[Dict]:
        """Lista todos os alunos ativos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE status = ? ORDER BY name", (status,))
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]

    def update_student(self, student_id: int, **kwargs) -> bool:
        """Atualiza dados de um aluno"""
        allowed_fields = ["age", "email", "phone", "objective", "limitations", "status"]
        fields = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not fields:
            return False

        conn = self.get_connection()
        cursor = conn.cursor()
        
        set_clause = ", ".join([f"{k} = ?" for k in fields.keys()])
        values = list(fields.values()) + [student_id]
        
        cursor.execute(f"UPDATE students SET {set_clause} WHERE id = ?", values)
        conn.commit()
        conn.close()
        return True

    def add_measurement(self, student_id: int, weight: float = None, height: float = None,
                       body_fat: float = None, chest: float = None, waist: float = None,
                       hip: float = None, arm: float = None, thigh: float = None,
                       notes: str = "") -> int:
        """Registra medidas do aluno"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO measurements 
            (student_id, weight, height, body_fat, chest, waist, hip, arm, thigh, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (student_id, weight, height, body_fat, chest, waist, hip, arm, thigh, notes))
        conn.commit()
        measurement_id = cursor.lastrowid
        conn.close()
        return measurement_id

    def get_student_measurements(self, student_id: int, limit: int = 10) -> List[Dict]:
        """Obtém histórico de medidas do aluno"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM measurements 
            WHERE student_id = ? 
            ORDER BY date DESC 
            LIMIT ?
        """, (student_id, limit))
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]

    def add_workout(self, student_id: int, name: str, day_of_week: str = "",
                   focus: str = "", description: str = "") -> int:
        """Cria um novo treino para o aluno"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO workouts (student_id, name, day_of_week, focus, description)
            VALUES (?, ?, ?, ?, ?)
        """, (student_id, name, day_of_week, focus, description))
        conn.commit()
        workout_id = cursor.lastrowid
        conn.close()
        return workout_id

    def get_student_workouts(self, student_id: int) -> List[Dict]:
        """Obtém treinos de um aluno"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM workouts 
            WHERE student_id = ? AND status = 'ativo'
            ORDER BY day_of_week
        """, (student_id,))
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]

    def get_workout_exercises(self, workout_id: int) -> List[Dict]:
        """Obtém exercícios de um treino"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM workout_exercises 
            WHERE workout_id = ? 
            ORDER BY order_index
        """, (workout_id,))
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]

    def add_workout_exercise(self, workout_id: int, exercise_name: str, sets: int,
                            reps: str, weight: float = 0, rest_seconds: int = 60,
                            notes: str = "", order_index: int = 0) -> int:
        """Adiciona exercício a um treino"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO workout_exercises 
            (workout_id, exercise_name, sets, reps, weight, rest_seconds, notes, order_index)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (workout_id, exercise_name, sets, reps, weight, rest_seconds, notes, order_index))
        conn.commit()
        exercise_id = cursor.lastrowid
        conn.close()
        return exercise_id

    def log_workout_history(self, student_id: int, workout_id: int, completed: bool = False,
                           exercises_completed: str = "", difficulty_rating: int = 5,
                           notes: str = "") -> int:
        """Registra execução de treino"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO workout_history 
            (student_id, workout_id, completed, exercises_completed, difficulty_rating, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (student_id, workout_id, int(completed), exercises_completed, difficulty_rating, notes))
        conn.commit()
        history_id = cursor.lastrowid
        conn.close()
        return history_id

    def get_student_workout_history(self, student_id: int, limit: int = 30) -> List[Dict]:
        """Obtém histórico de treinos do aluno"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT wh.*, w.name as workout_name FROM workout_history wh
            JOIN workouts w ON wh.workout_id = w.id
            WHERE wh.student_id = ?
            ORDER BY wh.date DESC
            LIMIT ?
        """, (student_id, limit))
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]

    def log_exercise_progress(self, student_id: int, exercise_name: str, weight: float,
                             reps: int, sets: int, notes: str = "") -> int:
        """Registra progresso de um exercício específico"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO exercise_progress 
            (student_id, exercise_name, weight, reps, sets, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (student_id, exercise_name, weight, reps, sets, notes))
        conn.commit()
        progress_id = cursor.lastrowid
        conn.close()
        return progress_id

    def get_exercise_progress(self, student_id: int, exercise_name: str, limit: int = 20) -> List[Dict]:
        """Obtém progresso histórico de um exercício"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM exercise_progress 
            WHERE student_id = ? AND exercise_name = ?
            ORDER BY date DESC
            LIMIT ?
        """, (student_id, exercise_name, limit))
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]

    def add_recommendation(self, student_id: int, type: str, content: str) -> int:
        """Adiciona uma recomendação para o aluno"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO recommendations (student_id, type, content)
            VALUES (?, ?, ?)
        """, (student_id, type, content))
        conn.commit()
        rec_id = cursor.lastrowid
        conn.close()
        return rec_id

    def get_student_recommendations(self, student_id: int, status: str = "novo") -> List[Dict]:
        """Obtém recomendações para o aluno"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM recommendations 
            WHERE student_id = ? AND status = ?
            ORDER BY date DESC
        """, (student_id, status))
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]

    def mark_recommendation_seen(self, recommendation_id: int) -> bool:
        """Marca recomendação como vista"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE recommendations SET status = 'visto' WHERE id = ?
        """, (recommendation_id,))
        conn.commit()
        conn.close()
        return True
