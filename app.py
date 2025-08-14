from flask import Flask, request, render_template, jsonify
import os
import tempfile

# 尝试导入所需的文件处理库，没有则提示安装
try:
    import pdfplumber  # 处理PDF
except ImportError:
    pdfplumber = None

try:
    import docx  # 处理Word
except ImportError:
    docx = None

app = Flask(__name__)

# 确保templates目录存在
os.makedirs('templates', exist_ok=True)

def extract_text_from_file(file_path, file_ext):
    """从不同类型的文件中提取文本"""
    text = ""
    
    if file_ext.lower() == '.txt':
        # 处理文本文件
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    
    elif file_ext.lower() == '.pdf' and pdfplumber:
        # 处理PDF文件
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    
    elif file_ext.lower() == '.docx' and docx:
        # 处理Word文件
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            if para.text:
                text += para.text + "\n"
    
    else:
        # 不支持的文件类型或缺少依赖库
        error_msg = f"不支持的文件类型: {file_ext}"
        if (file_ext.lower() == '.pdf' and not pdfplumber) or (file_ext.lower() == '.docx' and not docx):
            error_msg += "，请安装相应的依赖库"
        return None, error_msg
    
    return text, "提取成功"

@app.route('/', methods=['GET'])
def index():
    """显示上传页面"""
    return render_template('index.html')

@app.route('/extract', methods=['POST'])
def extract_text():
    """处理文件上传并提取文本"""
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': '请选择文件'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': '请选择文件'})
    
    # 获取文件扩展名
    _, file_ext = os.path.splitext(file.filename)
    
    # 使用临时文件处理上传的内容
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as temp_file:
        file.save(temp_file)
        temp_file_path = temp_file.name
    
    # 提取文本
    text, message = extract_text_from_file(temp_file_path, file_ext)
    
    # 删除临时文件
    os.unlink(temp_file_path)
    
    if text is None:
        return jsonify({'status': 'error', 'message': message})
    
    # 返回提取的文本（限制长度，避免过大）
    return jsonify({
        'status': 'success',
        'message': message,
        'text': text[:5000]  # 只返回前5000字符
    })

if __name__ == '__main__':
    app.run(debug=True)
