import streamlit as st
import google.generativeai as genai
from PIL import Image
import pandas as pd
import os
from dotenv import load_dotenv
from datetime import datetime

# ۱. بارگذاری کلید API
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("کلید API یافت نشد! لطفاً فایل .env را بررسی کنید.")
    st.stop()

genai.configure(api_key=api_key)

# تنظیمات صفحه
st.set_page_config(page_title="سامانه تریاژ هوشمند اورژانس (بر اساس ESI v4)", layout="wide")

st.title("🩺 سامانه دستیار تریاژ و ارزیابی نوار قلب (مبتنی بر پروتکل ESI)")
st.write("لطفاً چک‌لیست بالینی بیمار را تکمیل کرده و تصویر نوار قلب را آپلود نمایید.")

# ۲. فرم دریافت اطلاعات بیمار
with st.form("triage_form"):
    
    st.subheader("۱. اطلاعات پایه و علائم حیاتی")
    c1, c2, c3, c4 = st.columns(4)
    age = c1.number_input("سن بیمار", min_value=1, max_value=120, value=50)
    gender = c2.selectbox("جنسیت", ["مرد", "زن"])
    shift = c3.selectbox("شیفت مراجعه", ["صبح", "عصر", "شب"])
    pain_score = c4.slider("شدت درد (Pain Score)", 0, 10, 5)

    c5, c6, c7, c8, c9 = st.columns(5)
    bp_sys = c5.number_input("فشار خون سیستول", 50, 250, 120)
    bp_dia = c6.number_input("فشار خون دیاستول", 30, 150, 80)
    hr = c7.number_input("ضربان قلب (HR)", 30, 220, 80)
    rr = c8.number_input("تعداد تنفس (RR)", 10, 60, 16)
    spo2 = c9.number_input("اکسیژن (SpO2 %)", 50, 100, 98)

    st.markdown("---")
    
    st.subheader("۲. وضعیت درد و زمان شروع علائم")
    col_p1, col_p2 = st.columns(2)
    pain_pressure = col_p1.selectbox("احساس فشار، سنگینی یا سوزش در قفسه سینه", ["خیر", "بله"])
    pain_radiation = col_p2.selectbox("انتشار درد به فک، گردن، شانه یا دست چپ", ["خیر", "بله"])
    pain_sharp = col_p1.selectbox("درد نقطه‌ای یا تیرکشنده", ["خیر", "بله"])
    pain_walk = col_p2.selectbox("تشدید درد با راه رفتن", ["خیر", "بله"])
    pain_pos = col_p1.selectbox("تغییر درد با تغییر پوزیشن یا حرکت دست", ["خیر", "بله"])
    pain_duration = col_p2.selectbox("مدت زمان درد", ["کمتر از ۵ دقیقه", "بین ۵ تا ۲۰ دقیقه", "بین ۲۰ تا ۶۰ دقیقه", "بیش از یک ساعت"])
    
    symptom_onset = st.text_input("زمان شروع علائم (چند ساعت / روز پیش؟)", placeholder="مثال: ۲ ساعت پیش، یا ۳ روز پیش")

    st.markdown("---")
    
    st.subheader("۳. علائم همراه")
    col_s1, col_s2, col_s3 = st.columns(3)
    sym_dyspnea = col_s1.selectbox("تنگی نفس", ["خیر", "بله"])
    sym_sudden_dyspnea = col_s2.selectbox("شروع ناگهانی تنگی نفس", ["خیر", "بله"])
    sym_palpitation = col_s3.selectbox("تپش قلب", ["خیر", "بله"])
    
    sym_sweat = col_s1.selectbox("تعریق سرد", ["خیر", "بله"])
    sym_nausea = col_s2.selectbox("تهوع / استفراغ", ["خیر", "بله"])
    sym_weakness = col_s3.selectbox("ضعف و بی‌حالی ناگهانی", ["خیر", "بله"])
    
    sym_syncope = col_s1.selectbox("سنکوپ / سرگیجه", ["خیر", "بله"])
    sym_blackout = col_s2.selectbox("سیاهی رفتن چشم‌ها", ["خیر", "بله"])
    sym_edema = col_s3.selectbox("تورم اندام تحتانی (پاها)", ["خیر", "بله"])

    st.markdown("---")
    
    st.subheader("۴. سوابق و عوامل خطر")
    col_h1, col_h2 = st.columns(2)
    hist_cardiac = col_h1.selectbox("سابقه بیماری قلبی قبلی (سکته، آنژیو، نارسایی و...)", ["خیر", "بله"])
    hist_htn = col_h2.selectbox("فشار خون بالا", ["خیر", "بله"])
    hist_dm = col_h1.selectbox("دیابت", ["خیر", "بله"])
    hist_hlp = col_h2.selectbox("چربی خون بالا", ["خیر", "بله"])
    
    risk_smoke = col_h1.selectbox("مصرف دخانیات (سیگار/قلیان)", ["خیر", "بله"])
    risk_family = col_h2.selectbox("سابقه خانوادگی بیماری قلبی زودرس", ["خیر", "بله"])

    st.markdown("---")
    
    st.subheader("۵. سوابق دارویی (داروهای مرتبط)")
    col_m1, col_m2 = st.columns(2)
    med_antiplatelet = col_m1.selectbox("ضد پلاکت / رقیق‌کننده خون (آسپرین، پلاویکس و…)", ["خیر", "بله"])
    med_cardiac = col_m2.selectbox("داروهای قلبی (نیتروگلیسیرین، کنکور، کارودیلول و…)", ["خیر", "بله"])
    med_htn = col_m1.selectbox("داروهای فشار خون (والزومیکس، لوزارتان و…)", ["خیر", "بله"])

    st.markdown("---")
    
    st.subheader("۶. نوار قلب (ECG)")
    uploaded_file = st.file_uploader("تصویر نوار قلب (ECG) را آپلود کنید یا با دوربین عکس بگیرید:", type=["jpg", "jpeg", "png"])
    
    submit_button = st.form_submit_button("تحلیل و تعیین سطح تریاژ ESI 🚀")

