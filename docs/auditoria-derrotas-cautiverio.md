# Derrotas, retiradas, cautiverio y rescate cooperativo

**Primera decisión recomendada.** Corregir el tratamiento del resultado local y la entrega diferida de una derrota antes de ampliar las opciones de rescate. Un jugador puede volver al mapa con una derrota todavía en el cliente o con sus bajas ya consumidas y la captura sin registrar. Ambos recorridos necesitan un punto de confirmación inequívoco.

[Roadmap](../ROADMAP.md) · [Guardado y recuperación](auditoria-guardado-carga.md) · [Flujo de batalla](flows/battle-pipeline.md)

## Alcance y evidencia

Auditoría estática del árbol de trabajo sobre `5036a05`, incluidos los cambios locales de guardado. Se siguieron los menús, las misiones, el intercambio entre cliente y servidor, las fichas, el registro de entregas y las copias de campaña. Las pruebas anteriores de victorias y guardados no verifican los escenarios de derrota. No se ejecutaron combates nuevos en esta revisión.

Se contrastaron las operaciones compiladas de la instalación de Steam en `Modules/Native` con las ramas de un jugador del código fuente del proyecto. Estas últimas contienen adaptaciones del mod. Las referencias a líneas de Native corresponden a los archivos instalados, no a una distribución externa de fuentes.

| Referencia | Qué se contrastó | SHA-256 de la copia consultada |
|---|---|---|
| Native `menus.txt` | Retaguardia 83–84, derrota y daño 97–100, cautiverio y salidas 321–338 | `f9eafdb33df9692a4947be742cf9a1df8278c4b1fe16454506013aad342b236a` |
| Native `scripts.txt` | Saqueo 307, compañeros 321, tropas aptas 375, retirada 641, captura 881 | `4ebf34ca89b17f66e8569fe22aa1070a1d548c9e0a0c33fddd933d9448ea2aa8` |

### Guía de referencias

Los números que siguen a cada letra son líneas de la copia revisada. Los nombres de función permiten localizar el mismo código después de editarlo.

| Clave | Archivo |
|---|---|
| C | [Scripts cooperativos](../wse2work/Native-Coop-master/module_coop_scripts.py) |
| S | [Scripts compartidos y de un jugador](../wse2work/Native-Coop-master/module_scripts.py) |
| M | [Menús](../wse2work/Native-Coop-master/module_game_menus.py) |
| T | [Eventos de campaña](../wse2work/Native-Coop-master/module_simple_triggers.py) |
| L | [Misiones locales](../wse2work/Native-Coop-master/module_mission_templates.py) |
| D | [Misiones dedicadas](../wse2work/Native-Coop-master/module_coop_mission_templates.py) |
| P | [Interfaz de batalla](../wse2work/Native-Coop-master/module_coop_presentations.py) |

## 1. Qué determina el resultado

| Situación | Native | Warband Together | Evaluación |
|---|---|---|---|
| Encuentro en el mapa | Cuando se permite salir se puede abandonar el encuentro. Si queda bloqueado, ofrece rendición o sacrificio de tropas si alcanzan los efectivos. M 4030–4146. | La opción Leave de M 14739 no tiene condiciones. C 18164–18170 abandona el combate. | Falta aplicar el coste y la rendición desde el servidor. |
| Retaguardia | Se divide el número de enemigos aptos por dos y después por Táctica + 4, con divisiones enteras y un mínimo de uno. Exige regulares aptos. Por cada soldado retirado hay un 70 % de probabilidad de que pase a los prisioneros enemigos. | Sin equivalente en el encuentro cooperativo. | Es una decisión previa a la huida. No cobrarla automáticamente por cualquier retirada durante la misión. |
| Retirada dentro de la batalla | Las misiones pueden llamar a `simulate_retreat` con parámetros distintos según la escena. L 2616, 2821, 2885. | En el dedicado, el iniciador usa Esc y el evento 52. El servidor comprueba nombre, batalla iniciada y ronda abierta. C 1789–1829, P 1680–1684 y 1871. | Retirada conjunta disponible. No se ve una simulación adicional de persecución equivalente ni sucesión de mando. |
| Fin de ronda compartida | El juego individual considera al héroe y las fuerzas que aún pueden entrar en combate. | C 4883–4917 suma vivos y reservas tras 10 segundos y exige 5 de estabilidad. Si ambos bandos quedan a cero, conserva el valor inicial sin ganador. D 684 y 4799, C 4969–4977. | El resultado 0 agrupa retirada y empate. Deben distinguirse en el registro para probarlos por separado. |
| Derrota en campo o asalto | La derrota total considera fuerzas aptas, huidos y rendición. En el asalto perdido comprueba que no quedan tropas aptas. M 3909–3926 y 6114–6119. | En el dedicado, el resultado −1 deja una decisión pendiente por participante. En campo elige el primer enemigo activo del listado y en asalto el centro. Aplica bajas y cirugía antes de decidir la captura. C 10161–10298 y 20384–20442. | La condición individual permite que un aliado conserve su libertad. Falta probar ambos órdenes de regreso y los casos sin captor. |
| Tropas aptas | S 17064–17089 excluye al protagonista, cuenta regulares no heridos y héroes con salud de al menos 80 %. | La función compartida excluye también a los héroes de jugadores de campaña. La batalla local compara bajas aliadas con aptos iniciales antes de enviar el resultado. M 14619–14622 y 15641–15650. | Las dos rutas pueden discrepar si los aliados proceden de otros grupos o la cirugía salva tropas. |
| Combate abortado | Una pérdida del servidor dedicado carece de equivalente directo. | C 18687–18737 libera los grupos y el slot abandonado. El reinicio conserva los resultados finales ya escritos, C 10504–10539. | No convertir un corte sin resultado en derrota, captura ni victoria. |

