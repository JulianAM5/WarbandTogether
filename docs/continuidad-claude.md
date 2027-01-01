# Warband Together · Guía para continuar con Claude

El objetivo es trasladar la campaña de Mount & Blade Warband Native a un mundo cooperativo persistente. Cada jugador tiene su personaje y grupo. El servidor de campaña debe decidir y guardar las consecuencias individuales aunque un jugador se desconecte.

**Siguiente desarrollo recomendado — etapa 1 de [vasallaje y feudos](auditoria-vasallaje-feudos.md).** Probar V1–V4 y revisar cambios de señor, pago, renovación y entrada a combates campales. El bloqueo de refuerzos contra el propio reino en campo abierto sigue siendo una propuesta. Antes de adjudicar tierras, repetir S16–S18. La revisión del título debe cambiar aunque la bandera siga igual. Consultar las seis etapas en `vassalage_stages` de [roadmap.json](../roadmap.json).

**Validación pendiente de asedios — S7–S18 con dos jugadores.** El campamento, la defensa y el [asalto a las murallas](auditoria-asedios.md) están implementados en WTLocalTest y pendientes de prueba en partida. Por decisión de Julián, las torres tardan la mitad y la victoria atacante en la muralla decide la conquista. Las calles y la sala quedan fuera del asedio cooperativo. La etapa 6 también está en pruebas. Comprobar el crédito del líder tras volver en orden inverso, la guardia y el rescate de un cautivo desconectado.

## Antes de editar

