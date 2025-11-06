#!/usr/bin/env python3
import http.server
import socketserver
import os
import webbrowser
import threading
import time

def start_frontend_server():
    os.chdir('public')
    PORT = 3000
    Handler = http.server.SimpleHTTPRequestHandler
    
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"🌐 Frontend server running at http://localhost:{PORT}")
        print(f"📱 Chat interface: http://localhost:{PORT}/html/chat.html")
        
        # Auto-open browser after a short delay
        def open_browser():
            time.sleep(2)
            webbrowser.open(f'http://localhost:{PORT}/html/chat.html')
        
        threading.Thread(target=open_browser, daemon=True).start()
        httpd.serve_forever()

if __name__ == "__main__":
    start_frontend_server()