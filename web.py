import time
from datetime import datetime
from ftplib import FTP

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


TARGET_URL = "https://casteloporto.com.br/mediafinal/Media/Final/Professor/login.php"

LOGIN_XPATH = "/html/body/div/div[2]/form/div[1]/input"
PASSWORD_XPATH = "/html/body/div/div[2]/form/div[2]/input"
BUTTON_LOGIN_XPATH = "/html/body/div/div[2]/form/center/button"
SUCCESS_BUTTON_XPATH = "/html/body/div/div[2]/form/div[4]/button[1]"

USERNAME = "75267381934"
PASSWORD = "@By18041973"

CHECK_INTERVAL_SECONDS = 60

FTP_HOST = "ftp.escoladominos.com.br"
FTP_USER = "u516264506.dommf"
FTP_PASS = "@Dommf8246"
FTP_REMOTE_FILE = "index.html"

ACCESS_BUTTON_URL = TARGET_URL


def create_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.binary_location = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1366,768")
    chrome_options.add_argument("--remote-allow-origins=*")
    chrome_options.add_argument("--log-level=3")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-logging"])

    return webdriver.Chrome(options=chrome_options)


def check_media_final():
    driver = None
    try:
        driver = create_driver()
        wait = WebDriverWait(driver, 20)

        driver.get(TARGET_URL)

        login_input = wait.until(EC.presence_of_element_located((By.XPATH, LOGIN_XPATH)))
        password_input = wait.until(EC.presence_of_element_located((By.XPATH, PASSWORD_XPATH)))
        login_button = wait.until(EC.element_to_be_clickable((By.XPATH, BUTTON_LOGIN_XPATH)))

        login_input.clear()
        login_input.send_keys(USERNAME)

        password_input.clear()
        password_input.send_keys(PASSWORD)

        login_button.click()

        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, SUCCESS_BUTTON_XPATH))
            )
            return True, "Login realizado com sucesso."
        except TimeoutException:
            return False, "O botão esperado após o login não apareceu."

    except (TimeoutException, NoSuchElementException, WebDriverException) as e:
        return False, f"Erro durante a verificação: {e}"

    finally:
        if driver:
            driver.quit()


def build_html(is_online, details):
    status_text = "Média Final OK" if is_online else "Média Final Fora do AR"
    status_class = "online" if is_online else "offline"
    now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
    <meta http-equiv="Pragma" content="no-cache">
    <meta http-equiv="Expires" content="0">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Status Média Final</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #0f172a, #1e293b);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #fff;
        }}
        .container {{ width: 100%; max-width: 600px; padding: 20px; }}
        .card {{
            background: rgba(255,255,255,0.08);
            border-radius: 20px;
            padding: 32px;
            box-shadow: 0 12px 30px rgba(0,0,0,0.25);
            text-align: center;
        }}
        h1 {{ font-size: 2rem; margin-bottom: 24px; }}
        .status-box {{
            padding: 18px;
            border-radius: 14px;
            font-size: 1.4rem;
            font-weight: bold;
            margin-bottom: 18px;
        }}
        .online {{
            background: rgba(34, 197, 94, 0.18);
            border: 1px solid rgba(34, 197, 94, 0.5);
            color: #86efac;
        }}
        .offline {{
            background: rgba(239, 68, 68, 0.18);
            border: 1px solid rgba(239, 68, 68, 0.5);
            color: #fca5a5;
        }}
        .details {{ margin-bottom: 12px; line-height: 1.5; }}
        .last-check {{ margin-bottom: 24px; color: #cbd5e1; }}
        .access-button {{
            display: inline-block;
            padding: 14px 24px;
            border-radius: 12px;
            background: #2563eb;
            color: white;
            text-decoration: none;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <h1>Status do Sistema</h1>
            <div class="status-box {status_class}">{status_text}</div>
            <p hidden class="details">{details}</p>
            <p class="last-check">Última verificação: <strong>{now}</strong></p>
            <a class="access-button" href="{ACCESS_BUTTON_URL}" target="_blank">Acessar Média Final</a>
        </div>
    </div>
</body>
</html>"""


def upload_via_ftp(content):
    local_file = "index.html"

    with open(local_file, "w", encoding="utf-8") as f:
        f.write(content)

    ftp = FTP(FTP_HOST)
    ftp.login(FTP_USER, FTP_PASS)

    print("Pasta atual FTP:", ftp.pwd())
    print("Conteúdo inicial:", ftp.nlst())

    # Essa conta FTP já entra direto na pasta mfcheck
    with open(local_file, "rb") as f:
        ftp.storbinary(f"STOR {FTP_REMOTE_FILE}", f)

    ftp.quit()


def main():
    while True:
        is_online, details = check_media_final()
        html = build_html(is_online, details)

        try:
            upload_via_ftp(html)
            print(f"[OK] Página enviada em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        except Exception as e:
            print(f"[ERRO FTP] {e}")

        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
