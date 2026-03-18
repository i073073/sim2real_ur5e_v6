# src/visualization/dashboard.py
"""
Streamlit 기반 성능 비교 대시보드

최초 프로그램과 최적화된 프로그램의 성능을 비교 분석하고 시각화합니다.
- 구간별 시간 절감 히트맵
- 궤적 오버레이 3D 뷰
- 상세 메트릭 리포트 시각화
"""
import streamlit as st
import plotly.express as px
import numpy as np
import pandas as pd
import os
import time
from src.analysis.performance_analyzer import load_trajectories, calculate_performance_metrics, get_3d_trajectory_data, generate_metric_report

# --- 데이터 로드 및 분석 ---
def load_and_analyze_data():
    """데이터를 로드하고 분석 결과를 캐시합니다."""
    # Mock data file paths
    baseline_path = os.path.join(os.getcwd(), 'data', 'baseline_trajectory.json')
    optimized_path = os.path.join(os.getcwd(), 'data', 'optimized_trajectory.json')

    # 데이터 파일 존재 여부 확인
    if not os.path.exists(baseline_path) or not os.path.exists(optimized_path):
        st.error("Mock data files not found. Please run src/data/mock_trajectories.py first.")
        return None, None, None

    try:
        baseline_data, optimized_data = load_trajectories(baseline_path, optimized_path)
        metrics = calculate_performance_metrics(baseline_data, optimized_data)
        return baseline_data, optimized_data, metrics
    except Exception as e:
        st.error(f"Error loading or analyzing data: {e}")
        return None, None, None

# --- UI 레이아웃 ---
st.set_page_config(layout="wide")
st.title("AI Program Optimization Performance Dashboard")

# --- 데이터 로드 및 분석 실행 ---
baseline_data, optimized_data, metrics = load_and_analyze_data()

if metrics:
    # --- 1. 전체 성능 요약 ---
    st.header("1. Overall Performance Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Baseline Time", f"{metrics['baseline_total_time']:.2f} seconds")
    col2.metric("Optimized Time", f"{metrics['optimized_total_time']:.2f} seconds")
    col3.metric("Time Saved", f"{metrics['time_saved']:.2f} seconds", f"{metrics['time_saving_percentage']:.2f}% improvement")

    # --- 2. 구간별 시간 절감 히트맵 시각화 ---
    st.header("2. Segment Time Saving Heatmap")
    st.markdown("Heatmap visualization of time saving/increase for each segment. Green indicates time saved, red indicates time increased.")

    # 히트맵 데이터 준비
    heatmap_data = pd.DataFrame({
        "Segment": metrics['segment_names'],
        "Time Saving (s)": metrics['segment_time_savings']
    })

    # Plotly 히트맵 생성
    fig_heatmap = px.bar(
        heatmap_data,
        x="Segment",
        y="Time Saving (s)",
        color="Time Saving (s)",
        color_continuous_scale=["red", "lightgray", "green"], # Red for negative (time increase), Green for positive (time saving)
        title="Time Saving per Segment (Optimized vs Baseline)"
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

    # --- 3. 궤적 오버레이 3D 비교 뷰 ---
    st.header("3. Trajectory Overlay 3D Comparison View")
    st.markdown("3D visualization of the robot's TCP trajectory. Compare the path taken by the initial program (gray) and the optimized program (blue).")

    # 3D 궤적 데이터 준비
    baseline_3d = get_3d_trajectory_data(baseline_data)
    optimized_3d = get_3d_trajectory_data(optimized_data)

    # Plotly 3D 궤적 시각화
    fig_3d = px.line_3d(
        x=baseline_3d['x'],
        y=baseline_3d['y'],
        z=baseline_3d['z'],
        title="Trajectory Comparison (Baseline vs Optimized)",
        labels={"x": "X Coordinate (m)", "y": "Y Coordinate (m)", "z": "Z Coordinate (m)"}
    )
    fig_3d.add_trace(px.line_3d(x=optimized_3d['x'], y=optimized_3d['y'], z=optimized_3d['z']).data[0])

    # 색상 및 레이아웃 설정
    fig_3d.data[0].update(line=dict(color='gray', width=5), name='Baseline Trajectory')
    fig_3d.data[1].update(line=dict(color='blue', width=5), name='Optimized Trajectory')
    fig_3d.update_layout(scene=dict(aspectmode='data')) # Aspect ratio adjustment for better visualization

    st.plotly_chart(fig_3d, use_container_width=True)

    # --- 4. 상세 메트릭 리포트 시각화 ---
    st.header("4. Detailed Metric Report")
    st.markdown("Detailed quantitative analysis of performance improvements.")

    # 리포트 생성 및 표시
    report_content = generate_metric_report(metrics)
    st.code(report_content, language="markdown")

# --- 실행 방법 ---
# 1. 의존성 설치: pip install -r requirements.txt
# 2. 모의 데이터 생성: python src/data/mock_trajectories.py
# 3. Streamlit 실행: streamlit run src/visualization/dashboard.py