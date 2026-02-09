"""
Base de Conhecimento - Informações sobre exercícios, treinamento e dicas para personal trainer
"""

EXERCISES_DATABASE = {
    "Peito": {
        "Supino Reto": {
            "muscle_group": "Peito",
            "difficulty": "intermediário",
            "equipment": "Barra",
            "description": "Deitar no supino e empurrar a barra para cima",
            "sets_reps": "4x8-10",
            "rest": "90-120 segundos",
            "tips": ["Desça a barra até o peito", "Mantenha os cotovelos a 45 graus", "Respire ao descer"],
        },
        "Desenvolvimento com Halteres": {
            "muscle_group": "Peito",
            "difficulty": "intermediário",
            "equipment": "Halteres",
            "description": "Deitado, empurre os halteres para cima",
            "sets_reps": "3x10-12",
            "rest": "60-90 segundos",
            "tips": ["Amplitude total de movimento", "Halteres alinhados", "Controle a descida"],
        },
    },
    "Costas": {
        "Puxada Frontal": {
            "muscle_group": "Costas",
            "difficulty": "iniciante",
            "equipment": "Máquina",
            "description": "Puxe a barra em sua direção até o peito",
            "sets_reps": "3x10-12",
            "rest": "60 segundos",
            "tips": ["Controle a tração", "Puxe com os cotovelos", "Não use impulso"],
        },
        "Rosca Direta": {
            "muscle_group": "Costas",
            "difficulty": "iniciante",
            "equipment": "Barra",
            "description": "Com postura ereta, puxe a barra até o queixo",
            "sets_reps": "3x10-12",
            "rest": "60 segundos",
            "tips": ["Cotovelos sempre acima das mãos", "Movimento controlado", "Postura ereta"],
        },
    },
    "Ombros": {
        "Desenvolvimento com Barra": {
            "muscle_group": "Ombros",
            "difficulty": "intermediário",
            "equipment": "Barra",
            "description": "Em pé, levante a barra até a altura dos ombros",
            "sets_reps": "4x8-10",
            "rest": "90 segundos",
            "tips": ["Estabilizo com o core", "Movimento controlado", "Respire ao subir"],
        },
    },
    "Pernas": {
        "Agachamento": {
            "muscle_group": "Pernas",
            "difficulty": "intermediário",
            "equipment": "Barra",
            "description": "Descenda dobrando os joelhos até 90 graus",
            "sets_reps": "4x8-12",
            "rest": "120 segundos",
            "tips": ["Joelhos alinhados com os pés", "Costas retas", "Profundidade total"],
        },
        "Leg Press": {
            "muscle_group": "Pernas",
            "difficulty": "iniciante",
            "equipment": "Máquina",
            "description": "Empurre a plataforma com os pés",
            "sets_reps": "3x12-15",
            "rest": "90 segundos",
            "tips": ["Não tranque os joelhos", "Pés alinhados", "Amplitude completa"],
        },
    },
    "Bíceps": {
        "Rosca Direta com Halteres": {
            "muscle_group": "Bíceps",
            "difficulty": "iniciante",
            "equipment": "Halteres",
            "description": "Flexione os cotovelos levantando os halteres",
            "sets_reps": "3x10-12",
            "rest": "60 segundos",
            "tips": ["Cotovelos fixos ao corpo", "Movimento controlado", "Sem impulso"],
        },
    },
    "Tríceps": {
        "Rosca Francesa": {
            "muscle_group": "Tríceps",
            "difficulty": "intermediário",
            "equipment": "Barra/Halteres",
            "description": "Flexione os cotovelos descendo a barra atrás da cabeça",
            "sets_reps": "3x10-12",
            "rest": "60 segundos",
            "tips": ["Cotovelos fixos", "Movimento controlado", "Amplitude completa"],
        },
    },
}

