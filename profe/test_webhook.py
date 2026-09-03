# =====================================================================
# PRUEBA DIRECTA DEL WEBHOOK (Apps Script)
# Envía un POST con el NC y muestra la respuesta real del servidor.
# Uso: python profe/test_webhook.py
# =====================================================================
import json
import requests

APPS_SCRIPT_URL = 'https://script.google.com/macros/s/AKfycbzD5k2BVwJ6pHjBgbc3-f1pbV9zrX0AloZfPiCyHSrsRZ7Kfno6ZQOnqzEbTikVlO6lRQ/exec'
WEBHOOK_TOKEN = '43f6f220-fc6e-4972-a69e-a11b54a629ec'

NC_PRUEBA = '25330772'
TAREA_PRUEBA = 'U2_T2_Conceptos_basicos'

payload = {
    'token': WEBHOOK_TOKEN,
    'NC': NC_PRUEBA,
    'tarea': TAREA_PRUEBA,
    'respuestas': [1, 1, 1, 1, 1, 1, 1, 1],
    'pesos': [1, 2, 1, 1, 2, 1, 2, 1],
    'maxPuntos': 2,
    'desdeComputadora': True,   # activa el modo computadora (siguiente día de clase)
}

print('Enviando POST a Apps Script...')
print('   NC:', NC_PRUEBA)
print('   Payload:', json.dumps(payload, ensure_ascii=False))

try:
    r = requests.post(APPS_SCRIPT_URL, json=payload, timeout=30)
    print('\n--- Respuesta HTTP:', r.status_code, '---')
    print('Contenido crudo:', r.text)
    try:
        data = r.json()
        print('\n--- JSON parseado ---')
        print(json.dumps(data, ensure_ascii=False, indent=2))
    except Exception:
        print('\n(No se pudo parsear como JSON)')
except Exception as e:
    print('\n❌ Error de conexión:', e)
