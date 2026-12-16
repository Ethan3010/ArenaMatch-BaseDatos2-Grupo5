import pyodbc
from pymongo import MongoClient
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "arenamatch_grupo5_secret_key_2026"

# ==============================================================================
# CONFIGURACIÓN DE CONEXIÓN A MICROSOFT SQL SERVER
# ==============================================================================
def obtener_driver_sql():
    """Detecta automáticamente el driver ODBC de SQL Server instalado en tu PC."""
    drivers = pyodbc.drivers()
    for candidato in ["ODBC Driver 18 for SQL Server", "ODBC Driver 17 for SQL Server", "SQL Server"]:
        if candidato in drivers:
            return f"{{{candidato}}}"
    return "{ODBC Driver 17 for SQL Server}"


DB_CONFIG = {
    "driver": obtener_driver_sql(),
    "server": "LAPTOP-S774MTPO",
    "database": "ArenaMatch",
    "username": "AppPythonUser",
    "password": "StrongPassword2026*"
}


def obtener_conexion():
    """Establece una conexión segura con la base de datos ArenaMatch."""
    cadena_conexion = (
        f"DRIVER={DB_CONFIG['driver']};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(cadena_conexion, timeout=5)



def formatear_error_sql(error):
    """Convierte excepciones técnicas de SQL Server en alertas claras para el usuario."""
    mensaje = str(error)
    if "UNIQUE KEY" in mensaje or "duplicate key" in mensaje.lower():
        return "Error de duplicidad: Ya existe un registro con ese Nombre o Tag."
    if "REFERENCE constraint" in mensaje:
        return "No se puede eliminar este equipo porque ya tiene inscripciones o partidas asociadas."
    if "50001" in mensaje or "RN-12" in mensaje:
        return "Regla RN-12: El torneo no existe o sus inscripciones ya están cerradas."
    if "50002" in mensaje or "RN-15" in mensaje:
        return "Regla RN-15: El equipo tiene un jugador con sanción vigente y no puede inscribirse."
    if "50003" in mensaje:
        return "Error: La partida seleccionada no existe en el sistema."
    if "Login failed" in mensaje:
        return "Error de inicio de sesión: Activa el 'Modo de autenticación de SQL Server y Windows' en SSMS y reinicia el servicio."
    if "08001" in mensaje or "IM002" in mensaje:
        return f"Error de conexión con SQL Server ({DB_CONFIG['driver']}): {mensaje}"
    return f"Error en base de datos: {mensaje}"


# ==============================================================================
# RUTA PRINCIPAL (READ): LISTAR EQUIPOS Y VIDEOJUEGOS
# ==============================================================================
@app.route("/")
def index():
    """Consulta los equipos registrados y el catálogo de videojuegos para el CRUD."""
    equipos = []
    videojuegos = []
    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT e.EquipoID, e.Nombre, e.Tag, e.VideojuegoID,
                   v.Nombre AS Videojuego, e.Region, e.Estado, e.FechaRegistro
            FROM Competencia.Equipos e
            INNER JOIN Competencia.Videojuegos v ON e.VideojuegoID = v.VideojuegoID
            ORDER BY e.EquipoID DESC;
        """)
        cols_eq = [col[0] for col in cursor.description]
        equipos = [dict(zip(cols_eq, fila)) for fila in cursor.fetchall()]

        cursor.execute("SELECT VideojuegoID, Nombre FROM Competencia.Videojuegos ORDER BY Nombre;")
        cols_vj = [col[0] for col in cursor.description]
        videojuegos = [dict(zip(cols_vj, fila)) for fila in cursor.fetchall()]

    except pyodbc.Error as db_err:
        flash(formatear_error_sql(db_err), "danger")
    finally:
        if conexion:
            conexion.close()

    return render_template("index.html", equipos=equipos, videojuegos=videojuegos)


# ==============================================================================
# OPERACIÓN CREATE: CREAR EQUIPO MEDIANTE PROCEDIMIENTO ALMACENADO
# ==============================================================================
@app.route("/equipos/crear", methods=["POST"])
def crear_equipo():
    """Invoca Competencia.sp_CrearEquipo para registrar un nuevo equipo."""
    nombre = request.form.get("nombre", "").strip()
    tag = request.form.get("tag", "").strip().upper()
    region = request.form.get("region", "").strip()
    conexion = None

    try:
        videojuego_id = int(request.form.get("videojuego_id", 0))
        if not nombre or not tag or not region or videojuego_id <= 0:
            raise ValueError("Todos los campos del equipo son obligatorios.")

        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            "EXEC Competencia.sp_CrearEquipo @Nombre = ?, @Tag = ?, @VideojuegoID = ?, @Region = ?;",
            (nombre, tag, videojuego_id, region)
        )
        conexion.commit()
        flash(f"Equipo '{nombre}' [{tag}] creado exitosamente en SQL Server.", "success")

    except ValueError as val_err:
        flash(str(val_err), "warning")
    except pyodbc.Error as db_err:
        if conexion:
            conexion.rollback()
        flash(formatear_error_sql(db_err), "danger")
    finally:
        if conexion:
            conexion.close()

    return redirect(url_for("index"))


# ==============================================================================
# OPERACIÓN UPDATE: ACTUALIZAR EQUIPO MEDIANTE PROCEDIMIENTO ALMACENADO
# ==============================================================================
@app.route("/equipos/editar/<int:equipo_id>", methods=["POST"])
def editar_equipo(equipo_id):
    """Invoca Competencia.sp_ActualizarEquipo para modificar un equipo existente."""
    nombre = request.form.get("nombre", "").strip()
    tag = request.form.get("tag", "").strip().upper()
    region = request.form.get("region", "").strip()
    estado = request.form.get("estado", "Activo").strip()
    conexion = None

    try:
        videojuego_id = int(request.form.get("videojuego_id", 0))
        if not nombre or not tag or not region:
            raise ValueError("No se permiten campos vacíos al actualizar el equipo.")

        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            EXEC Competencia.sp_ActualizarEquipo
                @EquipoID = ?, @Nombre = ?, @Tag = ?,
                @VideojuegoID = ?, @Region = ?, @Estado = ?;
            """,
            (equipo_id, nombre, tag, videojuego_id, region, estado)
        )
        conexion.commit()
        flash(f"Equipo ID #{equipo_id} actualizado correctamente.", "success")

    except ValueError as val_err:
        flash(str(val_err), "warning")
    except pyodbc.Error as db_err:
        if conexion:
            conexion.rollback()
        flash(formatear_error_sql(db_err), "danger")
    finally:
        if conexion:
            conexion.close()

    return redirect(url_for("index"))