**Recompensas.** En dedicado, 1 representa victoria, −1 derrota y 0 retirada o empate. C 20045–20106 y 20220–20313 restringe la bolsa de XP y las consecuencias de victoria. Hay que distinguir la XP personal ganada en combate. En local C 17674–17676 aplica la XP comunicada antes de distinguir el desenlace. La prueba debe comparar cada origen de XP, además del oro, renombre, botín y reserva de prisioneros.

## 2. Qué pierde el derrotado

La ruta común [coop_player_defeat](../wse2work/Native-Coop-master/module_coop_scripts.py#L10752) evita recapturar a quien ya está preso. Si no queda un captor activo, anuncia una fuga y omite el bloque de pérdidas. Con captor válido ejecuta consecuencias políticas, saqueo, traslado de tropas y prisioneros, y oculta el grupo del jugador. La salida por falta de captor necesita una regla explícita para que el momento de reconexión no cambie arbitrariamente el coste.

| Componente | Paridad y límites |
|---|---|
| Dinero y objetos | S 15220–15270 usa la tropa afectada. El oro se sortea entre las divisiones enteras por 10 y por 5, con límite superior excluido. Mercancías 20 %, caballos 15 %, armas, armaduras y escudos clasificados 5 %. Son tiradas por objeto. Conviene comprobar objetos repetidos con modificadores, porque se retira por tipo. |
| Tropas, compañeros y cautivos previos | M 4865–4891 y C 10768–10786 comparten distribución y retirada. S 15553 y siguientes trata a los héroes de forma especial y excluye a los jugadores. Probar la identidad de cada compañero y señor, no solo la cantidad total. |
| Lesiones permanentes | M 4893–4899 y 4930–4969 usa suerte cuando no hay rendición. Puede reducir un atributo elegible superior a 3, excluyendo Carisma. La función cooperativa omite la tirada. Falta persistir suerte y daño por personaje si se busca paridad. |
| Política y misiones | Se reutiliza `battle_political_consequences` (S 40128), que contiene referencias a `p_main_party`. El evento individual de captura (S 35135–35155) puede fallar una misión de caravana y modificar escoltas. No aparece una adaptación completa en C 10752–10813. Revisar cada efecto con su propietario antes de reutilizarlo. |
| Simulación de la IA | S 15765–15782 distingue grupos humanos al limpiar una batalla. C 10646–10655 comunica derrota con fuga en esa ruta. No demuestra que se apliquen las mismas pérdidas ni que el grupo de un visitante esté protegido durante un asedio simulado. |

## 3. Cautiverio, pago y rescate

| Regla | Resultado de la comparación |
|---|---|
| Campo abierto | Native y C 10786–10794, 10914–10935 programan la fuga al cabo de 18–29 horas de campaña. No hay una nueva tirada de fuga en cada hora. |
| Fortaleza | Ambos vuelven a evaluar en 16–21 horas. Si el captor pertenece a un reino y la relación es no negativa, hay intercambio. El mod consulta la facción de ese jugador. M 12295–12324 y C 10868–10909. |
| Precio y sorteo | Con tirada de 0 a 9, 0–3 propone pagar si el oro supera `100 + 50 × nivel + piso(oro / 20)`. Si no se puede ofrecer, una tirada menor que 7 conduce al intercambio, incluidas las tiradas 0–3 sin fondos suficientes. 7–9 prolonga la espera. No hay un 40 % incondicional de pago. |
| Aceptar o rechazar | El servidor vuelve a comprobar cautiverio, oferta y fondos antes del cobro. Rechazar reinicia la espera. Una oferta pendiente detiene la siguiente tirada. C 11007–11045 y M 15427–15460. Probar igualdad de fondos, reconexión y respuestas tardías. |
| Mapa y restricciones | Se deshabilita el grupo y se sigue al captor en servidor y cliente. El menú, la tecla B y distintos encuentros consultan el estado. C 10697–10723, 10943–10961, 16177–16208, T 187, 281 y 4856–4986. El filtro del servidor enumera acciones prohibidas. Hace falta verificar también resultados aplazados y operaciones iniciadas antes de la captura. |
| Reconexión | Se conservan captor, plantilla, modalidad, plazo y precio en la ficha. C 8547–8557, 10345–10382 y 10968–11004. El reloj usa horas absolutas. La comprobación horaria se ejecuta para jugadores cargados, C 15676–15697. Si ya no existe el captor o cambia la plantilla, se trata como fuga. |
| Rescate por terceros | Ya existe un aviso con los nombres del capturado y del captor, C 10738–10744 y 17853–17863. La derrota del captor libera a jugadores conectados en campo local (C 17759), dedicado (C 20305), conquista (C 17594) y limpieza de grupos (S 15775). C 10819–10863 reactiva el grupo y limpia el registro. |
| Diferencias cooperativas | Native interrumpe la espera si desaparece el captor (T 4472–4477). Seguir al captor de otro jugador, mostrar al cautivo en su lista y permitir que participe en el rescate son decisiones cooperativas. El aviso actual no constituye un objetivo persistente en el mapa. |

El rescate del propio jugador, la venta de prisioneros comunes, el rescate de un compañero en la taberna y las ofertas por nobles cautivos tienen reglas distintas. Esta revisión cubre los tres últimos solo cuando interfieren con la derrota o las restricciones del jugador.

## 4. Riesgos por orden de intervención

**P0** indica una posible pérdida o aplicación incorrecta de progreso. **P1** afecta al desenlace o a la capacidad de seguir jugando. **P2** cubre diferencias de paridad y claridad. La columna de evidencia distingue el comportamiento visible en el código de los efectos que todavía requieren reproducción.

| Prioridad | Evidencia y efecto posible | Corrección propuesta |
|---|---|---|
| P0 · Resultado local sin identidad | [local_result.c](../src/asi/local_result.c#L15) escribe `coop_local_result.ini` en el directorio del juego. Contiene resultado, XP y bajas sin campaña, personaje ni encuentro. Lo borra en la línea 88 tras copiarlo a variables. T 332–396 lo envía después de sincronizar el inventario. [El intercambio de campañas del cliente](../deploy/scripts/coop_campaign_store.py#L234) cambia la carpeta WSE, fuera de la cual queda ese INI. Una interrupción puede perder el envío o dejarlo disponible al perfil o mundo equivocado. | Vincular el resultado a campaña, versión restaurada, ficha y encuentro. Conservarlo hasta recibir confirmación persistente. Rechazar entregas ajenas, duplicadas o ya cerradas. Aislar un INI antiguo sin identidad para su revisión. |
| P0 · Derrota diferida | C 10280–10298 guarda la ficha con consumo del resultado. Cuando la entrega es independiente, confirma el registro antes de evaluar la derrota. C 8434–8447 elimina los campos pendientes. En el reparto inicial se mantiene abierta la entrega exterior hasta C 20462 y siguientes. El riesgo adicional afecta al participante que regresa tarde. | Incluir bajas, evaluación, saqueo, estado del captor y cierre en la misma entrega recuperable. Verificar por separado el mundo y la ficha. Repetir una entrega interrumpida debe producir el mismo resultado. |
| P0 · Bajas locales incompletas | L 2282–2306, 3282–3306 y 3367–3391 cuentan aliados caídos y solo transmiten muertos regulares del lado aliado. M 15662–15694 y [local_result.h](../src/asi/local_result.h#L15) limitan el envío a diez tipos. T 390–392 envía la cantidad de tipos al campo que C 17664 llama total de bajas. C 17803–17810 aplica las filas con cero heridos explícitos. | Transmitir por grupo de origen, tipo, muertos y heridos, sin truncar. Distinguir número de filas y número de soldados. Verificar la cirugía una vez y excluir aliados ajenos del cálculo de captura. |
| P1 · Mando y cierre | C 1805–1810 compara el nombre guardado. Si el iniciador se va, falta un relevo. P 1671–1684 distingue el botón administrativo de la retirada, pero C 1779–1787 no repite ahí la comprobación de administrador. | Separar permisos de administración y mando. Usar la identidad persistente del participante, elegir un sucesor activo y resolver una sola vez las órdenes simultáneas y el final natural. |
| P1 · Cautivo ausente | C 10856–10863 recorre jugadores conectados. C 10981–11001 compara actividad y plantilla al volver. Un castillo conquistado sigue existiendo, C 17594–17600. Si el prisionero está ausente puede seguir figurando cautivo hasta otra comprobación. Una patrulla recreada con el mismo ID y plantilla tampoco queda distinguida. | Persistir una referencia a la captura y su liberación por personaje. Guardar el cambio de dueño o desaparición del captor aunque el cautivo esté desconectado. |
| P1 · Cobro y liberación | C 11007–11045 recibe una decisión sin identificador de oferta. Retira oro, después C 10845–10848 limpia la captura mediante C 10678–10686 y guarda la ficha completa. Un corte entre escrituras puede separar pago y libertad. La respuesta repetida inmediata se rechaza si ya no hay oferta. | Asociar cada respuesta a su oferta y confirmar conjuntamente saldo, estado, posición y plazo. Verificar rechazo, oferta siguiente, fondos insuficientes y reinicio. |
| P1 · Actividad durante la captura | El filtro C 10697–10723 y 18159–18162 cubre muchas acciones, pero no enumera el resultado local de C 18336 ni todos los cierres de acciones previas. C 17671 restablece el estado de ocupación. No se ha probado un desbloqueo indebido. | Definir operaciones permitidas durante el cautiverio y resolver primero los cambios anteriores legítimos. Comprobar que interfaz y servidor coinciden tras cada transición. |
| P2 · Salida y seguimiento | En C 10819–10848, fuga e intercambio reubican con radio 2 y pago con radio 1. Como M 12230–12238, 12338–12346 y 12368–12377, piden protección temporal. La liberación por victoria conserva la posición y omite esa rama. | Comprobar reaparición junto al ejército vencedor, ausencia de recaptura inmediata y desaparición de avisos y marcadores obsoletos. |

## 5. Etapas y criterios de aceptación

### Etapa 1. Derrotas y retiradas

Primero hacer reproducibles los cortes P0. Corregir el envío local, después la entrega diferida y la atribución de bajas. Centralizar la decisión individual para campo y asalto. La rendición explícita debe poder producir cautiverio aun con soldados aptos. Una retirada válida debe conservar las pérdidas que correspondan y excluir el cautiverio y las recompensas de victoria. Añadir retaguardia, sucesión de mando y las consecuencias individuales pendientes, incluida la suerte.

**Criterio de cierre.** Superar D1–D7. Cada ficha recibe exactamente sus bajas, pérdidas y XP, incluso después de volver a entrar. Un resultado de otra campaña no se aplica.

### Etapa 2. Cautiverio y rescate económico

Mantener la fórmula y los plazos ya contrastados. Hacer persistentes la identidad del captor y cada oferta, consolidar el pago y revisar los bloqueos. Representar al cautivo en la lista del captor sin contarlo dos veces, ocupar una plaza ordinaria o permitir su venta. Revisar misiones, escoltas y compañeros afectados.

**Estado.** Implementada tras esta auditoría. La [guía de continuidad](continuidad-claude.md) separa lo comprobado en el motor de lo pendiente en partida. Los hallazgos de las secciones 3 y 4 describen el código anterior.

**Criterio de cierre.** Superar C1–C4. El mismo personaje conserva captor, plazo y oferta tras recargar. Salir del cautiverio restaura el control una sola vez.

### Etapa 3. Rescate por otro jugador

Registrar liberaciones también para ausentes. Reutilizar el aviso existente y añadir un objetivo localizable con las reglas de visibilidad de campaña. Resolver victorias locales, compartidas, de la IA y cambios de dueño del centro. Tras validar esas rutas, evaluar como opción de diseño que el cautivo participe en su rescate. No se exige para cerrar esta etapa.

**Estado.** Implementada tras esta auditoría. La [guía de continuidad](continuidad-claude.md) indica qué falta jugar.

**Criterio de cierre.** Superar R1–R4. El cautivo vuelve libre en el lugar previsto, sin precio pendiente ni recompensas duplicadas. Una derrota del rescatador no libera al objetivo por error.

## 6. Matriz reproducible con dos jugadores

Usar la [campaña B de pruebas](../coop_launch_test_2players_B.bat) con perfiles distintos y una copia completa previa. A y B en la tabla son jugadores. Anotar hora, lugar, captor y propietario, aptos, heridos, compañeros, cautivos, XP, dinero y objetos con modificadores. Contrastar con las fichas después de reconectar. Para cortes entre escrituras utilizar una copia temporal con fallos controlados. No interrumpir los archivos originales.

| Caso | Preparación y acción | Resultado exigido |
|---|---|---|
| D1 | A inicia y B se une con la tecla B. Pierden. Solo A conserva aptos. Repetir invirtiendo jugadores y orden de retorno. | Solo quien quedó sin aptos afronta la captura. Si el captor ya no existe, se registra la salida correspondiente. |
| D2 | Ambos quedan sin aptos, luego repetir en solitario y en asalto fallido. | Cada cautivo queda asociado al ejército o centro correcto. Sin duplicar el saqueo al reconectar. |
| D3 | Retirada por Esc, desconexión del iniciador, reingreso y final natural simultáneo. Probar además un empate y un servidor sin resultado. | Una resolución y un regreso al mapa. Ninguna recompensa de victoria indebida. El sucesor puede ordenar la retirada conforme a las reglas. |
| D4 | Encuentro libre, bloqueado con y sin regulares suficientes, retaguardia y rendición. | Coste calculado con Táctica. Solo se descuentan regulares del grupo que toma la decisión. La rendición no aplica herida permanente. |
| D5 | Repetir bajas con tropas idénticas de dos grupos, más de diez tipos locales, heridos, héroes y cirugía. Añadir guarnición aliada y visita durante un asedio de la IA. | Sin filas perdidas, bajas ajenas ni doble cirugía. El cómputo de aptos coincide con la ficha final. |
| D6 | Interrumpir el resultado local antes y después de leer el INI, abrir otra campaña y después volver al perfil original. Repetir tras restaurar una copia anterior. | Solo el encuentro que originó el resultado puede consumirlo y solo una vez. |
| D7 | B vuelve tarde. Interrumpir entre consumo de bajas y captura y repetir tras recuperar. Incluir compañeros, prisioneros, mercancías y un arma repetida con distinto modificador. | Mismo saldo, objetos, cautivos y captores que en una ejecución sin corte con las mismas tiradas. |
| C1 | Guardar cautivo en campo, desconectar y volver a ambos lados del vencimiento. | Se sigue al captor hasta la fuga. La hora límite no se reinicia al entrar. |
| C2 | En fortaleza, controlar tiradas 0, 3, 4, 6, 7 y 9, relación no negativa y oro menor, igual y superior al precio. | Cada rama corresponde a la tabla. Rechazar genera un nuevo plazo de 16–21 horas. |
| C3 | Reconectar con oferta abierta, aceptar dos veces, responder a una oferta antigua y cortar durante el pago. | Como máximo un cobro por oferta aceptada. Ningún cargo por una oferta vencida o rechazada. |
| C4 | Intentar moverse, comerciar, entrar con B, reclutar, entregar acciones pendientes y cambiar equipo. Repetir tras quedar libre. | Acciones incompatibles rechazadas, cámara y menús recuperados al salir. |
| R1 | B derrota al captor móvil de A en combate local y luego en dedicado. | Aviso y liberación una sola vez. El grupo reaparece y puede moverse. |
| R2 | A desconectado. B conquista la fortaleza de A o derrota a su captor. Guardar antes de que A vuelva. | A vuelve libre incluso si el centro conserva su ID y plantilla. |
| R3 | La IA elimina al captor o toma el centro. Reutilizar una identidad de patrulla en una prueba controlada. | La captura antigua no se transfiere a otra patrulla. La liberación se conserva al reiniciar. |
| R4 | B pierde o se retira. Después, liberar a dos cautivos del mismo captor mediante la IA. | El primer intento no libera a A. La victoria posterior resuelve cada ficha una sola vez. |

**Evidencia para cerrar pruebas.** Conservar `rgl_log.txt` de cliente y servidores, `warband_coop_host.log`, los mensajes `[RETREAT]`, `[BATTLE RESULTS]`, `[DELIVERY]`, `[CAPTIVITY]` y `[CAMPAIGN]`, y las copias anterior y posterior. La validación estructural de [audit_saves.py](../tools/audit_saves.py) complementa la comparación de valores y el control del personaje en pantalla.
