# 🧠 TP-Link Switch Scraper con MQTT

Este proyecto permite realizar **web scraping** sobre la interfaz web de un **switch TP-Link gestionable**, extrayendo información de monitoreo de puertos y publicándola en un **broker MQTT**.

El script utiliza **Selenium** para automatizar la interfaz web del switch y **paho-mqtt** para publicar los datos en formato JSON.

---

## 🚀 Características

- Login automático al panel web del switch.
- Navegación a la sección **Monitoring**.
- Extracción periódica de la tabla de estado de puertos.
- Conversión de los datos a un **DataFrame de pandas**.
- Publicación de cada puerto en un **topic MQTT independiente**.
- Reconexión automática ante fallos de red o del navegador.
- Totalmente configurable mediante **variables de entorno**.

---

## ⚙️ Requisitos

### Dependencias de Python

```bash
pip install selenium pandas paho-mqtt
```

### Dependencias del sistema

- **Google Chrome o Chromium**
- **Chromedriver** (en `/usr/bin/chromedriver` por defecto)
- Acceso a red hacia el switch TP-Link

> Si usas Docker, todas estas dependencias ya están incluidas en la imagen.

---

## 🧩 Variables de entorno

El script obtiene su configuración desde variables de entorno, lo que permite ejecutarlo fácilmente dentro de un contenedor o add-on.

| Variable | Descripción | Valor por defecto |
|-----------|--------------|------------------|
| `BASE_URL` | URL o IP del switch TP-Link (sin `http://`) | *(obligatoria)* |
| `USERNAME` | Usuario de acceso al panel | *(obligatoria)* |
| `PASSWORD` | Contraseña del panel | *(obligatoria)* |
| `MQTT_BROKER` | Dirección del broker MQTT | *(obligatoria)* |
| `MQTT_PORT` | Puerto del broker MQTT | `1883` |
| `MQTT_BASE_TOPIC` | Topic base para publicación | `casa/switch` |
| `INTERVAL` | Intervalo de actualización (segundos) | `60` |

> ⚠️ Si falta alguna variable esencial (`BASE_URL`, `USERNAME`, `PASSWORD` o `MQTT_BROKER`), el script se detendrá con un mensaje de error.

---

## 🐳 Dockerfile y docker-compose

En el proyecto viene incluido los ficheros necesarios para poder ejecutar el script desde un contenedor docker, montando el contenedor con el dockerfile o automaticamente con todo configurado usando docker-compose (No te olvides de personalizar la configuración)

---

## ▶️ Ejecución con Docker Compose

Para construir y ejecutar el contenedor:

```bash
docker-compose up -d --build
```

Para ver los logs:

```bash
docker logs -f scraper
```

Para detener el contenedor:

```bash
docker-compose down
```

---

## 🔌 Ejemplo de uso

### Ejecución directa

```bash
export BASE_URL="http://192.168.1.X"
export USERNAME="username"
export PASSWORD="password"
export MQTT_BROKER="192.168.1.Y"
python switch_monitor.py
```

---

## 🧾 Publicación en MQTT

Cada puerto se publica como un mensaje JSON en un topic de la forma:

```
<MQTT_BASE_TOPIC>/puerto<N>/datos
```

Ejemplo:
```json
{
  "Port": "Port 1",
  "Status": "Enabled",
  "Link Status": "1000Full",
  "TxGoodPkt": "2306913",
  "TxBadPkt": "0",
  "RxGoodPkt": "2943710",
  "RxBadPkt": "0"
}
```

---

## 🛠️ Personalización

Puedes ajustar el intervalo de actualización (`INTERVAL`) o los topics base (`MQTT_BASE_TOPIC`) para adaptarlo a tu entorno de automatización (por ejemplo, Home Assistant).

También puedes modificar el **selector CSS** de la tabla si tu switch TP-Link tiene una interfaz diferente.

---

## 🧰 Estructura del proyecto

```
tplink_scraper/
│
├── switch_monitor.py       # Script principal
├── README.md               # Este archivo
├── Dockerfile               # Imagen Docker
└── docker-compose.yml       # Configuración del contenedor
```

---

## ⚠️ Aviso

Este script automatiza una interfaz web mediante Selenium.  
Los cambios en la estructura HTML del firmware del switch pueden requerir ajustar los selectores.

No está afiliado oficialmente a TP-Link. Úsese bajo su propia responsabilidad.

---