# ==============================================================================
# OPERACIÓN DELETE: ELIMINAR EQUIPO MEDIANTE PROCEDIMIENTO ALMACENADO
# ==============================================================================
@app.route("/equipos/eliminar/<int:equipo_id>", methods=["POST"])
def eliminar_equipo(equipo_id):
    """Invoca Competencia.sp_EliminarEquipo validando integridad referencial."""
    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("EXEC Competencia.sp_EliminarEquipo @EquipoID = ?;", (equipo_id,))
        conexion.commit()
        flash(f"Equipo ID #{equipo_id} eliminado de la base de datos.", "success")

    except pyodbc.Error as db_err:
        if conexion:
            conexion.rollback()
        flash(formatear_error_sql(db_err), "danger")
    finally:
        if conexion:
            conexion.close()

    return redirect(url_for("index"))


# ==============================================================================
# REGLA DE NEGOCIO RN-15: INSCRIPCIÓN DE EQUIPOS A TORNEOS
# ==============================================================================
@app.route("/inscripciones", methods=["GET", "POST"])
def inscripciones():
    """Ejecuta Torneos.sp_InscribirEquipoTorneo validando sanciones activas (RN-15)."""
    conexion = None

    if request.method == "POST":
        try:
            torneo_id = int(request.form.get("torneo_id"))
            equipo_id = int(request.form.get("equipo_id"))

            conexion = obtener_conexion()
            cursor = conexion.cursor()
            cursor.execute(
                "EXEC Torneos.sp_InscribirEquipoTorneo @TorneoID = ?, @EquipoID = ?;",
                (torneo_id, equipo_id)
            )
            conexion.commit()
            flash("Equipo inscrito correctamente en el torneo.", "success")

        except pyodbc.Error as db_err:
            if conexion:
                conexion.rollback()
            flash(formatear_error_sql(db_err), "danger")
        finally:
            if conexion:
                conexion.close()

        return redirect(url_for("inscripciones"))

    torneos = []
    equipos = []
    lista_inscripciones = []
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        cursor.execute("SELECT TorneoID, Nombre, Estado FROM Torneos.Torneos ORDER BY TorneoID;")
        torneos = [dict(zip([c[0] for c in cursor.description], r)) for r in cursor.fetchall()]

        cursor.execute("SELECT EquipoID, Nombre, Tag FROM Competencia.Equipos WHERE Estado = 'Activo';")
        equipos = [dict(zip([c[0] for c in cursor.description], r)) for r in cursor.fetchall()]

        cursor.execute("""
            SELECT i.InscripcionID, t.Nombre AS Torneo, e.Nombre AS Equipo, e.Tag, i.FechaInscripcion
            FROM Torneos.Inscripciones i
            INNER JOIN Torneos.Torneos t ON i.TorneoID = t.TorneoID
            INNER JOIN Competencia.Equipos e ON i.EquipoID = e.EquipoID
            ORDER BY i.InscripcionID DESC;
        """)
        lista_inscripciones = [dict(zip([c[0] for c in cursor.description], r)) for r in cursor.fetchall()]

    except pyodbc.Error as db_err:
        flash(formatear_error_sql(db_err), "danger")
    finally:
        if conexion:
            conexion.close()

    return render_template("inscripciones.html", torneos=torneos, equipos=equipos, inscripciones=lista_inscripciones)


