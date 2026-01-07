import streamlit as st
import pandas as pd
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# --- YouTube API 설정 (신규 키 반영) ---
api_key = 'AIzaSyB_J8iRr3zF3J0DZY8nz-CZm8xiBxv6tyo'
youtube = build("youtube", "v3", developerKey=api_key)


# --- 인기급상승 동영상 조회 함수 ---
def get_popular_videos(region="KR", category_id=None, max_results=50):
    params = {
        "part": "snippet,statistics,contentDetails,topicDetails",
        "chart": "mostPopular",
        "regionCode": region,
        "maxResults": max_results,
    }

    if category_id is not None:
        params["videoCategoryId"] = str(category_id)

    response = youtube.videos().list(**params).execute()
    return response


# --- 응답을 데이터프레임으로 변환 ---
def response_to_dataframe(response):
    items = response.get("items", [])
    rows = []

    for item in items:
        snippet = item.get("snippet", {})
        statistics = item.get("statistics", {})
        content = item.get("contentDetails", {})
        topics = item.get("topicDetails", {})

        rows.append({
            "video_id": item.get("id"),
            "title": snippet.get("title"),
            "channel": snippet.get("channelTitle"),
            "publishedAt": snippet.get("publishedAt"),
            "categoryId": snippet.get("categoryId"),
            "viewCount": int(statistics.get("viewCount", 0)),
            "likeCount": statistics.get("likeCount"),
            "commentCount": statistics.get("commentCount"),
            "duration": content.get("duration"),
            "tags": snippet.get("tags"),
            "topics": topics.get("topicIds"),
        })

    df = pd.DataFrame(rows)
    return df


# --- Streamlit UI ---
st.title("📊 YouTube 인기급상승 영상 대시보드")

st.write("두 개의 카테고리를 선택하면 인기급상승 영상 목록과 평균 조회수 비교 차트를 보여줍니다.")

# 카테고리 목록
category_map = {
    "🎵 Music": "10",
    "🎮 Gaming": "20",
    "😂 Comedy": "23",
    "🧑‍🏫 Education": "27",
    "🏀 Sports": "17",
    "📰 News & Politics": "25",
    "🎬 Film & Animation": "1",
}

# UI: 두 개 카테고리 선택
col1, col2 = st.columns(2)

with col1:
    category1 = st.selectbox("첫 번째 카테고리 선택", list(category_map.keys()), index=0)

with col2:
    category2 = st.selectbox("두 번째 카테고리 선택", list(category_map.keys()), index=1)

# 선택 완료 시 실행
if category1 and category2:

    cat1_id = category_map[category1]
    cat2_id = category_map[category2]

    try:
        # API 호출
        resp1 = get_popular_videos(category_id=cat1_id, max_results=10)
        resp2 = get_popular_videos(category_id=cat2_id, max_results=10)

        # 데이터프레임 변환
        df1 = response_to_dataframe(resp1)
        df2 = response_to_dataframe(resp2)

        # 데이터 테이블 출력
        st.subheader("📌 카테고리별 인기 영상 목록")

        st.write(f"▶ {category1}")
        st.dataframe(df1[["title", "channel", "viewCount"]])

        st.write(f"▶ {category2}")
        st.dataframe(df2[["title", "channel", "viewCount"]])

        # 평균 조회수 계산
        avg_views1 = df1["viewCount"].mean()
        avg_views2 = df2["viewCount"].mean()

        avg_df = pd.DataFrame({
            "카테고리": [category1, category2],
            "평균조회수": [avg_views1, avg_views2],
        })

        # 차트 출력
        st.subheader("📈 카테고리 평균 조회수 비교")
        st.bar_chart(avg_df.set_index("카테고리"))

    except HttpError as e:
        st.error("❌ YouTube API 호출 중 오류가 발생했습니다.")
        st.code(str(e))
