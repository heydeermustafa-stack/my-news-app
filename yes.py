import streamlit as st
import pandas as pd
import json
import os
import base64

# --- 1. إدارة البيانات ---
DB_FILE = "news_database.json"


def image_to_base64(image_file):
    return base64.b64encode(image_file.getvalue()).decode()


def load_data():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return create_default()
    return create_default()


def create_default():
    return {
        "users": {},
        "news_feed": [],
        "fans": ["مصطفى حيدر"],
        "admin_user": "مصطفى",
        "admin_pass": "12345"
    }


def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


if 'db' not in st.session_state:
    st.session_state['db'] = load_data()

db = st.session_state['db']

# --- 2. المظهر والتنسيق ---
if 'theme' not in st.session_state:
    st.session_state['theme'] = "داكن"

bg, txt, card = ("#0e1117", "#FFFFFF", "#262730") if st.session_state['theme'] == "داكن" else ("#FFFFFF", "#000000",
                                                                                               "#F0F2F6")

st.markdown(f"""
<style>
    .stApp {{ background-color: {bg} !important; color: {txt} !important; direction: rtl !important; text-align: right !important; }}
    section[data-testid="stSidebar"] {{ background-color: {card} !important; }}
    section[data-testid="stSidebar"] * {{ color: {txt} !important; font-weight: bold !important; }}
    button, .stButton>button {{ background-color: #3b8ed0 !important; color: white !important; width: 100%; border-radius: 10px; border: none; height: 3em; }}
    input {{ background-color: {bg} !important; color: {txt} !important; text-align: right !important; }}
    .news-card {{ background-color: {card}; padding: 20px; border-radius: 15px; margin-bottom: 25px; border: 1px solid #444; }}
</style>
""", unsafe_allow_html=True)

# --- القائمة الجانبية ---
st.sidebar.title("📺 المنصة الإخبارية")
theme_choice = st.sidebar.radio("نمط العرض:", ["داكن", "فاتح"], index=0 if st.session_state['theme'] == "داكن" else 1)
if theme_choice != st.session_state['theme']:
    st.session_state['theme'] = theme_choice
    st.rerun()

# --- 3. نظام الدخول ---
if 'user' not in st.session_state:
    st.session_state['user'] = None

if st.session_state['user'] is None:
    st.title("📰 المنصة الإخبارية")
    t1, t2 = st.tabs(["🆕 إنشاء حساب", "🔑 تسجيل دخول"])
    with t1:
        with st.form("r"):
            n, p, pw = st.text_input("الأسم الكامل"), st.text_input("الهاتف"), st.text_input("كلمة السر",
                                                                                             type="password")
            if st.form_submit_button("تسجيل حساب جديد"):
                if n and p and pw:
                    db['users'][n] = {"phone": p, "pass": pw}
                    save_data(db);
                    st.session_state['user'] = n;
                    st.rerun()
    with t2:
        with st.form("l"):
            ln = st.text_input("الأسم")
            lp = st.text_input("كلمة السر", type="password")
            if st.form_submit_button("دخول"):
                if ln == db.get('admin_user') and lp == db.get('admin_pass'):
                    st.session_state['user'] = "ADMIN";
                    st.rerun()
                elif ln in db['users'] and db['users'][ln]['pass'] == lp:
                    st.session_state['user'] = ln;
                    st.rerun()
                else:
                    st.error("عذراً، البيانات غير صحيحة")
