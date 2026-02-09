import streamlit as st
from database import Database
from whatsapp_handler import WhatsAppHandler
from datetime import datetime


st.set_page_config(page_title="CORPO EM DIA - Chat", layout="centered")
st.title("CORPO EM DIA — Chat (Streamlit)")


@st.cache_resource
def get_services():
    db = Database()
    handler = WhatsAppHandler(db)
    return db, handler


db, handler = get_services()


if 'messages' not in st.session_state:
    st.session_state['messages'] = []
if 'state' not in st.session_state:
    st.session_state['state'] = {
        'state': 'start',
        'student_id': None,
        'expecting': None,
        'phone_number': 'streamlit'
    }


def send_message(text: str):
    st.session_state['messages'].append({'from': 'user', 'text': text, 'time': datetime.now().isoformat()})
    try:
        response, new_state = handler.process_message(st.session_state['state'].get('phone_number', 'streamlit'), text, st.session_state['state'])
    except Exception as e:
        response = f"Erro interno: {e}"
        new_state = st.session_state['state']

    st.session_state['messages'].append({'from': 'bot', 'text': response, 'time': datetime.now().isoformat()})
    st.session_state['state'] = new_state


with st.sidebar:
    st.header("Controles")
    if st.button("Nova Conversa / Resetar"):
        st.session_state['messages'] = []
        st.session_state['state'] = {'state': 'start', 'student_id': None, 'expecting': None, 'phone_number': 'streamlit'}
    st.write("\n")
    st.write("Executando localmente — dados gravados em SQLite.")


for msg in st.session_state['messages']:
    if msg['from'] == 'user':
        st.markdown(f"<div style='text-align:right;padding:8px'><b>Você:</b> {msg['text']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div style='text-align:left;padding:8px;background:#f3f4f6;border-radius:8px'><b>Bot:</b> {msg['text']}</div>", unsafe_allow_html=True)


with st.form("chat_form", clear_on_submit=True):
    col1, col2 = st.columns([4, 1])
    with col1:
        user_input = st.text_input("Digite sua mensagem aqui...")
    with col2:
        submitted = st.form_submit_button("Enviar")
    
    if submitted and user_input and user_input.strip():
        send_message(user_input.strip())

# Suggestions
if st.session_state['state'].get('state') == 'active':
    suggestions = ['Qual meu treino?', 'Completei!', 'Meu progresso', 'Recomendação', 'Menu']
else:
    suggestions = []

if suggestions:
    st.write("**Sugestões rápidas**")
    cols = st.columns(len(suggestions))
    for i, s in enumerate(suggestions):
        if cols[i].button(s):
            send_message(s)