TRAINING_METHODS = {
    "Ganho de Força": {
        "description": "Foco em levantamento de pesos pesados com poucas repetições",
        "sets_reps": "4-5 séries x 3-6 repetições",
        "rest_time": "3-5 minutos entre séries",
        "frequency": "3-4 treinos/semana",
        "tips": [
            "Priorize exercícios compostos (agachamento, supino, rosca direta)",
            "Aumente gradualmente o peso (progressão linear)",
            "Descanse adequadamente entre treinos",
            "Mantenha a forma correta",
        ],
    },
    "Hipertrofia (Ganho de Volume)": {
        "description": "Foco em crescimento muscular com peso moderado e repetições médias",
        "sets_reps": "3-4 séries x 8-12 repetições",
        "rest_time": "60-90 segundos",
        "frequency": "4-5 treinos/semana",
        "tips": [
            "Combine exercícios compostos com isolados",
            "Mantenha tensão muscular durante o movimento",
            "Controle a descida (fase excêntrica)",
            "Aumente o volume total (séries x peso x reps)",
        ],
    },
    "Resistência Muscular": {
        "description": "Muitas repetições com peso leve para resistência",
        "sets_reps": "3 séries x 15-20 repetições",
        "rest_time": "30-45 segundos",
        "frequency": "3-4 treinos/semana",
        "tips": [
            "Mantenha ritmo constante",
            "Foque em controle e forma",
            "Combine com cardio",
            "Aumente as repetições gradualmente",
        ],
    },
}

RECOMMENDATIONS_TEMPLATES = {
    "baixa_consistencia": {
        "title": "Consistência Baixa",
        "template": "Olá {name}! Percebi que sua consistência caiu. Você completou apenas {rate}% dos treinos esta semana. "
                   "Que tal agendarmos um treino para resgatar o ritmo? A consistência é a chave! 💪",
    },
    "progresso_estagnado": {
        "title": "Platô Detectado",
        "template": "Seu peso em {exercise} não aumentou recentemente. Vamos ajustar o treino com "
                   "novas variações? Progressão é essencial! 📈",
    },
    "peso_aumentando": {
        "title": "Ganho de Peso",
        "template": "Seu peso corporal aumentou {change}kg. Isso pode ser músculo! 💪 "
                   "Vamos revisar o plano alimentar e treino.",
    },
    "peso_reduzindo": {
        "title": "Perda de Peso",
        "template": "Perdeu {change}kg! Ótimo progresso! 🎉 "
                   "Continue mantendo o déficit calórico e intensidade.",
    },
    "primeira_semana": {
        "title": "Bem-vindo!",
        "template": "Bem-vindo, {name}! Li seu objetivo: {objective}. "
                   "Vamos transformar isso em realidade juntos! Preparado? 🚀",
    },
}

MOTIVATIONAL_MESSAGES = [
    "Cada série além de ontem é progresso! 💪",
    "O corpo segue a mente. Pense em força! 🧠",
    "Hoje você é mais forte do que ontem! 🏆",
    "Consistência vence talento. Vamos treinar! 🎯",
    "Seu futuro self agradece! 💪",
    "Não dói, queima! 🔥",
    "Você é 100% mais forte do que acha que é! 💯",
    "Treinar é medicina. Dose diária! 💊",
]


class KnowledgeBase:
    """Gerenciador da base de conhecimento sobre treinamento"""

    @staticmethod
    def get_exercise_info(exercise_name: str) -> dict:
        """Busca informações sobre um exercício"""
        for category, exercises in EXERCISES_DATABASE.items():
            if exercise_name.lower() in [e.lower() for e in exercises.keys()]:
                for exercise, info in exercises.items():
                    if exercise.lower() == exercise_name.lower():
                        return {**info, "muscle_group": category}
        return None

    @staticmethod
    def get_all_exercises_by_muscle(muscle_group: str) -> dict:
        """Retorna todos os exercícios de um grupo muscular"""
        muscle_group_lower = muscle_group.lower()
        return {
            muscle: exercises
            for muscle, exercises in EXERCISES_DATABASE.items()
            if muscle.lower() == muscle_group_lower
        }

    @staticmethod
    def get_training_method(method_name: str) -> dict:
        """Retorna informações sobre um método de treinamento"""
        method_lower = method_name.lower()
        for method, info in TRAINING_METHODS.items():
            if method.lower() == method_lower:
                return {method: info}
        return None

    @staticmethod
    def list_all_muscles() -> list:
        """Lista todos os grupos musculares disponíveis"""
        return list(EXERCISES_DATABASE.keys())

    @staticmethod
    def get_recommendation_template(template_key: str) -> dict:
        """Retorna template de recomendação"""
        return RECOMMENDATIONS_TEMPLATES.get(template_key, None)

    @staticmethod
    def get_random_motivation() -> str:
        """Retorna uma mensagem motivacional aleatória"""
        import random
        return random.choice(MOTIVATIONAL_MESSAGES)
