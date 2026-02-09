# 🎯 FRONTEND STREAMLIT - Guia de Uso

## O que é?

`streamlit_frontend.py` é uma **interface gráfica moderna e bonita** para testar e usar seu bot localmente, sem precisar da Flask ou Twilio.

---

## ⚡ Instalação Rápida

Já está instalado! Streamlit e cryptography foram adicionados a `requirements.txt`.

Se faltou algo, execute:
```bash
pip install streamlit>=1.25.0 cryptography>=40.0.0
```

---

## 🚀 Como Rodar

Execute no terminal (na pasta do projeto):

```bash
streamlit run streamlit_frontend.py
```

**O que acontece:**
1. Abre automaticamente uma aba no navegador em `http://localhost:8501`
2. Chat interativo aparece na tela
3. Conversa é salva **localmente no SQLite** (`corpo_em_dia.db`)

---

## 💬 Usando o Chat

### Primeira Mensagem
Digite qualquer coisa para começar:
- `Opa`
- `Olá`
- `Fala`

Bot vai iniciar o cadastro automático.

### Cadastro
Responda as perguntas:
1. **Nome** (ex: `João Silva`)
2. **Idade** (ex: `28`)
3. **Objetivo** (ex: `2` para Hipertrofia)

### Depois de Cadastrado
Use comandos:
- `Qual meu treino?` — Ver treino do dia
- `Completei!` — Marcar treino como feito
- `Meu progresso` — Ver evolução
- `Recomendação` — Dicas personalizadas
- `Motivação!` — Mensagem motivadora
- `Menu` — Ver todas as opções

---

## 🎨 Interface

```
┌─────────────────────────────────────┐
│  CORPO EM DIA — Chat (Streamlit)   │
├─────────────────────────────────────┤
│                                     │
│  🤖 Bot: Bem-vindo ao CORPO EM DIA!│
│                                     │
│            Você: Opa           👤   │
│                                     │
│  🤖 Qual é o seu nome?              │
│                                     │
│            Você: João           👤  │
│                                     │
│  🤖 Quantos anos você tem?          │
│                                     │
├─────────────────────────────────────┤
│ [Digite aqui...] [Enviar]           │
│                                     │
│ Sugestões: [28] [30] [35]           │
└─────────────────────────────────────┘
```

### Recursos
- ✅ Caixa de entrada de texto
- ✅ Botão "Enviar" + Enter para enviar
- ✅ Sugestões rápidas (clique ou digite)
- ✅ Histórico completo de conversa
- ✅ Sidebar com "Nova Conversa"

---

## 💾 Dados

Tudo é salvo **localmente**:
- ✅ Informações do aluno (nome, idade, objetivo)
- ✅ Treinos cadastrados
- ✅ Histórico de treinos
- ✅ Medições corporais
- ✅ Performance em exercícios

Arquivo: `corpo_em_dia.db` (SQLite)

---

## 🔒 Segurança

Seu frontend Streamlit usa:
- ✅ **PBKDF2** para hashing de senhas (refatorado)
- ✅ **Fernet** para criptografia de dados sensíveis
- ✅ **Tokens assinados** com itsdangerous (se implementar auth)
- ✅ Dados armazenados **localmente** (sem envio)

---

## 🔄 Diferenças: Flask vs Streamlit

| Aspecto | Flask (`whatsapp_bot.py`) | Streamlit (`streamlit_frontend.py`) |
|---------|--------------------------|-------------------------------------|
| HTTP | Sim (webhook Twilio) | Não (local apenas) |
| Complexidade | Maior | Menor |
| Setup | Precisa .env | Sem config |
| Dados | Redis/Banner | SQLite |
| Dev Speed | Mais lento | Mais rápido |
| **Melhor para** | **Produção/Twilio** | **Teste/Demo** |

---

## ⚙️ Personalizações

### Mudar porta
Padrão: `8501`

```bash
streamlit run streamlit_frontend.py --server.port 8502
```

### Modo dev/slim
```bash
streamlit run streamlit_frontend.py --logger.level=debug
```

### Tema escuro
Streamlit > Settings > Theme > Dark (interface)

---

## 🐛 Troubleshooting

### `ModuleNotFoundError: No module named 'streamlit'`
**Solução:**
```bash
pip install streamlit>=1.25.0
```

### `ScriptRunContext` warnings
**Normal!** Aparecem quando importa diretamente. Ignorar.

### Chat não responde
**Verificar:**
1. `corpo_em_dia.db` existe?
2. Há erros no terminal?
3. Banco tem dados (Tables)?

---

## 📖 Exemplo Completo

```bash
# 1. Abrir terminal na pasta do projeto
cd "C:\Users\gomes\OneDrive\Área de Trabalho\Projetos Github\Corpo_em_Dia_AI"

# 2. Rodar Streamlit
streamlit run streamlit_frontend.py

# 3. Navegador abre automaticamente
# 4. Conversar com bot!
```

---

## 🎯 Próximos Passos

1. **teste aqui** no Streamlit
2. **Depois use Flask** (`python whatsapp_bot.py`) para produção
3. **Configure Twilio** (.env) para WhatsApp real
4. **Deploy** em servidor (Heroku, AWS, etc)

---

## 📞 Dúvidas?

- Veja `whatsapp_handler.py` para lógica das conversas
- Veja `database.py` para estrutura do banco
- Veja `security/` para criptografia

---

**Desenvolvido com ❤️ para você**

Aproveite seu novo frontend! 🚀
