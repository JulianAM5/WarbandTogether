# Vasallaje, feudos y gestión territorial

**Dictamen.** El primer trabajo es asegurar la lealtad individual al cambiar de servicio y al incorporarse a un combate. Después se puede introducir una adjudicación que respete tanto la decisión del reino como el historial de la conquista. Hoy un jugador puede servir a un rey y conquistar para él. No puede recibir, administrar ni cobrar un feudo propio.

[Roadmap](../ROADMAP.md) · [Datos de planificación](../roadmap.json) · [Asedios S7–S18](auditoria-asedios.md) · [Guardado y recuperación](auditoria-guardado-carga.md)

## Alcance y evidencia

Revisión estática de la copia local sobre `b435345`, incluidos los cambios pendientes de las seis etapas de asedios. Se siguieron los diálogos, eventos de red, comprobaciones del servidor, fichas, simulación, menús y presentación de cuentas. Se consultaron los archivos compilados de Steam en `MountBlade Warband/Modules/Native`. Los nombres de los scripts y las líneas siguientes permiten repetir la comparación. Los Python del mod contienen adaptaciones y ramas de un jugador. Una opción visible en esas ramas por sí sola no demuestra que el servidor persista el resultado.

No se ejecutó una partida para esta auditoría. Las comprobaciones anteriores de WSE2 cubrieron parte del contrato, paga, reino caído y recuperación tras conquista. Quedan pendientes la validación humana S7–S18 y las pruebas V de este documento. Las recomendaciones de diseño aún no son reglas del juego.

### Referencias de Native instalado

| Sistema | Archivo y líneas | Comportamiento de referencia |
|---|---|---|
| Servicio | `conversation.txt` 1216–1234 y 1310–1333, `scripts.txt` 757–760, `menus.txt` 171–172 y 389–390 | Contrato renovable con paga, juramento al soberano, renuncia ordinaria con devolución de tierras y fin de servicio por caída del reino. La condición de mercenario por sí sola no da derecho a tierras. |
| Conquista | `menus.txt` 153–164, `scripts.txt` 455–464 y 1129–1130 | Se distingue transferir la facción de dar el centro a un señor. Cabe solicitarlo para sí, en ciertos casos para el cónyuge o renunciar al premio. Si se concede a otro, hay opciones de aceptar o romper el juramento. |
| Decisión política | `scripts.txt` 537–538, 1001–1010 y 1093–1094, `conversation.txt` 754–755 y 784–786 | Los nobles expresan preferencias. El reino resuelve la distribución y el nombramiento del mariscal. La autoría de un asalto no garantiza la concesión. |
| Guarnición y prisión | `menus.txt` 219–220 y 287–288, `conversation.txt` 712–715, `simple_triggers.txt` 51, `scripts.txt` 907–908 | Permisos de depósito y retirada, ofertas por nobles y fugas. Cada 48 horas se usan 50 por mil en el grupo, 30 por mil en plaza y 5 por mil con torre para héroes elegibles. |
| Hacienda | `simple_triggers.txt` 47, `presentations.txt` 226–228, `scripts.txt` 41–44 y 473–476 | La cuenta semanal reúne rentas, aranceles, ineficiencia fiscal, paga mercenaria, salarios del grupo y media paga de guarnición. |
| Obras | `menus.txt` 179–180, 191–194 y 219–220, `scripts.txt` 851–852, `simple_triggers.txt` 72 y 84 | Una obra por centro, coste y plazo según Ingeniería, revisión cada 12 horas y efecto mensual de la escuela. |
| Ejército y diplomacia | `quests.txt` 20–25, `menus.txt` 305–306, 339–346 y 353–356, `scripts.txt` 531–532 | Convocatoria, seguimiento, suministros, asedio, cobertura, exploración, elección de mariscal y avisos de paz y tregua. |

## 1. Servicio y lealtad

