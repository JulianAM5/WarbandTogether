# Auditoría del guardado y la carga de Warband Together

## Etapa 3 en pruebas con WTLocalTest

El [gestor de campañas](../deploy/scripts/coop_campaign_store.py) identifica cada campaña por módulo, slot y UUID. El [lanzador A](../coop_launch_test_2players.bat) mantiene el slot 2 y el [lanzador B](../coop_launch_test_2players_B.bat) utiliza el 3. El primer inicio asigna las fichas anteriores a A aunque se abra B primero. En NativeCoop se asocian al slot 0. No se puede deducir a qué mundo pertenecía cada ficha si antes se compartían entre varios mundos.

Con los procesos cerrados, el lanzador intercambia directorios completos de WSE. En las dos instalaciones de cliente locales separa también la cámara y la cola de cambios de visita. El servidor conserva los datos inactivos en `Server/Campaigns/WTLocalTest/slotNN/live`. El archivo de mundo sigue en Documentos. Al crear un mundo se solicita un primer guardado.

El complemento espera la verificación del mundo y ejecuta el gestor con Python en el servidor. Este prepara una copia temporal con el mundo, las fichas, los respaldos, las batallas y las reservas. Comprueba el formato y compara las huellas SHA-256 antes de publicar la carpeta. Se conservan las ocho copias más recientes y la migración inicial. El motor sigue siendo responsable de validar internamente el mundo. Guardar puede producir una breve pausa.

Al reanudar el mismo mundo se conservan entregas posteriores al último guardado. Si el mundo falta, cambió de versión o faltan datos de una ficha guardada, el gestor recupera el conjunto correspondiente o la última copia íntegra disponible. Una restauración explícita también devuelve el botín y las reservas a ese momento. Se conserva el estado desplazado en `before-...`. Un registro permite repetir una restauración interrumpida antes de abrir el juego. Los cambios posteriores al punto recuperado pueden quedar fuera de la partida.

### Prueba con dos perfiles

1. Abrir A, anotar oro, tropas y objetos de ambos perfiles. Escribir `campaign_save` en WTTestCampaign y esperar `[CAMPAIGN] slot 2: complete snapshot verified` en `Server/warband_coop_host.log`.
2. Cerrar los clientes, esperar el último guardado y cerrar ambos servidores. Abrir B con los mismos perfiles. Crear personajes y guardar un progreso diferente.
3. Repetir el cierre y abrir A en orden inverso. Comparar ambos personajes y el mundo. Volver a B y verificar el progreso independiente.
4. Para probar una restauración en B, ejecutar desde la raíz del proyecto `coop_launch_test_2players_B.bat --list` en CMD. Después ejecutar `coop_launch_test_2players_B.bat --restore save-...` con el identificador elegido. Comparar mundo, inventarios, prisioneros y personajes desconectados.

## Etapa 2 en pruebas con WTLocalTest

Al arrancar, el servidor de campaña conserva las batallas con resultado final escrito. El primer participante que regresa activa el reparto pendiente. El [registro de entregas](../wse2work/Native-Coop-master/module_coop_delivery.py) prepara copias completas de los archivos, verifica el plan y publica el cierre de la batalla al final. Si se interrumpe la publicación, el siguiente arranque vuelve a escribir los mismos valores. El lanzador bloquea el arranque si detecta un plan incompleto.

El botín se confirma al recibir Return con todos los cambios de la sesión. Desconectarse antes descarta los movimientos provisionales y conserva la oferta original. La selección de prisioneros guarda la ficha y la reserva compartida en una misma entrega. La campaña retira el acceso a la reserva anterior al procesar el siguiente resultado.

Con dos clientes, reconectar en orden inverso y comparar bajas, oro y experiencia. Repetir la conexión antes y después de Return y comprobar que cada objeto se entrega una vez. Con una sola plaza libre, reclamar un prisionero y verificar desde el otro cliente que se descontó una unidad.

La recuperación requiere un resultado final escrito. No reanuda el combate en curso. La etapa 3 añade puntos de recuperación comunes para el mundo y las fichas.

## Etapa 1 implementada en WTLocalTest

El informe original describe el estado anterior a las tres etapas.

