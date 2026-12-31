# Warband Together · Guía para continuar con Claude

El objetivo es trasladar la campaña de Mount & Blade Warband Native a un mundo cooperativo persistente. Cada jugador tiene su personaje y grupo. El servidor de campaña debe decidir y guardar las consecuencias individuales aunque un jugador se desconecte.

**Siguiente tarea recomendada — etapa 2 de derrotas, cautiverio y rescate económico.** Las tres etapas de guardado ya están implementadas. La etapa 1 de derrotas tuvo una primera prueba favorable de Julián. Falta documentar los casos extremos D1–D7 uno a uno.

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

### Etapa 2 · Cautiverio y rescate económico

Empezar en [module_coop_scripts.py](../wse2work/Native-Coop-master/module_coop_scripts.py). Ya existen registro, seguimiento, ofertas, fuga y liberación. Seguir el recorrido de una ficha desde la captura hasta la reconexión antes de ampliar los datos persistentes.

1. **C1 — identidad y tiempo.** Revisar `coop_captivity_record_set`, `coop_captivity_hydrate` y `coop_captivity_tick`. La ficha conserva captor, plantilla, modalidad, plazo y precio. Distinguir una patrulla nueva que reutiliza un ID y un centro que cambia de dueño. Mantener compatibilidad con fichas anteriores. Probar reconexión antes y después del vencimiento. En campo la fuga se programa a 18–29 horas de campaña.
2. **C2 — fortaleza.** Conservar las revisiones cada 16–21 horas y el intercambio por relación no negativa con el reino captor. En `coop_captivity_castle_check`, contrastar la tirada 0–9 con Native. De 0 a 3 se ofrece pagar si el oro supera estrictamente `100 + 50 × nivel + piso(oro / 20)`. Si no se ofrece pago, una tirada menor que 7 da intercambio. De 7 a 9 se espera. Probar oro inferior, igual y superior al precio.
3. **C3 — pago único.** Dar identidad persistente a cada oferta. En `coop_ev_cli_captivity_ransom_answer` validar ficha, oferta vigente y fondos en el servidor. Guardar cobro y liberación de forma recuperable. Probar doble aceptación, respuesta vieja, rechazo, recarga con oferta abierta y corte durante el pago. Una oferta rechazada o vencida nunca cobra. Rechazar reinicia la espera.
4. **C4 — control.** Revisar `cf_coop_captive_refuses_event`, `coop_captivity_push_state` y `coop_captivity_release`. Bloquear movimiento, comercio, reclutamiento, equipo, entrada con B y acciones incompatibles en cola. Preservar entregas válidas anteriores. Restaurar grupo, cámara y menús una sola vez. Mostrar al cautivo sin ocupar una plaza ordinaria, duplicarlo ni permitir su venta. Revisar escoltas, misiones y compañeros afectados.

**Cierre de etapa** — ejecutar C1–C4 con dos perfiles, guardar y recargar, comparar captor, hora, saldo y control recuperado. Documentar por separado lo probado automáticamente y lo pendiente en partida.

### Etapa 3 · Rescate por otro jugador

Ya hay avisos y rutas de liberación para conectados. Revisar `coop_captivity_release_party_captives` y registrar también liberaciones de ausentes. Añadir un objetivo que respete la visibilidad del mapa y desaparezca al liberar. Interrumpir ofertas pendientes al producirse un rescate.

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
