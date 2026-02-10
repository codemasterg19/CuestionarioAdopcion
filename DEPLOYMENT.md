# Guía de Deployment Cloud - Evaluador de Adoptantes

Esta guía te explica cómo desplegar la API para que funcione 24/7 sin tu computadora.

## 🆓 Opción 1: Render.com (RECOMENDADO - Gratis)

### Ventajas:
- ✅ **Completamente GRATIS** (750 horas/mes = 24/7)
- ✅ Fácil de configurar (5 minutos)
- ✅ HTTPS automático
- ✅ Dominio incluido
- ✅ Logs en tiempo real

### Desventajas:
- ⚠️ Se "duerme" después de 15 min sin uso (despierta en ~30s)
- ⚠️ 512MB RAM (suficiente para esto)

### Pasos para desplegar en Render:

#### 1. Obtener API Key de Google Gemini (GRATIS)

```
1. Ve a https://aistudio.google.com/apikey
2. Click "Create API Key"
3. Copia la clave (empieza con AIza...)
```

**Límites gratuitos:** 15 requests/minuto, 1500/día (más que suficiente)

#### 2. Subir código a GitHub

```bash
# Crear repositorio en GitHub
# Ir a github.com → New repository → crear repo

# En tu terminal:
cd 03-evaluador-adoptantes

# Inicializar git (si no está)
git init
git add .
git commit -m "Initial commit"

# Conectar con GitHub
git remote add origin https://github.com/tu-usuario/evaluador-adoptantes.git
git branch -M main
git push -u origin main
```

#### 3. Configurar en Render

```
1. Ve a https://render.com (crear cuenta gratis)
2. Click "New +" → "Web Service"
3. Conecta tu repositorio de GitHub
4. Configuración:
   - Name: evaluador-adoptantes
   - Environment: Python 3
   - Build Command: pip install -r requirements_cloud.txt
   - Start Command: python main_cloud.py
   - Plan: Free

5. Variables de entorno:
   - GOOGLE_API_KEY = tu-api-key-de-google

6. Click "Create Web Service"
```

#### 4. ¡Listo! Tu API estará en:
```
https://evaluador-adoptantes.onrender.com
```

---

## 🚀 Opción 2: Railway.app (Gratis con límites)

### Ventajas:
- ✅ $5 crédito mensual gratis
- ✅ NO se duerme
- ✅ Más recursos que Render
- ✅ Fácil configuración

### Pasos:

```
1. Ve a https://railway.app
2. Conecta con GitHub
3. "New Project" → "Deploy from GitHub repo"
4. Selecciona tu repo
5. Railway detecta Python automáticamente
6. Agregar variable de entorno: GOOGLE_API_KEY
7. Deploy!
```

Costo: ~$3-4/mes (te alcanza con los $5 gratis)

---

## 💰 Opción 3: Fly.io (Gratis 3 máquinas)

### Ventajas:
- ✅ Gratis hasta 3 máquinas pequeñas
- ✅ NO se duerme
- ✅ Deploy global (elige región cerca de ti)

### Pasos:

```bash
# Instalar CLI
# Windows (PowerShell):
iwr https://fly.io/install.ps1 -useb | iex

# Autenticar
fly auth login

# Deploy (desde carpeta del proyecto)
cd 03-evaluador-adoptantes
fly launch

# Configurar variable de entorno
fly secrets set GOOGLE_API_KEY=tu-api-key
```

---

## 🔧 Opción 4: PythonAnywhere (Gratis limitado)

### Ventajas:
- ✅ Plan gratuito permanente
- ✅ Python especializado

### Desventajas:
- ⚠️ Solo para desarrollo/pruebas
- ⚠️ CPU limitado

---

## 📊 Comparación de opciones:

| Servicio | Costo | Siempre activo | Límites | Recomendación |
|----------|-------|----------------|---------|---------------|
| **Render** | Gratis | No* | 15 min inactividad | ⭐ Mejor para empezar |
| **Railway** | $3-4/mes | Sí | $5 crédito/mes | ⭐⭐ Mejor relación precio/calidad |
| **Fly.io** | Gratis | Sí | 3 máquinas | ⭐⭐ Bueno para producción |
| **PythonAnywhere** | Gratis | Sí | CPU bajo | Solo desarrollo |

*Se puede mantener activo con un "ping" cada 10 minutos desde n8n

---

## 🎯 Mi recomendación según tu caso:

### **Si usas n8n regularmente (varios usuarios por día):**
→ **Render.com** (gratis) será suficiente porque n8n lo mantendrá despierto

### **Si quieres 100% confiable sin dormirse:**
→ **Railway.app** ($3-4/mes) es muy económico y siempre activo

### **Si es solo para probar/aprender:**
→ **Render.com** gratis es perfecto

---

## 🔌 Integración con n8n

Una vez desplegado, en tu workflow de n8n cambia la URL:

**Antes (local):**
```
http://localhost:8000/evaluar-adoptante
```

**Después (cloud):**
```
https://tu-app.onrender.com/evaluar-adoptante
```

---

## 🛡️ Mantener Render activo (evitar que se duerma)

Agrega un nodo en n8n que haga ping cada 10 minutos:

```
Cron: */10 * * * * (cada 10 minutos)
  ↓
HTTP Request: GET https://tu-app.onrender.com/health
```

Esto mantiene la app despierta 24/7 en el plan gratuito.

---

## ⚠️ Nota sobre costos:

- **Google Gemini API:** GRATIS hasta 1500 requests/día
- **Render/Railway:** GRATIS o $3-4/mes
- **Total:** $0-4/mes (mucho menos que mantener tu PC 24/7 prendida)

---

## 📞 URLs importantes:

- Render: https://render.com
- Railway: https://railway.app
- Fly.io: https://fly.io
- Google AI Studio (API Key): https://aistudio.google.com/apikey

---

¿Necesitas ayuda con algún paso específico del deployment?