else:
    curr_user = st.session_state['user']
    st.sidebar.subheader(f"👤 مرحباً: {curr_user}")
    menu = ["🏠 الرئيسية", "⚙️ لوحة الإدارة", "📤 نشر خبر"] if curr_user == "ADMIN" else ["🏠 الرئيسية", "👤 الملف الشخصي"]
    choice = st.sidebar.radio("انتقل إلى:", menu)

    # --- الصفحة الرئيسية ---
    if choice == "🏠 الرئيسية":
        st.header("🌐 آخر التحديثات")
        tab_news, tab_fans = st.tabs(["📰 الأخبار والصور", "🌟 أبرز المعجبين"])

        with tab_news:
            if not db['news_feed']:
                st.info("لا توجد منشورات حالياً.")
            else:
                for idx, item in enumerate(reversed(db['news_feed'])):
                    real_idx = len(db['news_feed']) - 1 - idx
                    st.markdown(f'<div class="news-card">', unsafe_allow_html=True)
                    st.subheader(item['title'])
                    if item['type'] == "صورة":
                        st.image(base64.b64decode(item['content']), use_container_width=True)

                    # تفاعلات
                    c_l, c_s = st.columns([1, 4])
                    if c_l.button(f"❤️ {item.get('likes', 0)}", key=f"lk_{real_idx}"):
                        db['news_feed'][real_idx]['likes'] = item.get('likes', 0) + 1
                        save_data(db);
                        st.rerun()
                    c_s.button("🔗 مشاركة", key=f"sh_{real_idx}", on_click=lambda: st.toast("تم نسخ الرابط!"))

                    with st.expander(f"💬 التعليقات ({len(item.get('comments', []))})"):
                        for c in item.get('comments', []):
                            st.write(f"**{c['u']}**: {c['t']}")
                        new_c = st.text_input("تعليقك...", key=f"in_{real_idx}")
                        if st.button("نشر", key=f"bt_{real_idx}"):
                            if new_c:
                                if 'comments' not in db['news_feed'][real_idx]: db['news_feed'][real_idx][
                                    'comments'] = []
                                db['news_feed'][real_idx]['comments'].append({"u": curr_user, "t": new_c})
                                save_data(db);
                                st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

        with tab_fans:
            st.subheader("قائمة المبدعين والمعجبين 🏆")
            for fan in db['fans']:
                st.success(f"🏆 {fan}")

    # --- لوحة الإدارة (التحكم الكامل) ---
    elif choice == "⚙️ لوحة الإدارة":
        st.header("🛠️ تحكم المدير الشامل")

        # 1. إزالة المنشورات
        st.subheader("🗑️ حذف منشور (خبر/صورة)")
        if db['news_feed']:
            titles = [f"{i}: {p['title']}" for i, p in enumerate(db['news_feed'])]
            to_del = st.selectbox("اختر الخبر لحذفه:", titles)
            if st.button("❌ حذف الخبر"):
                db['news_feed'].pop(int(to_del.split(":")[0]))
                save_data(db);
                st.rerun()

        st.write("---")
        # 2. إدارة المعجبين
        st.subheader("🌟 إدارة المعجبين")
        c1, c2 = st.columns(2)
        with c1:
            nf = st.text_input("إضافة اسم معجب")
            if st.button("إضافة"):
                if nf: db['fans'].append(nf); save_data(db); st.rerun()
        with c2:
            if db['fans']:
                rf = st.selectbox("حذف معجب", db['fans'])
                if st.button("حذف الاسم"):
                    db['fans'].remove(rf);
                    save_data(db);
                    st.rerun()

        st.write("---")
        # 3. إعدادات المدير
        st.subheader("🔐 إعدادات الحساب")
        new_an = st.text_input("اسم المستخدم", value=db.get('admin_user'))
        new_ap = st.text_input("كلمة السر", value=db.get('admin_pass'), type="password")
        if st.button("حفظ التحديثات"):
            db['admin_user'], db['admin_pass'] = new_an, new_ap
            save_data(db);
            st.success("تم تحديث بياناتك!")

    # --- نشر خبر جديد ---
    elif choice == "📤 نشر خبر":
        st.subheader("📤 نشر محتوى جديد")
        t = st.text_input("عنوان الخبر / الصورة")
        m = st.radio("نوع الملف", ["صورة", "فيديو"])
        if m == "صورة":
            f = st.file_uploader("ارفع الصورة", type=["jpg", "png"])
            if st.button("🚀 انشر الآن"):
                if f and t:
                    db['news_feed'].append(
                        {"title": t, "type": "صورة", "content": image_to_base64(f), "likes": 0, "comments": []})
                    save_data(db);
                    st.success("تم النشر!")
        else:
            v = st.file_uploader("فيديو (MP4)", type=["mp4"])
            if st.button("🚀 انشر الفيديو"):
                if v and t:
                    db['news_feed'].append({"title": t, "type": "فيديو", "likes": 0, "comments": []})
                    save_data(db);
                    st.success("تم النشر!")

    elif choice == "👤 الملف الشخصي":
        st.header("👤 معلوماتك")
        u_info = db['users'].get(curr_user)
        if u_info:
            st.info(f"الاسم: {curr_user}")
            st.info(f"الهاتف: {u_info.get('phone')}")
        else:
            st.write("أنت مدير المنصة")

    if st.sidebar.button("🚪 خروج"):
        st.session_state['user'] = None;
        st.rerun()