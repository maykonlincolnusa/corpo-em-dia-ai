# 🏋️ CORPO EM DIA - Personal Trainer IA

**Um assistente inteligente para potencializar o acompanhamento de alunos e a entrega de valor em consultoria.**

Este projeto transforma a relação entre personal trainer e aluno, oferecendo automação inteligente para acompanhamento, análise de progresso e geração de recomendações personalizadas.

---

## 🎯 Objetivo Principal

Ser o **braço direito digital** do personal trainer, aumentando a qualidade das consultarias através de:

✅ **Acompanhamento Inteligente** - Registra e analisa dados de alunos em tempo real  
✅ **Recomendações Automáticas** - Sugere ajustes nos treinos baseado em desempenho  
✅ **Análise de Progresso** - Gera relatórios de força, medidas corporais e consistência  
✅ **Base de Conhecimento** - Biblioteca completa de exercícios e métodos de treinamento  
✅ **Chat Contextualizado** - IA que responde sobre treinos, motivação e progresso  
✅ **Gerenciamento de Alunos** - Organiza dados e histórico de cada aluno  

---

## 🚀 Funcionalidades

### 1️⃣ Dashboard
- Visão geral de todos os alunos
- Alunos mais consistentes (ranking)
- Treinos completados hoje
- Consistência média

### 2️⃣ Gestão de Alunos
- Cadastro completo: nome, idade, email, telefone, objetivo, limitações
- Visualização de perfil completo
- Histórico de acompanhamento
- Status do aluno (ativo/inativo)

### 3️⃣ Criação de Treinos
- Criar treinos personalizados por dia da semana
- Adicionar exercícios com séries, repetições, peso, descanso
- Foco: Hipertrofia, Força, Resistência, etc.
- Descrição e notas para cada treino

### 4️⃣ Acompanhamento de Progresso
- **Histórico de Treinos**: Data, completude, dificuldade, feedbacks
- **Medidas Corporais**: Peso, altura, gordura corporal, cintura, peito, braço, coxa
- **Progresso por Exercício**: Análise de força, tendências, volume total
- **Consistência**: Score automático de conclusão de treinos

### 5️⃣ Recomendações Inteligentes
- Alerta de consistência baixa
- Detecção de platô em exercícios
- Sugestão de variações para quebrar estagnação
- Análise semanal de coaching
- Feedback motivacional baseado em dados

### 6️⃣ Base de Conhecimento
- **Exercícios** (Peito, Costas, Ombros, Pernas, Bíceps, Tríceps)
  - Descrição, dificuldade, equipamento, séries/reps, descanso
  - Dicas de execução
- **Métodos de Treinamento** (Força, Hipertrofia, Resistência)
- **Mensagens Motivacionais**

### 7️⃣ Chat IA
- Responde sobre **progresso** do aluno
- Esclarece **dúvidas de exercícios**
- Registra **treinos completados**
- Oferece **motivação contextualizada**
- Usa dados reais do aluno para personalizar

---

## 📊 Estrutura do Banco de Dados

```
CORPO_EM_DIA.DB
│
├── students (id, name, age, email, phone, objective, limitations, status)
├── measurements (id, student_id, date, weight, height, body_fat, chest, waist, hip, arm, thigh)
├── workouts (id, student_id, name, day_of_week, focus, description, status)
├── workout_exercises (id, workout_id, exercise_name, sets, reps, weight, rest_seconds)
├── workout_history (id, student_id, workout_id, date, completed, difficulty_rating)
├── exercise_progress (id, student_id, exercise_name, date, weight, reps, sets)
└── recommendations (id, student_id, type, content, date, status)
```

---

## 🏗️ Arquitetura

