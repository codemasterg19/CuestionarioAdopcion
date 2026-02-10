# 🚀 Guía de Deployment en Render.com - PASO A PASO

## ✅ **DEPLOYMENT 100% GRATIS Y EN 10 MINUTOS**

---

## 📋 REQUISITOS PREVIOS

✅ Ya tienes:
- Google Form con cuestionario
- Google Sheet conectado
- n8n con normalización de datos

✅ Necesitas:
- Cuenta de GitHub (gratis)
- Cuenta de Render.com (gratis)

---

## 🎯 PASO 1: PREPARAR CÓDIGO PARA GITHUB (2 min)

### 1.1 Verificar archivos necesarios

Asegúrate de tener estos archivos en tu carpeta:
- ✅ `main_cloud.py` (API principal)
- ✅ `database.py` (gestor de base de datos)
- ✅ `requirements_cloud.txt` (dependencias)
- ✅ `.gitignore` (archivos a ignorar)

### 1.2 Inicializar Git (si no lo has hecho)

```powershell
# Abrir terminal en la carpeta del proyecto
cd "d:\Proyectos Personales\03-evaluador-adoptantes"

# Inicializar Git
git init

# Agregar todos los archivos
git add .

# Commit inicial
git commit -m "Initial commit - Evaluador de Adoptantes API Cloud"
```

---

## 🔗 PASO 2: SUBIR A GITHUB (3 min)

### 2.1 Crear repositorio en GitHub

1. Ve a https://github.com
2. Click en el botón **"+" → New repository**
3. Configuración:
   - **Repository name:** `evaluador-adoptantes-api`
   - **Description:** `API para evaluar solicitudes de adopción - Sistema de scoring automático`
   - **Visibility:** ✅ **Public** (gratis) o Private (también funciona)
   - ❌ NO marques "Add a README"
4. Click **"Create repository"**

### 2.2 Conectar y subir código

Copia los comandos que te muestra GitHub (o usa estos):

```powershell
# Agregar repositorio remoto (REEMPLAZA con tu usuario)
git remote add origin https://github.com/TU-USUARIO/evaluador-adoptantes-api.git

# Cambiar a rama main
git branch -M main

# Subir código
git push -u origin main
```

**¿Te pide autenticación?**  
Usa **Personal Access Token** (GitHub ya no acepta contraseñas):
- Ve a: GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
- Genera uno nuevo con permisos de `repo`
- Úsalo como "contraseña" al hacer push

---

## ☁️ PASO 3: CREAR WEB SERVICE EN RENDER (3 min)

### 3.1 Crear cuenta en Render

1. Ve a https://render.com
2. Click **"Get Started for Free"**
3. Regístrate con tu cuenta de GitHub (más fácil)

### 3.2 Crear nuevo Web Service

1. En el dashboard, click **"New +"**
2. Selecciona **"Web Service"**
3. Click **"Build and deploy from a Git repository"** → Next
4. Conecta tu repositorio GitHub:
   - Si es primera vez: Autoriza a Render a acceder a GitHub
   - Busca tu repositorio: `evaluador-adoptantes-api`
   - Click **"Connect"**

### 3.3 Configurar el servicio

**Configuración importante:**

| Campo | Valor |
|-------|-------|
| **Name** | `evaluador-adoptantes` (o el que prefieras) |
| **Root Directory** | *(dejar vacío)* |
| **Environment** | `Python 3` |
| **Region** | `Oregon (US West)` *(el más cercano gratis)* |
| **Branch** | `main` |
| **Build Command** | `pip install -r requirements_cloud.txt` |
| **Start Command** | `python main_cloud.py` |
| **Instance Type** | ⭐ **Free** |

### 3.4 Variables de entorno (Opcional)

Por ahora NO necesitas variables de entorno porque el sistema NO usa APIs externas.

Click **"Create Web Service"**

---

## ⏳ PASO 4: ESPERAR DEPLOYMENT (2-3 min)

Render comenzará a:
1. ✅ Clonar tu repositorio
2. ✅ Instalar dependencias (`pip install...`)
3. ✅ Iniciar la aplicación

**Verás logs en tiempo real:**
```
==> Cloning from https://github.com/...
==> Installing dependencies...
==> Starting service...
INFO: Started server process
INFO: Waiting for application startup.
INFO: Application startup complete.
```

**Cuando veas:**
```
==> Your service is live 🎉
```

**¡Está listo!**

---

## 🎉 PASO 5: VERIFICAR QUE FUNCIONA (1 min)

### 5.1 Obtener URL de tu API

Render te asignará una URL gratuita:
```
https://evaluador-adoptantes-XXXX.onrender.com
```

*(Lo encuentras en la parte superior del dashboard)*

### 5.2 Probar endpoints

**Opción A: Desde el navegador**
```
https://tu-app.onrender.com/
https://tu-app.onrender.com/docs ← Documentación interactiva
https://tu-app.onrender.com/health
```

**Opción B: Desde PowerShell**
```powershell
# Verificar que está viva
Invoke-RestMethod -Uri "https://tu-app.onrender.com/health"

# Ver documentación
Start-Process "https://tu-app.onrender.com/docs"
```

**Deberías ver:**
```json
{
  "status": "healthy",
  "sistema": "scoring basado en reglas...",
  "database": "SQLite local"
}
```

---

## 🔄 PASO 6: CONECTAR CON N8N (2 min)

### 6.1 Configurar nodo HTTP Request en n8n

**URL del endpoint principal:**
```
https://tu-app.onrender.com/solicitud
```

**Método:** `POST`

**Headers:**
```
Content-Type: application/json
```

