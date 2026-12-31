# Warband Together · Estado de la campaña cooperativa

> **Actualización posterior a esta revisión.** Las pruebas con dos jugadores confirmaron la composición y el mando de los grupos, las bajas, la experiencia, el equipo, el botín, la selección de prisioneros y el regreso normal al mapa. Consulta el [roadmap actualizado](../ROADMAP.md) y la [auditoría de guardado y carga](auditoria-guardado-carga.md) para conocer los riesgos de una interrupción.

Revisión estática de `main` en `0e946a8`. La campaña permite desarrollar un personaje, mantener tropas, comerciar, cumplir encargos y combatir. Ya hay código para servir a un reino y conquistar centros en su nombre. La progresión se interrumpe al llegar al reparto de tierras y al gobierno.

## Cómo interpretar el análisis

**Implementado** significa que hay un recorrido cooperativo identificable. **Parcial** indica que faltan consecuencias, opciones o persistencia. **En pruebas** recoge funciones con código que el proyecto todavía marca para validar. **Pendiente** indica que no encontré un flujo cooperativo equivalente. Los problemas descritos por la hoja de ruta se distinguen de las observaciones directas del código. No ejecuté Warband ni probé partidas en red.

La referencia es el Native incluido en el repositorio. Las definiciones individuales siguen presentes y pueden incluir contenido inactivo. Para valorar una función busqué su entrada desde el cliente, el procesamiento en el servidor y, cuando corresponde, la devolución o el guardado del resultado.

Las referencias abreviadas apuntan a [C · scripts cooperativos](../wse2work/Native-Coop-master/module_coop_scripts.py), [M · menús](../wse2work/Native-Coop-master/module_game_menus.py), [D · diálogos](../wse2work/Native-Coop-master/module_dialogs.py), [T · disparadores](../wse2work/Native-Coop-master/module_simple_triggers.py) y [S · scripts generales](../wse2work/Native-Coop-master/module_scripts.py). Los números son líneas de esa revisión.

## Qué puede hacer el jugador

