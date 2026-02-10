# Evaluador de Adoptantes - Refugio de Animales

API REST para evaluar automáticamente cuestionarios de adopción usando IA (LangChain + Ollama).

## 🎯 ¿Qué hace?

Recibe las respuestas de un cuestionario de adopción y:
- ✅ Evalúa con IA (gemma3:1b) las respuestas
- ✅ Asigna puntuación de 0-100
- ✅ Determina si aprueba (>= 70 puntos)
- ✅ Genera justificación detallada
- ✅ Da recomendación final

## � Estructura del proyecto

```
03-evaluador-adoptantes/
├── main.py                    # API FastAPI principal
├── requirements.txt           # Dependencias Python
├── .env.example              # Ejemplo de configuración
├── .gitignore               # Archivos a ignorar en git
├── ejemplos_requests.json    # Ejemplos de peticiones
└── README.md                 # Esta documentación
```

## 📋 Instalación y configuración

### 1. Requisitos previos

**Ollama instalado y corriendo:**
```bash
# Descargar desde: https://ollama.com/download

# Verificar instalación
ollama --version

# Descargar modelo
ollama pull gemma3:1b

# Verificar que está instalado
ollama list
```

**Python 3.13+ con entorno virtual:**
```powershell
# Crear entorno virtual (si no existe)
python -m venv venv

# Activar entorno virtual
# Windows:
venv\Scripts\Activate.ps1
# Linux/Mac:
source venv/bin/activate
```

### 2. Instalar dependencias

**Opción A - Desde este directorio:**
```bash
pip install -r requirements.txt
```

**Opción B - Instalación manual:**
```bash
python -m pip install fastapi uvicorn[standard] langchain langchain-core langchain-ollama pydantic python-dotenv
```

### 3. Configuración (opcional)

Copiar archivo de ejemplo y editar si necesitas personalizar:
```bash
cp .env.example .env
```

Editar `.env` para cambiar:
- Modelo de IA a usar
- Puerto del servidor
- Puntuación mínima para aprobar
- Temperatura del modelo

## 🚀 Ejecutar

### Método 1 - Directo con uvicorn:
```powershell
python -m uvicorn main:app --reload
```

### Método 2 - Ejecutar como script Python:
```powershell
python main.py
```

### Método 3 - Con configuración personalizada:
```powershell
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**La API estará disponible en:**
- API: http://127.0.0.1:8000
- Documentación Swagger: http://127.0.0.1:8000/docs
- Documentación ReDoc: http://127.0.0.1:8000/redoc

## 🧪 Probar la API

### 1. Desde el navegador (Swagger UI):

Abre http://127.0.0.1:8000/docs y prueba el endpoint `/evaluar-adoptante`

### 2. Ejemplos incluidos:

Ver archivo `ejemplos_requests.json` con 3 casos de prueba:
- **ejemplo_aprobado**: Candidato ideal (>80 puntos)
- **ejemplo_rechazado**: Candidato no apto (<50 puntos)
- **ejemplo_intermedio**: Caso límite (~70 puntos)

### 3. Desde curl:

```bash
curl -X POST "http://127.0.0.1:8000/evaluar-adoptante" \
  -H "Content-Type: application/json" \
  -d '{
    "tiene_jardin": "Sí, 40m2 con césped",
    "experiencia_previa": "Tuve 2 perros durante 8 años",
    "horas_solo": "4-5 horas máximo",
    "razon_adopcion": "Quiero darle un hogar a un perro rescatado"
  }'