# ==============================================================================
# PARTIDAS, MARCADORES Y BITÁCORA DE AUDITORÍA (TRIGGER)
# ==============================================================================
@app.route("/partidas", methods=["GET", "POST"])
def partidas():
    """Confirma marcadores oficiales y muestra la auditoría generada por el trigger."""
    conexion = None

    if request.method == "POST":
        try:
            partida_id = int(request.form.get("partida_id"))
            marcador_local = int(request.form.get("marcador_local"))
            marcador_visitante = int(request.form.get("marcador_visitante"))

            if marcador_local < 0 or marcador_visitante < 0:
                raise ValueError("Los marcadores no pueden ser negativos.")

            conexion = obtener_conexion()
            cursor = conexion.cursor()
            cursor.execute(
                """
                EXEC Torneos.sp_RegistrarResultadoPartida
                    @PartidaID = ?, @MarcadorLocal = ?, @MarcadorVisitante = ?;
                """,
                (partida_id, marcador_local, marcador_visitante)
            )
            conexion.commit()
            flash(f"Resultado de la partida #{partida_id} confirmado.", "success")

        except ValueError as val_err:
            flash(str(val_err), "warning")
        except pyodbc.Error as db_err:
            if conexion:
                conexion.rollback()
            flash(formatear_error_sql(db_err), "danger")
        finally:
            if conexion:
                conexion.close()

        return redirect(url_for("partidas"))

    lista_partidas = []
    auditoria = []
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT p.PartidaID, t.Nombre AS Torneo, p.Fase,
                   el.Nombre AS Local, ev.Nombre AS Visitante,
                   p.Formato, p.MarcadorLocal, p.MarcadorVisitante, p.EstadoPartida
            FROM Torneos.Partidas p
            INNER JOIN Torneos.Torneos t ON p.TorneoID = t.TorneoID
            INNER JOIN Competencia.Equipos el ON p.EquipoLocalID = el.EquipoID
            INNER JOIN Competencia.Equipos ev ON p.EquipoVisitanteID = ev.EquipoID
            ORDER BY p.PartidaID DESC;
        """)
        lista_partidas = [dict(zip([c[0] for c in cursor.description], r)) for r in cursor.fetchall()]

        cursor.execute("""
            SELECT TOP 15 AuditoriaID, TablaAfectada, Accion, Detalle, UsuarioBD, FechaHora
            FROM Seguridad.Auditoria
            ORDER BY AuditoriaID DESC;
        """)
        auditoria = [dict(zip([c[0] for c in cursor.description], r)) for r in cursor.fetchall()]

    except pyodbc.Error as db_err:
        flash(formatear_error_sql(db_err), "danger")
    finally:
        if conexion:
            conexion.close()

    return render_template("partidas.html", partidas=lista_partidas, auditoria=auditoria)

# ==============================================================================
# COMPONENTE NOSQL (MONGODB): TELEMETRÍA Y RANKING ANALÍTICO (RNN-01 / RNN-02)
# ==============================================================================
def obtener_db_mongo():
    """Conecta con la base documental ArenaMatch_NoSQL en MongoDB."""
    cliente = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
    return cliente["ArenaMatch_NoSQL"]


@app.route("/analitica", methods=["GET", "POST"])
def analitica():
    """Consulta telemetría con $lookup, ranking RNN-02 y registra métricas (RNN-01)."""
    partidas_mongo = []
    ranking_lol = []
    try:
        db_mongo = obtener_db_mongo()

        if request.method == "POST":
            partida_id = int(request.form.get("partida_id"))
            torres_local = int(request.form.get("torres_local", 0))
            torres_visitante = int(request.form.get("torres_visitante", 0))
            dragones_local = int(request.form.get("dragones_local", 0))
            dragones_visitante = int(request.form.get("dragones_visitante", 0))

            partida = db_mongo.partidas.find_one({"_id": partida_id})
            if not partida or partida.get("estado_partida") != "Confirmada":
                flash("Regla RNN-01: Solo se puede registrar telemetría en partidas Confirmadas.", "danger")
            else:
                db_mongo.partidas.update_one(
                    {"_id": partida_id},
                    {"$set": {
                        "telemetria.torres_destruidas": {"local": torres_local, "visitante": torres_visitante},
                        "telemetria.dragones": {"local": dragones_local, "visitante": dragones_visitante}
                    }}
                )
                flash(f"Telemetría actualizada en MongoDB para la partida #{partida_id} (RNN-01).", "success")
            return redirect(url_for("analitica"))

        partidas_mongo = list(db_mongo.partidas.aggregate([
            {"$lookup": {"from": "equipos", "localField": "equipo_local_id", "foreignField": "_id", "as": "local_info"}},
            {"$lookup": {"from": "equipos", "localField": "equipo_visitante_id", "foreignField": "_id", "as": "vis_info"}},
            {"$lookup": {"from": "torneos", "localField": "torneo_id", "foreignField": "_id", "as": "torneo_info"}},
            {"$project": {
                "_id": 1, "videojuego": 1, "fase": 1, "marcador_local": 1, "marcador_visitante": 1,
                "estado_partida": 1, "telemetria": 1,
                "torneo": {"$arrayElemAt": ["$torneo_info.nombre", 0]},
                "equipo_local": {"$arrayElemAt": ["$local_info.nombre", 0]},
                "equipo_visitante": {"$arrayElemAt": ["$vis_info.nombre", 0]}
            }}
        ]))

        ranking_lol = list(db_mongo.partidas.aggregate([
            {"$match": {"videojuego": "League of Legends", "estado_partida": "Confirmada"}},
            {"$unwind": "$telemetria.jugadores"},
            {"$group": {
                "_id": "$telemetria.jugadores.gamertag",
                "kills": {"$sum": "$telemetria.jugadores.kills"},
                "assists": {"$sum": "$telemetria.jugadores.assists"},
                "oro_promedio": {"$avg": "$telemetria.jugadores.oro"}
            }},
            {"$sort": {"kills": -1}}
        ]))

    except Exception as err:
        flash(f"Error de conexión con MongoDB: {err}", "danger")

    return render_template("analitica.html", partidas=partidas_mongo, ranking=ranking_lol)


if __name__ == "__main__":
    app.run(debug=True, port=5000)