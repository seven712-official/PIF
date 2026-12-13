
import http.server
import socketserver
import os
import tempfile
import subprocess
import imageio_ffmpeg
import webbrowser
import threading
import re
import sys

# 使用全新端口，避开之前卡死的旧进程
PORT = 9999
ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            with open('index.html', 'rb') as f:
                self.wfile.write(f.read())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == '/convert':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                
                boundary = self.headers['Content-Type'].split('=')[1].encode()
                parts = post_data.split(boundary)
                
                video_data = None
                fields = {}
                for part in parts:
                    if b'Content-Disposition' not in part: continue
                    
                    name_match = re.search(b'name="([^"]+)"', part)
                    if not name_match: continue
                    field_name = name_match.group(1).decode('utf-8')
                    
                    if b'filename=' in part:
                        video_data = part.split(b'\r\n\r\n', 1)[1].rsplit(b'\r\n', 1)[0]
                    else:
                        val_match = part.split(b'\r\n\r\n', 1)
                        if len(val_match) > 1:
                            val = val_match[1].rsplit(b'\r\n', 1)[0].decode('utf-8')
                            fields[field_name] = val
                
                if not video_data:
                    self.send_error(400, "未找到视频数据")
                    return

                start = fields.get('start', '0')
                duration = fields.get('duration', '3')
                fps = fields.get('fps', '10')
                width = fields.get('width', '480')

                print(f"\n[收到请求] 起点:{start}s, 时长:{duration}s, 帧率:{fps}fps, 宽度:{width}px")

                in_fd, in_path = tempfile.mkstemp(suffix='.mp4')
                out_fd, out_path = tempfile.mkstemp(suffix='.gif')
                os.close(in_fd)
                os.close(out_fd)

                with open(in_path, 'wb') as f:
                    f.write(video_data)

                # 使用新传入的 fps 参数
                cmd = [
                    ffmpeg_exe, "-y",
                    "-ss", start, "-t", duration,
                    "-i", in_path,
                    "-vf", f"fps={fps},scale={width}:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse",
                    out_path
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    print("[FFmpeg 报错]:", result.stderr)
                    self.send_response(500)
                    self.end_headers()
                    self.wfile.write(result.stderr.encode('utf-8'))
                    return
                
                self.send_response(200)
                self.send_header('Content-Type', 'image/gif')
                self.end_headers()
                with open(out_path, 'rb') as f:
                    self.wfile.write(f.read())
                
                print("[转换成功]")
                    
            except Exception as e:
                print("[服务器异常]:", str(e))
                self.send_response(500)
                self.end_headers()
                self.wfile.write(str(e).encode('utf-8'))
            finally:
                try: os.remove(in_path)
                except: pass
                try: os.remove(out_path)
                except: pass

if __name__ == '__main__':
    def open_browser():
        webbrowser.open(f"http://localhost:{PORT}")
        
    threading.Timer(1, open_browser).start()
    
    print("=======================================")
    print(f" 最新服务已启动，监听端口 {PORT}")
    print("=======================================")
    
    try:
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            httpd.serve_forever()
    except Exception as e:
        print("启动失败:", e)
        input("按回车键退出...")
