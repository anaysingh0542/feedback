# conftest.py
import pytest
import os
import subprocess
import time
import requests
import signal
import psutil
from pathlib import Path
import threading
import http.server
import socketserver

# Global process references for cleanup
backend_process = None
frontend_server = None
frontend_thread = None

def is_port_in_use(port):
    """Check if a port is already in use"""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0

def kill_process_on_port(port):
    """Kill any existing process running on the specified port"""
    for proc in psutil.process_iter(['pid', 'name', 'connections']):
        try:
            for conn in proc.info['connections'] or []:
                if conn.laddr.port == port:
                    print(f"Killing existing process {proc.info['pid']} on port {port}")
                    proc.kill()
                    proc.wait(timeout=5)
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False

def start_frontend_server():
    """Start a simple HTTP server for frontend files"""
    global frontend_server, frontend_thread

    frontend_port = 8000
    project_root = Path(__file__).parent.parent

    # Check if frontend server is already running
    if is_port_in_use(frontend_port):
        print("✅ Frontend server already running on port 8000")
        return

    try:
        # Change to frontend-reference directory where HTML files are located
        frontend_dir = project_root / "frontend-reference"

        if not frontend_dir.exists():
            print("⚠️ Frontend directory not found, creating minimal frontend")
            frontend_dir = project_root

        class QuietHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, format, *args):
                pass  # Suppress logging

        def run_server():
            global frontend_server
            os.chdir(str(frontend_dir))
            with socketserver.TCPServer(("", frontend_port), QuietHTTPRequestHandler) as httpd:
                frontend_server = httpd
                print(f"🌐 Frontend server started at http://localhost:{frontend_port}")
                httpd.serve_forever()

        frontend_thread = threading.Thread(target=run_server, daemon=True)
        frontend_thread.start()

        # Wait for server to start
        for _ in range(10):
            if is_port_in_use(frontend_port):
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("Frontend server failed to start")

    except Exception as e:
        print(f"❌ Failed to start frontend server: {e}")
        raise

@pytest.fixture(scope="session", autouse=True)
def ensure_servers_running():
    """Ensure both backend and frontend servers are running before tests"""
    global backend_process

    backend_port = 3001
    frontend_port = 8000
    api_url = f"http://localhost:{backend_port}/api/feedback"

    # Start frontend server first
    start_frontend_server()

    # Check if backend is already running
    try:
        response = requests.get(api_url, timeout=5)
        if response.status_code == 200:
            print("✅ Backend already running and responding")
            yield
            return
    except requests.RequestException:
        pass

    print("🚀 Starting backend server...")

    # Kill any existing process on the port
    if is_port_in_use(backend_port):
        kill_process_on_port(backend_port)
        time.sleep(2)  # Give time for port to be freed

    # Get the project root directory (parent of tests directory)
    project_root = Path(__file__).parent.parent

    try:
        # Start backend server
        backend_process = subprocess.Popen(
            ["npm", "run", "start:dev"],
            cwd=str(project_root),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            preexec_fn=os.setsid if os.name != 'nt' else None  # For Unix systems
        )

        # Wait for backend to be ready
        max_attempts = 60  # 60 seconds timeout
        for attempt in range(max_attempts):
            try:
                response = requests.get(api_url, timeout=2)
                if response.status_code == 200:
                    print(f"✅ Backend ready after {attempt + 1} seconds!")
                    break
            except requests.RequestException:
                if attempt == max_attempts - 1:
                    # Get process output for debugging
                    stdout, stderr = backend_process.communicate(timeout=5)
                    print(f"❌ Backend failed to start after {max_attempts} seconds")
                    print(f"STDOUT: {stdout.decode()}")
                    print(f"STDERR: {stderr.decode()}")
                    raise RuntimeError("Backend server failed to start")
                time.sleep(1)

        yield

    finally:
        # Cleanup: Stop both servers
        print("🧹 Cleaning up servers...")

        # Stop backend server
        if backend_process:
            try:
                if os.name == 'nt':  # Windows
                    backend_process.terminate()
                else:  # Unix/Linux/MacOS
                    os.killpg(os.getpgid(backend_process.pid), signal.SIGTERM)

                # Wait for graceful shutdown
                try:
                    backend_process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    print("⚠️ Forcing backend server shutdown...")
                    if os.name == 'nt':
                        backend_process.kill()
                    else:
                        os.killpg(os.getpgid(backend_process.pid), signal.SIGKILL)

                print("✅ Backend server stopped")
            except Exception as e:
                print(f"⚠️ Error stopping backend server: {e}")

        # Stop frontend server
        if frontend_server:
            try:
                frontend_server.shutdown()
                print("✅ Frontend server stopped")
            except Exception as e:
                print(f"⚠️ Error stopping frontend server: {e}")

@pytest.fixture
def api_base_url():
    """Provide the base URL for API endpoints"""
    return "http://localhost:3001"

@pytest.fixture
def frontend_base_url():
    """Provide the base URL for frontend application"""
    return "http://localhost:8000"

# Configure pytest-playwright
@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Configure browser launch arguments"""
    return {
        **browser_type_launch_args,
        "headless": True,  # Set to False for debugging
        "slow_mo": 50,     # Slow down operations for visibility when not headless
    }

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Configure browser context arguments"""
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": True,
    }