El [lanzador de dos jugadores](../coop_launch_test_2players.bat) inspecciona los archivos antes del arranque. Si falta la ficha o es ilegible y la copia es válida, restaura mediante un archivo temporal y verifica el resultado. Guarda el original dañado en `%LOCALAPPDATA%\WarbandTogether\TwoPlayers\Recovery`. Si detecta una pareja irrecuperable, cancela el arranque. Una ficha nueva sin archivos se crea normalmente. Si ambos archivos han desaparecido, la instalación carece de información para distinguir esa pérdida de un primer ingreso.

El [módulo de persistencia](../wse2work/Native-Coop-master/module_coop_persistence.py) valida datos del personaje y los grupos. Comprueba la escritura leyendo de nuevo todas las claves y valores. Un guardado completo verifica primero el respaldo y después la ficha. Las actualizaciones parciales mantienen la copia del último guardado completo. La copia puede ser anterior a los últimos cambios. La inspección binaria y el archivo de dañados antes del arranque son específicos del lanzador de pruebas.

### Prueba manual

1. Abrir el lanzador con los dos perfiles distintos. Cambiar algo identificable en cada uno, como el orden de las armas o el oro. Cerrar las pantallas y anotar posición, XP, objetos y tropas.
2. Escribir `campaign_save` en la consola de **WTTestCampaign**. La solicitud incluye los personajes conectados que terminaron de cargar. Si falla una ficha se omite ese guardado manual del mundo.
3. En `%LOCALAPPDATA%\WarbandTogether\TwoPlayers\Server`, revisar `rgl_log.txt` para localizar `[CHAR SAVE] Verified` por personaje y `warband_coop_host.log` para localizar `[WORLD SAVE] slot 2: new WRDR file verified`. Si aparece `NOT VERIFIED`, comprobar el registro del motor antes de cerrar el servidor. La comprobación del complemento verifica fecha nueva, cabecera y lectura del extremo final. WSE2 comprueba la suma de control.
4. Salir de ambos clientes, esperar la última escritura, cerrar los servidores y volver a entrar en orden inverso. Comparar las fichas con lo anotado. El cierre normal vuelve a guardar y puede cambiar la posición o el tiempo del mundo.

Se ejecutaron cinco pruebas aisladas en [test_save_recovery.py](../tools/test_save_recovery.py). En un servidor temporal WSE2 se comprobó la recuperación de 178 entradas, la recarga, el rechazo de dos fichas inválidas de la misma pareja, el caso sin ficha y la lectura del otro perfil. El complemento distinguió dos escrituras nuevas de una notificación repetida sin escritura. Queda por probar la secuencia manual con ambos jugadores.

## Informe original

Revisión de la copia de trabajo sobre `5563cd0`, incluidos el reparto de prisioneros y la corrección del equipo. [Hoja de ruta](../ROADMAP.md) · [Comprobador de archivos](../tools/audit_saves.py)

**Prioridad para Alpha 0.1.** Proteger primero la última ficha válida y hacer que `campaign_save` guarde a los jugadores conectados junto con el mundo. Después, recuperar resultados de batalla pendientes sin pagar dos veces. En los archivos revisados no encontré corrupción estructural. El mayor riesgo aparece si el proceso se interrumpe entre dos escrituras que representan la misma acción.

## Evidencia y límites

Revisión estática de las rutas de guardado, lectura de archivos existentes y contraste con los registros del último combate local. La prueba jugable la realizó el usuario. Durante la auditoría no se inició una partida, se provocaron cierres ni se restauraron copias sobre datos reales.

| Evidencia | Resultado |
|---|---|
| NativeCoop | Dos fichas y dos respaldos legibles, con 157 y 296 claves por pareja. Cuatro archivos de batalla con estado 0. Se encontraron `sg00.sav` y su respaldo. |
| WTLocalTest | Dos fichas y dos respaldos legibles, con 178 y 162 claves por pareja. En ambas parejas solo cambian X e Y. Cuatro batallas en estado 0. La reserva conserva únicamente el contador de serie 2. |
| Mundo de pruebas | `sg02.sav` de 22 776 907 bytes y respaldo de 22 442 579. En `Server/rgl_log.txt`, horas de campaña 883, 900 y 916, hubo verificación correcta, rotación y mensaje de éxito en las tres escrituras. El último guardado terminó a las 15:15:32. |
| Batalla y retorno | Dos participantes. Ocho coincidencias entre equipo del mapa y batalla, incluida una ranura vacía. Reserva de un tipo para dos jugadores. Dos confirmaciones de Return. El último archivo de batalla contiene victoria y estado cerrado. |
| Progresión | El registro pasa de 2092 a 2610 XP y de 685 a 840 XP. Las fichas finales coinciden y no tienen pagos ni botín pendientes. Se registró una venta de tres bandidos por 219 denares. |
| Reutilización de jugador | Al volver con 840 XP se reutilizó una tropa con 2092. `warband_coop_host.log` confirma que la DLL corrigió el valor a 840 y nivel 2. No demuestra dos correcciones simultáneas. |

