"""
تطبيق المذاكرة والتركيز - Prototype
=====================================
لتشغيل التطبيق:
    pip install streamlit pandas plotly --break-system-packages
    streamlit run study_focus_app.py

ملاحظة: البيانات هنا وهمية (mock data) لأغراض العرض فقط، وميزات مثل
"قفل التطبيقات" و"تلخيص المحاضرات بالـ AI" هي محاكاة توضيحية (simulation)
لأن هذه الأشياء تحتاج صلاحيات نظام تشغيل / مفتاح API حقيقي عند التطبيق الفعلي.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import random
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# إعدادات عامة
# ---------------------------------------------------------------------------
st.set_page_config(page_title="StudyFocus", page_icon="📚", layout="wide")

if "score" not in st.session_state:
    st.session_state.score = 1240
if "streak" not in st.session_state:
    st.session_state.streak = 6
if "focus_running" not in st.session_state:
    st.session_state.focus_running = False
if "blocked_apps" not in st.session_state:
    st.session_state.blocked_apps = {"TikTok": True, "Instagram": True, "YouTube": True, "WhatsApp": False}
if "notes" not in st.session_state:
    st.session_state.notes = [
        {"title": "محاضرة الشبكات - الأسبوع 5", "author": "أحمد", "likes": 12},
        {"title": "ملخص قواعد البيانات - Normalization", "author": "دعاء", "likes": 8},
    ]
if "rooms" not in st.session_state:
    st.session_state.rooms = [
        {"name": "غرفة مذاكرة نظم التشغيل", "members": 5, "tasks_done": 14, "active": True},
        {"name": "غرفة مراجعة قبل الامتحان", "members": 8, "tasks_done": 27, "active": True},
    ]

subjects_data = pd.DataFrame({
    "المادة": ["شبكات", "قواعد بيانات", "نظم تشغيل", "رياضة متقطعة", "برمجة"],
    "درجة الصعوبة (من صحبك)": [8, 6, 9, 7, 4],
    "ساعات المذاكرة": [5, 3, 6, 4, 2],
    "معدل درجاتك": [72, 88, 65, 79, 91],
})

friends_leaderboard = pd.DataFrame({
    "الاسم": ["أنت", "دعاء", "إسراء", "مصطفى", "سارة"],
    "النقاط الأسبوعية": [st.session_state.score, 1180, 1050, 990, 860],
})

st.sidebar.title("📚 StudyFocus")
st.sidebar.caption("تطبيق للمذاكرة الذكية ومحاربة التشتت")
page = st.sidebar.radio(
    "التنقل",
    ["🏠 الرئيسية", "🎯 وضع التركيز", "🧠 دفتري الذكي", "📊 التحليل الأسبوعي", "🏆 غرف المذاكرة", "📝 النوتس الجماعية", "🗓 الجدول الزمني"],
)

st.sidebar.divider()
st.sidebar.metric("🔥 أيام متتالية", st.session_state.streak)
st.sidebar.metric("⭐ نقاطك", st.session_state.score)

if page == "🏠 الرئيسية":
    st.title("أهلاً بيك 👋")
    st.write("نظرة سريعة على مذاكرتك النهاردة")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("النقاط", st.session_state.score, "+40 اليوم")
    c2.metric("أيام Streak", f"{st.session_state.streak} 🔥")
    c3.metric("مهام النهاردة", "3/5")
    c4.metric("أقرب امتحان", "بعد 9 أيام")

    st.divider()
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📈 إنجازك خلال الأسبوع")
        week_progress = pd.DataFrame({
            "اليوم": ["السبت", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"],
            "ساعات مذاكرة": [2, 3, 1.5, 4, 2.5, 3.5, 1],
        })
        fig = px.bar(week_progress, x="اليوم", y="ساعات مذاكرة", color="ساعات مذاكرة",
                     color_continuous_scale="Blues")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🏆 ترتيب الأصدقاء")
        st.dataframe(friends_leaderboard.sort_values("النقاط الأسبوعية", ascending=False),
                     hide_index=True, use_container_width=True)

elif page == "🎯 وضع التركيز":
    st.title("🎯 وضع التركيز (Focus Mode)")
    st.write("لما تفتح التطبيق عشان تذاكر، هيقفل التطبيقات المشتتة تلقائيًا زي ما اتفقتوا في الفكرة الأصلية.")

    st.subheader("التطبيقات اللي هيتم قفلها وقت المذاكرة")
    cols = st.columns(len(st.session_state.blocked_apps))
    for i, (app, blocked) in enumerate(st.session_state.blocked_apps.items()):
        with cols[i]:
            st.session_state.blocked_apps[app] = st.toggle(app, value=blocked)

    st.divider()

    duration = st.slider("مدة جلسة المذاكرة (بالدقايق)", 15, 120, 45, step=5)
    subject = st.selectbox("هتذاكر إيه دلوقتي؟", subjects_data["المادة"])

    if not st.session_state.focus_running:
        if st.button("🚀 ابدأ جلسة تركيز", type="primary", use_container_width=True):
            st.session_state.focus_running = True
            st.rerun()
    else:
        blocked_list = [a for a, b in st.session_state.blocked_apps.items() if b]
        st.success(f"🔒 وضع التركيز شغّال لمادة **{subject}** لمدة {duration} دقيقة.")
        st.info("التطبيقات المقفولة دلوقتي: " + (", ".join(blocked_list) if blocked_list else "لا يوجد"))
        st.progress(0.4, text="جاري التركيز... (محاكاة)")
        if st.button("⏹ إنهاء الجلسة", use_container_width=True):
            st.session_state.focus_running = False
            st.session_state.score += 40
            st.session_state.streak += 1
            st.balloons()
            st.rerun()

elif page == "🧠 دفتري الذكي":
    st.title("🧠 دفتري الذكي")
    st.write("اربط محاضراتك أو نوتاتك، والتطبيق يساعدك يلخصها ويطلعلك أهم النقاط.")

    lecture_text = st.text_area(
        "الصق نص المحاضرة أو النوتس هنا (في التطبيق الحقيقي هيتم الربط مباشرة بملف الـ notebook)",
        height=200,
        placeholder="مثال: المحاضرة كانت عن طبقات الشبكة السبعة (OSI Model)...",
    )

    if st.button("✨ لخّص وحلل المحاضرة"):
        if lecture_text.strip():
            sentences = [s.strip() for s in lecture_text.replace("\n", ". ").split(".") if s.strip()]
            key_points = sentences[:3] if len(sentences) >= 3 else sentences
            st.subheader("📌 أهم النقاط (محاكاة تلخيص)")
            for point in key_points:
                st.markdown(f"- {point}")
            st.caption("⚠️ هذا تلخيص مبسّط تجريبي. النسخة النهائية هتستخدم نموذج AI حقيقي عبر API لتلخيص أدق.")
        else:
            st.warning("محتاج تلصق نص المحاضرة الأول.")

    st.divider()
    st.subheader("🗂 دفاترك المرتبطة")
    st.table(pd.DataFrame({
        "الدفتر": ["نظم تشغيل - ترم 1", "شبكات - كل المحاضرات", "قواعد بيانات"],
        "آخر تحديث": ["منذ يومين", "منذ 5 أيام", "اليوم"],
        "عدد الصفحات الملخّصة": [12, 8, 3],
    }))

elif page == "📊 التحليل الأسبوعي":
    st.title("📊 التحليل الأسبوعي والمواد الصعبة")
    st.write("تحليل تلقائي للمواد الأصعب بالنسبالك، ومقارنة معدلك بمعدل أصدقائك.")

    col1, col2 = st.columns(2)
    with col1:
        fig1 = px.bar(subjects_data, x="المادة", y="درجة الصعوبة (من صحبك)",
                      color="درجة الصعوبة (من صحبك)", color_continuous_scale="Reds",
                      title="أصعب المواد بالنسبالك")
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        fig2 = px.scatter(subjects_data, x="ساعات المذاكرة", y="معدل درجاتك",
                          size="درجة الصعوبة (من صحبك)", color="المادة",
                          title="العلاقة بين ساعات المذاكرة والدرجات")
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    hardest = subjects_data.sort_values("درجة الصعوبة (من صحبك)", ascending=False).iloc[0]
    st.warning(f"💡 التحليل بيقول إن مادة **{hardest['المادة']}** هي الأصعب بالنسبالك حاليًا. "
               f"يفضل تزود ساعات مذاكرتها الأسبوع الجاي.")

    st.subheader("🏁 سباق النقاط مع الأصدقاء")
    fig3 = go.Figure(go.Bar(
        x=friends_leaderboard["النقاط الأسبوعية"],
        y=friends_leaderboard["الاسم"],
        orientation="h",
        marker_color=["#FFD700" if n == "أنت" else "#4C78A8" for n in friends_leaderboard["الاسم"]],
    ))
    fig3.update_layout(title="ترتيب النقاط هذا الأسبوع")
    st.plotly_chart(fig3, use_container_width=True)

elif page == "🏆 غرف المذاكرة":
    st.title("🏆 غرف المذاكرة الجماعية")
    st.write("زي فكرة Forest بالظبط - ادخل غرفة مع أصحابك، حل المهام، وحافظ على تركيزك سوا.")

    for room in st.session_state.rooms:
        with st.container(border=True):
            c1, c2, c3 = st.columns([3, 1, 1])
            c1.markdown(f"**{room['name']}**")
            c2.markdown(f"👥 {room['members']} أعضاء")
            c3.markdown(f"✅ {room['tasks_done']} مهمة")
            if st.button("انضم للغرفة", key=room["name"]):
                st.toast(f"انضممت لـ {room['name']} 🎉")

    st.divider()
    with st.form("new_room"):
        st.subheader("إنشاء غرفة جديدة")
        new_name = st.text_input("اسم الغرفة")
        submitted = st.form_submit_button("إنشاء")
        if submitted and new_name:
            st.session_state.rooms.append({"name": new_name, "members": 1, "tasks_done": 0, "active": True})
            st.success("تم إنشاء الغرفة!")
            st.rerun()

elif page == "📝 النوتس الجماعية":
    st.title("📝 مشاركة النوتس الجماعية")
    st.write("شارك ملخصاتك مع زمايلك، أو استفد من ملخصات غيرك.")

    for note in st.session_state.notes:
        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            c1.markdown(f"**{note['title']}**  \n✍️ بواسطة {note['author']}")
            if c2.button(f"👍 {note['likes']}", key=note["title"]):
                note["likes"] += 1
                st.rerun()

    st.divider()
    with st.form("add_note"):
        st.subheader("أضف ملخص جديد")
        title = st.text_input("عنوان الملخص")
        author = st.text_input("اسمك")
        submitted = st.form_submit_button("رفع الملخص")
        if submitted and title and author:
            st.session_state.notes.append({"title": title, "author": author, "likes": 0})
            st.success("تم رفع الملخص!")
            st.rerun()

elif page == "🗓 الجدول الزمني":
    st.title("🗓 الجدول الزمني للمذاكرة")
    st.write("بيتحمل تلقائيًا من الجدول الزمني بتاع الكلية (محاكاة)، ويبني خطة مذاكرة حسب مواعيد الامتحانات.")

    exams = pd.DataFrame({
        "المادة": subjects_data["المادة"],
        "تاريخ الامتحان": [
            (datetime.now() + timedelta(days=d)).strftime("%Y-%m-%d")
            for d in [9, 14, 6, 20, 25]
        ],
        "الأيام المتبقية": [9, 14, 6, 20, 25],
    }).sort_values("الأيام المتبقية")

    st.dataframe(exams, hide_index=True, use_container_width=True)

    st.subheader("📋 خطة المذاكرة المقترحة")
    for _, row in exams.iterrows():
        priority = "عالية 🔴" if row["الأيام المتبقية"] <= 7 else ("متوسطة 🟡" if row["الأيام المتبقية"] <= 15 else "منخفضة 🟢")
        st.write(f"- **{row['المادة']}**: امتحان يوم {row['تاريخ الامتحان']} — أولوية المذاكرة: {priority}")

st.sidebar.divider()
st.sidebar.caption("هذا Prototype تجريبي مبني بـ Streamlit — البيانات وهمية لغرض العرض على الفكرة.")
