import streamlit as st
from rembg import remove
from PIL import Image, ImageDraw, ImageFont
import google.generativeai as genai
import io

# --- Configuration & Styling ---
st.set_page_config(page_title="Yaung Mal AI - အွန်လိုင်းရောင်းသူများအတွက်", layout="wide", page_icon="🛍️")

# Custom CSS for Branding
st.markdown("""
    <style>
    .main-title { font-size: 40px; font-weight: bold; color: #FF4B4B; text-align: center; }
    .sub-title { font-size: 18px; text-align: center; color: #555; margin-bottom: 30px; }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<div class="main-title">🛍️ Yaung Mal AI (ရောင်းမယ် AI)</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">ပုံလှလှပြင်၊ စာအမိုက်စားရေး - အကုန်လုံးကို တစ်နေရာတည်းမှာ ဖြေရှင်းလိုက်ပါ။</div>', unsafe_allow_html=True)

# --- Helper Functions ---
def process_image(img, bg_color, watermark_text):
    # 1. Remove Background
    no_bg = remove(img)
    
    # 2. Add Background Color
    fg_width, fg_height = no_bg.size
    canvas_size = (max(fg_width, fg_height) + 100, max(fg_width, fg_height) + 100)
    final_img = Image.new("RGBA", canvas_size, bg_color)
    offset = ((canvas_size[0] - fg_width) // 2, (canvas_size[1] - fg_height) // 2)
    final_img.paste(no_bg, offset, no_bg)
    
    # 3. Add Watermark
    draw = ImageDraw.Draw(final_img)
    font_size = int(canvas_size[0] / 25)
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    draw.text((20, canvas_size[1] - font_size - 20), watermark_text, fill=(150, 150, 150, 150), font=font)
    return final_img.convert("RGB")

# --- Sidebar Setup ---
with st.sidebar:
    st.header("⚙️ Settings")
    shop_name = st.text_input("Page နာမည် (Watermark)", "My Online Shop")
    bg_theme = st.color_picker("နောက်ခံအရောင်ရွေးရန်", "#FFFFFF")
    tone = st.selectbox("စာသားပုံစံ", ["ဆွဲဆောင်မှုရှိသော", "ယဉ်ကျေးသော", "Promotion ဆန်သော", "ဟာသနှောသော"])
    st.divider()
    st.info("💡 Tip: ပုံကြည်လင်လေ AI က ပိုပြီး အနုစိတ် ရေးပေးနိုင်လေဖြစ်ပါတယ်။")

# --- Main App Logic ---
uploaded_file = st.file_uploader("ကုန်ပစ္စည်းဓာတ်ပုံ တင်ပါ...", type=["jpg", "jpeg", "png"])

if uploaded_file:
    col1, col2 = st.columns(2)
    original_img = Image.open(uploaded_file)
    
    with col1:
        st.image(original_img, caption="မူရင်းပုံ", use_container_width=True)
        
    with st.spinner("Yaung Mal AI က ပုံကို ပြုပြင်နေပါတယ်..."):
        result_img = process_image(original_img, bg_theme, shop_name)
        
    with col2:
        st.image(result_img, caption="Yaung Mal AI ပြင်ပေးထားသောပုံ", use_container_width=True)
        buf = io.BytesIO()
        result_img.save(buf, format="JPEG")
        st.download_button("📥 ပုံကို သိမ်းဆည်းရန်", buf.getvalue(), "yaung_mal_product.jpg", "image/jpeg")

    st.divider()
    
    # AI Marketing Section
    st.subheader("📝 AI Marketing Assistant (ရောင်းရမယ့်စာသားနှင့် အချိန်)")
    if st.button("AI နဲ့ စာသားထုတ်ပေးပါ ✨"):
        with st.spinner("Gemini AI က စဉ်းစားပေးနေပါတယ်..."):
            try:
                # Use Developer Key from Secrets
                genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                prompt = f"""
                Act as a professional Myanmar Digital Marketer. 
                Product Image is provided. Shop name is '{shop_name}'. 
                1. Write a catchy Facebook Sales Post in Myanmar language. 
                2. Use {tone} tone. 
                3. Include 5 relevant hashtags.
                4. Suggest the best 2 time slots (Myanmar Time) to post this on Facebook for maximum reach.
                """
                
                response = model.generate_content([prompt, original_img])
                st.success("စာသားများ အသင့်ဖြစ်ပါပြီ!")
                st.markdown(response.text)
            except Exception as e:
                st.error("API Limit ပြည့်သွားပါပြီ။ ၁ မိနစ်ခန့်နေမှ ပြန်ကြိုးစားကြည့်ပါ။")