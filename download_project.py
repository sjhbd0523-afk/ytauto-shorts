import os
from yt_dlp import YoutubeDL

# moviepy 버전에 따른 import 오류 방지
try:
    from moviepy.editor import VideoFileClip
except ImportError:
    from moviepy import VideoFileClip

def download_youtube_assets(video_url, output_dir="./downloads"):
    """
    유튜브 URL을 받아 영상(.mp4)을 다운로드하고 오디오(.mp3)를 추출하는 함수
    """
    # 1. 다운로드 폴더 생성
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📁 폴더 생성 완료: {output_dir}")

    # 2. yt-dlp 옵션 설정 (가장 좋은 화질의 영상+오디오 병합 다운로드)
    ydl_opts = {
        'format': 'bestvideo+bestaudio/best',
        'merge_output_format': 'mp4',
        'remote_components': ['ejs:github'],
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'noplaylist': True,
    }

    print("⏳ 유튜브에서 영상을 다운로드하는 중입니다... 잠시만 기다려주세요.")
    
    with YoutubeDL(ydl_opts) as ydl:
        # 영상 정보 가져오기 및 다운로드
        info_dict = ydl.extract_info(video_url, download=True)
        video_title = info_dict.get('title', 'video')
        video_filename = ydl.prepare_filename(info_dict)

    print(f"✅ 영상 다운로드 완료: {video_filename}")

    # 3. MoviePy를 활용한 오디오 추출 (.mp3)
    print("🎵 오디오 추출을 시작합니다...")
    base_name, _ = os.path.splitext(video_filename)
    audio_filename = f"{base_name}.mp3"

    try:
        # 영상 파일 열기
        video_clip = VideoFileClip(video_filename)
        # 오디오만 따로 추출하여 저장
        video_clip.audio.write_audiofile(audio_filename, codec='libmp3lame')
        # 파일 닫기 (메모리 해제)
        video_clip.close()
        print(f"✅ 오디오 추출 완료: {audio_filename}")
    except Exception as e:
        print(f"❌ 오디오 추출 중 오류 발생: {e}")

    return video_filename, audio_filename

# 🚀 실행 테스트
if __name__ == "__main__":
    # ⚠️ 테스트할 유튜브 주소로 바꿔주세요! (아래 주소는 예시입니다)
    TEST_URL = "https://www.youtube.com/watch?v=RNkbh5OrkIU"
    
    video_path, audio_path = download_youtube_assets(TEST_URL)
    print("\n🎉 1단계 준비 완료!")
    print(f"🎬 영상 경로: {video_path}")
    print(f"🎵 오디오 경로: {audio_path}")
