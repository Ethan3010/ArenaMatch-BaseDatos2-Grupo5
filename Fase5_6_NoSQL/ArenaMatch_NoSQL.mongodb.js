// ============================================================================
// PROYECTO INTEGRADOR: ARENA-MATCH (FASE 5-6: COMPONENTE NOSQL)
// SCRIPT DE CREACIÓN DE COLECCIONES, VALIDACIÓN, CRUD, AGREGACIONES E ÍNDICES
// ============================================================================
use('ArenaMatch_NoSQL');

// Reinicio limpio de colecciones para ejecución idempotente
db.usuarios.drop();
db.equipos.drop();
db.torneos.drop();
db.partidas.drop();
db.sanciones.drop();

// ----------------------------------------------------------------------------
// 1. CREACIÓN DE COLECCIONES CON REGLAS DE VALIDACIÓN ($jsonSchema - RNN-01)
// ----------------------------------------------------------------------------
db.createCollection('usuarios', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['_id', 'gamertag', 'correo', 'rol', 'estado'],
      properties: {
        _id: { bsonType: 'int' },
        gamertag: { bsonType: 'string' },
        correo: { bsonType: 'string' },
        rol: { enum: ['Administrador', 'Jugador', 'Arbitro'] },
        estado: { enum: ['Activa', 'Suspendida', 'Inactiva'] }
      }
    }
  }
});

db.createCollection('partidas', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['_id', 'torneo_id', 'videojuego', 'equipo_local_id', 'equipo_visitante_id', 'estado_partida'],
      properties: {
        _id: { bsonType: 'int' },
        videojuego: { enum: ['League of Legends', 'Valorant', 'EA Sports FC'] },
        estado_partida: { enum: ['Programada', 'Confirmada'] },
        telemetria: {
          bsonType: 'object',
          description: 'Métricas polimórficas exclusivas de partidas confirmadas (RNN-01)'
        }
      }
    }
  }
});

// ----------------------------------------------------------------------------
// 2. INSERCIÓN DE DOCUMENTOS MIGRADOS DESDE MSSQL Y TELEMETRÍA DINÁMICA
// ----------------------------------------------------------------------------
db.usuarios.insertMany([
  { _id: 1, gamertag: 'EythanMid', correo: 'eythan@arenamatch.gg', fecha_nacimiento: '2002-05-09', rol: 'Jugador', estado: 'Activa' },
  { _id: 2, gamertag: 'MateoJungle', correo: 'mateo@arenamatch.gg', fecha_nacimiento: '2001-08-14', rol: 'Jugador', estado: 'Activa' },
  { _id: 3, gamertag: 'NicoAim', correo: 'nicolas@arenamatch.gg', fecha_nacimiento: '2003-02-20', rol: 'Jugador', estado: 'Activa' },
  { _id: 4, gamertag: 'ValkyrieVal', correo: 'valeria@arenamatch.gg', fecha_nacimiento: '2000-11-30', rol: 'Jugador', estado: 'Activa' },
  { _id: 5, gamertag: 'KratosFC', correo: 'carlos@arenamatch.gg', fecha_nacimiento: '1999-04-12', rol: 'Jugador', estado: 'Activa' },
  { _id: 6, gamertag: 'ToxicShadow', correo: 'shadow@arenamatch.gg', fecha_nacimiento: '2004-07-19', rol: 'Jugador', estado: 'Suspendida' }
]);

db.equipos.insertMany([
  {
    _id: 1, nombre: 'Quito Titans', tag: 'QTT', region: 'LATAM Sur', estado: 'Activo',
    videojuego: { nombre: 'League of Legends', max_titulares: 5, max_suplentes: 2 },
    roster: [
      { usuario_id: 1, gamertag: 'EythanMid', rol_equipo: 'Capitan', activo: true },
      { usuario_id: 2, gamertag: 'MateoJungle', rol_equipo: 'Titular', activo: true }
    ]
  },
  {
    _id: 2, nombre: 'Andes Viper', tag: 'AVP', region: 'LATAM Sur', estado: 'Activo',
    videojuego: { nombre: 'League of Legends', max_titulares: 5, max_suplentes: 2 },
    roster: []
  },
  {
    _id: 4, nombre: 'Cyber Kondor', tag: 'CKD', region: 'LATAM Sur', estado: 'Activo',
    videojuego: { nombre: 'Valorant', max_titulares: 5, max_suplentes: 2 },
    roster: [{ usuario_id: 4, gamertag: 'ValkyrieVal', rol_equipo: 'Capitan', activo: true }]
  },
  {
    _id: 5, nombre: 'Pichincha United FC', tag: 'PUFC', region: 'Ecuador', estado: 'Activo',
    videojuego: { nombre: 'EA Sports FC', max_titulares: 1, max_suplentes: 1 },
    roster: [{ usuario_id: 5, gamertag: 'KratosFC', rol_equipo: 'Capitan', activo: true }]
  },
  {
    _id: 6, nombre: 'Guayas Strikers FC', tag: 'GSFC', region: 'Ecuador', estado: 'Activo',
    videojuego: { nombre: 'EA Sports FC', max_titulares: 1, max_suplentes: 1 },
    roster: []
  }
]);

db.torneos.insertMany([
  {
    _id: 1, nombre: 'Copa Mitad del Mundo LoL 2026', videojuego: 'League of Legends',
    fecha_inicio: '2026-12-15', fecha_fin: '2026-12-22', cupo_maximo: 8, estado: 'Inscripciones Abiertas',
    inscripciones: [
      { equipo_id: 1, nombre_equipo: 'Quito Titans', tag: 'QTT' },
      { equipo_id: 2, nombre_equipo: 'Andes Viper', tag: 'AVP' }
    ]
  },
  {
    _id: 3, nombre: 'Liga Nacional EA Sports FC', videojuego: 'EA Sports FC',
    fecha_inicio: '2026-12-01', fecha_fin: '2026-12-10', cupo_maximo: 16, estado: 'En Curso',
    inscripciones: [
      { equipo_id: 5, nombre_equipo: 'Pichincha United FC', tag: 'PUFC' },
      { equipo_id: 6, nombre_equipo: 'Guayas Strikers FC', tag: 'GSFC' }
    ]
  }
]);

