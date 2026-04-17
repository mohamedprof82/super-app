import streamlit as st
import requests
from supabase import create_client, Client

# =========================
# إعداد الصفحة
# =========================
st.set_page_config(page_title="🌐 العالم بين يديك", layout="wide")

# =========================
# Supabase Setup
# =========================
SUPABASE_URL = "https://iygwhaecgtxnbnfvsngp.supabase.co"
SUPABASE_KEY = "sb_publishable_dICwXbCa6menX3uJoLpYEQ_6ZyI2EQK"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# =========================
# OpenRouter API
# =========================
API_KEY = st.secrets.get("OPENROUTER_API_KEY") if hasattr(st, "secrets") else None
if not API_KEY:
    API_KEY = st.text_input("أدخل OpenRouter API Key", type="password")

# =========================
# حالة الجلسة
# =========================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "user" not in st.session_state:
    st.session_state.user = None

if "role" not in st.session_state:
    st.session_state.role = None

# =========================
# تسجيل الدخول
# =========================
if st.session_state.user is None:

    st.title("🌐 منصة العالم بين يديك")

    choice = st.selectbox("نوع الدخول", ["مستخدم", "أدمن"])

    if choice == "أدمن":
        username = st.text_input("اسم الأدمن")
        password = st.text_input("كلمة المرور", type="password")

        if st.button("دخول الأدمن"):
            if username == "admin" and password == "123456":
                st.session_state.user = "ADMIN"
                st.session_state.role = "admin"
                st.rerun()
            else:
                st.error("❌ خطأ بيانات الأدمن")

    else:
        username = st.text_input("اكتب اسمك")

        if st.button("دخول"):
            if username.strip():

                # حفظ في Supabase
                supabase.table("users").insert({
                    "username": username
                }).execute()

                st.session_state.user = username
                st.session_state.role = "user"
                st.rerun()

            else:
                st.warning("اكتب اسمك")

    st.stop()

# =========================
# لوحة الأدمن
# =========================
if st.session_state.role == "admin":

    st.title("🛠️ لوحة التحكم")

    data = supabase.table("users").select("*").execute()

    st.subheader("📊 المستخدمين المسجلين:")

    if data.data:
        for u in data.data:
            st.write(f"👤 {u['username']}")
    else:
        st.info("لا يوجد مستخدمين")

    if st.button("تسجيل خروج"):
        st.session_state.clear()
        st.rerun()

    st.stop()

# =========================
# واجهة المستخدم
# =========================
st.title(f"🌟 مرحباً {st.session_state.user}")

age = st.selectbox("الفئة العمرية", ["طفل", "مراهق", "بالغ"])
category = st.selectbox("المجال", ["عام", "طب", "اقتصاد", "تعليم", "برمجة"])

# =========================
# عرض الرسائل
# =========================
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# =========================
# شات
# =========================
prompt = st.chat_input("اسأل أي شيء...")

if prompt:

    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("جاري التفكير..."):
            try:
                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {API_KEY}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "http://localhost:8501",
                        "X-Title": "World In Your Hands"
                    },
                    json={
                        "model": "openai/gpt-3.5-turbo",
                        "messages": [
                            {
                                "role": "system",
                                "content": f"""
أنت مساعد ذكي.

المجال: {category}
العمر: {age}

اشرح بطريقة بسيطة وواضحة.
"""
                            },
                            {"role": "user", "content": prompt}
                        ]
                    }
                )

                if response.status_code == 200:
                    answer = response.json()["choices"][0]["message"]["content"]
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    st.error("خطأ في الاتصال مع API")

            except Exception as e:
                st.error(f"خطأ: {e}")

# =========================
# خروج
# =========================
if st.button("تسجيل خروج"):
    st.session_state.clear()
    st.rerun()