# ۳. پردازش و ارسال به مدل هوش مصنوعی
if submit_button:
    if uploaded_file is None:
        st.warning("لطفاً جهت تکمیل ارزیابی، تصویر نوار قلب (ECG) را آپلود کنید.")
    else:
        with st.spinner("در حال ارزیابی بر اساس الگوریتم ESI v4 و تحلیل نوار قلب..."):
            try:
                image = Image.open(uploaded_file)
                
                # پرامپت تخصصی بر اساس گایدلاین ESI
                prompt = f"""
                شما یک فوق‌تخصص قلب و عروق و متخصص طب اورژانس هستید.
                وظیفه شما ارزیابی بیمار بر اساس استاندارد بین‌المللی Emergency Severity Index (ESI Version 4) و تحلیل نوار قلب است.

                اطلاعات بیمار:
                - سن و جنس: {age} ساله، {gender}
                - علائم حیاتی: فشار خون: {bp_sys}/{bp_dia} mmHg | ضربان قلب: {hr} BPM | تنفس: {rr} | اکسیژن: {spo2}%
                - شدت درد (از 10): {pain_score}
                
                وضعیت درد و شروع علائم:
                - زمان شروع علائم: {symptom_onset}
                - احساس فشار/سنگینی/سوزش سینه: {pain_pressure}
                - انتشار درد (فک/گردن/شانه/دست): {pain_radiation}
                - درد نقطه‌ای یا تیرکشنده: {pain_sharp}
                - تشدید درد با راه رفتن: {pain_walk}
                - تغییر درد با پوزیشن/حرکت دست: {pain_pos}
                - مدت زمان درد: {pain_duration}
                
                علائم همراه:
                - تنگی نفس: {sym_dyspnea} | شروع ناگهانی تنگی نفس: {sym_sudden_dyspnea} | تپش قلب: {sym_palpitation}
                - تعریق سرد: {sym_sweat} | تهوع/استفراغ: {sym_nausea} | ضعف/بی‌حالی ناگهانی: {sym_weakness}
                - سنکوپ/سرگیجه: {sym_syncope} | سیاهی رفتن چشم‌ها: {sym_blackout} | تورم پاها: {sym_edema}
                
                سوابق و عوامل خطر:
                - سابقه بیماری قلبی: {hist_cardiac} | فشار خون بالا: {hist_htn} | دیابت: {hist_dm} | چربی خون بالا: {hist_hlp}
                - دخانیات: {risk_smoke} | سابقه خانوادگی قلبی: {risk_family}
                
                داروهای مصرفی:
                - رقیق‌کننده خون: {med_antiplatelet} | داروهای قلبی: {med_cardiac} | داروهای فشار خون: {med_htn}
                
                دستورالعمل خروجی:
                ۱. **یافته‌های نوار قلب**: تفسیر دقیق ECG پیوست شده (بررسی تغییرات ST-T، آریتمی‌ها، Q wave و...).
                ۲. **تعیین سطح تریاژ ESI**: تعیین دقیق سطح تریاژ از ۱ تا ۵ بر اساس منطق ESI (توضیح دهید چرا بیمار در این سطح قرار گرفته است).
                ۳. **نیاز به بستری و سرویس ارجاع**: آیا نیاز به بستری دارد؟ سرویس پیشنهادی (قلب / داخلی / طب اورژانس).
                ۴. **اقدامات فوری اورژانسی**: دستورات بالینی اولیه (مانند گرفتن رگ، مونیتورینگ، اکسیژن، نیتروگلیسیرین، آسپرین و...).
                """
                
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content([prompt, image])
                
                st.success("✅ تحلیل بالینی و سطح تریاژ ESI با موفقیت تعیین شد:")
                st.markdown(response.text)
                
                # ۴. ذخیره داده‌ها
                data = {
                    "زمان": [datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
                    "شیفت": [shift],
                    "سن": [age], "جنسیت": [gender],
                    "BP_Sys": [bp_sys], "BP_Dia": [bp_dia], "HR": [hr], "RR": [rr], "SpO2": [spo2], "Pain_Score": [pain_score],
                    "زمان_شروع_علائم": [symptom_onset], "درد_فشاری": [pain_pressure], "انتشار_درد": [pain_radiation], "درد_نقطه_ای": [pain_sharp], 
                    "تشدید_با_راه_رفتن": [pain_walk], "تغییر_با_پوزیشن": [pain_pos], "مدت_درد": [pain_duration],
                    "تنگی_نفس": [sym_dyspnea], "شروع_ناگهانی_تنگی_نفس": [sym_sudden_dyspnea], "تپش_قلب": [sym_palpitation],
                    "تعریق_سرد": [sym_sweat], "تهوع_استفراغ": [sym_nausea], "ضعف": [sym_weakness],
                    "سنکوپ": [sym_syncope], "سیاهی_چشم": [sym_blackout], "ورم_پا": [sym_edema],
                    "سابقه_قلبی": [hist_cardiac], "سابقه_فشارخون": [hist_htn], "دیابت": [hist_dm], "چربی_خون": [hist_hlp],
                    "دخانیات": [risk_smoke], "سابقه_خانوادگی": [risk_family],
                    "دارو_ضدپلاکت": [med_antiplatelet], "دارو_قلبی": [med_cardiac], "دارو_فشارخون": [med_htn]
                }
                df = pd.DataFrame(data)
                file_exists = os.path.exists("triage_records.csv")
                df.to_csv("triage_records.csv", mode='a', header=not file_exists, index=False, encoding='utf-8-sig')
                st.info("اطلاعات ثبت شد.")

            except Exception as e:
                st.error(f"خطایی رخ داد: {e}")