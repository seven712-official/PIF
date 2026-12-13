
import sys
import os
import subprocess
import imageio_ffmpeg

def convert_video(input_path):
    if not os.path.exists(input_path):
        print("文件不存在！")
        return
    
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    base_name = os.path.splitext(input_path)[0]
    out_path = base_name + "_转GIF.gif"
    
    print(f"\n准备转换视频: {os.path.basename(input_path)}")
    start = input("请输入截取起点 (秒, 默认0): ") or "0"
    duration = input("请输入截取时长 (秒, 默认3): ") or "3"
    fps = input("请输入帧率 (默认10): ") or "10"
    width = input("请输入宽度 (默认480): ") or "480"
    
    print("\n正在转换，请稍候...")
    
    cmd = [
        ffmpeg_exe, "-y",
        "-ss", start, "-t", duration,
        "-i", input_path,
        "-vf", f"fps={fps},scale={width}:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse",
        out_path
    ]
    
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    
    try:
        subprocess.run(cmd, check=True, startupinfo=startupinfo, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"✅ 转换成功！文件已保存至: {out_path}")
    except subprocess.CalledProcessError:
        print("❌ 转换失败，请检查视频格式或参数！")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for file in sys.argv[1:]:
            convert_video(file)
    else:
        print("请直接将视频拖拽到本脚本上运行！")
        os.system("pause")
