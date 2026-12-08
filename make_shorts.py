import os
import glob
import cv2
import numpy as np

try:
    from moviepy.editor import VideoFileClip, CompositeVideoClip
except ImportError:
    from moviepy import VideoFileClip, CompositeVideoClip

def blur_frame(image):
    """배경 영상을 흐리게(Gaussian Blur) 만들고 어둡게 처리하는 함수"""
    # 이미지를 흐리게 만듦
    blurred = cv2.GaussianBlur(image, (51, 51), 0)
    # 메인 영상이 돋보이도록 배경을 약간 어둡게(0.6배) 조절
    darkened = (blurred * 0.6).astype(np.uint8)
    return darkened

def create_smart_shorts(video_path, start_sec, end_sec, output_filename):
    """
    자막이 잘리지 않도록 9:16 세로 화면에 블러 배경을 깔고,
    가운데에 16:9 원본 영상을 온전히 배치하는 함수
    """
    print(f"\n🎬 스마트 쇼츠(자막 보존형) 편집 시작: {start_sec}초 ~ {end_sec}초 구간")
    
    clip = VideoFileClip(video_path)
    
    # 1. 하이라이트 구간 자르기
    if hasattr(clip, "subclipped"):
        sub_clip = clip.subclipped(start_sec, end_sec)
    else:
        sub_clip = clip.subclip(start_sec, end_sec)
        
    # 쇼츠 표준 해상도 설정 (720x1280 - 렌더링 속도와 화질의 최적 밸런스)
    target_w, target_h = 720, 1280
    
    # 2. 배경 클립 생성 (세로 높이에 맞춰 확대한 뒤 중앙 크롭 + 블러 처리)
    if hasattr(sub_clip, "resized"):
        bg_clip = sub_clip.resized(height=target_h)
        bg_w, _ = bg_clip.size
        bg_clip = bg_clip.cropped(x1=int(bg_w/2 - target_w/2), y1=0, x2=int(bg_w/2 + target_w/2), y2=target_h)
        bg_clip = bg_clip.image_transform(blur_frame)
        # 메인 전경 클립 (가로 폭 720에 맞춰 비율 유지 축소 -> 자막 100% 보존!)
        fg_clip = sub_clip.resized(width=target_w).with_position("center")
    else:
        bg_clip = sub_clip.resize(height=target_h)
        bg_w, _ = bg_clip.size
        bg_clip = bg_clip.crop(x1=int(bg_w/2 - target_w/2), y1=0, x2=int(bg_w/2 + target_w/2), y2=target_h)
        bg_clip = bg_clip.fl_image(blur_frame)
        fg_clip = sub_clip.resize(width=target_w).set_position("center")
        
    # 3. 배경 위에 메인 영상 합성
    final_clip = CompositeVideoClip([bg_clip, fg_clip], size=(target_w, target_h))
    
    print(f"💾 파일 저장 중... ({output_filename})")
    final_clip.write_videofile(
        output_filename, 
        codec="libx264", 
        audio_codec="aac",
        fps=30
    )
    
    final_clip.close()
    sub_clip.close()
    clip.close()
    print(f"✅ 자막 보존형 쇼츠 제작 완료! -> {output_filename}")

if __name__ == "__main__":
    mp4_files = glob.glob("./downloads/*.mp4")
    # 이미 만들어진 shorts 파일은 제외하고 원본 파일만 선택
    source_videos = [f for f in mp4_files if "shorts_" not in f]
    
    if not source_videos:
        print("⚠️ downloads 폴더에 원본 .mp4 파일이 없습니다!")
    else:
        source_video = source_videos[0]
        print(f"📂 원본 영상 인식 완료: {source_video}")
        
        create_smart_shorts(
            video_path=source_video, 
            start_sec=426, 
            end_sec=471, 
            output_filename="./downloads/shorts_smart_1.mp4"
        )
        
        print("\n🎉 업그레이드된 쇼츠 영상 제작이 완료되었습니다!")
