import streamlit as st
from pa import analyze_price_action

st.set_page_config(page_title="PA — Price Action Signal Scanner", layout="centered")

st.title("PA: Price Action Trend & Signal Check")
st.caption("Structured swing high/low and moving-average evaluation for ETFs.")

col1, col2, col3 = st.columns(3)
with col1:
    ticker = st.text_input("ETF Ticker", value="SPY").strip().upper()
with col2:
    period = st.selectbox("Lookback Period", options=["3mo", "6mo", "1y", "2y"], index=1)
with col3:
    interval = st.selectbox("Bar Interval", options=["1d", "1wk", "1h"], index=0)

window = st.slider("Swing Lookback/Lookahead Bars", min_value=2, max_value=7, value=3)

if st.button("Analyze Price Action", type="primary"):
    if not ticker:
        st.warning("Enter an ETF ticker symbol first.")
    else:
        try:
            with st.spinner(f"Analyzing {ticker}..."):
                result = analyze_price_action(
                    ticker=ticker,
                    period=period,
                    interval=interval,
                    window=window,
                )

            signal = result["signal"]
            if signal == "BUY":
                st.success(f"Signal: **{signal}** — {result['ticker']}")
            elif signal == "SELL":
                st.error(f"Signal: **{signal}** — {result['ticker']}")
            else:
                st.info(f"Signal: **{signal}** — {result['ticker']}")

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Last Close", f"${result['close']:.2f}")
            m2.metric("Support", f"${result['support']:.2f}")
            m3.metric("Resistance", f"${result['resistance']:.2f}")
            invalidation_str = (
                f"${result['invalidation']:.2f}" if result["invalidation"] is not None else "N/A"
            )
            m4.metric("Invalidation", invalidation_str)

            st.write("**Rationale:**", result["reason"])
        except Exception as exc:
            st.error(f"Could not analyze {ticker}: {exc}")
