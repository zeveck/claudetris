#!/usr/bin/env python3
"""
Multi-threaded HTTP Server for serving tetris.html on port 1984
Production-ready with proper error handling, logging, and concurrent user support
"""

import http.server
import socketserver
import os
import sys
import logging
import threading
import signal
from pathlib import Path

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        thread_id = threading.current_thread().ident
        logging.info(f"Thread {thread_id} handling request from {self.address_string()}: {self.path}")
        
        if self.path == '/' or self.path == '/tetris.html':
            self.path = '/tetris.html'
        return super().do_GET()
    
    def log_message(self, format, *args):
        thread_id = threading.current_thread().ident
        logging.info(f"Thread {thread_id} - {self.address_string()} - {format % args}")
    
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    """Multi-threaded TCP server that can handle multiple simultaneous connections"""
    daemon_threads = True
    allow_reuse_address = True
    
    def server_bind(self):
        self.socket.setsockopt(socketserver.socket.SOL_SOCKET, socketserver.socket.SO_REUSEADDR, 1)
        super().server_bind()

def setup_logging():
    """Configure logging for production use"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('server.log')
        ]
    )

def signal_handler(signum, frame):
    """Handle graceful shutdown on SIGINT/SIGTERM"""
    logging.info("Received shutdown signal, stopping server...")
    sys.exit(0)

def main():
    PORT = 1984
    HOST = "0.0.0.0"  # Listen on all available interfaces
    
    setup_logging()
    
    # Set up signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    if hasattr(signal, 'SIGTERM'):
        signal.signal(signal.SIGTERM, signal_handler)
    
    # Verify tetris.html exists
    if not Path("tetris.html").exists():
        logging.error("tetris.html not found in current directory")
        sys.exit(1)
    
    server = None
    try:
        server = ThreadedTCPServer((HOST, PORT), CustomHTTPRequestHandler)
        
        logging.info(f"Multi-threaded server starting on http://{HOST}:{PORT}")
        logging.info(f"Serving tetris.html from {os.getcwd()}")
        logging.info(f"Server can now handle multiple concurrent users")
        logging.info("Press Ctrl+C to stop the server")
        
        # Display active thread count periodically
        def log_stats():
            active_threads = threading.active_count()
            logging.info(f"Active threads: {active_threads}")
            threading.Timer(30.0, log_stats).start()
        
        log_stats()
        server.serve_forever()
            
    except KeyboardInterrupt:
        logging.info("Server stopped by user")
    except OSError as e:
        if e.errno == 10048:  # Address already in use on Windows
            logging.error(f"Port {PORT} is already in use")
        elif e.errno == 98:  # Address already in use on Linux
            logging.error(f"Port {PORT} is already in use")
        else:
            logging.error(f"Failed to start server: {e}")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        sys.exit(1)
    finally:
        if server:
            server.server_close()
            logging.info("Server shutdown complete")

if __name__ == "__main__":
    main()