Es una muestra de dos entornos. Las dos fichas de prueba terminan sin grupos de soldados, por lo que esta muestra no valida la restauración de mejoras ni heridos. Los tamaños de los mundos y sus respaldos permiten comprobar su presencia. Para validar todo el contenido de un `.sav` hace falta cargarlo en el motor y comparar el estado anterior. No se verificaron reinicios forzados, disco lleno, partidas antiguas migradas ni dos cuentas reales de Steam.

## Qué se guarda y quién lo restaura

Las referencias C corresponden a [module_coop_scripts.py](../wse2work/Native-Coop-master/module_coop_scripts.py), T a [module_simple_triggers.py](../wse2work/Native-Coop-master/module_simple_triggers.py) y M a [module_scripts.py](../wse2work/Native-Coop-master/module_scripts.py). Los números señalan líneas de esta revisión.

| Área | Escritura, lectura y observaciones |
|---|---|
| Mundo | [Lanzador normal](../deploy/scripts/coop_launch_all.bat) con `--load-game` y slot 0. [Debug](../deploy/scripts/coop_launch_all_debug.bat) usa slot 1 del mismo módulo. [Dos jugadores](../tools/local_two_players.py) usa WTLocalTest y slot 2. Los mundos van en `Documents/Mount&Blade Warband WSE2/<módulo>/Savegames`. El respaldo se llama `last_savegame_backup.sav`. |
| Frecuencia y salida | T 4643–4676 y C 8082–8107, 10490–10536. Cada 300 horas de campaña, o 75 en debug, se guardan los jugadores activos y luego el mundo. Al salir se reactiva la partida del jugador, se guarda la ficha y se liberan bloqueos. El último jugador programa el mundo para el siguiente ciclo. Cerrar inmediatamente el servidor puede impedirlo. |
| Reinicio | M 51224–51239, T 161 y C 10439–10487. Al cargar se reinician batallas, bloqueos, marcas de misiones y grupos temporales. Esto permite reutilizar índices. Hay que distinguir sesiones abandonadas de resultados ya finalizados. |
| Identidad | C 8025–8078, 9889–9926 y 10257–10348, T 4744–4768. En `WSE/<módulo>` se usa el identificador Steam o, si es cero, el nombre. La carga tardía por nombre puede separar el progreso de Steam. La prueba local usa nombres distintos intencionadamente. La ficha solo se guarda si está lista. |
| Ficha y progreso | C 8109–8268 y 8638–8781. Se reconstruye el diccionario, conservando campos auxiliares. Atributos, habilidades, competencias, puntos sin gastar, oro, renombre y XP tienen rutas de carga. La XP negativa se corrige al final del cuadro en [set_xp.c](../src/set_xp.c). El nivel se deriva de XP en esa ruta. |
| Inventario | C 8269–8307, 8760–8822 y 20556–20760. Equipo 0–9 y mochila 10–105, con modificadores y cantidades. Se limpian huecos y se validan recuentos por tipo contra la ficha anterior. Dos consumibles iguales con cantidades distintas se reasignan por posición y cantidad disponible. Probar intercambios con deterioro y cierre de pantalla. |
| Posición y grupo | C 8309–8410, 8841–8967. X e Y se guardan con multiplicador 1, con pérdida de precisión. Se restauran estandarte, moral, grupos por tipo, tamaño, heridos, XP, mejoras y prisioneros. El héroe jugador se vincula aparte. La niña de la misión se restaura desde su encargo. |
| Compañeros y salud | C 8342–8390, 8916–8932, 14124–14136 y 19841–19847. Se guarda la pertenencia del compañero al grupo. La ficha no contiene una copia independiente de todo su equipo, habilidades y XP. Los héroes y su salud también dependen del mundo y del resultado de combate. Probar cambios y reinicio antes de declarar persistencia completa. |
| Relaciones, misiones y economía | C 8437–8602, 12314–12338, 13173 y 21028. Se preservan relaciones y encuentros, ofertas, encargos, deuda, plazos, salarios, comida, deterioro, moral, reino, juramento y renovación. Las referencias a grupos, centros y objetivos dependen del mundo cargado. El honor completo y el equipo de compañeros mantienen sus limitaciones. |
| Cautiverio y asedios | C 8413–8437, 8527–8538, 10231–10245, 10863 y 20260–20304. Se conservan captor, plantilla, plazo, rescate, centro y consecuencias pendientes. Se consume el resultado antes de procesar la captura por derrota. Probar una interrupción en ese punto, además de retirada, rescate y desaparición del captor. |
| Batalla | C 4948, 10118–10247, 19785–19847 y 20288–20304. El servidor de batalla publica el resultado. Campaña lo distribuye por participante y aplica pendientes a la ficha cargada. Un guardado ordinario conserva pagos pendientes. El guardado de consumo los borra junto con la actualización de la ficha. |