```

### 4. Desde PowerShell:

```powershell
$body = @{
    tiene_jardin = "Sí, tengo jardín grande"
    experiencia_previa = "Tuve 3 perros"
    horas_solo = "2-3 horas"
    razon_adopcion = "Amo los animales y quiero adoptar"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/evaluar-adoptante" `
  -Method Post `
  -Body $body `
  -ContentType "application/json"
```

### 5. Desde Python:

```python
import requests

respuesta = requests.post(
    "http://127.0.0.1:8000/evaluar-adoptante",
    json={
        "tiene_jardin": "Sí, tengo jardín grande",
        "experiencia_previa": "Sí, 3 perros",
        "horas_solo": "2-3 horas",
        "razon_adopcion": "Amo los animales"
    }
)

resultado = respuesta.json()
print(f"Puntuación: {resultado['score']}/100")
print(f"Aprobado: {resultado['aprobado']}")
print(f"Justificación:\n{resultado['justificacion']}")
```

### 6. Verificar salud del servicio:

```bash
curl http://127.0.0.1:8000/health
```

## 📝 Uso desde n8n

### Nodo HTTP Request en n8n:
- **URL**: `http://localhost:8000/evaluar-adoptante`
- **Método**: `POST`
- **Body** (JSON):
  ```json
  {
    "tiene_jardin": "Sí, tengo un jardín de 50m2 con césped",
    "experiencia_previa": "Sí, tuve 2 perros durante 10 años",
    "horas_solo": "Máximo 4 horas, trabajo desde casa",
    "razon_adopcion": "Quiero darle un hogar a un animal que lo necesite"
  }
  ```

### Respuesta:
```json
{
  "score": 85,
  "aprobado": true,
  "justificacion": "- Excelente espacio exterior (25/25)\n- Gran experiencia previa (23/25)\n- Tiempo disponible adecuado (22/25)\n- Motivación genuina (15/25)",
  "recomendacion": "✅ ADOPTANTE APROBADO - Continuar con el proceso de adopción"
}
```

## 🔧 Criterios de evaluación

La IA evalúa según estos criterios (100 puntos totales):

| Criterio | Puntos máximos | Descripción |
|----------|----------------|-------------|
| **Espacio** | 25 | Jardín, patio, espacio adecuado |
| **Experiencia** | 25 | Mascotas previas, conocimiento |
| **Tiempo disponible** | 25 | Horas que estará solo el animal |
| **Motivación** | 25 | Razones genuinas para adoptar |

**Mínimo para aprobar: 70/100**

## 📊 Flujo completo con n8n

```
Google Forms (cuestionario)
    ↓
n8n: Detecta nueva respuesta
    ↓
n8n: Extrae datos del formulario
    ↓
FastAPI: POST /evaluar-adoptante
    ↓ (respuesta con score)
n8n: IF score >= 70
    ├─ TRUE → WhatsApp a mamá + Email a ti
    └─ FALSE → Email de rechazo al solicitante
```

## 🧪 Probar la API

### Desde navegador (Swagger UI):
http://127.0.0.1:8000/docs

### Desde curl:
```bash
curl -X POST "http://127.0.0.1:8000/evaluar-adoptante" \
  -H "Content-Type: application/json" \
  -d '{
    "tiene_jardin": "Sí, 40m2",
    "experiencia_previa": "Tuve un gato 5 años",
    "horas_solo": "6 horas",
    "razon_adopcion": "Para compañía"
  }'
```

### Desde Python:
```python
import requests

respuesta = requests.post(
    "http://127.0.0.1:8000/evaluar-adoptante",
    json={
        "tiene_jardin": "Sí, tengo jardín grande",
        "experiencia_previa": "Sí, 3 perros",
        "horas_solo": "2-3 horas",
        "razon_adopcion": "Amo los animales"
    }
)

resultado = respuesta.json()
print(f"Puntuación: {resultado['score']}/100")
print(f"Aprobado: {resultado['aprobado']}")
print(f"Justificación: {resultado['justificacion']}")
```

## ⚙️ Personalización

### Cambiar el modelo de IA:
Edita `main.py` línea 19:
```python
llm = ChatOllama(model="deepseek-r1:1.5b", temperature=0.3)
```

### Ajustar puntuación mínima:
Edita `main.py` línea 132:
```python
aprobado = score >= 60  # Cambiar de 70 a 60
```

### Modificar criterios:
Edita el `SYSTEM_PROMPT` en `main.py` líneas 24-43

## 📞 Endpoints disponibles

- `GET /` - Información de la API
- `POST /evaluar-adoptante` - Evaluar cuestionario
- `GET /health` - Estado de salud del servicio
- `GET /docs` - Documentación Swagger UI

## 🐛 Solución de problemas

### Error: "model 'gemma3:1b' not found"
```bash
ollama pull gemma3:1b
ollama list  # Verificar que aparece
```

### Error: "Ollama connection refused"
```bash
# Verificar que Ollama está corriendo
ollama list

# Si no funciona, reiniciar Ollama
# Windows: Abrir Ollama desde menú inicio
# Mac/Linux: ollama serve
```

### Error: "ModuleNotFoundError: langchain_ollama"
```bash
# Activar entorno virtual primero
venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate   # Linux/Mac

# Instalar dependencias
pip install -r requirements.txt
```

### Error: "Port 8000 already in use"
```powershell
# Cambiar puerto
python -m uvicorn main:app --port 8001 --reload

# O matar el proceso que usa el puerto 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Error: "No module named 'dotenv'"
```bash
pip install python-dotenv
```

### La IA da respuestas inconsistentes
```python
# Reducir temperatura en main.py línea 19:
llm = ChatOllama(model="gemma3:1b", temperature=0.1)  # Más determinista
```

### Respuestas muy lentas
```python
# Cambiar a un modelo más pequeño
llm = ChatOllama(model="gemma3:1b", temperature=0.3)  # Ya es el más pequeño

# O usar un modelo más rápido si está disponible
# llm = ChatOllama(model="tinyllama", temperature=0.3)
```

## 📦 Despliegue

### Opción 1 - Servidor local (desarrollo)
```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

### Opción 2 - Docker (producción)

Crear `Dockerfile`:
```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Construir y ejecutar:
```bash
docker build -t evaluador-adoptantes .
docker run -p 8000:8000 evaluador-adoptantes
```

### Opción 3 - Render/Railway (cloud gratuito)

1. Crear `Procfile`:
   ```
   web: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

2. Subir a GitHub

3. Conectar con Render o Railway

**Nota:** Necesitarás tener Ollama corriendo en algún servidor accesible o usar API de OpenAI/Anthropic en lugar de Ollama para producción cloud.

## 🔒 Seguridad

### Producción:
- [ ] Agregar autenticación (API keys)
- [ ] Limitar rate limiting
- [ ] Validar y sanitizar inputs
- [ ] Usar HTTPS
- [ ] No exponer errores detallados

### Ejemplo con autenticación:
```python
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = "tu-api-key-secreta"
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key
```

## 📚 Recursos adicionales

- [Documentación FastAPI](https://fastapi.tiangolo.com/)
- [Documentación LangChain](https://python.langchain.com/)
- [Documentación Ollama](https://ollama.com/docs)
- [n8n Documentation](https://docs.n8n.io/)

## 🤝 Contribuir

Si encuentras bugs o mejoras:
1. Documenta el problema
2. Propón una solución
3. Crea un pull request (si aplica)

## 📄 Licencia

Este proyecto es de código abierto para uso en refugios de animales.
