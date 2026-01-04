import time
import os
import sys
import pandas as pd
import paho.mqtt.client as mqtt
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
# --- Configuración desde el addon ---
BASE_URL = os.getenv("BASE_URL", "")
USERNAME = os.getenv("USERNAME", "")
PASSWORD = os.getenv("PASSWORD", "")
MQTT_BROKER = os.getenv("MQTT_BROKER", "")
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_BASE_TOPIC = os.getenv("MQTT_BASE_TOPIC", "casa/switch")
INTERVAL = int(os.getenv("INTERVAL", 60))

# --- Comprobar configuración esencial ---
required_fields = {
    "BASE_URL": BASE_URL,
    "USERNAME": USERNAME,
    "PASSWORD": PASSWORD,
    "MQTT_BROKER": MQTT_BROKER
}

missing = [k for k, v in required_fields.items() if not v]
if missing:
    print(f"[ERROR] El addon no puede iniciar. Faltan los siguientes campos de configuración: {missing}")
    print("Por favor, complete la configuración antes de iniciar.")
    sys.exit(1)

# --- Funciones Selenium ---
def iniciar_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def login(driver):
    try:
        driver.get(BASE_URL)
        time.sleep(1)
        driver.find_element(By.NAME, "username").send_keys(USERNAME)
        driver.find_element(By.NAME, "password").send_keys(PASSWORD)
        driver.find_element(By.NAME, "logon").click()
        time.sleep(2)
        print("[OK] Login realizado")
    except Exception as e:
        print(f"[ERROR Selenium] {e}. Intentando logout y re-login...")
        driver.switch_to.default_content()
        driver.switch_to.frame("bottomLeftFrame")
        driver.find_element(By.LINK_TEXT, "Logout").click()
        time.sleep(2)
        login(driver)

def click_monitoring(driver):
    driver.switch_to.default_content()
    driver.switch_to.frame("bottomLeftFrame")
    driver.find_element(By.LINK_TEXT, "Monitoring").click()
    time.sleep(1)

# --- Función principal de scraping ---
def scrape(driver, client):
    try:
        driver.switch_to.default_content()
        driver.switch_to.frame("mainFrame")

        # Refresh si no es la primera ejecución
        if getattr(scrape, "first_run", True):
            scrape.first_run = False
        else:
            driver.find_element(By.NAME, "refresh").click()
            time.sleep(1)

        tabla = driver.find_element(By.CSS_SELECTOR, "table.BORDER")
        filas = tabla.find_elements(By.TAG_NAME, "tr")

        # Extraer datos con pandas
        data = []
        encabezados = [th.text for th in filas[0].find_elements(By.TAG_NAME, "td")]
        for fila in filas[1:]:
            celdas = fila.find_elements(By.TAG_NAME, "td")
            data.append([c.text for c in celdas])

        df = pd.DataFrame(data, columns=encabezados)

        # Publicar cada fila en MQTT
        for _, row in df.iterrows():
            puerto = row['Port'].split()[-1]
            topic = f"{MQTT_BASE_TOPIC}/puerto{puerto}/datos"
            payload = row.to_json()
            try:
                client.publish(topic, payload)
                print(f"[MQTT] {topic}: {payload}")
            except Exception as e:
                print(f"[ERROR MQTT] {e}")

    except Exception as e:
        print(f"[ERROR Selenium] {e}")
        # Reconexión automática
        driver.quit()
        time.sleep(5)
        driver = iniciar_driver()
        login(driver)
        click_monitoring(driver)

# --- Inicializar MQTT con reconexión ---
def mqtt_init():
    while True:
        try:
            client = mqtt.Client()
            client.connect(MQTT_BROKER, MQTT_PORT)
            print("[OK] Conectado al broker MQTT")
            return client
        except Exception as e:
            print(f"[ERROR MQTT] {e}. Reintentando en 5s...")
            time.sleep(5)

# --- Main loop ---
def main():
    driver = iniciar_driver()
    login(driver)
    click_monitoring(driver)
    client = mqtt_init()

    while True:
        scrape(driver, client)
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
