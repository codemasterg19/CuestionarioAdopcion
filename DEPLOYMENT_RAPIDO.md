# 🚀 DEPLOYMENT RÁPIDO - Comandos Esenciales

## ⚡ PASOS RÁPIDOS (10 minutos)

### 1️⃣ Preparar Git (en PowerShell)

```powershell
cd "d:\Proyectos Personales\03-evaluador-adoptantes"

# Inicializar Git
git init
git add .
git commit -m "API Evaluador Adoptantes Cloud"
```

### 2️⃣ Crear Repo en GitHub

1. https://github.com/new
2. Nombre: `evaluador-adoptantes-api`
3. Public o Private
4. NO marcar "Add README"
5. Crear

### 3️⃣ Subir código

```powershell
# REEMPLAZA "TU-USUARIO" con tu usuario de GitHub
git remote add origin https://github.com/TU-USUARIO/evaluador-adoptantes-api.git
git branch -M main
git push -u origin main
```

### 4️⃣ Crear servicio en Render

1. https://render.com/new
2. Conectar con GitHub
3. Seleccionar repo `evaluador-adoptantes-api`
4. Configurar:
   - **Name:** `evaluador-adoptantes`
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements_cloud.txt`
   - **Start Command:** `python main_cloud.py`
   - **Instance Type:** Free
5. **Create Web Service**

### 5️⃣ Esperar deploy (2-3 min)

Verás en logs:
```
==> Your service is live 🎉
```

### 6️⃣ Obtener URL

Tu API estará en:
```
https://evaluador-adoptantes-XXXX.onrender.com
```

### 7️⃣ Verificar

```
https://tu-app.onrender.com/docs
https://tu-app.onrender.com/health
```

### 8️⃣ Usar en n8n

**URL:** `https://tu-app.onrender.com/solicitud`  
**Método:** POST  
**Body:** Ver archivo `DEPLOYMENT_RENDER.md`

---

## 🎯 URL para n8n

```
https://TU-APP.onrender.com/solicitud
```

Reemplaza `TU-APP` con el nombre que te asignó Render.

---

## 📝 Valores permitidos (para mapeo en n8n)

### tipo_vivienda:
- "Casa propia"
- "Casa alquilada"
- "Apartamento propio"
- "Apartamento alquilado"

### horas_solo:
- "Menos de 4"
- "Entre 4 y 8"
- "Más de 8"

### lugar_noche:
- "Dentro de casa"
- "Patio techado"
- "Patio exterior"

### respuesta_veterinario:
- "Lo llevo al veterinario inmediatamente"
- "Espero a ver si mejora"
- "Uso remedios caseros"

### respuesta_mudanza:
- "Me llevo al animal conmigo"
- "Lo doy en adopción"
- "Lo devuelvo al refugio"

### motivacion:
- "Compañía"
- "Seguridad/Cuidar casa"
- "Para los niños"
- "Rescatar un animal"
- "Otro"

---

## ⚠️ IMPORTANTE

Los valores deben coincidir EXACTAMENTE con los de arriba (incluyendo tildes y mayúsculas).

Si en Google Form tienes "Menos de 4", en n8n debe mapear exactamente a "Menos de 4".

---

## ✅ Lista de verificación

Antes de integrar con n8n:

1. [ ] API desplegada en Render
2. [ ] URL de Render copiada
3. [ ] `/health` responde "healthy"
4. [ ] `/docs` funciona
5. [ ] Probado 1 solicitud desde `/docs`
6. [ ] Mapeados valores de Google Form a valores de API

---

## 🆘 Si algo falla

1. Ve a Render Dashboard → tu servicio → **Logs**
2. Busca líneas rojas (errores)
3. Copia el error completo

**Errores comunes:**

- ❌ "Module not found" → Falta archivo, verifica que esté en GitHub
- ❌ "Application failed" → Revisa logs para ver qué falta
- ❌ "Port already in use" → Normal en deploy, Render lo maneja

---

**¿Listo? Empieza con el PASO 1️⃣** 🚀