db.sanciones.insertOne({
  _id: 1, usuario_id: 6, gamertag: 'ToxicShadow', tipo_sancion: 'Suspension temporal',
  motivo: 'Comportamiento antideportivo en sala oficial', fecha_inicio: '2026-12-01', fecha_fin: '2026-12-20', activa: true
});

db.partidas.insertMany([
  {
    _id: 1, torneo_id: 1, videojuego: 'League of Legends', fase: 'Grupos',
    equipo_local_id: 1, equipo_visitante_id: 2, formato: 'BO3', marcador_local: 2, marcador_visitante: 1, estado_partida: 'Confirmada',
    telemetria: {
      torres_destruidas: { local: 9, visitante: 4 },
      dragones: { local: 4, visitante: 1 },
      jugadores: [
        { usuario_id: 1, gamertag: 'EythanMid', kills: 11, deaths: 2, assists: 8, oro: 16400, subditos: 245 },
        { usuario_id: 2, gamertag: 'MateoJungle', kills: 5, deaths: 3, assists: 14, oro: 13200, subditos: 178 }
      ]
    }
  },
  {
    _id: 2, torneo_id: 3, videojuego: 'EA Sports FC', fase: 'Eliminatorias',
    equipo_local_id: 5, equipo_visitante_id: 6, formato: 'BO1', marcador_local: 3, marcador_visitante: 2, estado_partida: 'Confirmada',
    telemetria: {
      goles: { local: 3, visitante: 2 },
      posesion_pct: { local: 56, visitante: 44 },
      tiros_puerta: { local: 8, visitante: 5 },
      faltas: { local: 4, visitante: 7 },
      tarjetas_amarillas: { local: 1, visitante: 2 },
      pases_completados: { local: 142, visitante: 118 }
    }
  },
  {
    _id: 3, torneo_id: 1, videojuego: 'League of Legends', fase: 'Eliminatorias',
    equipo_local_id: 2, equipo_visitante_id: 1, formato: 'BO5', marcador_local: 0, marcador_visitante: 0, estado_partida: 'Programada'
  }
]);

// ----------------------------------------------------------------------------
// 3. CREACIÓN DE ÍNDICES SIMPLES, ÚNICOS Y COMPUESTOS
// ----------------------------------------------------------------------------
db.usuarios.createIndex({ gamertag: 1 }, { unique: true });
db.equipos.createIndex({ 'videojuego.nombre': 1, region: 1 });
db.partidas.createIndex({ videojuego: 1, estado_partida: 1 });

// ----------------------------------------------------------------------------
// 4. OPERACIONES CRUD (READ, UPSERT Y DELETE)
// ----------------------------------------------------------------------------
db.usuarios.findOne({ gamertag: 'EythanMid' }, { _id: 1, gamertag: 1, correo: 1, rol: 1, estado: 1 });
db.equipos.find({ 'videojuego.nombre': 'League of Legends', estado: 'Activo' }, { nombre: 1, tag: 1, region: 1, roster: 1 });

db.equipos.updateOne(
  { _id: 99 },
  { $set: { nombre: 'Cotopaxi Esports', tag: 'CTX', region: 'Ecuador', estado: 'Activo', videojuego: { nombre: 'Valorant', max_titulares: 5, max_suplentes: 2 }, roster: [] } },
  { upsert: true }
);
db.equipos.deleteOne({ _id: 99 });

// ----------------------------------------------------------------------------
// 5. BÚSQUEDAS AVANZADAS, $LOOKUP, AGREGACIÓN RNN-02 Y EXPLAIN (IXSCAN)
// ----------------------------------------------------------------------------
// Consulta profunda sobre telemetría embebida
db.partidas.find({ videojuego: 'League of Legends', estado_partida: 'Confirmada', 'telemetria.dragones.local': { $gte: 3 } });

// Cruce entre colecciones con $lookup
db.partidas.aggregate([
  { $match: { estado_partida: 'Confirmada' } },
  { $lookup: { from: 'equipos', localField: 'equipo_local_id', foreignField: '_id', as: 'info_equipo_local' } },
  { $lookup: { from: 'torneos', localField: 'torneo_id', foreignField: '_id', as: 'info_torneo' } },
  { $project: { videojuego: 1, fase: 1, torneo: { $arrayElemAt: ['$info_torneo.nombre', 0] }, equipo_local: { $arrayElemAt: ['$info_equipo_local.nombre', 0] }, marcador_local: 1, marcador_visitante: 1 } }
]);

// Ranking de rendimiento por jugador (RNN-02)
db.partidas.aggregate([
  { $match: { videojuego: 'League of Legends', estado_partida: 'Confirmada' } },
  { $unwind: '$telemetria.jugadores' },
  { $group: { _id: '$telemetria.jugadores.gamertag', total_kills: { $sum: '$telemetria.jugadores.kills' }, total_assists: { $sum: '$telemetria.jugadores.assists' }, oro_promedio: { $avg: '$telemetria.jugadores.oro' } } },
  { $sort: { total_kills: -1 } }
]);

// Verificación de uso de índice compuesto (IXSCAN)
db.partidas.find({ videojuego: 'League of Legends', estado_partida: 'Confirmada' }).explain('executionStats');