La base revisada está integrada en `main` mediante `b435345` (PR #10), con el mismo contenido que `6550c59` de `captivity-and-rescue`. Comprobar que la rama de trabajo incluye esos cambios antes de continuar. Revisar `git status --short` y `git diff` para preservar cualquier trabajo local.

El gestor escribe `initial` y `branch` en `coop server cfg initial.wsedict`. La rama se deriva de la identidad de campaña y de la última restauración. Se conserva al reanudar, incluso tras visitar otra campaña, y cambia al restaurar una copia. La prueba `test_server_branch_survives_resume_but_changes_on_switch_and_restore` verifica el archivo que lee el servidor. Las 18 pruebas automatizadas pasan. Para actualizar desde una versión que omitía `branch`, terminar primero las batallas locales pendientes y confirmar la entrega de sus resultados, ya que las fichas con rama cero dejan de coincidir.

Consultar el [roadmap](../ROADMAP.md) y su [versión JSON](../roadmap.json) juntos. La [auditoría de derrotas](auditoria-derrotas-cautiverio.md) compara con Native y define las pruebas. Sus hallazgos originales preceden a la etapa 1. En D6, interrumpir el envío del informe WSE antes de la confirmación del servidor. La referencia al antiguo INI quedó obsoleta. Buscar las funciones por nombre porque las líneas cambiaron.

## Qué conviene preservar

- **Batallas.** Julián probó con dos clientes órdenes, composición de tropas, botín, bajas, experiencia, selección y reparto de prisioneros y armas equipadas. También se corrigió el bloqueo al salir del botín en batallas consecutivas. La sospecha de que el iniciador recibía siempre todos los prisioneros fue retirada.
- **Guardado.** Las tres etapas recibieron comentarios positivos. Conservar la entrega de resultados pendientes, las copias completas, la recuperación y el aislamiento por campaña. Una restauración debe impedir aplicar resultados de una rama anterior. Ver [auditoría de guardado](auditoria-guardado-carga.md) y [gestor de campañas](../deploy/scripts/coop_campaign_store.py).
- **Derrotas y retiradas, etapa 1.** El [módulo de derrotas](../wse2work/Native-Coop-master/module_coop_defeat.py) identifica cada informe local por rama y encuentro, conserva el informe hasta recibir confirmación y atribuye las bajas por origen. La captura se decide después de las bajas según los efectivos aptos de cada participante. El iniciador tiene prioridad para retirarse. Si se desconecta, manda el primer participante registrado que siga conectado. Si vuelve, recupera el mando. Hay retaguardia y rendición. La rendición evita la lesión permanente. La integración con misiones y efectos políticos sigue parcial.
- **Evidencia.** Las 18 pruebas de Python pasaron en la auditoría de asedios. Julián informó de 145 comprobaciones de WSE2 sin clientes. En la etapa 1 de derrotas se probó el informe con 12 tipos de tropa y 24 bajas simuladas. Se rechazó un informe incompleto y el reenvío no duplicó bajas. El comentario posterior de Julián fue favorable, sin resultados separados para cada caso. Mantener como regresiones D1–D7, especialmente asedios, desconexión del iniciador, entregas interrumpidas y retorno en orden inverso.

## Trabajo previo y verificaciones pendientes

### Etapa 2 · Cautiverio y rescate económico · implementada, validación parcial

El código está en [module_coop_scripts.py](../wse2work/Native-Coop-master/module_coop_scripts.py) (`coop_captivity_*`) y en el [módulo de derrotas](../wse2work/Native-Coop-master/module_coop_defeat.py) (`cf_coop_captor_holds`, `coop_captive_*`).

1. **C1 — identidad y tiempo.** El captor recibe una marca persistente en `slot_party_coop_captor_token`, guardada con el mundo. La ficha conserva esa marca y la facción. `cf_coop_captor_holds` rechaza un ID reutilizado, un captor vencido y un centro con otro dueño. Vencer al captor anula la marca, también para cautivos ausentes. Una derrota entregada con retraso comprueba la misma marca. Las fichas anteriores se aceptan y se marcan al conectar.
2. **C2 — fortaleza.** Se contrastó con Native y no hizo falta cambiar la tirada ni el precio.
3. **C3 — pago único.** Cada oferta lleva un número que nunca se reinicia. La respuesta debe nombrar la oferta abierta. Oro, ficha libre y posición se publican en una sola entrega recuperable.
4. **C4 — control.** El servidor rechaza también equipo, tropas, comercio de visita en cola, deuda del gremio y órdenes de retirada, y devuelve al cliente su inventario correcto. El servidor de batalla expulsa a un cautivo que se conecte directamente. Los menús de encuentro y de centro nombran a los jugadores retenidos, que no son prisioneros del captor.

**Probado automáticamente en WSE2, sin clientes.** Recarga antes y después del vencimiento, ficha antigua, captor vencido con el cautivo ausente, cambio de dueño, oferta equivocada, rechazada, repetida o tardía, oro insuficiente, corte antes y durante la publicación del pago, filtro de acciones, derrota tardía con marca válida e inválida, y tirada de fortaleza con oro inferior, igual y superior. La sonda usó el jugador 0 del servidor en una copia temporal y no se conserva en el repositorio.

**Pendiente en partida.** Menús, cámara y control al quedar libre. Cambio de equipo rechazado con el inventario abierto. Entrada con B durante la captura. La reutilización real de un ID no se pudo provocar en 200 creaciones de grupos. Las misiones de escolta siguen su curso durante el cautiverio y no se adaptó el evento individual de Native `event_player_captured_as_prisoner`.

### Etapa 3 · Rescate por otro jugador · implementada, validación parcial

1. **Liberación.** `coop_captivity_release_party_captives` libera a los conectados, avisa de los ausentes y anula la marca del captor. `coop_center_changed_flag` la llama en cada ruta que cambia el dueño de un centro. Un ausente vuelve libre aunque la fortaleza se recupere antes de su regreso.
2. **Salida.** Quien es liberado en un centro aparece a su lado. Los grupos cercanos lo ignoran un tiempo, como en Native. La oferta de rescate abierta queda anulada.
3. **Lista de cautivos.** `coop captives.wsedict` guarda nombre, captor y marca de cada cautivo, también de los ausentes. Solo informa. Manda la ficha, y la lista se rehace si se pierde. Se publica en la misma entrega que la ficha. `local_two_players.py` acepta ese archivo como destino de una entrega pendiente. Una versión anterior de esa herramienta la rechazaría.
4. **Objetivo.** La tecla H abre la lista en el mapa. El captor muestra a quién retiene junto a su nombre, y el motor solo dibuja ese texto si el grupo está a la vista. El menú no indica la posición de un captor móvil.

**Probado automáticamente en WSE2, sin clientes.** 22 comprobaciones: rescate fallido con la rutina real de derrota, victoria de la IA con dos cautivos del mismo captor, segunda victoria sin efecto, conquista con oferta abierta, castillo perdido y recuperado con el cautivo ausente, cambio de dueño por cesión y por deserción de un señor, corte antes de publicar, lista perdida y captor disuelto. Las 32 de la etapa 2 siguen pasando.

**Visto en partida el 30-12-2026, con la etapa 2.** Según los registros de la campaña B, los bandidos capturaron a Bubu_2 con plazo hasta la hora 162. El servidor se reinició, Bubu luchó contra ellos, perdió y quedó preso del mismo grupo. Bubu_2 volvió en la hora 172 y salió por fuga. Coincide con C1 y con la primera mitad de R4.

**Segunda partida del 30-12-2026, con la etapa 3.** Julián confirma que la tecla H funciona y que vencer al captor libera al cautivo. Los registros aportan dos matices.

- A las 21:03:34 Bubu_2 salió liberado (estado 7) porque su captor cayó sin que combatiera ningún jugador. Es la ruta de R3.
- A las 21:05:50 salió por fuga (estado 4) mientras Bubu aún peleaba contra su captor en el servidor dedicado. La victoria se aplicó a las 21:06:33. R1 en dedicado sigue sin confirmar.

**Plazo durante el rescate.** Las 18–29 horas de campaña equivalen a unos dos minutos reales, así que el cautivo escapaba antes de la victoria. Ahora `coop_captivity_tick` espera mientras un jugador pelea contra el captor (`cf_coop_captor_fights_player`). En el dedicado usa `slot_party_coop_battle_slot`. En local, también en asaltos, usa `slot_party_coop_local_fight_until`, que se borra con el resultado y caduca si el rescatador no vuelve. La espera máxima es de 45 horas de campaña, unos tres minutos reales, por decisión de Julián. En local cuenta desde que empieza el combate. En el dedicado, desde que vence el plazo. En un combate más largo el cautivo puede escapar antes de la victoria. Si el rescate fracasa, el cautivo escapa en la hora siguiente. En una fortaleza se reanuda la tirada. Pasó 12 comprobaciones en el motor, con victoria, retirada, abandono y asalto locales reales.

**Pendiente en partida.**

- **R1.** Vencer al captor en combate local. En el dedicado quedó confirmado a las 21:31:51 del 30-12-2026, con el plazo en espera desde las 21:30:38. El cautivo debe leer que sus captores han sido derrotados, no que ha escapado.
- **R2.** Conquistar la fortaleza con el cautivo desconectado, guardar y comprobar su regreso. Caso pendiente en partida.
- **R3.** La reutilización real de un ID no se pudo provocar.
- **Interfaz.** Etiqueta del captor al entrar y salir de la vista, avisos de liberación, y rescate con el menú de oferta abierto.

La participación del cautivo en su propia liberación es una decisión opcional posterior.

### Cambios de visita al desconectar · visita confirmada, faltan cortes en partida

Lo hecho dentro de una ciudad (comercio, tropas, prisioneros, misiones, relaciones) se guarda en una cola del cliente y se envía al volver al mapa. Antes se borraba al enviarla.

1. **Número de visita.** La ficha guarda `char_visit_id`. El cliente nombra la cola con ese número y la rama de campaña (`coop client visit RAMA NÚMERO.wsedict`). Otro personaje, otra campaña o una copia restaurada no la recogen.
2. **Envío.** `coop_cli_visit_begin`, los eventos sin cambios y `coop_cli_visit_end`. El servidor reúne las filas y no aplica nada hasta tener el lote completo.
3. **Aplicación única.** `coop_ev_cli_visit_end` ejecuta el lote dentro de una sola entrega recuperable, junto con el cambio de número. Los manejadores de esos eventos no deben abrir ni confirmar entregas propias.
4. **Confirmación.** El servidor comunica el número vigente y el último guardado (`coop_srv_visit`), también en cada entrada. El cliente borra la cola solo entonces. Las filas añadidas después del envío pasan a la visita siguiente.

Julián lo jugó el 30-12-2026 y le pareció correcto, sin detallar cada caso. Pasaron 21 comprobaciones en el motor. Cubren corte a mitad del lote, repetición, número de filas erróneo, otra rama, otro personaje, almacenamiento bloqueado, corte antes y durante la publicación, y la cola de una versión anterior.

**Pendiente en partida.** Comprar, vender prisioneros y aceptar una misión en una visita. Al volver debe aparecer «N visit changes saved.». Repetir cerrando el cliente dentro de la ciudad y justo al regresar, y comprobar que oro y objetos cambian una sola vez.

### Equipo y puntos de los compañeros · equipo confirmado, faltan combate y puntos

Antes no había forma de equipar a un compañero. Hablar abre solo su ficha, el servidor no enviaba su equipo al cliente y este solo existía en el archivo del mundo. El código está en [module_coop_companions.py](../wse2work/Native-Coop-master/module_coop_companions.py).

1. **Guardado.** La ficha del jugador contiene un registro `char_comp_TROPA_CAMPO` por compañero, con equipo, atributos, habilidades, competencias, puntos y experiencia. Un objeto traspasado sale de la mochila y llega al compañero en el mismo guardado. Al volver el jugador, su ficha manda sobre un mundo más antiguo.
2. **Interfaz.** La tecla K en el mapa lista los compañeros y abre `change_screen_equip_other` desde ese menú. El motor ignora esa orden si se da desde un disparador del mapa. Los puntos se gastan en la ficha que abre Hablar desde la ventana de grupo.
3. **Comprobación.** `coop_inv_check_counts` cuenta juntos los objetos del jugador y de sus compañeros, y acepta o deshace el lote entero. `coop_comp_spend` limita las subidas a los puntos disponibles.
4. **Cortes.** Si la conexión cae a mitad de un cambio de inventario, `coop_inv_drop_open_batch` lo deshace antes del guardado de salida. Protege también el inventario del jugador.
5. **Batallas.** El resultado del dedicado solo devuelve la salud del compañero. Antes reponía el equipo que tenía al empezar.

Pasaron 20 comprobaciones en el motor. Julián confirmó en partida el 30-12-2026 que la ventana se abre, que el equipo se puede cambiar y que se conserva entre sesiones.

**Pendiente en partida.** Llevar al compañero a un combate local y a otro dedicado y ver su equipo. Subirle de nivel y gastar puntos. Cerrar el cliente justo al cerrar la ventana.

### Minimapa en batallas del servidor dedicado · visto en partida, faltan casos

Retroceso muestra u oculta el mapa de Native en batallas de campo y asedios. El código está en [module_coop_minimap.py](../wse2work/Native-Coop-master/module_coop_minimap.py). El dedicado avisa de los cambios de mando y el cliente dibuja el mapa sin capturar el ratón. Por decisión de Julián no incluye el panel de órdenes.

Cerrar una presentación cierra todas las abiertas. Por eso el mapa se oculta en vez de cerrarse, y el disparador de la misión lo recupera tras la tabla de puntuación o el menú. Las tropas propias salen en verde solo si el cliente conoce su grupo. Si no, se ven como aliadas.

Julián lo vio en partida el 30-12-2026 y le pareció bien. No indicó si sus tropas salían en verde.

**Pendiente en partida.** Color de las tropas propias, asedios, abrir la tabla con Tab y el menú con Escape, morir, recibir refuerzos y pulsar Retroceso al escribir en el chat.

### Misiones, recompensas y cortes · juego confirmado, faltan casos de recuperación

La revisión del 30-12-2026 encontró cuatro fallos en `QUEST SYNC`. Los tres primeros se reprodujeron en el motor.

1. **Misión sin su grupo.** La ficha se guardaba al aceptar y el mundo hasta 20 minutos después. Tras un cierre brusco, los secuestradores ausentes daban la misión por ganada, el rebaño ausente costaba 1000 denarios y un ID reutilizado permitía apropiarse de otra caravana. Ahora aceptar una misión que crea un grupo guarda también el mundo. El grupo lleva una marca (`slot_party_coop_quest_token`) que la ficha repite (`char_quest_N_token`). El mundo recuerda las últimas 512 marcas. Si la ficha nombra una que ese mundo nunca tuvo, la misión se anula sin premio ni castigo y se devuelve el rescate adelantado.
2. **Chica rescatada y cautiverio.** Native sorteaba su destino como si fuera un compañero y podía acabar presa en un castillo. Ahora se aparta durante el cautiverio y vuelve al quedar libre. En Native la misión fracasa. Aquí se conserva por decisión cooperativa.
3. **Entrega el último día.** `coop_quest_tick` espera a que el cliente envíe su cola de visita o avise de que está vacía (`slot_visit_settled`).
4. **Pago en dos escrituras.** El estado de la misión y su recompensa salen en una sola entrega recuperable, también en el pago del rescate desde el mapa.

Pasaron 19 comprobaciones en el motor. Julián lo jugó y le pareció correcto, sin detallar cada caso. Los plazos siguen corriendo mientras un jugador está desconectado si otro mantiene viva la campaña. No se cambió.

**Pendiente en partida.** Aceptar una caravana o un rebaño, cerrar la ventana del servidor sin salir antes y comprobar que la misión continúa. Ser capturado con la chica. Entregar vino el último día.

### Contrato, paga y lealtad · revisado, falta probarlo en partida

El servicio vive en la ficha (`char_kingdom*`) y `coop_kingdom_hydrate` lo rehace al entrar. La revisión del 30-12-2026 corrigió dos fallos.

1. **Conquista para el reino equivocado.** Al aplicar un asalto dedicado se usaba el reino que tuviera entonces quien lo inició. Si no había vuelto, el centro pasaba al reino de su compañero. Si su ficha aún no había cargado, no pasaba a ningún reino. Ahora el archivo de batalla guarda la facción del iniciador al empezar (`battle_host_faction`). Si ese reino cayó mientras tanto, el centro va a la facción común.
2. **Día de paga en varias escrituras.** Calendario, deuda y oro salen en una sola entrega recuperable. Con el almacenamiento bloqueado la paga espera y se cobra una vez.

Pasaron 19 comprobaciones en el motor. Cubren anticipo único, recarga del contrato, paga, fin de mes, renovación, juramento, liberación por el rey y caída del reino.

**Lealtad.** Para asedios, B ya impide atacar al reino que se sirve. La participación en batallas campales sigue pendiente de decisión.

**Pendiente en partida.** Firmar un contrato, esperar un día de paga y recargar. Jurar vasallaje. Asaltar un castillo con dos jugadores de reinos distintos y que vuelva primero quien no lo inició.

## Cinco fases del proyecto

Las etapas anteriores atraviesan las fases 1 y 2. El roadmap registra 207 tareas de tamaños distintos. Solo 46 figuran como `Works`. El resto incluye trabajo ya implementado pendiente de validación.

| Fase | Funcionales / total | Prioridades pendientes |
|---|---:|---|
| 1. Aventurero | 33 / 121 | Probar los puntos de compañeros, su equipo en batalla y los cortes durante visitas. Revisar comercio, misiones, pueblos, informes, pausa e identidad Steam. |
| 2. Campaña militar | 13 / 59 | Reserva del centro, fuerzas y bajas, campamento, defensa, combate por fases y conquista. |
| 3. Mercenario y vasallo | 0 / 16 | Servicio y lealtad, títulos, guarniciones y prisiones, hacienda, obras, política y campañas. Ver V1–V16. |
| 4. Nobleza y economía | 0 / 5 | Empresas, cortejo y matrimonio persistentes, misiones de compañeros, banquetes e intriga política. |
| 5. Soberanía | 0 / 6 | Pretendientes, reino propio, gobierno, diplomacia, reclutamiento de vasallos y combate entre jugadores de reinos enemigos. |

Las [seis etapas de asedios](auditoria-asedios.md) agrupan tareas de las fases existentes. Quedan abiertas la lealtad al entrar con B en batallas campales y la política de plazos para ausentes.

## Compilar y probar sin tocar la partida habitual

Desde la raíz del proyecto en PowerShell, con los procesos de prueba cerrados y las dependencias de [compilación](BUILD.md) disponibles, ejecutar

```powershell
python.exe -B -m unittest discover -s tools
python.exe -B tools/local_two_players.py --prepare
git diff --check
```

El segundo comando prepara servidor y dos clientes sin abrir el juego en `%LOCALAPPDATA%\WarbandTogether\TwoPlayers`. Usar [campaña B](../coop_launch_test_2players_B.bat) con dos perfiles distintos para pruebas de riesgo. B usa el slot 3 y [A](../coop_launch_test_2players.bat) el 2. Conservar la instalación habitual de NativeCoop. Ejecutar `campaign_save` antes de probar y verificar la copia completa. Simular cortes solo en copias temporales.

Para reproducir errores, registrar jugador, campaña, hora, captor, propietario, saldo, tropas, objetos y orden de reconexión. Conservar `rgl_log.txt` de clientes y servidores, `warband_coop_host.log` y mensajes `[CAPTIVITY]`, `[DELIVERY]`, `[BATTLE RESULTS]`, `[RETREAT]` y `[CAMPAIGN]`. Actualizar ambos roadmaps según la evidencia.
