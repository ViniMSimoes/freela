import subprocess
import time
import os

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE_DIR = r"C:\Users\06165\Desktop\FreeLA"
OUTPUT_DIR = os.path.join(BASE_DIR, "docs", "img")
TEMP_DB = os.path.join(BASE_DIR, "freela_screenshots_temp.db")
PORT = 3055

if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)

env = os.environ.copy()
env["PORT"] = str(PORT)
env["DB_PATH"] = TEMP_DB

node_proc = subprocess.Popen(["node", "src/server.js"], cwd=BASE_DIR, env=env)
time.sleep(2.5)

tabs = [
    ("print_landing.png", f"http://localhost:{PORT}"),
    ("print_overview.png", f"http://localhost:{PORT}#overview"),
    ("print_mural.png", f"http://localhost:{PORT}#mural"),
    ("print_escrow.png", f"http://localhost:{PORT}#escrow"),
    ("print_carteira.png", f"http://localhost:{PORT}#carteira"),
    ("print_notificacoes.png", f"http://localhost:{PORT}#notificacoes"),
    ("print_prestadores.png", f"http://localhost:{PORT}#prestadores"),
    ("print_admin.png", f"http://localhost:{PORT}#admin")
]

try:
    for filename, url in tabs:
        out_file = os.path.join(OUTPUT_DIR, filename)
        subprocess.run([
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--virtual-time-budget=3500",
            "--window-size=1366,860",
            f"--screenshot={out_file}",
            url
        ], check=True)
        print(f"✓ Screenshot atualizado: {filename}")
finally:
    node_proc.terminate()
    node_proc.wait()
    for suffix in ["", "-wal", "-shm"]:
        p = TEMP_DB + suffix
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass
