import requests
import json

SERVICE_URL = "https://middleware-orchestrator-127184876599.us-central1.run.app"
TEST_ENDPOINT = f"{SERVICE_URL}/process"

payload = {
    "phone_number": "573178113767",
    "message_text": "Hola, necesito ayuda con un contrato."
}

print(f"Enviando petición a: {TEST_ENDPOINT}")
print(f"Payload: {json.dumps(payload, indent=2)}")

try:
    response = requests.post(TEST_ENDPOINT, json=payload, timeout=70)
    print(f"\nStatus Code: {response.status_code}")
    
    if response.status_code == 200:
        print("Respuesta del Middleware:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    else:
        print("Error en la respuesta:")
        print(response.text)

except Exception as e:
    print(f"Error de conexión: {e}")
