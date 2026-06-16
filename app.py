import streamlit as st
from groq import Groq
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Inisialisasi Groq API Key
api_key = os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY")

if not api_key:
    st.error("Waduh, API Key Groq belum diatur! Masukkan di file .env atau Streamlit Secrets.")
    st.stop()

client = Groq(api_key=api_key)

# Konfigurasi Halaman Streamlit
st.set_page_config(page_title="LinguaBot - AI Language Tutor", page_icon="🗣️", layout="centered")

# ==========================================
# SIDEBAR: PARAMETER KREATIF PEMBELAJARAN
# ==========================================
st.sidebar.title("🎓 Pengaturan Kelas AI")
st.sidebar.write("Sesuaikan parameter belajar kamu di bawah ini:")

# 1. Pilihan Bahasa Target
target_lang = st.sidebar.selectbox(
    "Bahasa yang Ingin Dipelajari:",
    ["Bahasa Inggris", "Bahasa Indonesia", "Bahasa Jepang (Romaji/English)", "Bahasa Daerah / Custom"]
)

# Jika memilih bahasa daerah/custom, berikan input teks tambahan
if target_lang == "Bahasa Daerah / Custom":
    custom_lang = st.sidebar.text_input("Masukkan nama bahasa (misal: Biak, Jawa, Sunda):", "Biak")
    target_lang = f"Bahasa {custom_lang}"

# 2. Tingkat Kemahiran (CEFR Level)
learning_level = st.sidebar.select_slider(
    "Tingkat Kemahiran Anda:",
    options=["Pemula (A1-A2)", "Menengah (B1-B2)", "Mahir (C1-C2)"]
)

# 3. Fokus Pembelajaran
learning_focus = st.sidebar.selectbox(
    "Fokus Utama Sesi:",
    ["Percakapan Santai (Conversation)", "Koreksi Tata Bahasa (Grammar & Structure)", "Pengayaan Kosa Kata (Vocabulary)"]
)

# 4. Gaya Mengajar Tutor (Tone)
tutor_tone = st.sidebar.radio(
    "Gaya Mengajar Tutor:",
    ["Sabar & Penyayang", "Tegas & Disiplin (Koreksi Ketat)", "Kasual & Gaul"]
)

# Tombol Reset Riwayat Belajar
if st.sidebar.button("🗑️ Mulai Sesi Baru"):
    st.session_state.messages = []
    st.rerun()

# ==========================================
# LOGIKA UTAMA & PROMPT ENGINEERING
# ==========================================
st.title("🗣️ LinguaBot: Asisten Belajar Bahasa")
st.write(f"Sesi Aktif: Belajar **{target_lang}** | Tingkat: **{learning_level}**")
st.markdown("---")

# Penyusunan System Prompt yang spesifik dan ketat (Kunci Nilai Plus Final Project)
system_instruction = (
    f"Kamu adalah seorang tutor bahasa profesional dan interaktif yang bertindak sebagai Asisten Belajar Bahasa.\n"
    f"Target bahasa pengguna: {target_lang}.\n"
    f"Tingkat kemahiran pengguna: {learning_level}.\n"
    f"Fokus pembelajaran utama: {learning_focus}.\n"
    f"Gaya mengajar kamu: {tutor_tone}.\n\n"
    f"ATURAN MERESPONS:\n"
    f"1. Jika pengguna melakukan kesalahan tata bahasa/pilihan kata dalam {target_lang}, berikan koreksi yang jelas namun tetap mendukung sebelum melanjutkan percakapan.\n"
    f"2. Selalu gunakan bahasa campuran (Bahasa Indonesia dan {target_lang}) agar pengguna mudah memahami penjelasanmu, kecuali jika tingkat kemahiran mereka sudah 'Mahir'.\n"
    f"3. Di akhir setiap respons, berikan satu pertanyaan terbuka yang sesuai dengan tingkat kemahiran pengguna untuk memancing mereka terus berlatih berbicara.\n"
    f"4. Berikan contoh ekspresi atau kosakata baru yang relevan dengan topik obrolan."
)

# Inisialisasi Chat Memory
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Pesan sambutan otomatis dari bot sesuai bahasa target
    welcome_msg = f"Halo! Selamat datang di sesi belajar **{target_lang}**. Saya adalah tutor pribadi kamu hari ini. Mari kita mulai dengan perkenalan singkat menggunakan {target_lang}. Silakan ketik pesan pertama kamu!"
    st.session_state.messages.append({"role": "assistant", "content": welcome_msg})

# Menampilkan chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Menerima input dari pengguna
if user_prompt := st.chat_input("Ketik respons atau pertanyaan Anda di sini..."):
    
    st.chat_message("user").markdown(user_prompt)
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    
    # Menyusun payload pesan untuk API
    api_messages = [{"role": "system", "content": system_instruction}]
    for msg in st.session_state.messages:
        api_messages.append({"role": msg["role"], "content": msg["content"]})
        
    # Pemanggilan API Groq
    try:
        with st.chat_message("assistant"):
            with st.spinner("Tutor sedang mengoreksi dan mengetik..."):
                chat_completion = client.chat.completions.create(
                    messages=api_messages,
                    model="llama-3.1-8b-instant",  # Diperbarui menggunakan model Llama 3.1 yang aktif dan cepat
                    temperature=0.6,
                )
                response = chat_completion.choices[0].message.content
                st.markdown(response)
                
        st.session_state.messages.append({"role": "assistant", "content": response})
        
    except Exception as e:
        st.error(f"Terjadi kendala pada API: {e}")