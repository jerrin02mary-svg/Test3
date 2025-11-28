import streamlit as st
import pandas as pd
import numpy as np
from math import log, sqrt, exp
from scipy.stats import norm

st.set_page_config(page_title="USD/INR Options App", page_icon="💱", layout="wide")

# -------------------------
# CUSTOM CSS
# -------------------------
st.markdown("""
<style>
.title {
    font-size: 42px;
    font-weight: 700;
    text-align: center;
    background: -webkit-linear-gradient(#005bea, #00c6fb);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 20px;
}

.card {
    background: #ffffff;
    padding: 25px;
    border-radius: 15px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.stButton>button {
    background-color: #005bea;
    color: white;
    padding: 12px 20px;
    font-size: 18px;
    border-radius: 10px;
    border: none;
    transition: 0.3s;
}
.stButton>button:hover {
    background-color: #0041a8;
    transform: scale(1.05);
}
</style>
""", unsafe_allow_html=True)

# -------------------------
# TITLE
# -------------------------
st.markdown("<h1 class='title'>USD/INR Forex Options Dashboard</h1>", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📈 USD/INR Option Chain", "🧮 Options Calculator"])

# ================================================
#   TAB 1 → OPTION CHAIN
# ================================================
with tab1:
    st.subheader("📌 USD/INR Option Chain Viewer")

    st.write(
        """
        Upload a USD/INR Option Chain CSV or connect an API later.  
        Columns expected: **Strike, Call LTP, Put LTP, OI, Volume, IV, Bid, Ask**
        """
    )

    uploaded_file = st.file_uploader("Upload Option Chain CSV", type=["csv"])

    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Upload a CSV to view option chain. Live API option will be added later.")

# ================================================
#   TAB 2 → OPTIONS CALCULATOR
# ================================================
with tab2:
    st.subheader("🧮 Forex Options Calculator (Black-Scholes FX Model)")

    col1, col2 = st.columns(2)

    with col1:
        spot = st.number_input("Spot Price (USD/INR)", value=83.30, step=0.01)
        strike = st.number_input("Strike Price", value=83.50, step=0.01)
        rate_domestic = st.number_input("Domestic Interest Rate (India)", value=6.5)
        rate_foreign = st.number_input("Foreign Interest Rate (USA)", value=5.25)

    with col2:
        volatility = st.number_input("Volatility (%)", value=5.0)
        time = st.number_input("Time to Expiry (Years)", value=30/365)
        opt_type = st.selectbox("Option Type", ["Call", "Put"])
    
    calc = st.button("Calculate Option Premium")

    # -----------------------------
    # Black-Scholes for Forex
    # -----------------------------
    def fx_black_scholes(S, K, r_d, r_f, vol, T, type_="Call"):
        r_d /= 100
        r_f /= 100
        vol /= 100

        d1 = (np.log(S/K) + (r_d - r_f + 0.5*vol*vol)*T) / (vol*np.sqrt(T))
        d2 = d1 - vol*np.sqrt(T)

        if type_ == "Call":
            premium = S*np.exp(-r_f*T)*norm.cdf(d1) - K*np.exp(-r_d*T)*norm.cdf(d2)
        else:
            premium = K*np.exp(-r_d*T)*norm.cdf(-d2) - S*np.exp(-r_f*T)*norm.cdf(-d1)

        delta = norm.cdf(d1) if type_ == "Call" else -norm.cdf(-d1)
        gamma = norm.pdf(d1) / (S * vol * np.sqrt(T))
        vega = S * np.exp(-r_f*T) * norm.pdf(d1) * np.sqrt(T)
        theta = - (S * norm.pdf(d1) * vol) / (2*np.sqrt(T))
        rho = K*T*np.exp(-r_d*T)*norm.cdf(d2) if type_ == "Call" else -K*T*np.exp(-r_d*T)*norm.cdf(-d2)

        return premium, delta, gamma, vega, theta, rho

    if calc:
        premium, delta, gamma, vega, theta, rho = fx_black_scholes(
            spot, strike, rate_domestic, rate_foreign, volatility, time, opt_type
        )

        st.markdown("<div class='card'>", unsafe_allow_html=True)

        st.markdown(f"### 📌 Option Premium: **₹ {premium:.4f}**")

        st.write("#### Greeks:")
        st.write(f"**Delta:** {delta:.4f}")
        st.write(f"**Gamma:** {gamma:.6f}")
        st.write(f"**Vega:**  {vega:.4f}")
        st.write(f"**Theta:** {theta:.4f}")
        st.write(f"**Rho:**   {rho:.4f}")

        st.markdown("</div>", unsafe_allow_html=True)
