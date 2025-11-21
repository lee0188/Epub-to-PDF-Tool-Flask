# EPUB to PDF Converter (Flask)

A simple web-based tool to convert EPUB files to PDF using Python, Flask, and Calibre.

## ⚠️ Important: Calibre Portable Required

Due to file size limits, the conversion engine is **not included** in this repository. You must download it manually:

1. Download **Calibre Portable** from the official website:  
   [https://calibre-ebook.com/download_portable](https://calibre-ebook.com/download_portable)
2. Extract the downloaded file.
3. Rename the extracted folder to exactly: `Calibre Portable`
4. Place the `Calibre Portable` folder inside the root directory of this project.

## 🛠️ Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/lee0188/Epub-to-PDF-Tool-Flask.git
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 Usage

1. Run the application:
   ```bash
   python app.py
   ```
2. Open your browser and go to: `http://127.0.0.1:5000`
3. Upload an EPUB file and wait for the conversion to finish.

## 📂 Project Structure

- `app.py` - Main Flask application.
- `templates/` - HTML templates.
- `uploads/` - Stores uploaded EPUBs.
- `downloads/` - Stores converted PDFs.
- `Calibre Portable/` - **(You must add this folder manually)**
```
