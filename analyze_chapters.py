import os
import glob
import numpy as np
import librosa
import matplotlib.pyplot as plt
from scipy.ndimage import uniform_filter1d

def find_best_shorts_spot(audio_path, start_min, start_sec, end_min, end_sec, shorts_duration=45):
    """
    지정된 챕터 구간 내에서 데시벨(웃음, 환호성, 텐션)이 가장 높은 
    쇼츠 최적 구간(기본 45초)을 자동으로 찾아내는 함수
    """
    start_time_sec = start_min * 60 + start_sec
    end_time_sec = end_min * 60 + end_sec
    duration_to_read = end_time_sec - start_time_sec
    
    print(f"\n🎵 [{start_min}:{start_sec:02d} ~ {end_min}:{end_sec:02d}] 구간 오디오 분석 중...")

    # 1. 지정된 구간의 오디오만 빠르게 로드
    y, sr = librosa.load(audio_path, sr=None, offset=start_time_sec, duration=duration_to_read, mono=True)
    
    # 2. 단시간 에너지를 데시벨(dB)로 변환
    stft = np.abs(librosa.stft(y))
    rms = librosa.feature.rms(S=stft)[0]
    db = librosa.amplitude_to_db(rms, ref=np.max)
    
    # 원래 영상 기준 시간(초) 계산
    frames = range(len(db))
    times = librosa.frames_to_time(frames, sr=sr, hop_length=512) + start_time_sec
    
    # 3. 2초 단위 이동평균으로 노이즈 제거 (부드러운 볼륨 흐름 파악)
    time_per_frame = times[1] - times[0]
    window_size = max(1, int(2.0 / time_per_frame))
    smooth_db = uniform_filter1d(db, size=window_size)
    
    # 4. 슬라이딩 윈도우 방식으로 가장 소리 에너지가 높은 'shorts_duration(45초)' 구간 탐색
    frame_rate = len(times) / duration_to_read
    window_frames = int(shorts_duration * frame_rate)
    
    best_avg_db = -999
    best_start_time = start_time_sec
    
    # 1초 간격으로 이동하며 평균 데시벨 계산
    for start_frame in range(0, len(smooth_db) - window_frames, int(frame_rate)):
        end_frame = start_frame + window_frames
        current_avg = np.mean(smooth_db[start_frame:end_frame])
        
        if current_avg > best_avg_db:
            best_avg_db = current_avg
            best_start_time = times[start_frame]
            
    best_end_time = best_start_time + shorts_duration
    
    # 결과 출력
    s_min, s_sec = int(best_start_time // 60), int(best_start_time % 60)
    e_min, e_sec = int(best_end_time // 60), int(best_end_time % 60)
    
    print(f"🔥 발굴 완료! 추천 쇼츠 구간: {s_min}분 {s_sec:02d}초 ~ {e_min}분 {e_sec:02d}초 (평균 볼륨: {round(best_avg_db, 2)} dB)")
    
    # 5. 과제 보고서/발표용 시각화 그래프 저장
    plt.figure(figsize=(10, 4))
    plt.plot(times, smooth_db, label='Audio Volume (dB)', color='#4A90E2', alpha=0.8)
    plt.axvspan(best_start_time, best_end_time, color='#FF5A5F', alpha=0.35, label=f'Best Shorts ({shorts_duration}s)')
    plt.title(f'Highlight Detection [{start_min}:{start_sec:02d} - {end_min}:{end_sec:02d}]')
    plt.xlabel('Video Time (seconds)')
    plt.ylabel('Volume Level (dB)')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)
    
    graph_filename = f"./downloads/highlight_{start_min}m{start_sec}s.png"
    plt.savefig(graph_filename, bbox_inches='tight')
    plt.close()
    print(f"📈 분석 그래프 이미지 저장됨: {graph_filename}")
    
    return round(best_start_time, 2), round(best_end_time, 2)

if __name__ == "__main__":
    # downloads 폴더 안의 mp3 파일을 자동으로 검색
    mp3_files = glob.glob("./downloads/*.mp3")
    
    if not mp3_files:
        print("⚠️ downloads 폴더에 .mp3 파일이 없습니다!")
    else:
        target_audio = mp3_files[0]
        print(f"📂 분석 대상 파일 자동 인식: {target_audio}")
        
        # 후보 1: 판매 교육 (이준X크러쉬 게임 시연 및 난폭 운전 구간)
        spot1 = find_best_shorts_spot(target_audio, start_min=4, start_sec=17, end_min=8, end_sec=21, shorts_duration=45)
        
        # 후보 2: 손님 응대 (손님들과 대결하며 당황하는 구간)
        spot2 = find_best_shorts_spot(target_audio, start_min=8, start_sec=21, end_min=12, end_sec=6, shorts_duration=45)
        
        print("\n🎉 2단계 오디오 분석이 모두 끝났습니다!")
        print(f"👉 1번 후보(초 단위로 변환): {spot1[0]}초 ~ {spot1[1]}초")
        print(f"👉 2번 후보(초 단위로 변환): {spot2[0]}초 ~ {spot2[1]}초")
