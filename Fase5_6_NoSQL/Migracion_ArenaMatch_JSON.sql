USE ArenaMatch;
GO

-- 1. Exportar Usuarios
SELECT 
    UsuarioID AS _id,
    Gamertag AS gamertag,
    Correo AS correo,
    FechaNacimiento AS fecha_nacimiento,
    Rol AS rol,
    Estado AS estado
FROM Seguridad.Usuarios
FOR JSON PATH, ROOT('usuarios');

-- 2. Exportar Equipos con Videojuego y Roster embebidos
SELECT 
    e.EquipoID AS _id,
    e.Nombre AS nombre,
    e.Tag AS tag,
    e.Region AS region,
    e.Estado AS estado,
    v.Nombre AS [videojuego.nombre],
    v.MaxTitulares AS [videojuego.max_titulares],
    v.MaxSuplentes AS [videojuego.max_suplentes],
    (
        SELECT 
            r.UsuarioID AS usuario_id,
            u.Gamertag AS gamertag,
            r.RolEquipo AS rol_equipo,
            r.Activo AS activo
        FROM Competencia.Rosters r
        INNER JOIN Seguridad.Usuarios u ON r.UsuarioID = u.UsuarioID
        WHERE r.EquipoID = e.EquipoID
        FOR JSON PATH
    ) AS roster
FROM Competencia.Equipos e
INNER JOIN Competencia.Videojuegos v ON e.VideojuegoID = v.VideojuegoID
FOR JSON PATH, ROOT('equipos');

-- 3. Exportar Torneos con Inscripciones embebidas
SELECT 
    t.TorneoID AS _id,
    t.Nombre AS nombre,
    v.Nombre AS videojuego,
    t.FechaInicio AS fecha_inicio,
    t.FechaFin AS fecha_fin,
    t.CupoMaximo AS cupo_maximo,
    t.Estado AS estado,
    (
        SELECT 
            i.EquipoID AS equipo_id,
            eq.Nombre AS nombre_equipo,
            eq.Tag AS tag,
            i.FechaInscripcion AS fecha_inscripcion
        FROM Torneos.Inscripciones i
        INNER JOIN Competencia.Equipos eq ON i.EquipoID = eq.EquipoID
        WHERE i.TorneoID = t.TorneoID
        FOR JSON PATH
    ) AS inscripciones
FROM Torneos.Torneos t
INNER JOIN Competencia.Videojuegos v ON t.VideojuegoID = v.VideojuegoID
FOR JSON PATH, ROOT('torneos');

-- 4. Exportar Sanciones
SELECT 
    s.SancionID AS _id,
    s.UsuarioID AS usuario_id,
    u.Gamertag AS gamertag,
    s.TipoSancion AS tipo_sancion,
    s.Motivo AS motivo,
    s.FechaInicio AS fecha_inicio,
    s.FechaFin AS fecha_fin,
    s.Activa AS activa
FROM Competencia.Sanciones s
INNER JOIN Seguridad.Usuarios u ON s.UsuarioID = u.UsuarioID
FOR JSON PATH, ROOT('sanciones');

-- 5. Exportar Partidas base
SELECT 
    p.PartidaID AS _id,
    p.TorneoID AS torneo_id,
    v.Nombre AS videojuego,
    p.Fase AS fase,
    p.EquipoLocalID AS equipo_local_id,
    p.EquipoVisitanteID AS equipo_visitante_id,
    p.Formato AS formato,
    p.MarcadorLocal AS marcador_local,
    p.MarcadorVisitante AS marcador_visitante,
    p.EstadoPartida AS estado_partida
FROM Torneos.Partidas p
INNER JOIN Torneos.Torneos t ON p.TorneoID = t.TorneoID
INNER JOIN Competencia.Videojuegos v ON t.VideojuegoID = v.VideojuegoID
FOR JSON PATH, ROOT('partidas');
GO
