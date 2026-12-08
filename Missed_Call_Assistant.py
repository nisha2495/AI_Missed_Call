import streamlit as st
from datetime import datetime
import os, csv
from collections import Counter

st.set_page_config(page_title="ufound AI - Pro Dispatcher", page_icon="📞", layout="wide")

st.markdown("""
<style>
.big { font-size:36px; font-weight:800; color:#1a1a2e; }
.sub { color:#666; font-size:15px; }
.card { background:white; padding:18px; border-radius:16px; box-shadow:0 4px 18px rgba(0,0,0,0.07); margin-bottom:12px; }
</style>
""", unsafe_allow_html=True)

# --- LOAD ---
if "bookings" not in st.session_state:
    st.session_state.bookings = []
    if os.path.exists("bookings.csv"):
        try:
            with open("bookings.csv", newline='', encoding='utf-8') as f:
                st.session_state.bookings = list(csv.DictReader(f))
        except:
            st.session_state.bookings = []

def save():
    if st.session_state.bookings:
        with open("bookings.csv","w",newline='',encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=st.session_state.bookings[0].keys())
            w.writeheader()
            w.writerows(st.session_state.bookings)

st.markdown('<div class="big">📞 AI Missed-Call + Smart Dispatcher</div>', unsafe_allow_html=True)
st.markdown('<div class="sub">ufound AI Concept • For Plumbers • HVAC • Electricians • Koi Lead Miss Nahi Hoga</div>', unsafe_allow_html=True)

total = len(st.session_state.bookings)
urgent_n = sum(1 for b in st.session_state.bookings if "URGENT" in str(b.get("Status","")))
normal_n = total - urgent_n

c1,c2,c3,c4 = st.columns(4)
c1.metric("📦 Total Bookings", total)
c2.metric("🔴 Urgent Jobs", urgent_n)
c3.metric("🟢 Normal Jobs", normal_n)
c4.metric("💰 Est. Revenue", f"${total*120}")
st.divider()

left, right = st.columns([1, 1.4])

with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📩 New Missed Call")
    name = st.text_input("Customer Name", "Ahmed Khan")
    phone = st.text_input("Phone", "0300-1234567")
    service = st.selectbox("Service", ["Plumbing", "HVAC / AC", "Electrician", "Appliance Repair", "Cleaning"])
    msg = st.text_area("Customer Message", "Mere ghar me pani leak ho raha hai, Rawalpindi Saddar me, urgent hai")
    time_slot = st.selectbox("Preferred Time", ["ASAP - Urgent", "Today Evening", "Tomorrow Morning", "Tomorrow Evening"])
    if st.button("✨ AI se Booking Karo", use_container_width=True, type="primary"):
        low = msg.lower()
        urgency = "🔴 URGENT" if any(w in low for w in ["urgent","emergency","leak","aag","paani","band","flood"]) else "🟢 NORMAL"
        if "rawalpindi" in low: loc = "Rawalpindi - Saddar"
        elif "islamabad" in low: loc = "Islamabad"
        elif "lahore" in low: loc = "Lahore"
        elif "karachi" in low: loc = "Karachi"
        else: loc = "Location - Confirm Karein"
        reply = f"Hi {name}! Aapki {service} booking confirm hai. Technician {time_slot} me {loc} aayega. - ufound AI"
        st.session_state.bookings.append({"Time": datetime.now().strftime("%I:%M %p"), "Name": name, "Phone": phone, "Service": service, "Issue": msg, "Location": loc, "Slot": time_slot, "Status": urgency})
        save()
        st.success("✅ Booking Ho Gayi!")
        st.info(f"**AI Auto-Reply:** {reply}")
        st.balloons()
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📅 Live Dashboard")
    search = st.text_input("🔍 Search Name / Service", "")
    filt = st.selectbox("Filter", ["All", "🔴 URGENT Only", "🟢 NORMAL Only"])
    data = st.session_state.bookings
    if search:
        data = [b for b in data if search.lower() in str(b.values()).lower()]
    if filt == "🔴 URGENT Only":
        data = [b for b in data if "URGENT" in b["Status"]]
    if filt == "🟢 NORMAL Only":
        data = [b for b in data if "NORMAL" in b["Status"]]
    if data:
        st.table(data)
        if st.button("🗑️ Sab Clear Karo", use_container_width=True):
            st.session_state.bookings = []
            if os.path.exists("bookings.csv"): os.remove("bookings.csv")
            st.rerun()
        counts = Counter([b["Service"] for b in st.session_state.bookings])
        st.bar_chart(counts)
    else:
        st.info("Abhi koi booking nahi. Left se ek test booking karo.")
    st.markdown('</div>', unsafe_allow_html=True)

st.caption("Built with Python + Streamlit | No Pandas | No API Key | Refresh ke baad bhi data save rahega")