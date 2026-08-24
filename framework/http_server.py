#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""framework/http_server.py — 通用 HTTP 服务基座（从具体项目 Handler 提取）

提供：
  - BasicAuthHandler：BaseHTTPRequestHandler 通用子类（Basic Auth 鉴权 / JSON API / 静态页渲染 / 单连接模式）
  - ApiServer：ThreadingHTTPServer 封装
  - 接入方式：继承 BaseApiHandler，在 do_GET/do_POST 中实现业务路由（可参考 tools/ 示例），
    机器人相关 API 由接入方在自己的 Handler 中实现——本文件无任何机器人依赖。
"""
import base64
import json
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler


class BaseApiHandler(BaseHTTPRequestHandler):
    """通用 API Handler 基座。

    子类需提供：
      CREDS = (user, pass) 或 None（None = 不启用鉴权）
      PAGE_RENDERER = func(motion_mode, nav_mode, dev) -> str 或 None（页面渲染器，可选）
    路由由子类在 do_GET / do_POST 中实现，本类只提供通用基础设施。
    """
    # 保持 HTTP/1.0；parse_request 强制单请求连接（HTTP/1.0 keep-alive 下无 Content-Length
    # 的响应会挂起或污染后续响应头——多客户端兼容的稳妥选择）
    protocol_version = "HTTP/1.0"
    CREDS = None                # Basic Auth 凭证 (user, pass)，None=不鉴权
    PAGE_RENDERER = None        # 页面渲染函数（可选）

    def log_message(self, f, *a):
        pass

    def parse_request(self):
        r = super().parse_request()
        self.close_connection = True
        return r

    # ---------- 通用响应 ----------
    def _json(self, code=200):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()

    def _api(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _result(self, ok, msg):
        self._api(200 if ok else 500, {"message": msg} if ok else {"error": msg})

    def _send_bytes(self, data, content_type, filename=None):
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        if filename:
            self.send_header('Content-Disposition', 'attachment; filename="%s"' % filename)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)

    def _send_page(self, page_bytes):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html;charset=utf-8')
        self.send_header('Content-Length', str(len(page_bytes)))
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self.end_headers()
        self.wfile.write(page_bytes)

    def _not_found(self):
        self._json(404)
        self.wfile.write(b'404')

    # ---------- 鉴权 ----------
    def _check_auth(self):
        if not self.CREDS:
            return True
        h = self.headers.get('Authorization', '')
        if not h.startswith('Basic '):
            return False
        try:
            u, p = base64.b64decode(h[6:]).decode('utf-8').split(':', 1)
        except Exception:
            return False
        return (u, p) == self.CREDS

    def _deny_auth(self, realm="API"):
        self.send_response(401)
        self.send_header('WWW-Authenticate', 'Basic realm="%s"' % realm)
        self.send_header('Content-Length', '0')
        self.end_headers()

    # ---------- 默认 GET：页面 + 404 ----------
    def do_GET(self):
        if not self._check_auth():
            self._deny_auth()
            return
        if self.path in ('/', '/index.html') and self.PAGE_RENDERER:
            body = self.PAGE_RENDERER().encode()
            self._send_page(body)
            return
        self._not_found()

    # ---------- 默认 POST：JSON 解析 + 404 ----------
    def do_POST(self):
        if not self._check_auth():
            self._deny_auth()
            return
        try:
            cl = int(self.headers.get('Content-Length', 0) or 0)
            if cl < 0 or cl > 2 * 1024 * 1024:
                self._api(413, {'error': 'request body too large, limit 2MB'})
                return
            data = json.loads(self.rfile.read(cl))
        except Exception as e:
            self._api(400, {"error": str(e)})
            return
        self.handle_json_post(data)   # 子类实现

    def handle_json_post(self, data):
        """子类实现：处理 JSON POST 请求（本类默认 404）"""
        self._not_found()


class ApiServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, addr, handler_cls, queue_size=256):
        super().__init__(addr, handler_cls)
        try:
            self.socket.listen(queue_size)
        except Exception:
            pass

    def serve(self, banner="🚀 API Server"):
        print(banner)
        try:
            self.serve_forever()
        except KeyboardInterrupt:
            import os
            os._exit(0)


# ========== 快速接入示例 ==========
def run_demo():
    """示例：带 Basic Auth 的最小 API 服务"""
    class DemoHandler(BaseApiHandler):
        CREDS = ('admin', 'demo123')

        def do_GET(self):
            if not self._check_auth():
                self._deny_auth()
                return
            if self.path == '/api/hello':
                self._api(200, {"message": "hello from robot-control framework"})
                return
            self._not_found()

        def handle_json_post(self, data):
            if self.path == '/api/echo':
                self._api(200, {"echo": data})
                return
            self._not_found()

    ApiServer(('0.0.0.0', 5000), DemoHandler).serve("🚀 Demo Server http://0.0.0.0:5000")


if __name__ == '__main__':
    run_demo()
