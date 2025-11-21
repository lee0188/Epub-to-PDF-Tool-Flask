import os
import subprocess
import re
import time
from flask import Flask, render_template, request, send_file, jsonify, Response

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def get_calibre_path():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, 'Calibre Portable', 'Calibre', 'ebook-convert.exe')

@app.route('/')
def index():
    return render_template('index.html')

# 第一步：單純上傳檔案
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': '沒有上傳檔案'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': '未選擇檔案'}), 400

    if file and file.filename.endswith('.epub'):
        # 儲存檔案
        file.save(os.path.join(UPLOAD_FOLDER, file.filename))
        return jsonify({'status': 'success', 'filename': file.filename})
    
    return jsonify({'status': 'error', 'message': '請上傳 EPUB 格式'}), 400

# 第二步：即時串流轉換進度 (Server-Sent Events)
@app.route('/stream_convert/<filename>')
def stream_convert(filename):
    def generate():
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        output_filename = filename.replace('.epub', '.pdf')
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        calibre_path = get_calibre_path()

        if not os.path.exists(calibre_path):
            yield "data: error:找不到 Calibre 工具\n\n"
            return

        # 使用 Popen 來即時獲取輸出
        # startupinfo 用來隱藏跳出的 cmd 黑視窗 (Windows 專用)
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        
        process = subprocess.Popen(
            [calibre_path, input_path, output_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            encoding='utf-8', # 嘗試用 utf-8 讀取
            errors='ignore',  # 忽略編碼錯誤避免崩潰
            startupinfo=startupinfo
        )

        # 逐行讀取 Calibre 的輸出
        for line in iter(process.stdout.readline, ''):
            # Calibre 輸出通常長這樣: "67% Converting..."
            # 我們用正規表達式抓取數字
            match = re.search(r'(\d+)%', line)
            if match:
                percent = match.group(1)
                # SSE 格式: data: 訊息\n\n
                yield f"data: {percent}\n\n"
            
        process.stdout.close()
        return_code = process.wait()

        if return_code == 0:
            yield "data: DONE\n\n"
        else:
            yield "data: error:轉換失敗\n\n"

    # 設定 mimetype 為 text/event-stream 瀏覽器才能識別為串流
    return Response(generate(), mimetype='text/event-stream')

# 第三步：下載檔案
@app.route('/download/<filename>')
def download_file(filename):
    output_filename = filename.replace('.epub', '.pdf')
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)
    if os.path.exists(output_path):
        return send_file(output_path, as_attachment=True)
    return "檔案不存在", 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