## Hallazgos priorizados

Los mecanismos descritos se constatan en el código. Las pérdidas por fallos intermedios son escenarios deducidos salvo que se indique evidencia de ejecución.

| Prioridad | Hallazgo e impacto | Cambio y criterio de aceptación |
|---|---|---|
| P0 | **Una ficha dañada puede parecer nueva.** C 8150–8157 y 8654–8663. Se copia la anterior si existe `char_level`. El cargador mira el archivo principal y la falta de esa clave lleva a creación. No intenta recuperar la copia. Una ficha incompleta con nivel también puede desplazar una copia buena. | Distinguir ausencia, error y formato incompatible. Validar versión, estructura y rangos antes de rotar. Conservar la generación buena y bloquear la creación si hay indicios de una partida previa. |
| P0 | **El guardado manual es parcial.** M 51299–51304 llama a `coop_world_save` y responde que ha guardado. Omite el recorrido de personajes de `coop_save_all`. El propio comentario de M 51224 indica que el callback se ejecuta incluso si falla la escritura. C 8629–8634 tampoco relee la ficha antes de anunciar el guardado. | Hacer que el comando use el recorrido completo, distinguir solicitud de confirmación y verificar el resultado. Simular fallo de escritura y conservar la generación anterior. |
| P0 | **Resultado cerrado demasiado pronto.** C 10439–10449 y 19827–19837. El arranque cambia todas las batallas a 0, incluso una terminada en estado 4. Durante el retorno, el cierre se escribe antes que las bajas y pagos individuales. Una caída puede dejar cero o solo parte de los jugadores actualizados. | Asignar un identificador duradero por batalla, registrar los destinatarios y confirmar cada aplicación. Al reiniciar, completar solo las pendientes antes de liberar el servidor. |
| P1 | **Mundo y fichas pueden pertenecer a momentos o campañas diferentes.** C 8054–8078 no incluye el slot del mundo en el nombre. Normal y debug de NativeCoop comparten fichas. Una ficha puede avanzar entre dos guardados del mundo. | Separar por campaña y guardar un identificador común de generación. Migrar explícitamente los archivos previos. Restaurar una generación compatible de mundo, fichas, reservas y batallas. |
| P1 | **Botín sin confirmar.** C 19455–19476 y 19531–19541 ponen `char_loot_n` a cero al enviar la oferta. El inventario final se guarda después de Return. Desconectarse mientras la pantalla está abierta puede perder la oferta. | Conservar oferta e identificador hasta guardar el inventario confirmado. Reabrir si falta confirmación y rechazar la segunda aplicación del mismo retorno. |
| P1 | **Prisioneros en dos escrituras.** C 22152–22238 descuenta la reserva antes de guardar el grupo receptor. Un corte entre ambas puede perder al prisionero. Un jugador desconectado conserva acceso hasta que termine o entre en otra batalla. | Registrar la transferencia y reconciliarla al cargar. La suma de capturados, disponibles y liberados debe coincidir con los heridos capturables. |
| P1 | **Cambios locales pendientes sin acuse.** C 11339–11396 usa un único `coop_client_outbox` por instalación y módulo. Tras enviar los eventos borra el archivo sin esperar al servidor. Cambiar de perfil antes del reenvío puede aplicar cambios a otro personaje. | Vincular cada cola al servidor, campaña y personaje. Confirmar operaciones por identificador antes de borrarlas. Probar dos desconexiones seguidas y cambio de perfil. **Implementado** el 30-12-2026, falta jugarlo. Ver la [guía de continuidad](continuidad-claude.md). |
| P1 | **Identidad tardía y correcciones simultáneas de XP.** T 4744–4768 y C 10257–10279 fijan la primera identidad aceptada. C 8715–8760 y la DLL usan un único conjunto de variables para corregir XP a la baja. Dos solicitudes antes de procesarlas pueden sobrescribirse. | Separar el modo LAN explícito de una identidad Steam todavía pendiente y procesar correcciones por jugador. Comprobar dos fichas de nivel bajo sobre índices de nivel alto en el mismo ciclo. |
| P2 | **Compatibilidad y referencias antiguas.** C 9011–9044 y 17620–17622. Ambas fichas de prueba conservan un identificador de enemigo local con la batalla dedicada cerrada. Es un dato residual posible, sin evidencia de daño. La ficha no declara versión propia del esquema. | Comprobar el contexto de la pelea local y la vigencia del grupo antes de usar el identificador. Versionar claves y probar una migración con ranura 9 ausente. |

