import os
import threading
import time
from datetime import datetime

from flask import Flask, jsonify, render_template
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

app = Flask(__name__)

# =========================
# CONFIG
# =========================
TARGET_URL = "https://casteloporto.com.br/mediafinal/Media/Final/Professor/login.php"

LOGIN_XPATH = "/html/body/div/div[2]/form/div[1]/input"
PASSWORD_XPATH = "/html/body/div/div[2]/form/div[2]/input"
BUTTON_LOGIN_XPATH = "/html/body/div/div[2]/form/center/button"
SUCCESS_BUTTON_XPATH = "/html/body/div/div[2]/form/div[4]/button[1]"

USERNAME = "75267381934"
PASSWORD = "@By18041973"

CHECK_INTERVAL_SECONDS = 60  # verifica a cada 60 segundos

status_data = {
    "status": "Verificando...",
    "online": False,
    "last_check": None,
    "details": ""
}

lock = threading.Lock()


from webdriver_manager.chrome import ChromeDriverManager

def create_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1366,768")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--ignore-certificate-errors")

    # Selenium Manager baixa e usa o driver compatível automaticamente
    driver = webdriver.Chrome(options=chrome_options)
    return driver


def check_media_final():
    driver = None
    try:
        driver = create_driver()
        wait = WebDriverWait(driver, 20)

        driver.get(TARGET_URL)

        login_input = wait.until(
            EC.presence_of_element_located((By.XPATH, LOGIN_XPATH))
        )
        password_input = wait.until(
            EC.presence_of_element_located((By.XPATH, PASSWORD_XPATH))
        )
        login_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, BUTTON_LOGIN_XPATH))
        )

        login_input.clear()
        login_input.send_keys(USERNAME)

        password_input.clear()
        password_input.send_keys(PASSWORD)

        login_button.click()

        # Espera alguns segundos pelo elemento de sucesso
        try:
            wait_success = WebDriverWait(driver, 10)
            wait_success.until(
                EC.presence_of_element_located((By.XPATH, SUCCESS_BUTTON_XPATH))
            )

            return {
                "status": "Média Final OK",
                "online": True,
                "last_check": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                "details": "Login realizado com sucesso e botão de confirmação encontrado."
            }

        except TimeoutException:
            return {
                "status": "Média Final Fora do AR",
                "online": False,
                "last_check": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                "details": "O botão esperado após o login não apareceu."
            }

    except (TimeoutException, NoSuchElementException, WebDriverException) as e:
        return {
            "status": "Média Final Fora do AR",
            "online": False,
            "last_check": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "details": f"Erro durante a verificação: {str(e)}"
        }

    finally:
        if driver:
            driver.quit()


def background_checker():
    global status_data
    while True:
        result = check_media_final()
        with lock:
            status_data = result
        time.sleep(CHECK_INTERVAL_SECONDS)


@app.route("/")
def index():
    with lock:
        data = status_data.copy()
    return render_template("index.html", data=data, target_url=TARGET_URL)


@app.route("/api/status")
def api_status():
    with lock:
        return jsonify(status_data)


if __name__ == "__main__":
    thread = threading.Thread(target=background_checker, daemon=True)
    thread.start()

    app.run(host="0.0.0.0", port=5000, debug=True)
