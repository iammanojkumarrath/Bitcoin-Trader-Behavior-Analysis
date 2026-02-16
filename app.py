import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Load Data (Cache it for speed)
@st.cache_data
def load_data():
    # ADJUST PATHS IF NEEDED
    path_sentiment = r'C:\MANOJ\Primetrade_Assignment\fear_greed_index.csv'
    path_trades = r'C:\MANOJ\Primetrade_Assignment\historical_data.csv'
    
    df_s = pd.read_csv(path_sentiment)
    df_t = pd.read_csv(path_trades)
    
    # Quick Merge Logic
    df_s['date'] = pd.to_datetime(df_s['date'])
    
    # Fix timestamp
    sample = df_t['Timestamp'].iloc[0]
    unit = 'ms' if sample > 10_000_000_000 else 's'
    df_t['date'] = pd.to_datetime(df_t['Timestamp'], unit=unit).dt.normalize()
    
    # Merge
    merged = pd.merge(df_t, df_s[['date', 'classification', 'value']], on='date', how='left')
    merged['closed_pnl'] = merged['Closed PnL'] if 'Closed PnL' in merged.columns else merged['closedPnL']
    return merged

st.title("Trader Performance vs Market Sentiment")

# 2. Sidebar Controls
df = load_data()
sentiments = df['classification'].unique()
selected_sentiment = st.sidebar.multiselect("Select Sentiment", sentiments, default=sentiments)

# 3. Filter Data
filtered_df = df[df['classification'].isin(selected_sentiment)]

# 4. Key Metrics
col1, col2, col3 = st.columns(3)
col1.metric("Total Trades", len(filtered_df))
col2.metric("Avg PnL", f"${filtered_df['closed_pnl'].mean():.2f}")
col3.metric("Win Rate", f"{(filtered_df['closed_pnl'] > 0).mean():.1%}")

# 5. Charts
st.subheader("PnL Distribution by Sentiment")
fig, ax = plt.subplots(figsize=(10, 5))
sns.boxplot(x='classification', y='closed_pnl', data=filtered_df, ax=ax)
st.pyplot(fig)

st.subheader("Leverage (Position Size) vs PnL")
fig2, ax2 = plt.subplots(figsize=(10, 5))
sns.scatterplot(x='Size USD', y='closed_pnl', hue='classification', data=filtered_df, alpha=0.5, ax=ax2)
st.pyplot(fig2)