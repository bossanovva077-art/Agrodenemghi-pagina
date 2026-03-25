import requests
import pandas as pd
import os
import time
import base64
import json

OUTPUT_FOLDER = "imagenes_agrodemeneghi"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

df = pd.read_excel("CLASIFICACION_AGRODEMENEGHI_CON_PROMPTS.xlsx", sheet_name="PROMPTS IMAGEN")

API_KEY = "AIzaSyA-HysURYIjlDKjGSE9aYD1Zzs4zt2CaV0"
MODEL = "gemini-3.1-flash-image-preview"
URL = "https://generativelanguage.googleapis.com/v1beta/models/" + MODEL + ":generateContent?key=" + API_KEY

total = len(df)
descargadas = 0
errores = 0

print("Iniciando generacion de " + str(total) + " imagenes con Gemini " + MODEL + "...")
print("-" * 50)

for i, row in df.iterrows():
    num = int(row["#"])
    filename = str(row["NOMBRE ARCHIVO"])
    prompt = str(row["PROMPT PARA POLLINATIONS.AI"])
    filepath = os.path.join(OUTPUT_FOLDER, filename)

    if os.path.exists(filepath):
        print("[" + str(num) + "/" + str(total) + "] Ya existe: " + filename)
        descargadas += 1
        continue

    print("[" + str(num) + "/" + str(total) + "] Generando: " + filename[:50] + "...")

    try:
        payload = {
            "contents": [{
                "parts": [{"text": prompt[:400]}]
            }],
            "generationConfig": {
                "responseModalities": ["IMAGE", "TEXT"]
            }
        }

        response = requests.post(
            URL,
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=90
        )

        if response.status_code == 200:
            data = response.json()
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            guardado = False
            for part in parts:
                if "inlineData" in part:
                    img_bytes = base64.b64decode(part["inlineData"]["data"])
                    with open(filepath, "wb") as f:
                        f.write(img_bytes)
                    descargadas += 1
                    print("[" + str(num) + "/" + str(total) + "] OK! (" + str(round(len(img_bytes)/1024)) + " KB)")
                    guardado = True
                    break
            if not guardado:
                print("[" + str(num) + "/" + str(total) + "] Sin imagen: " + str(data)[:120])
                errores += 1
        else:
            print("[" + str(num) + "/" + str(total) + "] Error " + str(response.status_code) + ": " + response.text[:150])
            errores += 1

    except Exception as e:
        print("[" + str(num) + "/" + str(total) + "] Error: " + str(e)[:100])
        errores += 1

    time.sleep(4)

print("-" * 50)
print("Generadas: " + str(descargadas) + "/" + str(total))
print("Errores: " + str(errores))
print("Imagenes en: ./" + OUTPUT_FOLDER + "/")
input("Presiona Enter para cerrar...")
