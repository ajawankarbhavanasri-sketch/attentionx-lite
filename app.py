import streamlit as st
import random
import re
import io
# import pandas as pd  # Disabled due to corrupted global pandas.py
from datetime import timedelta

st.set_page_config(page_title="AttentionX Lite", layout="wide", initial_sidebar_state="expanded")

st.title(" AttentionX - AI Viral Moment Finder")
st.markdown("**Upload transcript or paste text to detect your video's most engaging moments instantly.**")

# Sidebar for customization
st.sidebar.header(" Customize Analysis")
keywords = st.sidebar.text_area("Keywords (one per line)", 
    value="success\nmistake\nimportant\nsecret\ntruth\nlearn\nfail\ngrowth\nwow\namazing\nshocking\nhack\ntip\nnever\nalways\nwhy\nhow\nlesson", 
    height=200)
threshold = st.sidebar.slider("Score Threshold", 1.0, 10.0, 2.5)
max_results = st.sidebar.slider("Max Results", 3, 20, 5)

keywords_list = [k.strip().lower() for k in keywords.split('\n') if k.strip()]

# Enhanced scoring function
def score_line(line):
    score = 0.0
    clean_line = line.lower()
    
    # Keyword matches
    for word in keywords_list:
        score += clean_line.count(word) * 2
    
    # Length bonus
    words = len(line.split())
    score += words * 0.1
    
    # Question bonus
    score += clean_line.count('?') * 1.5
    
    # Exclamation/caps bonus
    score += line.count('!') * 1.0
    score += sum(1 for c in line if c.isupper()) * 0.05
    
    # Number/emotion bonus
    score += bool(re.search(r'\d+', line)) * 0.5
    emotion_words = ['love', 'hate', 'crazy', 'insane', 'epic']
    for word in emotion_words:
        score += clean_line.count(word) * 1.0
    
    return score

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.header(" Input Transcript")
    uploaded_file = st.file_uploader("Choose transcript file", type=['txt', 'srt', 'vtt'])
    
    text = st.text_area("Or paste text here:", height=300, 
                       placeholder="e.g., 00:01 - Welcome to the course...\n00:02 - Here's the first big secret...")

if uploaded_file:
    text = uploaded_file.read().decode('utf-8')

if st.button(" Analyze Viral Moments", type="primary"):
    if text.strip():
        with st.spinner(" Analyzing for viral potential..."):
            # Parse timestamps if present
            timestamp_pattern = r'(\d{2}:\d{2})\s*-?\s*(.*)'
            lines = re.split(r'\n', text)
            scored_lines = []
            current_time = timedelta()
            
            for i, line in enumerate(lines):
                clean_line = line.strip()
                if not clean_line:
                    continue
                
                # Try to parse timestamp
                match = re.match(timestamp_pattern, clean_line)
                if match:
                    try:
                        mins, secs = map(int, match.group(1).split(':'))
                        current_time = timedelta(minutes=mins, seconds=secs)
                        content = match.group(2).strip()
                    except:
                        content = clean_line
                else:
                    content = clean_line
                
                if content:
                    score = score_line(content)
                    if score >= threshold:
                        scored_lines.append((content, score, current_time))
                
                # Auto-increment for lines without timestamps (assume 3-5 sec/line)
                current_time += timedelta(seconds=random.randint(3,5))
            
            # Sort and take top
            scored_lines.sort(key=lambda x: x[1], reverse=True)
            top_moments = scored_lines[:max_results]
        
        st.success(" Analysis Complete!")
        
        # Results
        st.header(" Top Viral Moments")
        
        data = []
        for i, (line, score, timestamp) in enumerate(top_moments):
            ts_str = str(timestamp).split('.')[0]  # Remove microseconds
            st.markdown(f"**{i+1}.** {line}")
            st.caption(f" {ts_str} |  {score:.2f} |  Words: {len(line.split())}")
            
            data.append({
                'Rank': i+1,
                'Timestamp': ts_str,
                'Moment': line[:200] + '...' if len(line) > 200 else line,
                'Score': round(score, 2)
            })
        
        # Export (manual CSV - pandas disabled due to corruption)
        st.subheader(" Export")
        if data:
            csv_content = "Rank,Timestamp,Moment,Score\n" + "\n".join([f"{d['Rank']},{d['Timestamp']},\"{d['Moment']}\",{d['Score']}" for d in data])
            st.download_button(
                " Download CSV",
                data=csv_content.encode('utf-8'),
                file_name="viral-moments.csv",
                mime="text/csv"
            )
        else:
            st.info("No moments to export")
        
        # Metrics
        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Total Moments Found", len(scored_lines))
        col_b.metric("Top Score", f"{top_moments[0][1]:.2f}" if top_moments else 0)
        col_c.metric("Avg Score", f"{sum(x[1] for x in top_moments)/len(top_moments):.2f}" if top_moments else 0)
        
    else:
        st.warning(" Please provide transcript text or upload a file.")

# Example
with st.expander(" Example Usage"):
    st.info("""
**Sample Transcript:**
```
00:01 - Welcome to the course
00:15 - Here's the first BIG secret nobody tells you
00:45 - The biggest mistake beginners make
01:20 - How I went from 0 to 10K subs in 3 months!
```
    """)

st.markdown("---")
st.markdown("*Powered by advanced NLP scoring | No API keys needed*")

