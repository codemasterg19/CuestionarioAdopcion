#!/usr/bin/env python3
"""
API Evaluador de Adoptantes para Refugio de Animales - Versión Cloud
Sistema de evaluación basado en reglas + almacenamiento SQLite
100% GRATIS - No requiere APIs externas ni IA
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, EmailStr
from typing import Dict, Optional, List
from enum import Enum
import os
from datetime import datetime
from database import db_manager

app = FastAPI(
    title="Evaluador de Adoptantes API - Cloud Edition",
    description="API con scoring basado en reglas + base de datos SQLite. Ideal para deployment gratuito.",
    version="2.0.0"
)


# ============================================================================
# MODELOS PYDANTIC
# ============================================================================


class TipoVivienda(str, Enum):
    """Tipos de vivienda permitidos"""
    CASA_PROPIA = "Casa propia"
    CASA_ALQUILADA = "Casa alquilada"
    APARTAMENTO_PROPIO = "Apartamento propio"
    APARTAMENTO_ALQUILADO = "Apartamento alquilado"


class HorasSolo(str, Enum):
    """Horas que el animal estará solo"""
    MENOS_4 = "Menos de 4"
    ENTRE_4_8 = "Entre 4 y 8"
    MAS_8 = "Más de 8"


class LugarNoche(str, Enum):
    """Lugar donde dormirá el animal"""
    DENTRO_CASA = "Dentro de casa"
    PATIO_TECHADO = "Patio techado"
    PATIO_EXTERIOR = "Patio exterior"


class RespuestaVeterinario(str, Enum):
    """Respuesta ante emergencia veterinaria"""
    VETERINARIO_INMEDIATO = "Lo llevo al veterinario inmediatamente"
    ESPERAR_MEJORAR = "Espero a ver si mejora"
    REMEDIOS_CASEROS = "Uso remedios caseros"


class RespuestaMudanza(str, Enum):
    """Respuesta ante una mudanza"""
    ME_LO_LLEVO = "Me llevo al animal conmigo"
    LO_DOY_ADOPCION = "Lo doy en adopción"
    LO_DEVUELVO = "Lo devuelvo al refugio"


class Motivacion(str, Enum):
    """Motivación principal para adoptar"""
    COMPANIA = "Compañía"
    SEGURIDAD = "Seguridad/Cuidar casa"
    NINOS = "Para los niños"
    RESCATE = "Rescatar un animal"
    OTRO = "Otro"


class CuestionarioEstructurado(BaseModel):
    """Cuestionario completo normalizado para adopción"""
    
    # Vivienda
    tipo_vivienda: TipoVivienda = Field(..., description="Tipo de vivienda")
    permiso_arriendo: bool = Field(..., description="Si alquila, ¿tiene permiso para mascotas?")
    tiene_patio: bool = Field(..., description="¿Tiene patio o jardín?")
    
    # Convivencia
    hay_ninos: bool = Field(..., description="¿Hay niños en casa?")
    
    # Experiencia con mascotas
    tuvo_mascotas: bool = Field(..., description="¿Ha tenido mascotas antes?")
    vacunas_ok: bool = Field(..., description="¿Mantuvo vacunas al día en mascotas previas?")
    esterilizados_previos: bool = Field(..., description="¿Esterilizó mascotas previas?")
    
    # Cuidado diario
    horas_solo: HorasSolo = Field(..., description="Horas que estará solo el animal")
    lugar_noche: LugarNoche = Field(..., description="Lugar donde dormirá el animal")
    
    # Escenarios críticos
    respuesta_veterinario: RespuestaVeterinario = Field(..., description="Qué haría ante emergencia")
    respuesta_mudanza: RespuestaMudanza = Field(..., description="Qué haría si se muda")
    
    # Compromisos
    acepta_esterilizar: bool = Field(..., description="¿Acepta esterilizar al animal?")
    acepta_seguimiento: bool = Field(..., description="¿Acepta visitas de seguimiento?")
    
    # Motivación y compromiso
    motivacion: Motivacion = Field(..., description="Motivación principal")
    compromiso_tiempo: str = Field(..., description="¿Por cuánto tiempo desea tener al animal?")


class EstadoEvaluacion(str, Enum):
    """Estado final de la evaluación"""
    APROBADO = "aprobado"
    POSIBLE = "posible"
    RECHAZADO = "rechazado"


class ResultadoEvaluacionV2(BaseModel):
    """Resultado de evaluación del cuestionario estructurado"""
    score: int = Field(..., ge=0, le=100, description="Puntuación de 0 a 100")
    estado: EstadoEvaluacion = Field(..., description="Estado: aprobado, posible o rechazado")
    justificacion: str = Field(..., description="Justificación detallada con desglose de puntos")
    recomendacion: str = Field(..., description="Recomendación final para el refugio")
    motivo_rechazo: str | None = Field(None, description="Motivo específico si fue rechazo automático")


class DatosSolicitante(BaseModel):
    """Datos de contacto del solicitante"""
    nombre: str = Field(..., min_length=2, max_length=200, description="Nombre completo")
    email: EmailStr = Field(..., description="Email de contacto")
    telefono: str = Field(..., min_length=7, max_length=20, description="Teléfono de contacto")


class SolicitudCompleta(BaseModel):
    """Solicitud completa: datos del solicitante + cuestionario"""
    solicitante: DatosSolicitante = Field(..., description="Datos de contacto")
    cuestionario: CuestionarioEstructurado = Field(..., description="Respuestas del cuestionario")


class ResultadoConRegistro(ResultadoEvaluacionV2):
    """Resultado de evaluación con ID de registro en base de datos"""
    solicitud_id: int = Field(..., description="ID de la solicitud guardada en base de datos")
    fecha_registro: str = Field(..., description="Fecha y hora del registro")


class SolicitudRegistrada(BaseModel):
    """Solicitud completa registrada en base de datos"""
    id: int
    fecha_solicitud: str
    nombre: str
    email: str
    telefono: str
    cuestionario: Dict
    score: int
    estado: str
    justificacion: str
    recomendacion: str
    motivo_rechazo: Optional[str] = None
    tipo_evaluacion: str


def evaluar_cuestionario_scoring(cuestionario: CuestionarioEstructurado) -> ResultadoEvaluacionV2:
    """
    Evalúa un cuestionario estructurado usando sistema de scoring basado en reglas.
    
    Args:
        cuestionario: Datos del cuestionario normalizado
        
    Returns:
        ResultadoEvaluacionV2 con score, estado, justificación y recomendación
    """
    
    score = 0
    desglose = []
    motivo_rechazo = None
    
    # ========== RECHAZOS AUTOMÁTICOS ==========
    
    if not cuestionario.acepta_esterilizar:
        return ResultadoEvaluacionV2(
            score=0,
            estado=EstadoEvaluacion.RECHAZADO,
            justificacion="❌ RECHAZO AUTOMÁTICO: No acepta esterilizar al animal",
            recomendacion="No continuar con el proceso. La esterilización es obligatoria para prevenir sobrepoblación.",
            motivo_rechazo="No acepta compromiso de esterilización"
        )
    
    if not cuestionario.acepta_seguimiento:
        return ResultadoEvaluacionV2(
            score=0,
            estado=EstadoEvaluacion.RECHAZADO,
            justificacion="❌ RECHAZO AUTOMÁTICO: No acepta visitas de seguimiento",
            recomendacion="No continuar con el proceso. El seguimiento es esencial para garantizar el bienestar del animal.",
            motivo_rechazo="No acepta visitas de seguimiento"
        )
    
    if cuestionario.lugar_noche == LugarNoche.PATIO_EXTERIOR:
        return ResultadoEvaluacionV2(
            score=0,
            estado=EstadoEvaluacion.RECHAZADO,
            justificacion="❌ RECHAZO AUTOMÁTICO: El animal dormiría permanentemente en el exterior",
            recomendacion="No continuar. Los animales necesitan refugio seguro y contacto con la familia.",
            motivo_rechazo="Animal viviría permanentemente en exterior"
        )
    
    if cuestionario.respuesta_mudanza in [RespuestaMudanza.LO_DOY_ADOPCION, RespuestaMudanza.LO_DEVUELVO]:
        return ResultadoEvaluacionV2(
            score=0,
            estado=EstadoEvaluacion.RECHAZADO,
            justificacion=f"❌ RECHAZO AUTOMÁTICO: Indica abandono/devolución ante mudanza ({cuestionario.respuesta_mudanza.value})",
            recomendacion="No continuar. La adopción debe ser un compromiso permanente.",
            motivo_rechazo="No demuestra compromiso permanente con el animal"
        )
    
    # ========== SCORING (si pasa rechazos automáticos) ==========
    
    # Vivienda y espacio (+20 puntos máximo)
    if cuestionario.tiene_patio:
        score += 10
        desglose.append("✓ Tiene patio/jardín: +10 pts")
    else:
        desglose.append("○ No tiene patio: 0 pts")
    
    if cuestionario.tipo_vivienda in [TipoVivienda.CASA_ALQUILADA, TipoVivienda.APARTAMENTO_ALQUILADO]:
        if cuestionario.permiso_arriendo:
            score += 10
            desglose.append("✓ Tiene permiso del arrendador: +10 pts")
        else:
            desglose.append("✗ NO tiene permiso del arrendador: 0 pts (RIESGO)")
    else:
        score += 10
        desglose.append("✓ Vivienda propia: +10 pts")
    
    # Experiencia previa (+20 puntos máximo)
    if cuestionario.tuvo_mascotas:
        score += 10
        desglose.append("✓ Tuvo mascotas antes: +10 pts")
        
        if cuestionario.vacunas_ok:
            score += 5
            desglose.append("✓ Mantuvo vacunas al día: +5 pts")
        else:
            desglose.append("○ No mantuvo vacunas: 0 pts")
        
        if cuestionario.esterilizados_previos:
            score += 5
            desglose.append("✓ Esterilizó mascotas previas: +5 pts")
        else:
            desglose.append("○ No esterilizó previas: 0 pts")
    else:
        desglose.append("○ Sin experiencia previa: 0 pts")
    
    # Respuesta veterinario (+15 puntos)
    if cuestionario.respuesta_veterinario == RespuestaVeterinario.VETERINARIO_INMEDIATO:
        score += 15
        desglose.append("✓ Llevaría inmediatamente al veterinario: +15 pts")
    elif cuestionario.respuesta_veterinario == RespuestaVeterinario.ESPERAR_MEJORAR:
        score += 5
        desglose.append("△ Esperaría a ver si mejora: +5 pts (preocupante)")
    else:
        desglose.append("✗ Usaría remedios caseros: 0 pts (RIESGO)")
    
    # Horas solo (+10 puntos)
    if cuestionario.horas_solo == HorasSolo.MENOS_4:
        score += 10
        desglose.append("✓ Menos de 4 horas solo: +10 pts")
    elif cuestionario.horas_solo == HorasSolo.ENTRE_4_8:
        score += 5
        desglose.append("○ Entre 4-8 horas solo: +5 pts")
    else:
        desglose.append("✗ Más de 8 horas solo: 0 pts")
    
    # Lugar donde dormirá (+5 puntos)
    if cuestionario.lugar_noche == LugarNoche.DENTRO_CASA:
        score += 5
        desglose.append("✓ Dormirá dentro de casa: +5 pts")
    elif cuestionario.lugar_noche == LugarNoche.PATIO_TECHADO:
        score += 2
        desglose.append("△ Dormirá en patio techado: +2 pts")
    
    # Compromiso de por vida (+15 puntos)
    if any(palabra in cuestionario.compromiso_tiempo.lower() for palabra in ["vida", "siempre", "permanente", "toda"]):
        score += 15
        desglose.append("✓ Compromiso de por vida: +15 pts")
    elif any(palabra in cuestionario.compromiso_tiempo.lower() for palabra in ["años", "largo plazo"]):
        score += 10
        desglose.append("○ Compromiso largo plazo: +10 pts")
    else:
        desglose.append("✗ Compromiso incierto: 0 pts")
    
    # Motivación (+10 puntos)
    if cuestionario.motivacion in [Motivacion.COMPANIA, Motivacion.RESCATE]:
        score += 10
        desglose.append(f"✓ Motivación genuina ({cuestionario.motivacion.value}): +10 pts")
    elif cuestionario.motivacion == Motivacion.SEGURIDAD:
        score += 5
        desglose.append("△ Motivación: seguridad: +5 pts")
    else:
        score += 2
        desglose.append(f"○ Motivación: {cuestionario.motivacion.value}: +2 pts")
    
    # ========== DETERMINAR ESTADO ==========
    
    if score >= 60:
        estado = EstadoEvaluacion.APROBADO
        recomendacion = f"✅ APROBADO ({score}/100) - Continuar con el proceso de adopción. Verificar documentación y realizar entrevista personal."
    elif score >= 40:
        estado = EstadoEvaluacion.POSIBLE
        recomendacion = f"⚠️ POSIBLE ({score}/100) - Requiere entrevista detallada. Evaluar caso individualmente antes de decidir."
    else:
        estado = EstadoEvaluacion.RECHAZADO
        recomendacion = f"❌ RECHAZADO ({score}/100) - No cumple con los requisitos mínimos. Agradecer interés."
    
    # Construir justificación completa
    justificacion = f"PUNTUACIÓN TOTAL: {score}/100\n\n"
    justificacion += "DESGLOSE:\n" + "\n".join(desglose)
    
    return ResultadoEvaluacionV2(
        score=score,
        estado=estado,
        justificacion=justificacion,
        recomendacion=recomendacion,
        motivo_rechazo=motivo_rechazo
    )


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """Endpoint raíz con información de la API"""
    return {
        "status": "ok",
        "service": "Evaluador de Adoptantes - Cloud Edition",
        "version": "2.0.0",
        "deployment": "Render.com / Railway.app (Free Tier)",
        "endpoints": {
            " evaluacion": {
                "v2_scoring_sin_guardar": "/evaluar-cuestionario-v2 (POST)",
                "v3_solicitud_completa": "/solicitud (POST) - RECOMENDADO"
            },
            "consultas": {
                "listar_todas": "/solicitudes (GET)",
                "filtrar_por_estado": "/solicitudes?estado=aprobado (GET)",
                "obtener_una": "/solicitudes/{id} (GET)",
                "estadisticas": "/solicitudes/stats/general (GET)"
            },
            "exportar": {
                "csv_para_sheets": "/solicitudes/exportar/csv (GET)"
            }
        },
        "docs": "/docs",
        "base_de_datos": "SQLite local (solicitudes_adopcion.db)",
        "sistema": "Scoring basado en reglas (sin IA ni APIs externas)"
    }


@app.get("/health")
async def health_check():
    """Endpoint de salud para monitoring de Render"""
    return {
        "status": "healthy",
        "sistema": "scoring basado en reglas (no requiere API externa)",
        "database": "SQLite local",
        "version": "2.0.0"
    }


@app.post("/evaluar-cuestionario-v2", response_model=ResultadoEvaluacionV2)
async def evaluar_cuestionario_v2(cuestionario: CuestionarioEstructurado) -> ResultadoEvaluacionV2:
    """
    Evalúa cuestionario estructurado usando sistema de scoring basado en reglas.
    
    Este endpoint NO usa IA, sino reglas de negocio predefinidas:
    - Rechazos automáticos por condiciones críticas
    - Scoring basado en criterios objetivos
    - Clasificación: aprobado (>=60), posible (40-59), rechazado (<40)
    
    Returns:
        ResultadoEvaluacionV2 con score, estado, justificación detallada
    """
    try:
        return evaluar_cuestionario_scoring(cuestionario)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al evaluar cuestionario: {str(e)}"
        )


# ============================================================================
# ENDPOINTS CON ALMACENAMIENTO EN BASE DE DATOS
# ============================================================================

@app.post("/solicitud", response_model=ResultadoConRegistro, status_code=201)
async def registrar_solicitud(solicitud: SolicitudCompleta) -> ResultadoConRegistro:
    """
    Endpoint principal: Evalúa cuestionario Y guarda en base de datos.
    
    Recibe:
    - Datos del solicitante (nombre, email, teléfono)
    - Cuestionario completo normalizado
    
    Devuelve:
    - Resultado de evaluación (score, estado, justificación)
    - ID de la solicitud guardada
    - Fecha de registro
    
    La solicitud se guarda automáticamente en SQLite local.
    """
    try:
        # 1. Evaluar el cuestionario
        resultado = evaluar_cuestionario_scoring(solicitud.cuestionario)
        
        # 2. Guardar en base de datos
        from datetime import datetime
        
        solicitud_id = db_manager.guardar_solicitud(
            nombre=solicitud.solicitante.nombre,
            email=solicitud.solicitante.email,
            telefono=solicitud.solicitante.telefono,
            cuestionario=solicitud.cuestionario.dict(),
            score=resultado.score,
            estado=resultado.estado.value,
            justificacion=resultado.justificacion,
            recomendacion=resultado.recomendacion,
            motivo_rechazo=resultado.motivo_rechazo,
            tipo_evaluacion="v2_scoring"
        )
        
        # 3. Devolver resultado con ID
        return ResultadoConRegistro(
            **resultado.dict(),
            solicitud_id=solicitud_id,
            fecha_registro=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar solicitud: {str(e)}"
        )


@app.get("/solicitudes", response_model=List[SolicitudRegistrada])
async def listar_solicitudes(
    estado: Optional[str] = Query(None, description="Filtrar por estado: aprobado, posible, rechazado"),
    limite: int = Query(100, ge=1, le=1000, description="Máximo de resultados"),
    offset: int = Query(0, ge=0, description="Desplazamiento para paginación")
) -> List[SolicitudRegistrada]:
    """
    Lista todas las solicitudes registradas con filtros opcionales.
    
    Parámetros:
    - estado: Filtrar por "aprobado", "posible" o "rechazado" (opcional)
    - limite: Máximo número de resultados (default: 100)
    - offset: Para paginación (default: 0)
    
    Ejemplos:
    - GET /solicitudes → Todas las solicitudes
    - GET /solicitudes?estado=aprobado → Solo aprobados
    - GET /solicitudes?estado=rechazado&limite=50 → Últimos 50 rechazados
    """
    try:
        solicitudes = db_manager.listar_solicitudes(
            estado=estado,
            limite=limite,
            offset=offset
        )
        return solicitudes
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al listar solicitudes: {str(e)}"
        )


@app.get("/solicitudes/{solicitud_id}", response_model=SolicitudRegistrada)
async def obtener_solicitud(solicitud_id: int) -> SolicitudRegistrada:
    """
    Obtiene una solicitud específica por ID.
    
    Args:
        solicitud_id: ID de la solicitud
    
    Returns:
        Datos completos de la solicitud
    """
    try:
        solicitud = db_manager.obtener_solicitud(solicitud_id)
        if not solicitud:
            raise HTTPException(
                status_code=404,
                detail=f"Solicitud con ID {solicitud_id} no encontrada"
            )
        return solicitud
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener solicitud: {str(e)}"
        )


@app.get("/solicitudes/stats/general")
async def obtener_estadisticas():
    """
    Obtiene estadísticas generales de todas las solicitudes.
    
    Returns:
    - Total de solicitudes
    - Cantidad por estado (aprobado/posible/rechazado)
    - Score promedio general
    - Score promedio por estado
    """
    try:
        stats = db_manager.obtener_estadisticas()
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener estadísticas: {str(e)}"
        )


@app.get("/solicitudes/exportar/csv")
async def exportar_solicitudes_csv():
    """
    Exporta todas las solicitudes a archivo CSV.
    
    Útil para:
    - Importar a Google Sheets
    - Análisis en Excel
    - Backup de datos
    
    Returns:
        Archivo CSV con todas las solicitudes
    """
    try:
        ruta_archivo = db_manager.exportar_a_csv("solicitudes_export.csv")
        return FileResponse(
            path=ruta_archivo,
            filename="solicitudes_adopcion.csv",
            media_type="text/csv"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al exportar CSV: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
