# Warband Together · Guía para continuar con Claude

El objetivo es trasladar la campaña de Mount & Blade Warband Native a un mundo cooperativo persistente. Cada jugador tiene su personaje y grupo. El servidor de campaña debe decidir y guardar las consecuencias individuales aunque un jugador se desconecte.

**Siguiente tarea recomendada — probar C1–C4 con dos clientes y continuar con la etapa 3, rescate por otro jugador.** La etapa 2 está implementada y probada en el motor sin clientes. Falta jugarla. Las tres etapas de guardado ya están implementadas. La etapa 1 de derrotas tuvo una primera prueba favorable de Julián. Falta documentar los casos extremos D1–D7 uno a uno.

## Antes de editar

Partir de la última versión de `main` de [JulianAM5/WarbandTogether](https://github.com/JulianAM5/WarbandTogether). Revisar `git status --short` y `git diff` para preservar cualquier trabajo local.

El gestor escribe `initial` y `branch` en `coop server cfg initial.wsedict`. La rama se deriva de la identidad de campaña y de la última restauración. Se conserva al reanudar, incluso tras visitar otra campaña, y cambia al restaurar una copia. La prueba `test_server_branch_survives_resume_but_changes_on_switch_and_restore` verifica el archivo que lee el servidor. Las 17 pruebas automatizadas pasan. Para actualizar desde una versión que omitía `branch`, terminar primero las batallas locales pendientes y confirmar la entrega de sus resultados, ya que las fichas con rama cero dejan de coincidir.

Consultar el [roadmap](../ROADMAP.md) y su [versión JSON](../roadmap.json) juntos. La [auditoría de derrotas](auditoria-derrotas-cautiverio.md) compara con Native y define las pruebas. Sus hallazgos originales preceden a la etapa 1. En D6, interrumpir el envío del informe WSE antes de la confirmación del servidor. La referencia al antiguo INI quedó obsoleta. Buscar las funciones por nombre porque las líneas cambiaron.

## Qué conviene preservar

- **Batallas.** Julián probó con dos clientes órdenes, composición de tropas, botín, bajas, experiencia, selección y reparto de prisioneros y armas equipadas. También se corrigió el bloqueo al salir del botín en batallas consecutivas. La sospecha de que el iniciador recibía siempre todos los prisioneros fue retirada.
- **Guardado.** Las tres etapas recibieron comentarios positivos. Conservar la entrega de resultados pendientes, las copias completas, la recuperación y el aislamiento por campaña. Una restauración debe impedir aplicar resultados de una rama anterior. Ver [auditoría de guardado](auditoria-guardado-carga.md) y [gestor de campañas](../deploy/scripts/coop_campaign_store.py).
- **Derrotas y retiradas, etapa 1.** El [módulo de derrotas](../wse2work/Native-Coop-master/module_coop_defeat.py) identifica cada informe local por rama y encuentro, conserva el informe hasta recibir confirmación y atribuye las bajas por origen. La captura se decide después de las bajas según los efectivos aptos de cada participante. El iniciador tiene prioridad para retirarse. Si se desconecta, manda el primer participante registrado que siga conectado. Si vuelve, recupera el mando. Hay retaguardia y rendición. La rendición evita la lesión permanente. La integración con misiones y efectos políticos sigue parcial.
- **Evidencia.** La compilación anterior pasó 17 pruebas automatizadas y una prueba aislada de WSE2 con 12 tipos de tropa y 24 bajas simuladas. Se rechazó un informe incompleto y el reenvío no duplicó bajas. El comentario posterior de Julián fue favorable, sin resultados separados para cada caso. Mantener como regresiones D1–D7, especialmente asedios, desconexión del iniciador, entregas interrumpidas y retorno en orden inverso.

## Prioridad inmediata de la alfa

### Etapa 2 · Cautiverio y rescate económico · implementada, falta probarla en partida

El código está en [module_coop_scripts.py](../wse2work/Native-Coop-master/module_coop_scripts.py) (`coop_captivity_*`) y en el [módulo de derrotas](../wse2work/Native-Coop-master/module_coop_defeat.py) (`cf_coop_captor_holds`, `coop_captive_*`).

1. **C1 — identidad y tiempo.** El captor recibe una marca persistente en `slot_party_coop_captor_token`, guardada con el mundo. La ficha conserva esa marca y la facción. `cf_coop_captor_holds` rechaza un ID reutilizado, un captor vencido y un centro con otro dueño. Vencer al captor anula la marca, también para cautivos ausentes. Una derrota entregada con retraso comprueba la misma marca. Las fichas anteriores se aceptan y se marcan al conectar.
2. **C2 — fortaleza.** Se contrastó con Native y no hizo falta cambiar la tirada ni el precio.
3. **C3 — pago único.** Cada oferta lleva un número que nunca se reinicia. La respuesta debe nombrar la oferta abierta. Oro, ficha libre y posición se publican en una sola entrega recuperable.
4. **C4 — control.** El servidor rechaza también equipo, tropas, comercio de visita en cola, deuda del gremio y órdenes de retirada, y devuelve al cliente su inventario correcto. El servidor de batalla expulsa a un cautivo que se conecte directamente. Los menús de encuentro y de centro nombran a los jugadores retenidos, que no son prisioneros del captor.

**Probado automáticamente en WSE2, sin clientes.** Recarga antes y después del vencimiento, ficha antigua, captor vencido con el cautivo ausente, cambio de dueño, oferta equivocada, rechazada, repetida o tardía, oro insuficiente, corte antes y durante la publicación del pago, filtro de acciones, derrota tardía con marca válida e inválida, y tirada de fortaleza con oro inferior, igual y superior. La sonda usó el jugador 0 del servidor en una copia temporal y no se conserva en el repositorio.

**Pendiente en partida.** Menús, cámara y control al quedar libre. Cambio de equipo rechazado con el inventario abierto. Lista de cautivos en el otro cliente. Entrada con B durante la captura. Liberación de un jugador conectado. La reutilización real de un ID no se pudo provocar en 200 creaciones de grupos. Las misiones de escolta siguen su curso durante el cautiverio y no se adaptó el evento individual de Native `event_player_captured_as_prisoner`.

### Etapa 3 · Rescate por otro jugador

Ya hay avisos y rutas de liberación para conectados. `coop_captivity_release_party_captives` ya anula la marca del captor, de modo que un ausente vuelve libre. Falta probarlo con conquista, guardado y regreso. Añadir un objetivo que respete la visibilidad del mapa y desaparezca al liberar. La liberación ya cierra la oferta pendiente. Falta comprobarlo con el menú abierto.

- **R1 y R2.** Vencer al captor en combate local y dedicado. Conquistar la fortaleza con el cautivo desconectado, guardar y comprobar su regreso libre.
- **R3 y R4.** Probar intervención de la IA, reutilización de ID, dos cautivos del mismo captor y rescate fallido. Una derrota o retirada del rescatador deja al cautivo en su estado previo. Una victoria libera una sola vez, sin cobros ni premios duplicados.

La participación del cautivo en su propia liberación es una decisión opcional posterior.

## Cinco fases del proyecto

Las etapas anteriores atraviesan las fases 1 y 2. El roadmap registra 201 tareas de tamaños distintos. Solo 46 figuran como `Works`. El resto incluye trabajo ya implementado pendiente de validación.

| Fase | Funcionales / total | Prioridades pendientes |
|---|---:|---|
| 1. Aventurero | 33 / 121 | Evitar pérdidas de equipo de compañeros y cambios de visita al desconectar. Revisar comercio, misiones, pueblos, informes, pausa e identidad Steam. |
| 2. Campaña militar | 13 / 53 | Cerrar cautiverio y rescates. Validar asedios, refuerzos, participación, bloqueos de centros y consecuencias de batalla. |
| 3. Mercenario y vasallo | 0 / 16 | Verificar contratos, paga y lealtad tras recargar. Completar órdenes del mariscal, feudos, guarniciones, rentas y noticias. |
| 4. Nobleza y economía | 0 / 5 | Empresas, cortejo y matrimonio persistentes, misiones de compañeros, banquetes e intriga política. |
| 5. Soberanía | 0 / 6 | Pretendientes, reino propio, gobierno, diplomacia, reclutamiento de vasallos y combate entre jugadores de reinos enemigos. |

Después de R1–R4, priorizar pérdidas de objetos y acciones pendientes antes de ampliar contenido. Continuar con crédito de misiones, bloqueos de asentamientos y validación de paga y lealtad.

## Compilar y probar sin tocar la partida habitual

Desde la raíz del proyecto en PowerShell, con los procesos de prueba cerrados y las dependencias de [compilación](BUILD.md) disponibles, ejecutar

```powershell
python.exe -B -m unittest discover -s tools
python.exe -B tools/local_two_players.py --prepare
git diff --check
```

El segundo comando prepara servidor y dos clientes sin abrir el juego en `%LOCALAPPDATA%\WarbandTogether\TwoPlayers`. Usar [campaña B](../coop_launch_test_2players_B.bat) con dos perfiles distintos para pruebas de riesgo. B usa el slot 3 y [A](../coop_launch_test_2players.bat) el 2. Conservar la instalación habitual de NativeCoop. Ejecutar `campaign_save` antes de probar y verificar la copia completa. Simular cortes solo en copias temporales.

Para reproducir errores, registrar jugador, campaña, hora, captor, propietario, saldo, tropas, objetos y orden de reconexión. Conservar `rgl_log.txt` de clientes y servidores, `warband_coop_host.log` y mensajes `[CAPTIVITY]`, `[DELIVERY]`, `[BATTLE RESULTS]`, `[RETREAT]` y `[CAMPAIGN]`. Actualizar ambos roadmaps según la evidencia.
