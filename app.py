import streamlit as st
import sqlite3
import pandas as pd

# ૧. ટેબલ બનાવવું
def create_table():
    conn = sqlite3.connect("maro_data.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  naam TEXT, 
                  umar INTEGER, 
                  gam TEXT)''')
    conn.commit()
    conn.close()

# ૨. ડેટા સેવ કરવો
def add_data(naam, umar, gam):
    conn = sqlite3.connect("maro_data.db")
    c = conn.cursor()
    c.execute("INSERT INTO users (naam, umar, gam) VALUES (?, ?, ?)", (naam, umar, gam))
    conn.commit()
    conn.close()

# ૩. ડેટા જોવો
def view_data():
    conn = sqlite3.connect("maro_data.db")
    df = pd.read_sql_query("SELECT * FROM users", conn)
    conn.close()
    return df

# ૪. ડેટા સુધારવો
def update_data(user_id, navu_naam, navi_umar, navu_gam):
    conn = sqlite3.connect("maro_data.db")
    c = conn.cursor()
    c.execute("UPDATE users SET naam=?, umar=?, gam=? WHERE id=?", (navu_naam, navi_umar, navu_gam, user_id))
    conn.commit()
    conn.close()

# ૫. ડેટા ડીલીટ કરવો
def delete_data(user_id):
    conn = sqlite3.connect("maro_data.db")
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()

# ૬. ડેટા સર્ચ કરવો
def search_data(keyword):
    conn = sqlite3.connect("maro_data.db")
    query = f"SELECT * FROM users WHERE naam LIKE '%{keyword}%' OR gam LIKE '%{keyword}%'"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# ----------------------------------------------------
# વેબસાઈટનો દેખાવ (UI) - Login System સાથે
# ----------------------------------------------------
st.set_page_config(page_title="મારી ડેટાબેઝ એપ", layout="wide") 
create_table()

# --- સેક્શન સ્ટેટ (Session State) સેટઅપ ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# જો યુઝર લોગિન નથી, તો માત્ર લોગિન ફોર્મ બતાવો
if not st.session_state['logged_in']:
    st.title("🔒 કૃપા કરીને લોગિન કરો")
    
    with st.container(border=True):
        username = st.text_input("યુઝરનેમ:")
        password = st.text_input("પાસવર્ડ:", type="password") 
        
        if st.button("Login", type="primary"):
            if username == "admin" and password == "1234":
                st.session_state['logged_in'] = True
                st.rerun() 
            else:
                st.error("❌ ખોટો પાસવર્ડ કે યુઝરનેમ! ફરી પ્રયાસ કરો.")

# જો યુઝર લોગિન છે, તો આપણી આખી માસ્ટર એપ બતાવો
else:
    st.sidebar.title("📌 મુખ્ય મેનુ")
    # અહીં મેનુમાં નવો ઓપ્શન ઉમેર્યો છે: 📸 ફોટો અને કેમેરા
    menu_options = ["🏠 ડેશબોર્ડ (Home)", "➕ નવો ડેટા (Add)", "✏️ મેનેજ ડેટા (Edit/Delete)", "📸 ફોટો અને કેમેરા (Camera)"]
    choice = st.sidebar.radio("તમારું પેજ પસંદ કરો:", menu_options)
    
    st.sidebar.markdown("---")
    if st.sidebar.button("🚪 લૉગ આઉટ (Logout)"):
        st.session_state['logged_in'] = False
        st.rerun()

    # ==========================================
    # પેજ 1: ડેશબોર્ડ (Dashboard)
    # ==========================================
    if choice == "🏠 ડેશબોર્ડ (Home)":
        st.title("🚀 માસ્ટર ડેશબોર્ડ")
        my_data = view_data()
        
        if not my_data.empty:
            m1, m2, m3 = st.columns(3)
            with m1:
                total_users = len(my_data)
                st.metric(label="👥 કુલ યુઝર્સ", value=total_users)
            with m2:
                avg_age = my_data['umar'].mean()
                st.metric(label="📈 સરેરાશ ઉંમર", value=f"{avg_age:.1f} વર્ષ")
            with m3:
                total_cities = my_data['gam'].nunique()
                st.metric(label="🏙️ કુલ ગામ/શહેરો", value=total_cities)
                
        st.markdown("---")
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("🔍 ડેટા શોધો:")
            search_term = st.text_input("નામ કે ગામથી સર્ચ કરો...")
            if search_term != "":
                st.dataframe(search_data(search_term), hide_index=True)
                
        with col2:
            st.subheader("📊 ઉંમરનો આલેખ:")
            if not my_data.empty:
                chart_data = my_data.set_index('naam')['umar']
                st.bar_chart(chart_data)
            else:
                st.info("ગ્રાફ જોવા માટે પહેલા ડેટા ઉમેરો.")
                
        st.markdown("---")
        st.subheader("📋 સંપૂર્ણ ડેટાબેઝ લિસ્ટ:")
        
        if not my_data.empty:
            st.dataframe(my_data, hide_index=True, use_container_width=True)
            csv_data = my_data.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 આ ડેટા Excel (CSV) માં ડાઉનલોડ કરો",
                data=csv_data,
                file_name="maro_database.csv",
                mime="text/csv",
                type="primary"
            )

    # ==========================================
    # પેજ 2: નવો ડેટા ઉમેરવાનું પેજ
    # ==========================================
    elif choice == "➕ નવો ડેટા (Add)":
        st.title("➕ નવી માહિતી ઉમેરો")
        
        with st.container(border=True): 
            n_naam = st.text_input("નામ દાખલ કરો:")
            n_umar = st.number_input("ઉંમર દાખલ કરો:", min_value=1, max_value=100, step=1)
            n_gam = st.text_input("ગામ/શહેર દાખલ કરો:")

            if st.button("માહિતી સેવ કરો", type="primary"):
                if n_naam != "" and n_gam != "":
                    add_data(n_naam, n_umar, n_gam)
                    st.balloons() 
                    st.success(f"'{n_naam}' ની માહિતી સેવ થઇ ગઈ છે!")
                else:
                    st.error("નામ અને ગામ લખવું જરૂરી છે!")

    # ==========================================
    # પેજ 3: ડેટા સુધારવા કે ડીલીટ કરવાનું પેજ
    # ==========================================
    elif choice == "✏️ મેનેજ ડેટા (Edit/Delete)":
        st.title("✏️ માહિતીમાં ફેરફાર કરો")
        
        my_data = view_data()
        if not my_data.empty:
            my_data['display_name'] = my_data['id'].astype(str) + " - " + my_data['naam']
            user_list = my_data['display_name'].tolist()
            
            selected_user = st.selectbox("યુઝર પસંદ કરો:", user_list)
            selected_id = int(selected_user.split(" - ")[0])
            current_row = my_data[my_data['id'] == selected_id].iloc[0]

            with st.container(border=True):
                st.write(f"**{current_row['naam']}** નો ડેટા:")
                u_naam = st.text_input("નવું નામ:", value=current_row['naam'])
                u_umar = st.number_input("નવી ઉંમર:", value=int(current_row['umar']), min_value=1, max_value=100)
                u_gam = st.text_input("નવું ગામ:", value=current_row['gam'])

                btn1, btn2 = st.columns(2)
                with btn1:
                    if st.button("Update Data", use_container_width=True):
                        update_data(selected_id, u_naam, u_umar, u_gam)
                        st.success("માહિતી અપડેટ થઇ ગઈ!")
                        st.rerun()
                with btn2:
                    if st.button("Delete Data", type="primary", use_container_width=True): 
                        delete_data(selected_id)
                        st.success("માહિતી ડીલીટ થઇ ગઈ!")
                        st.rerun()
        else:
            st.info("અત્યારે ડેટાબેઝ ખાલી છે.")
            
    # ==========================================
    # પેજ 4: કેમેરા અને ફોટો અપલોડ (નવું બોનસ લેવલ)
    # ==========================================
    elif choice == "📸 ફોટો અને કેમેરા (Camera)":
        st.title("📸 કેમેરા અને પ્રોફાઇલ")
        st.write("Streamlit નો જાદુ જુઓ! તમે વેબસાઈટ પરથી જ કેમેરા વાપરી શકો છો.")
        
        with st.container(border=True):
            # કેમેરા માટેનો કોડ
            my_photo = st.camera_input("અહીં ક્લિક કરીને સેલ્ફી લો (Take a Selfie):")
            
            if my_photo is not None:
                st.success("વાહ! તમારો ફોટો ખુબ સરસ છે! 🤩")
                st.image(my_photo, width=300)
                st.snow() # નવો જાદુ (બરફ પાડવા માટે)
                
        st.markdown("---")
        st.subheader("અથવા તમારા કમ્પ્યુટરમાંથી ફોટો અપલોડ કરો:")
        
        # ફાઈલ અપલોડ કરવાનો કોડ
        uploaded_file = st.file_uploader("કોઈ પણ ફોટો પસંદ કરો...", type=["jpg", "jpeg", "png"])
        
        if uploaded_file is not None:
            st.success("ફોટો સફળતાપૂર્વક અપલોડ થઇ ગયો!")
            st.image(uploaded_file, width=400)