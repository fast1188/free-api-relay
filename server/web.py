"""免费 Key Web 服务 - 注册 + 领取 + 文档"""
import json
from datetime import datetime
from key_manager import create_free_key, validate_key, get_stats, cleanup_expired

# 简单 Web 框架(不依赖 FastAPI, 减少部署依赖)
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HTML_PAGE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>免费 API Key 领取 - fast1188</title>
<style>
* { margin:0; padding:0; box-sizing:border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0d1117; color: #c9d1d9; min-height: 100vh; }
.container { max-width: 800px; margin: 0 auto; padding: 40px 20px; }
h1 { font-size: 2em; margin-bottom: 10px; color: #58a6ff; }
.subtitle { color: #8b949e; margin-bottom: 30px; }
.card { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 30px; margin-bottom: 20px; }
.card h2 { font-size: 1.3em; margin-bottom: 15px; color: #f0f6fc; }
.btn { display: inline-block; padding: 12px 28px; background: #238636; color: white; border: none; border-radius: 6px; font-size: 16px; cursor: pointer; text-decoration: none; }
.btn:hover { background: #2ea043; }
.btn:disabled { background: #30363d; cursor: not-allowed; }
.key-box { background: #0d1117; border: 1px solid #30363d; border-radius: 6px; padding: 15px; font-family: monospace; font-size: 14px; word-break: break-all; margin: 15px 0; }
.copy-btn { padding: 6px 14px; background: #21262d; color: #c9d1d9; border: 1px solid #30363d; border-radius: 4px; cursor: pointer; font-size: 12px; }
.copy-btn:hover { background: #30363d; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: 10px 15px; text-align: left; border-bottom: 1px solid #30363d; }
th { color: #8b949e; font-weight: normal; font-size: 13px; }
.info { color: #8b949e; font-size: 13px; margin-top: 10px; }
code { background: #21262d; padding: 2px 6px; border-radius: 3px; font-size: 13px; }
#result { display: none; }
#error { display: none; color: #f85149; margin-top: 10px; }
.tiers { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin: 20px 0; }
.tier-card { background: #0d1117; border: 1px solid #30363d; border-radius: 6px; padding: 20px; text-align: center; }
.tier-card h3 { color: #58a6ff; margin-bottom: 8px; }
.tier-card .count { font-size: 2em; font-weight: bold; color: #f0f6fc; }
.footer { text-align: center; color: #484f58; margin-top: 40px; font-size: 13px; }
.footer a { color: #58a6ff; }
</style>
</head>
<body>
<div class="container">
    <h1>free-api-relay</h1>
    <p class="subtitle">免费大模型 API 中转 · 国内直连 · DeepSeek/GPT/Claude/Gemini</p>

    <div class="card">
        <h2>领取免费 API Key</h2>
        <p style="color:#8b949e;margin-bottom:15px">每日 {{daily_limit}} 次请求, 有效期 90 天, 无需实名</p>
        <button class="btn" onclick="getKey()" id="getBtn">免费领取 API Key</button>
        <div id="result">
            <p style="margin-top:15px;color:#8b949e">你的 API Key:</p>
            <div class="key-box" id="keyText"></div>
            <button class="copy-btn" onclick="copyKey()">复制 Key</button>
            <span id="copyMsg" style="color:#58a6ff;margin-left:10px;display:none">已复制!</span>
        </div>
        <div id="error"></div>
        <p class="info">⚠️ 免费 Key 仅供个人非商业使用, 禁止商用。滥用将被封禁。</p>
    </div>

    <div class="card">
        <h2>使用方法</h2>
        <p style="color:#8b949e;margin-bottom:15px">拿到 Key 后, 在任意 OpenAI 兼容客户端中配置:</p>
        <p><strong>API 地址:</strong> <code>https://api.skillai.top/v1</code></p>
        <p><strong>API Key:</strong> <code>sk-free-你的key</code></p>
        <p style="margin-top:10px"><strong>模型名:</strong> <code>deepseek-chat</code> / <code>deepseek-v4-flash</code> / <code>gpt-4o-mini</code></p>
    </div>

    <div class="card">
        <h2>支持模型</h2>
        <table>
            <tr><th>模型</th><th>免费额度</th><th>说明</th></tr>
            <tr><td>deepseek-chat (V3)</td><td>50次/天</td><td>DeepSeek 最新对话模型</td></tr>
            <tr><td>deepseek-v4-flash</td><td>50次/天</td><td>DeepSeek V4 快速版</td></tr>
            <tr><td>deepseek-v4-pro</td><td>30次/天</td><td>DeepSeek V4 专业版</td></tr>
            <tr><td>deepseek-reasoner (R1)</td><td>50次/天</td><td>DeepSeek 推理模型</td></tr>
            <tr><td>gpt-4o-mini</td><td>30次/天</td><td>OpenAI 轻量模型</td></tr>
        </table>
        <p class="info">更多模型接入中。需要更高额度?  <a href="#" style="color:#58a6ff">查看付费方案</a></p>
    </div>

    <div class="footer">
        <p><a href="https://github.com/fast1188/free-api-relay">GitHub</a> · MIT License · fast1188</p>
    </div>
</div>

<script>
async function getKey() {
    const btn = document.getElementById('getBtn');
    btn.disabled = true;
    btn.textContent = '生成中...';
    document.getElementById('error').style.display = 'none';

    try {
        const resp = await fetch('/api/key/create');
        const data = await resp.json();
        if (data.api_key) {
            document.getElementById('keyText').textContent = data.api_key;
            document.getElementById('result').style.display = 'block';
            btn.textContent = '再次领取';
            btn.disabled = false;
        } else {
            document.getElementById('error').textContent = data.error || '生成失败,请稍后重试';
            document.getElementById('error').style.display = 'block';
            btn.disabled = false;
            btn.textContent = '免费领取 API Key';
        }
    } catch(e) {
        document.getElementById('error').textContent = '网络错误,请稍后重试';
        document.getElementById('error').style.display = 'block';
        btn.disabled = false;
        btn.textContent = '免费领取 API Key';
    }
}

function copyKey() {
    const text = document.getElementById('keyText').textContent;
    navigator.clipboard.writeText(text).then(() => {
        document.getElementById('copyMsg').style.display = 'inline';
        setTimeout(() => document.getElementById('copyMsg').style.display = 'none', 2000);
    });
}
</script>
</body>
</html>
"""

class FreeKeyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path

        if path == '/' or path == '/index.html':
            self._serve_html()
        elif path == '/api/key/create':
            self._create_key()
        elif path == '/api/stats':
            self._serve_stats()
        elif path == '/health':
            self._json({"status": "ok"})
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def _serve_html(self):
        cleanup_expired()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode('utf-8'))

    def _create_key(self):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        try:
            result = create_free_key(tier="free")
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
        except Exception as e:
            self.wfile.write(json.dumps({"error": str(e)}, ensure_ascii=False).encode('utf-8'))

    def _serve_stats(self):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        stats = get_stats()
        self.wfile.write(json.dumps(stats, ensure_ascii=False).encode('utf-8'))

    def _json(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def log_message(self, format, *args):
        pass  # 静默日志

def run_server(host="0.0.0.0", port=8788):
    print(f"[FreeKey] Web 服务启动 http://{host}:{port}")
    server = HTTPServer((host, port), FreeKeyHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()

if __name__ == "__main__":
    run_server()