**Body (JSON):**
```json
{
  "solicitante": {
    "nombre": "{{ $json.nombre_completo }}",
    "email": "{{ $json.email }}",
    "telefono": "{{ $json.telefono }}"
  },
  "cuestionario": {
    "tipo_vivienda": "{{ $json.tipo_vivienda }}",
    "permiso_arriendo": {{ $json.permiso_arriendo }},
    "tiene_patio": {{ $json.tiene_patio }},
    "hay_ninos": {{ $json.hay_ninos }},
    "tuvo_mascotas": {{ $json.tuvo_mascotas }},
    "vacunas_ok": {{ $json.vacunas_ok }},
    "esterilizados_previos": {{ $json.esterilizados_previos }},
    "horas_solo": "{{ $json.horas_solo }}",
    "lugar_noche": "{{ $json.lugar_noche }}",
    "respuesta_veterinario": "{{ $json.respuesta_veterinario }}",
    "respuesta_mudanza": "{{ $json.respuesta_mudanza }}",
    "acepta_esterilizar": {{ $json.acepta_esterilizar }},
    "acepta_seguimiento": {{ $json.acepta_seguimiento }},
    "motivacion": "{{ $json.motivacion }}",
    "compromiso_tiempo": "{{ $json.compromiso_tiempo }}"
  }
}
```

### 6.2 Procesar respuesta

La API te devolverá:
```json
{
  "score": 85,
  "estado": "aprobado",
  "justificacion": "PUNTUACIÓN TOTAL: 85/100...",
  "recomendacion": "✅ APROBADO (85/100)...",
  "solicitud_id": 1,
  "fecha_registro": "2026-02-09T..."
}
```

**Campos para escribir en Google Sheets:**
- `{{ $json.solicitud_id }}` → ID de la solicitud
- `{{ $json.score }}` → Puntuación (0-100)
- `{{ $json.estado }}` → "aprobado", "posible" o "rechazado"
- `{{ $json.justificacion }}` → Desglose completo
- `{{ $json.recomendacion }}` → Decisión final

---

## ⚠️ IMPORTANTE: COMPORTAMIENTO DEL PLAN GRATUITO

### ¿Qué pasa con el plan gratis de Render?

**✅ Ventajas:**
- Completamente gratis forever
- 750 horas/mes (= 24/7)
- HTTPS automático
- Logs en tiempo real

**⚠️ Limitación:**
- Se "duerme" después de **15 minutos de inactividad**
- Al despertar tarda **~30-60 segundos**

**Solución:**
Si necesitas respuesta instantánea, tienes 2 opciones:
1. **Ping automático:** Un workflow de n8n que haga ping cada 14 minutos
2. **Upgrade a plan paid:** $7/mes sin sleep

Para 99% de casos, el plan gratis funciona perfecto.

---

## 🔧 TROUBLESHOOTING

### ❌ Error: "Application failed to start"

**Solución:**
Verifica en los logs de Render:
- Que `requirements_cloud.txt` se instaló correctamente
- Que `main_cloud.py` existe
- Que NO haya errores de sintaxis

### ❌ Error: "ModuleNotFoundError: No module named 'database'"

**Solución:**
Asegúrate de que `database.py` está en GitHub:
```powershell
git add database.py
git commit -m "Add database module"
git push
```
Render re-deployará automáticamente.

### ❌ La API funciona pero no guarda datos

**Causa:** SQLite se resetea en cada deploy (por limitación de Render Free Tier)

**Solución:** 
Los datos se mantienen mientras la App esté corriendo, pero se pierden en:
- Cada nuevo deploy
- Cada reinicio del servicio

Para persistencia permanente, exporta a CSV frecuentemente:
```
GET https://tu-app.onrender.com/solicitudes/exportar/csv
```

---

## 🎯 SIGUIENTES PASOS

### ✅ Ya tienes:
1. ✅ API corriendo 24/7 en la nube (gratis)
2. ✅ Google Form + Sheets
3. ✅ n8n con normalización

### 🚀 Conectar todo:

**Flujo final en n8n:**
```
Google Sheets Trigger (nueva fila)
  ↓
Set (normalizar datos)
  ↓
HTTP Request (POST a Render)
  ↓
Google Sheets (escribir resultado)
  ↓
IF (aprobar/rechazar)
  ↓
Gmail (enviar notificación)
```

---

## 📊 MONITOREO

**Dashboard de Render:**
- **Logs:** Ver requests en tiempo real
- **Metrics:** CPU, memoria, requests/segundo
- **Events:** Deploys, errores, reinicicios

**Endpoints útiles:**
```
GET /health → Estado del servicio
GET /solicitudes/stats/general → Estadísticas
GET /solicitudes?estado=aprobado → Filtrar por estado
```

---

## 💰 COSTOS

**100% GRATIS:**
- Render Free Tier: $0/mes
- GitHub: $0/mes  
- n8n.cloud Free: $0/mes (2500 ejecuciones/mes)
- Google Forms/Sheets: $0/mes

**TOTAL: $0/mes 🎉**

---

## 🆘 SOPORTE

**¿Problemas al deployar?**
- Logs de Render: Click en "Logs" en el dashboard
- Email de Render: Te avisarán si hay problemas

**¿Necesitas ayuda?**
Pega el error de los logs y te ayudo a solucionarlo.

---

## ✅ CHECKLIST FINAL

Antes de conectar con n8n, verifica:

- [ ] API corriendo en Render: `https://tu-app.onrender.com`
- [ ] Endpoint `/health` responde "healthy"
- [ ] Endpoint `/docs` muestra documentación
- [ ] Endpoint `/` muestra info de la API
- [ ] Probaste POST a `/solicitud` desde `/docs`

**¡Todo listo para conectar con n8n!** 🚀
