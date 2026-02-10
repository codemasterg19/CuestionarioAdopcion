"""
Sistema de base de datos para almacenar solicitudes de adopción
Usa SQLite para almacenamiento local con posibilidad de exportar a CSV/Google Sheets
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from pathlib import Path


class DatabaseManager:
    """Gestor de base de datos SQLite para solicitudes de adopción"""
    
    def __init__(self, db_path: str = "solicitudes_adopcion.db"):
        """
        Inicializa el gestor de base de datos
        
        Args:
            db_path: Ruta al archivo de base de datos SQLite
        """
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Crea las tablas si no existen"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla principal de solicitudes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS solicitudes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                
                -- Datos del solicitante
                nombre TEXT NOT NULL,
                email TEXT NOT NULL,
                telefono TEXT NOT NULL,
                
                -- Datos del cuestionario (JSON)
                cuestionario_json TEXT NOT NULL,
                
                -- Resultado de evaluación
                score INTEGER NOT NULL,
                estado TEXT NOT NULL,
                justificacion TEXT NOT NULL,
                recomendacion TEXT NOT NULL,
                motivo_rechazo TEXT,
                
                -- Metadata
                tipo_evaluacion TEXT DEFAULT 'v2_scoring'
            )
        """)
        
        # Índices para búsquedas rápidas
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_estado ON solicitudes(estado)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_email ON solicitudes(email)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_fecha ON solicitudes(fecha_solicitud)
        """)
        
        conn.commit()
        conn.close()
    
    def guardar_solicitud(
        self,
        nombre: str,
        email: str,
        telefono: str,
        cuestionario: Dict[str, Any],
        score: int,
        estado: str,
        justificacion: str,
        recomendacion: str,
        motivo_rechazo: Optional[str] = None,
        tipo_evaluacion: str = "v2_scoring"
    ) -> int:
        """
        Guarda una nueva solicitud en la base de datos
        
        Returns:
            ID de la solicitud guardada
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO solicitudes (
                nombre, email, telefono,
                cuestionario_json,
                score, estado, justificacion, recomendacion, motivo_rechazo,
                tipo_evaluacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            nombre, email, telefono,
            json.dumps(cuestionario, ensure_ascii=False),
            score, estado, justificacion, recomendacion, motivo_rechazo,
            tipo_evaluacion
        ))
        
        solicitud_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return solicitud_id
    
    def obtener_solicitud(self, solicitud_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene una solicitud por ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM solicitudes WHERE id = ?", (solicitud_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return self._row_to_dict(row)
        return None
    
    def listar_solicitudes(
        self,
        estado: Optional[str] = None,
        limite: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Lista solicitudes con filtros opcionales
        
        Args:
            estado: Filtrar por estado (aprobado/rechazado/posible)
            limite: Máximo número de resultados
            offset: Desplazamiento para paginación
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if estado:
            cursor.execute("""
                SELECT * FROM solicitudes 
                WHERE estado = ? 
                ORDER BY fecha_solicitud DESC 
                LIMIT ? OFFSET ?
            """, (estado, limite, offset))
        else:
            cursor.execute("""
                SELECT * FROM solicitudes 
                ORDER BY fecha_solicitud DESC 
                LIMIT ? OFFSET ?
            """, (limite, offset))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_dict(row) for row in rows]
    
    def obtener_estadisticas(self) -> Dict[str, Any]:
        """Obtiene estadísticas generales"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total de solicitudes
        cursor.execute("SELECT COUNT(*) FROM solicitudes")
        total = cursor.fetchone()[0]
        
        # Por estado
        cursor.execute("""
            SELECT estado, COUNT(*) as cantidad 
            FROM solicitudes 
            GROUP BY estado
        """)
        por_estado = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Score promedio
        cursor.execute("SELECT AVG(score) FROM solicitudes")
        score_promedio = cursor.fetchone()[0] or 0
        
        # Score promedio por estado
        cursor.execute("""
            SELECT estado, AVG(score) as promedio
            FROM solicitudes 
            GROUP BY estado
        """)
        score_por_estado = {row[0]: round(row[1], 2) for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            "total_solicitudes": total,
            "por_estado": por_estado,
            "score_promedio": round(score_promedio, 2),
            "score_por_estado": score_por_estado
        }
    
    def exportar_a_csv(self, ruta_archivo: str = "solicitudes_export.csv") -> str:
        """
        Exporta todas las solicitudes a CSV para Google Sheets
        
        Returns:
            Ruta del archivo generado
        """
        import csv
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM solicitudes ORDER BY fecha_solicitud DESC")
        rows = cursor.fetchall()
        
        if rows:
            with open(ruta_archivo, 'w', newline='', encoding='utf-8-sig') as f:
                # Obtener nombres de columnas
                headers = rows[0].keys()
                writer = csv.DictWriter(f, fieldnames=headers)
                
                writer.writeheader()
                for row in rows:
                    writer.writerow(dict(row))
        
        conn.close()
        return ruta_archivo
    
    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        """Convierte Row a diccionario y parsea JSON"""
        data = dict(row)
        # Parsear el JSON del cuestionario
        if 'cuestionario_json' in data and data['cuestionario_json']:
            data['cuestionario'] = json.loads(data['cuestionario_json'])
            del data['cuestionario_json']
        return data


# Instancia global del gestor de base de datos
db_manager = DatabaseManager()
