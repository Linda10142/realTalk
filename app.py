import streamlit as st
import pandas as pd
import re

# 구글 시트 정보
SHEET_ID = "1L4z-yPHkeFBHQlArwkx6oxAsNZBguMEI2KEpJsHKcs8"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

st.set_page_config(page_title="영어 회화 쉐도잉", layout="wide")

def parse_youtube_url(url):
    if pd.isna(url) or not str(url).strip():
        return None, 0
    video_id = None
    start_time = 0
    id_match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11})", url)
    if id_match:
        video_id = id_match.group(1)
    time_match = re.search(r"[?&]t=(\d+)", url)
    if time_match:
        start_time = int(time_match.group(1))
    return video_id, start_time

@st.cache_data(ttl=300)
def load_data():
    return pd.read_csv(CSV_URL)

st.title("🎬 나만의 영어 회화 학습 앱")
st.markdown("---")

try:
    df = load_data()
    st.sidebar.header("🔍 필터 및 설정")
    selected_sit = st.sidebar.selectbox("상황 선택", ["전체"] + sorted(df['상황'].unique().tolist()))
    st.sidebar.markdown("---")
    hide_en = st.sidebar.checkbox("영어 문장 가리기")
    hide_ko = st.sidebar.checkbox("한글 해석 가리기")

    filtered_df = df
    if selected_sit != "전체":
        filtered_df = filtered_df[filtered_df['상황'] == selected_sit]

    for _, row in filtered_df.iterrows():
        display_title = "Click to open" if hide_en else row['영어']
        with st.expander(display_title):
            col1, col2 = st.columns([1, 1])
            with col1:
                if hide_en:
                    st.info(f"**영어:** {row['영어']}")
                st.write(f"**해석:** {row['한글'] if not hide_ko else '???'}")
                st.caption(f"🏷️ {row['상황']}")
            with col2:
                video_id, start_sec = parse_youtube_url(row['영상 링크'])
                if video_id:
                    st.video(f"https://www.youtube.com/watch?v={video_id}", start_time=start_sec)
                else:
                    st.warning("영상을 불러올 수 없습니다.")
except Exception as e:
    st.error(f"데이터 로딩 오류: {e}")