| Sistema | Estado y alcance | Límites | Evidencia |
|---|---|---|---|
| Personaje | Implementados equipo inicial, oro, atributos, habilidades, competencias y experiencia. Creación parcial. | Falta elegir ciudad de inicio y trasladar todo el honor y renombre del trasfondo. | C 7077–7544, 9043–9480 |
| Guardado | Implementados guardado del mundo y ficha por jugador, carga al entrar y aplicación de resultados pendientes. | Son guardados separados. Conviene probar desconexiones entre una batalla y el regreso. | C 8099–8975, 10017–10336, T 4655–4675 |
| Inventario | Implementados equipo, mochila, intercambio y sincronización. | La hoja de ruta advierte de conflictos al cerrar el inventario mientras se estropea comida y de pérdida de objetos al equipar compañeros. | C 10964–11212, 20410–20680 |
| Ejército | Implementados reclutamiento, promoción, despido, bajas, heridos y cirugía. Curación parcial. | Falta aplicar el límite por liderazgo de forma equivalente a Native, acelerar la curación al descansar y recuperar caballos cojos. | C 7989, 16291–16389, 17088, 19570 |
| Mantenimiento | Implementados salarios semanales, deuda, moral, consumo y deterioro de alimentos. | Se usa tiempo de conexión para varios cálculos. Falta deserción por moral baja. | T 4929–4938, C 15412–15911 |
| Mapa | Implementados desplazamiento, encuentros, guaridas y grupos de IA. Simulación del mundo en pruebas. | Faltan rastros, campamento de campo y descanso completo. No hay equivalencia plena en la conducta de los bandidos. | S 2971–3035, C 9949–10016, 16003–16049, M 15134 |
| Conversaciones en ruta | Parcial. Peaje de bandidos y desertores, conversaciones breves con caravanas, campesinos y cazadores de recompensas. Se pueden entregar cartas y reclutas a señores. | Falta diálogo general con señores en el mapa, intimidar o saquear caravanas y exigir rendición. | M 14566–14844, C 21309–21578 |
| Batallas | Implementados combate local, batalla en servidor y asalto a guaridas en servidor. Selector con B, mando y tropas de refuerzo con código específico. | Unirse a una batalla cooperativa disponible durante su preparación es distinto de intervenir en una batalla espontánea entre dos ejércitos de IA. Falta esa intervención, enviar tropas solas, rendirse y resolver retiradas con retaguardia. | M 14578–14677, 15528–15644, C 3787–3914, 9835, 16148 |
| Resultados | Implementados recuento de bajas y experiencia. Botín seleccionable en pruebas. | Las rutas local y dedicada difieren. El informe local transmite hasta diez tipos de bajas propias. Falta elegir si se libera a un señor vencido. | M 15645–15764, [puente local](../src/asi/local_result.c#L15), C 17226, 18912–19357, 19652–20269 |
| Prisioneros | Captura y custodia implementadas. Venta por grupos o en bloque y ofertas de rescate de nobles en pruebas. | Falta reclutar prisioneros. La captura del jugador tiene reglas distintas para quien se une con B. | D 20189–20210, C 18179–18187, 21579–21866 |
| Derrota | Parcial. Cautiverio, seguimiento del captor, fuga, rescate económico o liberación por otro jugador. | La ficha del captor no refleja al jugador cautivo según la hoja de ruta. | C 10544–10846, 15912–15952, 20112–20155 |
| Ciudades y castillos | Implementados mercado, calles, taberna, mercenarios y emboscadas nocturnas. Visita al salón y castillos parcial. | Un jugador por centro. Faltan arena, torneos, entrenamiento, peleas de taberna, infiltración y visita simultánea. | M 14845–15299, C 16390–16889 |
| Comercio | Compra y venta de mercancías, armas, armaduras y caballos. | El servidor comprueba el comerciante y limita el pago a sus fondos, pero recibe el saldo del cliente sin recalcular cada precio. Falta evaluar precios locales. | C 11337–11496, 16890–16982, 17034–17087 |
| Aldeas | Parcial. Visita, anciano, comercio y voluntarios desde el menú. | Faltan restricciones por saqueo o infestación, compra y gestión de ganado propio, liberar aldeas y saquearlas. El rebaño de misión tiene lógica separada. | M 14882–14968, 15214–15270, C 16778, 17088 |
| Compañeros | Contratación en pruebas. | Hablar desde la ventana del grupo abre la ficha. Equipo y puntos requieren revisión. Faltan conflictos, abandonos y misiones personales. | D 2979–3025, C 13936, [desvío del botón Hablar](../src/asi/coop.c#L593) |
| Relaciones | Parcial. Relaciones individuales, personajes conocidos y renombre guardado. | Faltan honor persistente, pérdida gradual de renombre, gratitud por ayuda militar y reacciones políticas completas. | C 8345, 8942, 11704–12018, 16983–17033 |
| Servicio a reinos | En pruebas. Contrato mercenario, anticipo, paga semanal, renovación, vasallaje, liberación del juramento y facción individual. | Falta recibir feudos, participar en campañas del mariscal y enfrentar a jugadores de bandos enemigos. | D 13503, 13649, 14411, C 15563, 18158–18171, 20882–21320 |
| Asedios | Implementados asalto directo local o dedicado y cambio de facción del centro. | Faltan preparación, construcción, negociación, defensa jugable y adjudicación personal. La hoja de ruta señala errores de bajas en asedios locales. | M 43–56, C 16177–16259, 17330–17386, 17443, 20003 |
| Política y patrimonio | Guerras y paz de IA parciales. Progresión patrimonial pendiente. | Faltan empresas, gestión de feudos, cortejo y matrimonio persistentes, banquetes, pretendientes, rebelión y gobierno de un reino propio. | C 17330–17386, 20928–20965, D 13500–13503, hoja de ruta |
| Información | Diario de misiones implementado. Informes generales y notas incompletos según el proyecto. | Datos antiguos o de ejemplo en relaciones, moral y enciclopedia. Faltan avisos de guerras, asedios y saqueos. | C 13016–13355, [hoja de ruta](../ROADMAP.md) |

## Misiones con adaptación cooperativa

Encontré **12 identificadores** comunes a las reglas de misión (C 12079), la generación de ofertas (12454 y 12625), la aceptación (14050) y la resolución (14466). El servidor revisa el progreso periódicamente (T 4911, C 15266) y restaura el diario al volver (C 13016). La tabla separa cobertura del código y estado declarado por el proyecto.

| Origen | Encargo | Identificador sin prefijo qst_ | Estado o límite |
|---|---|---|---|
| Gremio | Llevar ganado | `move_cattle_herd` | Implementado para el encargo |
| Gremio | Escoltar caravana | `escort_merchant_caravan` | Parcial, faltan órdenes de esperar y seguir |
| Gremio | Entregar vino | `deliver_wine` | Parcial, textos y deuda por pérdidas por validar |
| Gremio | Eliminar bandidos problemáticos | `troublesome_bandits` | En pruebas, importa quién derrota al objetivo |
| Gremio | Rescatar a la joven secuestrada | `kidnapped_girl` | Implementado |
| Gremio | Persuadir a dos señores para lograr la paz | `persuade_lords_to_make_peace` | Parcial, falta honor al rechazar la recompensa |
| Gremio | Acabar con saqueadores | `deal_with_looters` | Implementado |
| Gremio | Acabar con bandidos nocturnos | `deal_with_night_bandits` | Implementado |
| Anciano | Entregar grano | `deliver_grain` | En pruebas, incluida la cancelación |
| Señor | Entregar una carta | `deliver_message` | Implementado, también en el mapa |
| Señor | Entrenar y entregar tropas | `raise_troops` | Implementado, también en el mapa |
| Señor | Destruir una guarida | `destroy_bandit_lair` | Implementado, requiere batalla dedicada |

[module_quests.py](../wse2work/Native-Coop-master/module_quests.py) contiene 64 entradas con nombre tras excluir reservas y el marcador final. Entre ellas hay etapas de cadenas y contenido que podría estar inactivo. Usar 12/64 como porcentaje de campaña distorsionaría el resultado. Entre las ausencias destacan la cadena inicial del mercader, entrenar campesinos, entregar ganado al anciano, cobrar impuestos, perseguir fugitivos, espionaje y encargos militares. El campesino de la taberna puede ofrecer salvar una aldea, pero el proyecto advierte que no se puede completar.

## Diferencias frente a la hoja de ruta original de `0e946a8`

Esta sección conserva los resultados de la comparación inicial. La [hoja de ruta actualizada](../ROADMAP.md) incorpora estos hallazgos y separa las exclusiones de las cinco fases.

1. **Derrota de quien entra con B.** C 9835 lee las tropas sanas del jugador durante la preparación. C 19895 atribuye las bajas a los propietarios. Sin embargo, C 20121–20126 aún presupone que solo combatió el iniciador y compara su nombre antes de activar la derrota. Hay que decidir cuándo debe quedar cautivo cada participante.
2. **Destino de una conquista.** El reino del captor tiene preferencia sobre la facción común (C 16763, 17330). Si el iniciador está desconectado, la ruta dedicada puede usar la facción de quien aplica el resultado (C 19985–20003). Dos aliados de reinos distintos permiten comprobarlo.
3. **Hostilidad y movimiento.** El menú oculta ambos ataques contra el propio reino (M 14578–14601, C 21309). Además existen marcas para inmovilizar al enemigo local y dedicado (C 17190, 18579, S 3196–3207). La descripción de que todos son hostiles y el enemigo siempre sigue moviéndose requiere una nueva prueba.
4. **Recuentos originales.** En esa revisión, `roadmap.json` incluía 182 entradas, con 38 en `Works`, 24 en pruebas, 24 parciales, 21 con incidencias, 48 previstas, 15 sin evaluar y 12 excluidas. En mercenario y vasallo había dos filas `Works` aunque el resumen indicaba una. Las entradas mezclan funciones, herramientas y estabilidad, por lo que no permiten calcular un porcentaje fiable de campaña completada.

## Pruebas prioritarias con dos jugadores

| Prueba | Qué comprobar al volver al mapa y reconectar |
|---|---|
| A inicia, B se une con tropas del mismo tipo, ambos pierden | Bajas y heridos por propietario, cautiverio según supervivientes y ausencia de bajas duplicadas. Repetir invirtiendo el orden de regreso. |
| A y B sirven a reinos distintos y asaltan un centro. A se desconecta antes del regreso | Facción receptora, estado de guarnición y liberación del bloqueo del centro. |
| A acepta una cacería, B elimina el objetivo sin A | Cancelación sin penalización para A, sin recompensa duplicada ni objetivo huérfano. |
| A comercia y equipa un compañero mientras B intenta entrar al centro | Conservación de oro, objetos y modificadores, equipo tras reconexión y acceso de B al salir A. Usar una partida de prueba por el riesgo de pérdida de objetos. |
| A cumple un contrato mercenario y B jura vasallaje | Anticipo único, balance semanal, renovación, acceso a centros y persistencia de ambas facciones tras reiniciar el servidor. |

Para ampliar la campaña, priorizaría resolver las diferencias de resultados entre participantes y validar la persistencia de las facciones. Después abordaría la adjudicación y gestión de feudos, que conecta las conquistas actuales con la progresión de señor y el gobierno posterior.