```
CORPO_EM_DIA/
│
├── app.py                          # Interface Streamlit principal
├── config.py                       # Configurações do projeto
├── database.py                     # Gerenciador do banco de dados SQLite
│
├── services/                       # Lógica de negócio
│   ├── student_service.py          # Gerenciamento de alunos
│   ├── workout_service.py          # Gerenciamento de treinos
│   ├── progress_service.py         # Análise de progresso
│   ├── recommendation_engine.py    # Motor de recomendações
│   └── knowledge_base.py           # Base de conhecimento
│
├── chat_engine.py                  # Motor de chat contextualizado
│
├── ml/                             # Módulos de Machine Learning (legado)
│   └── ...
│
└── data/                           # Dados estáticos
    └── exercises.csv
```

---

## 📦 Dependências

```
streamlit==1.28.1
streamlit-option-menu==0.3.6
pandas==2.0.3
numpy==2.2.6
torch==2.10.0
scikit-learn==1.3.1
plotly==5.17.0
python-dotenv==1.0.0
```

---

## 🎮 Como Usar

### Instalação

```bash
# Clone o repositório
git clone https://seu-repo.git
cd Corpo_em_Dia_AI

# Instale as dependências
pip install -r requirements.txt
```

### Executar

```bash
# Inicie a aplicação Streamlit
streamlit run app.py
```

A aplicação abrirá em `http://localhost:8501`

---

## 💡 Casos de Uso

### Para o Personal Trainer

🏋️ **Segunda-feira**: Cadastra novo aluno  
📋 **Terça**: Cria plano de treino personalizado  
📊 **Quinta**: Revisa progresso, gera recomendações  
💬 **Diariamente**: Usa o chat IA para responder dúvidas dos alunos  
📈 **Fim da semana**: Gera análise semanal de coaching  

### Para o Aluno

✅ **Registra** treinos completados  
📸 **Atualiza** medidas corporais  
❓ **Pergunta** sobre exercícios no chat  
💪 **Recebe** motivação inteligente  
📊 **Acompanha** seu progresso em tempo real  

---

## 🔮 Roadmap Futuro

- [ ] Integração com aplicativo mobile
- [ ] Análise de nutrição e calorias
- [ ] Geração automática de planos de treino (IA)
- [ ] Videoaulas de exercícios integradas
- [ ] Alertas e lembretes automáticos
- [ ] Integração com sensores/smartwatches
- [ ] API pública para integrações

---

## 👨‍💻 Desenvolvimento

Este projeto foi desenvolvido com foco em:

✨ **Arquitetura Modular** - Fácil de expandir  
🔒 **Banco de Dados Robusto** - SQLite com schema completo  
🎯 **Lógica de Negócio Clara** - Serviços bem definidos  
🤖 **IA Contextualizada** - Chat e recomendações inteligentes  
👥 **UX Intuitiva** - Interface Streamlit user-friendly  

---

## 📄 Licença

Este projeto é de uso interno para portfólio profissional.

---

## 🤝 Contribuições

Ideias e melhorias são bem-vindas!

---

**Desenvolvido com 💪 para potencializar personal trainers!**

Isso permite:
- Execução em computadores antigos
- Treinamento rápido
- Fácil explicação técnica (ideal para entrevistas)

---

## 🚀 Como rodar o projeto

### 1️⃣ Criar o ambiente (opcional, mas recomendado)
```bash
conda create -n mini_llm python=3.10
conda activate mini_llm

🔐 Segurança

O projeto possui uma camada inicial de segurança com:

Hash de texto

Criptografia simples

Estrutura preparada para:

Tokens

Autenticação

Proteção de dados sensíveis

🧩 Próximas evoluções (roadmap)

 Conectar banco de dados (SQLite / PostgreSQL)

 Implementar RAG (Retrieval-Augmented Generation)

 Melhorar o motor de respostas

 Integrar modelos maiores (BERT / LLMs)

 Criar assistentes especializados (ex: saúde, negócios)

📌 Objetivo do projeto

Este projeto foi criado para:

Demonstrar domínio prático de IA

Mostrar capacidade de resolver problemas reais

Servir como base para sistemas inteligentes maiores

Evoluir para aplicações comerciais no futuro

👤 Autor

Maykon Lincoln
Engenharia de Dados • Inteligência Artificial • Machine Learning e sistemas