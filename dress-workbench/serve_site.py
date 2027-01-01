"""本机看打好的网站：python3 serve_site.py <_site 文件夹> <端口>。让浏览器每次都来核对，不拿缓存里的旧网页。"""
import sys,http.server,functools
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def end_headers(s): s.send_header("Cache-Control","no-cache"); super().end_headers()
class S(http.server.ThreadingHTTPServer): request_queue_size=128; daemon_threads=True      # 默认只排 5 个连接，网页一次要十几个文件会漏掉
if __name__=="__main__": S(("127.0.0.1",int(sys.argv[2])),functools.partial(H,directory=sys.argv[1])).serve_forever()