## Cómo repetir la inspección

Con el servidor detenido o en una copia estable, desde la raíz del repositorio en PowerShell, ejecutar lo siguiente.

```powershell
$test = Join-Path $env:LOCALAPPDATA 'WarbandTogether\TwoPlayers\Server'
$worlds = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Mount&Blade Warband WSE2'
python.exe -B tools/audit_saves.py "$test\WSE\WTLocalTest" --world "$worlds\WTLocalTest\Savegames\sg02.sav"
```

La herramienta de solo lectura comprueba cabecera DESW v2, longitudes, claves duplicadas, campos básicos, pares de respaldo, equipo, mochila y límites de grupos. Para el mundo informa de presencia y tamaño. Un código de salida 1 pide revisión. Una primera ficha puede carecer todavía de respaldo. Una versión antigua puede carecer de campos recientes. El informe evita imprimir nombres de perfil. Se rechazaron nueve muestras inválidas construidas en memoria, entre ellas un registro truncado, una clave duplicada y más heridos que soldados.

## Pruebas de aceptación pendientes

Usar una copia desechable del entorno completo, incluidos archivos del servidor, colas de ambos clientes y carpeta de mundos. Conservar fuera de esa copia la generación inicial. Los siguientes escenarios siguen pendientes de ejecución dentro de Warband.

1. **Cierre normal.** Anotar fichas de A y B con objetos repetidos y modificadores distintos, comida parcial, oro, XP, heridos, mejoras, compañeros y prisioneros. Salir A y luego B, esperar el guardado, reiniciar y entrar en orden inverso. Comparar valores, hora, posiciones y propiedad de grupos. Repetir tras `campaign_save` y autoguardado.
2. **Recuperación.** En copias independientes probar archivo ausente, truncado, nivel presente con grupos incompletos, respaldo antiguo y escritura fallida. Ningún caso debe sobrescribir el último estado válido ni mezclar mundos.
3. **Combate.** Interrumpir tras publicarse el estado 4, a mitad del reparto, con botín abierto, tras Return y durante la última captura. Repetir la conexión dos veces. Verificar una sola aplicación de bajas, XP, objetos, oro, fama y prisioneros por destinatario.
4. **Campaña.** Cambiar equipo de compañero, comerciar, entregar una misión, cambiar relaciones, cobrar sueldo y jurar vasallaje. Reiniciar entre cada cambio y su siguiente plazo. Comprobar también guarnición, captor, rescate, liberación de centros y objetivos de misión.
5. **Identidad y concurrencia.** Repetir con dos entradas simultáneas, Steam demorado, perfiles LAN distintos, desconexión durante visita y cambio de servidor. Ninguna ficha, deuda, cola o recompensa debe pasar de un personaje a otro.
