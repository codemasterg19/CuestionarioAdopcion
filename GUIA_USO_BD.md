# 📊 Sistema de Registro de Solicitudes - Guía de Uso

## ✅ ¿Qué se agregó?

Sistema completo de almacenamiento en **base de datos SQLite local** con:
- ✅ Guardar automáticamente cada evaluación
- ✅ Datos de contacto del solicitante (nombre, email, teléfono)
- ✅ Score, estado y justificación completa
- ✅ Consultas con filtros  por estado
- ✅ Estadísticas en tiempo real
- ✅ Exportación a CSV para Google Sheets

---

## 🎯 ENDPOINT PRINCIPAL (Recomendado)

### `POST /solicitud` - Evaluar y Guardar

**URL:** `http://localhost:8000/solicitud`

**Body JSON:**
```json
{
  "solicitante": {
    "nombre": "María García López",
    "email": "maria.garcia@email.com",
    "telefono": "+34 612345678"
  },
  "cuestionario": {
    "tipo_vivienda": "Casa propia",
    "permiso_arriendo": true,
    "tiene_patio": true,
    "hay_ninos": false,
    "tuvo_mascotas": true,
    "vacunas_ok": true,
    "esterilizados_previos": true,
    "horas_solo": "Menos de 4",
    "lugar_noche": "Dentro de casa",
    "respuesta_veterinario": "Lo llevo al veterinario inmediatamente",
    "respuesta_mudanza": "Me llevo al animal conmigo",
    "acepta_esterilizar": true,
    "acepta_seguimiento": true,
    "motivacion": "Rescatar un animal",
    "compromiso_tiempo": "Toda su vida"
  }
}
```

**Respuesta:**
```json
{
  "score": 95,
  "estado": "aprobado",
  "justificacion": "PUNTUACIÓN TOTAL: 95/100\n\nDESGLOSE:\n✓ Tiene patio...",
  "recomendacion": "✅ APROBADO (95/100) - Continuar con el proceso...",
  "motivo_rechazo": null,
  "solicitud_id": 1,
  "fecha_registro": "2026-02-09T20:19:56.499331"
}
```

---

## 📋 ENDPOINTS DE CONSULTA

### 1. Listar todas las solicitudes
```http
GET /solicitudes
GET /solicitudes?estado=aprobado
GET /solicitudes?estado=rechazado
GET /solicitudes?estado=posible
GET /solicitudes?limite=50
```

**Respuesta:**
```json
[
  {
    "id": 1,
    "fecha_solicitud": "2026-02-10 01:19:56",
    "nombre": "María García López",
    "email": "maria.garcia@email.com",
    "telefono": "+34 612345678",
    "cuestionario": { ... },
    "score": 95,
    "estado": "aprobado",
    "justificacion": "...",
    "recomendacion": "...",
    "tipo_evaluacion": "v2_scoring"
  }
]
```

### 2. Obtener una solicitud específica
```http
GET /solicitudes/1
```

### 3. Estadísticas generales
```http
GET /solicitudes/stats/general
```

**Respuesta:**
```json
{
  "total_solicitudes": 10,
  "por_estado": {
    "aprobado": 6,
    "posible": 2,
    "rechazado": 2
  },
  "score_promedio": 72.5,
  "score_por_estado": {
    "aprobado": 85.3,
    "posible": 54.5,
    "rechazado": 15.0
  }
}
```

### 4. Exportar a CSV para Google Sheets
```http
GET /solicitudes/exportar/csv
```

Descarga archivo `solicitudes_adopcion.csv` listo para importar a Google Sheets.

---

## 🔄 INTEGRACIÓN CON N8N

### Nodo HTTP Request

**URL:** `http://localhost:8000/solicitud`  
**Método:** `POST`  
**Content-Type:** `application/json`

**Body:**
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

**Usar respuesta:**
- `{{ $json.solicitud_id }}` - ID de la solicitud guardada
- `{{ $json.score }}` - Puntuación 0-100
- `{{ $json.estado }}` - "aprobado", "posible" o "rechazado"
- `{{ $json.justificacion }}` - Desglose de puntos
- `{{ $json.recomendacion }}` - Decisión final

---

## 📊 EXPORTAR A GOOGLE SHEETS

### Opción 1: Manual (CSV)

1. Llama a `GET /solicitudes/exportar/csv`
2. Descarga `solicitudes_adopcion.csv`
3. En Google Sheets: Archivo → Importar → Subir CSV
4. Listo

### Opción 2: Automática con n8n

**Flujo sugerido:**
```
Google Sheets (trigger nueva fila) 
  → HTTP Request (POST /solicitud)
  → Google Sheets (escribir resultado en la misma fila)
```

**Campos a escribir en Sheets:**
- Columna "solicitud_id": `{{ $json.solicitud_id }}`
- Columna "score": `{{ $json.score }}`
- Columna "estado": `{{ $json.estado }}`
- Columna "justificacion": `{{ $json.justificacion }}`
- Columna "recomendacion": `{{ $json.recomendacion }}`

---

## 📁 ARCHIVOS CREADOS

- `database.py` - Gestor de base de datos SQLite
- `solicitudes_adopcion.db` - Base de datos (se crea automáticamente)
- `ejemplos_solicitudes_completas.json` - Ejemplos de uso
- `solicitudes_export.csv` - Exportación CSV (se genera al exportar)

---

## 🎯 PRÓXIMOS PASOS

1. ✅ API funcionando localmente con almacenamiento
2. ⏭️ Integrar con tu flujo n8n existente
3. ⏭️ (Opcional) Desplegar en cloud para 24/7
4. ⏭️ Configurar sincronización automática con Google Sheets desde n8n

---

## 🛠️ VALORES PERMITIDOS (Enums)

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

## ✅ ESTADO ACTUAL

- ✅ API corriendo en: http://localhost:8000
- ✅ Docs interactivas: http://localhost:8000/docs
- ✅ Base de datos creada: `solicitudes_adopcion.db`
- ✅ 1 solicitud de prueba guardada
- ✅ Sistema listo para integrarse con n8n