**Implementado, pendiente de partida.** Los [diálogos](../wse2work/Native-Coop-master/module_dialogs.py#L13497) de juramento, salida y contrato pasan por los eventos 46–48. El [servidor](../wse2work/Native-Coop-master/module_coop_scripts.py#L22214) conserva reino, homenaje, día de renovación y estado vencido en la ficha. Al entrar restaura los datos y limpia un reino inactivo. Actualiza la facción del grupo y envía el estado al cliente. Los independientes comparten `fac_player_faction`. Las relaciones personales con señores y centros se sincronizan aparte mediante `coop_relation_dict_set` y `coop_relation_push_all`.

- El servidor comprueba proximidad, presencia del noble, reino activo y si habla el rey. Un señor distinto del rey contrata al independiente. Anticipo redondeado de fuerza + 100 y paga redondeada de media fuerza + 30. El contrato fija 30 días y se ofrece renovar cuando el día actual **supera** el fijado. Hasta contestar sigue vigente. Comprobar los dos lados de ese límite.
- [El reloj personal](../wse2work/Native-Coop-master/module_coop_scripts.py#L16358) suma solo horas conectadas. Cada 168 procesa la paga, nómina, deuda y saldo en una entrega. El contrato compara días del mundo. Al volver después de una ausencia puede tocar renovar sin que se haya devengado una semana personal. Si coinciden paga y caída del reino, el despachador ejecuta salarios antes de revisar servicio.
- [La visita](../wse2work/Native-Coop-master/module_coop_scripts.py#L11999) agrupa eventos y guarda el identificador aplicado. En `coop_kingdom_set` la actualización en memoria y el aviso al cliente siguen fuera del bloque que carga y escribe la ficha. Hay riesgo de mostrar un cambio que no se confirmó si falla el almacenamiento. Probar fallo y reenvío antes de asociar tierras a esta operación.
- **Riesgo de transición.** En `coop_ev_cli_kingdom_join` el servidor admite un juramento a otro reino aun con homenaje activo si el reino es distinto. El diálogo cliente evalúa relación y renombre. Esto no demuestra que el menú ofrezca siempre ese camino. Faltan la comprobación autoritativa de elegibilidad y una salida explícita que resuelva títulos, deudas y solicitudes antes de cambiar de señor.
- [Acceso a centros](../wse2work/Native-Coop-master/module_coop_scripts.py#L17787) comprueba hostilidad en ciudades y castillos. El bloqueo de visita evita accesos simultáneos. No constituye un permiso de gestión. [La admisión al asedio](../wse2work/Native-Coop-master/module_coop_siege.py#L190) consulta la ficha y el bando. Los filtros de anuncio en `module_coop_scripts.py` 10603–10609 y 17123–17130 se acotan a fortalezas o asedios. La incorporación a campo abierto sigue sin una regla equivalente contra el propio reino. Revalidar al entrar, incluso con invitación antigua. La guerra directa entre jugadores queda en fase 5.

## 2. Propiedad y adjudicación

| Dato | Autoridad actual | Brecha |
|---|---|---|
| Reino de la plaza | [Resolución de conquista](../wse2work/Native-Coop-master/module_coop_conquest.py#L151) y [traspaso de facción](../wse2work/Native-Coop-master/module_scripts.py#L20711) | El reino inicial activo recibe la plaza, con alternativa común. Las aldeas vinculadas cambian de bandera. Cada una necesita resolución de titular independiente. |
| Responsable de la victoria | [Crédito de conquista](../wse2work/Native-Coop-master/module_coop_conquest.py#L87) | Clave de la ficha del líder, incluso si vuelve primero otro participante. La visita muestra el crédito. No se guardan ahí una petición ni una concesión. |
| Propietario | [Entrega a un señor](../wse2work/Native-Coop-master/module_scripts.py#L21040) | Native usa `slot_town_lord` y una tropa. `trp_player` es compartido y la tropa multijugador se reutiliza. Ni uno ni otra identifican a un titular persistente. El [juramento cooperativo](../wse2work/Native-Coop-master/module_dialogs.py#L13500) omite la concesión de la invitación. |
| Decisión del reino | [Agenda de la IA](../wse2work/Native-Coop-master/module_scripts.py#L24234) | El servidor recalcula la IA. Los señores votan y la resolución puede llamar a `give_center_to_lord` sin añadir guardia. Los centros con señor negativo cuentan como vacantes. Una tabla paralela sin integrar en esa agenda permitiría una segunda adjudicación. |
| Cambio posterior | [Cambio de bandera](../wse2work/Native-Coop-master/module_coop_defeat.py#L895) | La revisión de asedio aumenta al cambiar de facción. Una reasignación entre vasallos del mismo rey mantiene la bandera, por lo que exige su propia revisión de titularidad. |

**Diseño propuesto.** Mantener en el mundo una única asignación por centro, con reino, tipo de titular (vacante, noble o jugador), identificador persistente de personaje dentro de la campaña, revisión y fecha de efecto. Reutilizar la [identidad de guardado](../wse2work/Native-Coop-master/module_coop_scripts.py#L8059), resolver cambios de nombre y evitar que otra rama o un asiento reutilizado hereden bienes. Derivar de ahí la lista de feudos del personaje. Una partida antigua conserva sus nobles y vacantes. Nunca convertir el crédito histórico en propiedad automática.

Al conquistar, registrar una oportunidad ligada al centro y a esa conquista. El líder vasallo elegible puede pedir o declinar. Si está ausente, guardar la decisión pendiente con plazo visible. Una vez vencido, continuar la adjudicación del reino. Revalidar servicio y bandera al decidir. Un mercenario puede conquistar para el rey sin convertirse en propietario. Las conquistas independientes quedan comunes hasta definir soberanía. Integrar la propuesta con la agenda de la IA y guardar **un** fallo del rey, con aviso recuperable, incluso para ausentes. Conceder sobre una guardia existente preserva sus efectivos.

Al perder la plaza, cambiar de titular, quedar libre del juramento o caer el reino, cerrar la cuenta anterior, invalidar permisos y solicitudes caducadas y conservar el historial. La renuncia ordinaria devuelve los feudos. La rebelión con tierras y las peticiones del cónyuge dependen de soberanía y matrimonio. Exponer inicialmente aceptación de la negativa y renuncia ordinaria explicando sus consecuencias.

## 3. Guarnición y prisión

La [guardia inicial](../wse2work/Native-Coop-master/module_coop_conquest.py#L28) se forma con liberados aptos y voluntarios hasta un mínimo de cinco en castillos y diez en ciudades. Los rendidos pasan a prisión aparte. El [registro de defensores](../wse2work/Native-Coop-master/module_coop_siege_roster.py#L36) distingue la guarnición de los grupos residentes. Una cesión de feudo o una carga de partida no debe ejecutar otra vez la conquista. Revisar los [refuerzos de IA](../wse2work/Native-Coop-master/module_simple_triggers.py#L888), que consultan señor, asedio y riqueza. Un identificador de tropa ficticio podría activar contrataciones indebidas.

El [menú heredado](../wse2work/Native-Coop-master/module_game_menus.py#L9675) usa intercambio local y contempla titular, cónyuge y situaciones especiales de vacantes o solicitudes. Falta un intercambio persistente y autorizado para cada jugador. Propongo que solo el titular retire, que un aliado pueda donar regulares con confirmación y que las plazas comunes tengan reglas explícitas antes de permitir retiradas. Bloquear durante asedio reservado, combate, cautiverio o cambio de titular. Excluir compañeros y grupos visitantes del depósito ordinario. Validar aforo, heridos y experiencia por tipo de tropa.

Separar tres circuitos de cautiverio.

- **Tropas ordinarias.** Transferir cantidades entre dos listas comprobando capacidad y conservación del total. Distinguir prisioneros de efectivos heridos.
- **Nobles.** [Las ofertas actuales](../wse2work/Native-Coop-master/module_coop_scripts.py#L23137) examinan el grupo del jugador. Al depositar hay que actualizar también `slot_troop_prisoner_of_party` y cancelar la oferta del custodio anterior. El [disparador de fuga](../wse2work/Native-Coop-master/module_simple_triggers.py#L2258) excluye multijugador. Recuperar la cadencia de Native, sus excepciones de misión y el efecto de la torre. Una oferta, fuga, paz, entrega o conquista debe cerrar todas las alternativas incompatibles.
- **Jugadores.** Mantener la marca del captor y la liberación de ausentes. Una reasignación interna no equivale a conquista. Nunca incluir personas conectadas o ausentes en el intercambio de tropas. Repetir S17 al cambiar de enemigo.

## 4. Hacienda y persistencia

El [cálculo territorial](../wse2work/Native-Coop-master/module_simple_triggers.py#L1902) se ejecuta en el servidor. Una aldea en estado normal y un castillo parten de 1.200 denares semanales, una ciudad de 2.400. Se aplica `(20 + prosperidad) / 120` con aritmética entera y hay ajustes de dificultad ligados al jugador de Native. Los centros sin señor quedan fuera del cálculo de renta directa. La renta de la aldea también puede incrementar la del castillo vinculado. Los aranceles tienen acumulador propio. El saqueo limpia acumulados de la aldea en `module_scripts.py` 22630–22631.

[Los señores de IA](../wse2work/Native-Coop-master/module_scripts.py#L23495) recogen los fondos y vacían acumuladores. La [presentación presupuestaria](../wse2work/Native-Coop-master/module_presentations.py#L12665) conserva ramas con `trp_player`, ineficiencia y media paga de guarniciones. [La liquidación cooperativa](../wse2work/Native-Coop-master/module_coop_scripts.py#L16504) opera sobre la ficha, deuda y grupo móvil. Falta enlazar ingresos, descuentos y gastos de plazas a la cuenta de su titular. No basta con activar filas del informe.

**Recomendación.** Mantener el reloj actual del grupo móvil y liquidar por separado la hacienda territorial cada 168 horas del mundo, aunque el titular esté ausente. Anotar por centro, periodo y revisión del título los ingresos y gastos con su beneficiario. Aplicar al reconectar los saldos pendientes una sola vez. Al cambiar de manos cerrar los importes ya devengados para el antiguo titular y asignar al nuevo los posteriores. Calcular la ineficiencia sobre el conjunto de feudos del propietario. Evitar que la IA cobre esas mismas partidas. Mostrar en el informe saldo inicial, rentas, aranceles, descuentos, salarios, deuda y saldo final.

**Ejemplo de control.** Ciudad con prosperidad 60, dificultad normal, 100 de aranceles y guarnición con 400 de salario completo. Si no hay ineficiencia ni otros movimientos, corresponden 1.600 + 100 − 200 = 1.500 denares. Reiniciar y abrir el informe dos veces debe conservar el saldo. Para un castillo, medir por separado el aporte de su aldea vinculada y la renta de quien posee esa aldea.

## 5. Obras

[Menú y cálculo](../wse2work/Native-Coop-master/module_game_menus.py#L8016) · [Costes base](../wse2work/Native-Coop-master/module_scripts.py#L34353) · [Terminación de obra](../wse2work/Native-Coop-master/module_simple_triggers.py#L3016)

| Mejora | Centro y coste base | Efecto y trabajo pendiente |
|---|---|---|
| Mansión | Aldea, 8.000 | El descanso ya consulta la mansión para el descuento salarial. Verificar permisos y el tiempo real de estancia. |
| Molino | Aldea, 6.000 | El código usa `slot_center_has_fish_pond`. Incrementa en 5 la prosperidad al terminar y en 5 el objetivo de prosperidad. Evitar repetir la bonificación al cargar. |
| Atalaya | Aldea, 5.000 | El avance del saqueo se multiplica por 2/3 en `module_scripts.py` 22576–22578. Comprobar el efecto con incursión de IA. |
| Escuela | Aldea, 9.000 | +1 de relación cada 30 días hasta 100. El [disparador](../wse2work/Native-Coop-master/module_simple_triggers.py#L3528) solo corre en individual. Resolver el beneficiario por título vigente. |
| Puesto de mensajeros | Todos, 4.000 | Las alertas de incursión y sitio usan supuestos de un jugador en `module_scripts.py` 23008 y 23665. Dirigirlas al titular correcto y resumir las pendientes al volver. |
| Torre de prisioneros | Castillo o ciudad, 7.000 | Reducir la fuga de nobles en plaza de 30 a 5 por mil en cada chequeo elegible. Mantener aparte la fuga de jugadores. |

Native usa coste entero `base × (20 − Ingeniería) / 20` y duración en días `entero(coste / 100) + 3`. El servidor ya comprueba el fin de obra cada 12 horas. Falta seleccionar la mejor Ingeniería válida del grupo en el servidor, autorizar el proyecto, descontar y guardar juntos el coste y el plazo. Ejemplo de referencia para molino con Ingeniería 5, 4.500 denares y 48 días. Propongo dejar estos tiempos como referencia configurable y medirlos en línea. La reducción acordada para torres de asedio se aplica a otro sistema. Mantener las obras pagadas en el centro al transferirlo, con un aviso al nuevo titular.

## 6. Política, mandos e información

La simulación conserva guerras, paz, nombramientos y preferencias de nobles. Las relaciones individuales y la misión de gremio para persuadir a dos señores de hacer la paz son aprovechables. No acreditan participación política general. El [diálogo de compra de un prisionero](../wse2work/Native-Coop-master/module_dialogs.py#L7234) contiene operaciones locales. No se identificó una entrega cooperativa específica al señor con traslado de custodia y compensación persistente. Tampoco un circuito completo de favores, apoyo político, treguas personales o voto por personaje. Por eso `vassal_politics` pasa de pendiente de evaluación a planificado.

El mariscal necesita destinatarios por personaje, orden, objetivo, plazo, participación y recompensa. Separar aceptar una orden de entrar a la batalla. Resolver qué ocurre si cambia el mariscal, concluye la guerra o un vasallo se desconecta. La primera versión debería admitir convocatoria, seguimiento, víveres, exploración y asedio. Después, cobertura, apoyos y elección. Los informes actuales de relaciones de facción y señor tienen incidencias registradas. Actualizarlos desde el estado del servidor junto con avisos de cambios de titular, guerra, paz y ataques. Un estandarte es presentación y nunca prueba de identidad.

## Orden de implementación y pruebas de aceptación

Las seis etapas pertenecen a la fase 3 del proyecto. Las referencias V identifican pruebas propuestas, no resultados. Usar [campaña B](../coop_launch_test_2players_B.bat) aislada con dos personajes A y B. Registrar rama, hora, centro, revisión, relación, oro, deuda, efectivos, heridos y cautivos antes y después. Comparar el caso normal con reconexión y reinicio. Para pruebas de corte, usar una copia desechable.

| Etapa | Caso reproducible | Resultado exigido |
|---|---|---|
| 1. Servicio | V1. A firma contrato, B sigue independiente. Reenviar visita y reiniciar en día de paga. | Un anticipo y una paga para A. Cuadran deuda y oro. B conserva su ficha. |
| 1 | V2. Mantener B conectado y volver con A en los días 30 y 31. Repetir renovando, rechazando y con reino caído. | Plazo coherente, una decisión, sin semanas móviles cobradas por ausencia. Documentar el orden si coincide la paga. |
| 1 | V3. Jurar, intentar cambiar de rey sin salir, pedir liberación y volver a jurar. Simular fallo de escritura. | El estado confirmado coincide en ficha, grupo y menú. No se eluden obligaciones ni se duplica la penalización. |
| 1 | V4. B sirve al objetivo de A. Probar inicio, incorporación tardía y reconexión en campo y asedio. Repetir con aliado válido. | Según la regla propuesta, B no combate contra su reino. El aliado válido sí entra. Ningún rechazo deja plazas bloqueadas. |
| 2. Feudos | V5. A lidera y B vuelve primero. Repetir en local y dedicado, con A ausente, mercenario e independiente. | S16 sigue válido. Solo el vasallo elegible recibe la oportunidad. Pedir o declinar se aplica una vez. |
| 2 | V6. Resolver petición concurrente con decisión de IA, negativa del rey y oferta al jurar. Recargar una partida anterior. | Una decisión persistente por título, aviso recuperable y ninguna guardia duplicada. Se respetan nobles y vacantes previos. |
| 2 | V7. Reasignar A → B bajo la misma bandera. Repetir tras reconquista, renuncia y caída del reino. | Caducan menús y derechos de A. La propiedad de cada aldea es explícita. Una solicitud antigua no revive. |
| 3. Guarnición | V8. Depositar heridos y veteranos, donar como aliado, retirar como dueño y reenviar dos veces. | Se conservan totales, experiencia y heridas. B no retira de A. No se mueven compañeros ni séquitos visitantes. |
| 3 | V9. Iniciar un sitio o cambiar de titular mientras queda un intercambio abierto. Cortar entre guardado y publicación. | La operación obsoleta se rechaza. Tras recuperar, los efectivos están en un único destino y el asedio usa el inventario correcto. |
| 3 | V10. Depositar un noble con oferta, provocar fuga o rescate y conquistar con cautivo humano ausente. | Un custodio, una resolución y ningún rescate tardío. Repetir S17 con oferta abierta y comprobar la lista H. |
| 4. Hacienda | V11. Medir ciudad de control, aldea normal y saqueada, castillo vinculado, aranceles y varios feudos. | Cifras conciliadas con prosperidad, dificultad, ineficiencia y media paga. Sin cobro paralelo por la IA. |
| 4 | V12. A ausente dos semanas, B mantiene el mundo y recibe el feudo entre cierres. Interrumpir y repetir. | Cada periodo corresponde a su titular. Informe, deuda y oro cuadran tras dos reconexiones. |
| 5. Obras | V13. Intentar las seis mejoras, saldo insuficiente, doble clic y cambio de ingeniero. | Centro válido, una obra, un cargo, coste y hora final fijados al contratar. |
| 5 | V14. Cambiar de titular y reiniciar antes de la terminación. Forzar controles de escuela, alerta, saqueo y fuga. | Un efecto por plazo y beneficiario correcto. Comparar tiradas controladas con y sin torre. |
| 6. Política | V15. Convocar A y B, completar objetivos distintos, desconectar uno y cambiar mariscal o firmar paz. | Órdenes, cancelación, plazos y recompensas individuales coherentes. |
| 6 | V16. A apoya a un candidato y B a otro. Transferir un prisionero y contrastar treguas, informes y avisos. | Voto individual, una transferencia y saldo, relaciones y noticias consistentes en ambos clientes. |

### Garantías comunes

Para toda mutación que afecte al mapa y a una ficha, validar en el servidor identidad, campaña, centro, título, revisión, acceso y cantidades. Usar un identificador de operación y la [entrega recuperable](../wse2work/Native-Coop-master/module_coop_delivery.py#L133) con guardado del mundo cuando corresponda. Una respuesta repetida debe devolver el resultado previo. Ensayar cortes antes de guardar, después de guardar y antes de confirmar al cliente. El plan de entrega se escribe antes del guardado del mundo. Comprobar que la recuperación reconcilia la revisión del mundo con la operación antes de publicar efectos territoriales. La prueba anterior de asedio cubrió solo el corte posterior al guardado.

Antes de pasar a la etapa 2 conviene cerrar V1–V4 y repetir S16–S18. Antes de abrir la gestión, exigir un titular único incluso con decisiones simultáneas de la IA. Registrar como decisiones pendientes las excepciones de lealtad en campo abierto, el plazo de solicitud del ausente, los permisos de donación, el reparto de costes en ausencia y el ritmo de construcción.
