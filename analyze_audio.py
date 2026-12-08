import numpy as np
import librosa
import matplotlib.pyplot as plt
from scipy.ndimage import uniform_filter1d

def find_highlight_intervals(audio_path, threshold_db= -15, min_duration=5, max_duration=15, top_n=3):
    """
    오디오 파일을 분석하여 소리가 큰 (하이라이트) 구간의 시작/종료 시간을 추출하는 함수
    """
    print("🎵 오디오 파일을 로드하는 중입니다... (시간이 조금 걸릴 수 있습니다)")
    # 로드 속도를 높이기 위해 mono로 읽고, sr은 기본값 활용
    y, sr = librosa.load(audio_path, sr=None, mono=True)
    
    # 1. 단시간 에너지를 데시벨(dB) 단위로 변환 (Short-Time Fourier Transform 활용)
    print("📊 오디오 볼륨(데시벨) 분석 중...")
    stft = np.abs(librosa.stft(y))
    rms = librosa.feature.rms(S=stft)[0]
    db = librosa.amplitude_to_db(rms, ref=np.max)
    
    # 프레임당 시간 계산
    frames = range(len(db))
    times = librosa.frames_to_time(frames, sr=sr, hop_length=512)
    
    # 2. 부드러운 흐름 분석을 위해 이동평균(Smoothing) 적용 (초 단위 창 설정)
    # 약 2초 간의 평균 데시벨 흐름을 도출
    window_size = int(2 / (times[1] - times[0]))
    smooth_db = uniform_filter1d(db, size=window_size)
    
    # 3. 임계값(Threshold) 이상인 구간 탐지
    print(f"🔍 평균 볼륨 대비 {threshold_db}dB 이상인 하이라이트 후보 구간 검색 중...")
    is_above = smooth_db > threshold_db
    
    intervals = []
    in_interval = False
    start_time = 0
    
    for i, above in enumerate(is_above):
        if above and not in_interval:
            start_time = times[i]
            in_interval = True
        elif not above and in_interval:
            end_time = times[i]
            duration = end_time - start_time
            # 너무 짧은 순간적인 소음(예: 툭 치는 소리)은 제외하고 min_duration 이상인 구간만 채택
            if duration >= min_duration:
                intervals.append((start_time, end_time, np.mean(smooth_db[i - len(frames):i])))
            in_interval = False
            
    # 4. 탐지된 구간 중 가장 소리가 컸던 상위 N개 구간 정렬 및 쇼츠 길이(max_duration) 조절
    # 소리 평균 크기(데시벨) 순으로 정렬
    intervals = sorted(intervals, key=lambda x: x[2], reverse=True)
    
    final_highlights = []
    for start, end, score in intervals[:top_n]:
        # 쇼츠는 1분 미만이어야 하므로 설정한 max_duration(예: 15초) 내외로 제한
        if (end - start) > max_duration:
            end = start + max_duration
        final_highlights.append((round(start, 2), round(end, 2)))
        
    # 시간 순서대로 재정렬
    final_highlights = sorted(final_highlights, key=lambda x: x[0])
    
    # 5. 시각화 그래프 생성 및 저장 (과제 발표용으로 최고!)
    plt.figure(figsize=(12, 4))
    plt.plot(times, smooth_db, label='Volume (dB)', color='gray')
    plt.axhline(y=threshold_db, color='r', linestyle='--', label='Threshold')
    
    for idx, (start, end) in enumerate(final_highlights):
        plt.axvspan(start, end, color='orange', alpha=0.4, label='Highlight' if idx == 0 else "")
        
    plt.title('Audio Highlight Detection')
    plt.xlabel('Time (seconds)')
    plt.ylabel('Database Level (dB)')
    plt.legend()
    plt.grid(True)
    
    graph_path = audio_path.replace('.mp3', '_analysis.png')
    plt.savefig(graph_path)
    print(f"📈 분석 그래프 저장 완료: {graph_path}")
    
    return final_highlights

if __name__ == "__main__":
    # ⚠️ 1단계에서 생성된 실제 본인의 mp3 파일 경로를 넣어주세요!
    # 예시: "./downloads/무한도전 레전드 영상.mp3"
    AUDIO_FILE = "./downloads/YOUR_DOWNLOADED_AUDIO.mp3" 
    
    import os
    if not os.path.exists(AUDIO_FILE):
        print(f"⚠️ {AUDIO_FILE} 파일이 없습니다. 1단계에서 다운로드된 실제 파일명으로 수정해 주세요.")
    else:
        highlights = find_highlight_intervals(AUDIO_FILE, threshold_db=-20)
        print("\n🎉 하이라이트 구간 추출 완료!")
        for i, (start, end) in enumerate(highlights):
            print(f" [하이라이트 {i+1}] 시작: {start}초 ~ 종료: {end}초 (길이: {round(end-start, 1)}초)")
