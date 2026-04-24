import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime

# Page Configuration
st.set_page_config(page_title="My Stock Tracker", layout="wide")

# Main title
st.title("📈 :rainbow[Daily Stock Tracker]")
st.write("Automatically fetching the last 15 trading days of Open, High, Low, Close, Volume, and Latest News.")

# Complete dictionary of requested stocks and their Yahoo Finance tickers
stocks = {
    # Original List
    "Paras Defence & Space Tech": "PARAS.NS",
    "Data Patterns India": "DATAPATTNS.NS",
    "PTC Industries": "PTCIL.NS",
    "Servotech Power Systems": "SERVOTECH.NS",
    "Vedanta Ltd": "VEDL.NS",
    "Multi Commodity Exchange (MCX)": "MCX.NS",
    "NMDC Ltd": "NMDC.NS",
    "IFCI Ltd": "IFCI.NS",
    
    # New Additions
    "Pro Fin Capital": "511557.BO",
    "Bartronics India Ltd (ASMS)": "ASMS.NS",
    "Goldstar Power": "GOLDSTAR.NS",
    "Zee Media": "ZEEMEDIA.NS",
    "Cella Space Limited": "532701.BO",
    "KPIT Technologies": "KPITTECH.NS",
    "JBM Auto Ltd": "JBMA.NS", 
    "SPML Infra Ltd": "SPMLINFRA.NS", 
    "KNR Constructions": "KNRCON.NS"
}

# Function to fetch and process data
@st.cache_data(ttl=3600) 
def get_stock_data(ticker):
    stock = yf.Ticker(ticker)
    hist = stock.history(period="1mo")
    
    try:
        news = stock.news[:3]
    except:
        news = []
    
    if not hist.empty:
        data = hist[['Open', 'High', 'Low', 'Close', 'Volume']].tail(15)
        data.index = data.index.strftime('%Y-%m-%d')
        data[['Open', 'High', 'Low', 'Close']] = data[['Open', 'High', 'Low', 'Close']].round(2)
        return data, news
    return pd.DataFrame(), news

# Layout: Create a grid of columns for the dashboard
cols = st.columns(2)

for index, (company_name, ticker) in enumerate(stocks.items()):
    col = cols[index % 2]
    
    with col:
        st.subheader(f":blue[{company_name}] ({ticker})")
        
        df, news = get_stock_data(ticker)
        
        if not df.empty:
            latest_close = df['Close'].iloc[-1]
            previous_close = df['Close'].iloc[-2]
            pct_change = ((latest_close - previous_close) / previous_close) * 100
            
            st.metric(
                label="Latest Close", 
                value=f"₹{latest_close:.2f}", 
                delta=f"{pct_change:.2f}%"
            )
            
            # Pandas Styling for Table Heatmaps
            styled_df = df.style.background_gradient(subset=['Close'], cmap='Blues') \
                                .background_gradient(subset=['Volume'], cmap='Purples')
            
            st.dataframe(styled_df, use_container_width=True)
            
            # Dynamic Chart Colors
            chart_color = "#00FF00" if pct_change >= 0 else "#FF0000"
            st.line_chart(df['Close'], height=200, color=chart_color)
            
            # Expandable News Section
            with st.expander("📰 View Latest News"):
                if news:
                    for article in news:
                        title = article.get('title', 'No Title Available')
                        link = article.get('link', '#')
                        publisher = article.get('publisher', 'Unknown Publisher')
                        st.markdown(f"- [{title}]({link}) *(Source: {publisher})*")
                else:
                    st.write("No recent news found for this ticker.")
            
        else:
            st.error(f"Could not fetch data for {company_name}")
            
        st.divider()

st.caption(f"Data last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Data provided by Yahoo Finance")
