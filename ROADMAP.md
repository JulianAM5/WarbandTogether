# Warband Together roadmap

Follow a character from their first recruits to ruling a kingdom. Each phase includes the co-op work needed to support it. Development can overlap across phases.

Based on the [campaign code review in Spanish](docs/estado-campana-cooperativa.md) at `0e946a8`. The review identified 12 quest types with co-op handling across eight guild jobs, one village job and three lord jobs. Their individual limitations appear below.

## Progress by phase

| Phase | Works | In testing | Partly works | Known issue | Planned | Not yet assessed | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Phase 1. Adventurer](#phase-1-adventurer) | 33 | 26 | 19 | 12 | 23 | 8 | 121 |
| [Phase 2. Military campaign](#phase-2-military-campaign) | 13 | 21 | 3 | 2 | 11 | 4 | 54 |
| [Phase 3. Mercenary and vassal](#phase-3-mercenary-and-vassal) | 0 | 3 | 2 | 1 | 9 | 1 | 16 |
| [Phase 4. Nobility and economy](#phase-4-nobility-and-economy) | 0 | 0 | 0 | 1 | 4 | 0 | 5 |
| [Phase 5. Sovereignty](#phase-5-sovereignty) | 0 | 0 | 0 | 0 | 6 | 0 | 6 |
| **All phases** | **46** | **50** | **24** | **16** | **53** | **13** | **202** |

Only **Works** counts toward `done` in [roadmap.json](roadmap.json). **In testing** means the implementation needs gameplay verification. **Partly works** identifies missing behavior. **Known issue** records a specific defect or inconsistency. **Planned** and **Not yet assessed** distinguish intended work from open questions.

Counts include gameplay, networking and maintenance tasks of different sizes. The 12 exclusions are listed separately.

## Alpha 0.1 priority: defeat, captivity and cooperative rescue

Two local clients passed the reported field victory and campaign switching tests. Keep the [save and load checks](docs/auditoria-guardado-carga.md) as regression tests. The [Native comparison and two-player test plan](docs/auditoria-derrotas-cautiverio.md) sets out the three stages below. They span the existing campaign phases. Each feature counts once.

| Stage | Work in order | Acceptance tests |
|---|---|---|
| 1. Defeat and retreat (in testing) | Confirm local results before discarding them. Recover delayed defeats together with capture. Attribute casualties to their owners, handle retreat leadership and surrender, then compare losses and permanent injuries with Native. | D1-D7. Reverse the return order, interrupt delivery and switch campaigns. Each participant receives only their own consequences once. |
| 2. Captivity and ransom (in testing) | Persist captor identity, enforce restrictions, show held players and commit payment with release. Preserve Native escape timing and castle offers. | C1-C4. Reload with an open offer. Verify one charge, one release and restored controls. |
| 3. Cooperative rescue (in testing) | Record liberation for offline allies, including fortress ownership changes. Reuse capture notices and add a rescue objective within map visibility rules. | R1-R4. Check connected and absent players, field and siege victories, AI intervention and failed rescues. |

Participation in one's own rescue is an optional design question after stage 3. Subsequent checks cover companions, quest credit, settlement locks, mercenary pay and allegiance after reloading.

## Phase 1. Adventurer

Build a party, manage supplies, explore settlements and complete early quests. Stabilize saving, trading and companion equipment before expanding town activities.

### Character & party

| Feature | Status | Note |
|---|---|---|
| Food and supplies | Works | Your party eats food and meat spoils, counted over the time you are online. |
| Inventory and equipment | Works |  |
| Levels, attributes and skills | Works |  |
| Party morale | Works |  |
| Starting gold, troops and gear | Works |  |
| Taking and keeping prisoners | Works | Regular prisoners can be held by each party. Lord capture and ransom use separate rules. |
| Weekly wages | Works | Your troops cost weekly wages, paid from your gold; unpaid wages become debt. |
| Wounded troops and surgery | Works |  |
| Bookseller | In testing |  |
| Permanent injuries after defeat | In testing | Character luck starts at 200 and falls every 180 campaign hours from the first tracked save. Surrender skips the injury roll. |
| Ransom offers for captured lords | In testing | Kingdoms now offer ransom for lords and ladies you hold, at most once a day; refusing costs relation with the prisoner. Built and waiting for a test. |
| Selling prisoners to ransom brokers | In testing | The test log records three Forest Bandits sold for 219 denars. Verify partial sales, selling all and the balance after a restart. |
| Character creation | Partly works | Character creation applies your background's stats and gold, but not its renown or honor, and you cannot pick a starting town yet. |
| Healing over time | Partly works | Wounds heal over time, but resting does not speed it up yet and lame horses stay lame. |
| Party and troop upgrades | Partly works | Recruiting and upgrading work, but party size is not limited by leadership yet. |
| Companion equipment and skill points | In testing | K on the map lists your companions and opens their equipment. Gear, skills and unspent points are saved in the player's character file and checked by the server. Changing equipment and keeping it after rejoining were confirmed in play. Verify battles and spending points. |
| Item modifiers trusted from the client | Known issue | Closing the inventory right as food spoils can undo the spoiling. |
| Low-morale desertion | Planned | Troops never desert when your party's morale is low. |
| Reading books | Planned | You can buy books but cannot read them yet. |
| Recruiting prisoners | Planned | You cannot recruit your prisoners yet. |

### Travel & world map

| Feature | Status | Note |
|---|---|---|
| Map conversations and tolls with common parties | Works | Pay bandits or deserters for three days of safe passage from that group. Talk to farmers, caravans and manhunters. General lord dialogue, demands for surrender and robbery are still missing. |
| Map travel | Works |  |
| Party icon on the map (rider, camp) | In testing | Your party shows a rider on the map when you have a horse equipped. The camp icon is not shown yet. Built and waiting for a test. |
| The world moves on: lords, caravans, prosperity | In testing |  |
| Bandits, deserters and manhunters on the map | Partly works | Deserter bands don't grow with your level, and bandits don't go after richer players more than poorer ones. |
| Camping, waiting and resting | Partly works | You can't set up camp or wait in the field. You can wait inside a town, but resting there has no cost or effects yet. Time runs at one speed for everyone. |
| Map encounters | Partly works | Both combat options are hidden when the other party belongs to your kingdom. Some groups also offer conversation or a toll. Full encounter choices are still missing. |
| Spotting parties and tracks | Partly works | Parties are spotted normally, but tracks on the map do not show yet. |

### Combat

| Feature | Status | Note |
|---|---|---|
| A captive's camera follows the captor smoothly | Works | While you are a prisoner, the map camera follows your captor. |
| Actions allowed during captivity | In testing | The server also refuses equipment, party and queued visit-trade changes, and battle servers turn captives away. Verify the screens and controls before capture and after release. |
| Defeat, captivity and escape | In testing | The record names its captor by a persistent token. Engine tests cover reloading on both sides of the deadline. Verify capture, rejoining and recovering controls in play. |
| Paying for your own release | In testing | Each offer has its own number and payment is published together with release. Engine tests cover repeated, late and refused answers and an interrupted payment. Verify the menu with a real client. |
| A captive player shows in the captor's party as a prisoner | In testing | The encounter and center menus name the players held there. They are not prisoner stacks, so they take no place and cannot be sold. Verify with two clients. |

### Towns

| Feature | Status | Note |
|---|---|---|
| Enemy towns and castles turn players away | Works | Enemy towns and castles turn players away. |
| Marketplace and merchants | Works |  |
| Street fights and night bandits | Works |  |
| Tavern and mercenaries | Works |  |
| Town menu and streets | Works |  |
| Ransom broker | In testing | Ransoming a captured companion and selling prisoners to the broker are built and waiting for a test. |
| Castle visits | Partly works | Town and castle gates have no guards or meeting requests yet. |
| Lord's hall | Partly works | Every lady staying in a town or castle shows up in its hall, even those who would not receive you. |
| Server-checked trade prices | Partly works | The server checks for an active merchant and caps sales at the merchant's available gold. It still accepts the reported balance without recalculating item prices. |
| Buying the tavern a round | Known issue | Buying a round for the tavern does not charge you properly yet. |
| Giving money to the poor in town | Known issue | Giving money to the poor in town does not work correctly yet. |
| Paying travellers for news | Known issue | Travellers in taverns cannot be paid for news yet. |
| Arena | Planned | The arena is not available yet. |
| Assessing local prices | Planned | You cannot yet assess a town's prices from the marketplace. |
| Tavern brawls and duels | Planned | Tavern brawls and assassins do not fight yet. |
| Tournaments | Planned | Tournaments cannot be entered yet. |
| Tournaments with several players | Planned | Players cannot yet compete in the same tournament. |
| Town prison | Planned | Town and castle prisons cannot be visited yet. |
| Training grounds | Planned | Training grounds are not available yet. |
| Visiting a town together | Planned | A settlement accepts one visitor at a time. Test shared access alongside merchant stock and simultaneous purchases. |
| Greetings from townsfolk, guards and soldiers | Not yet assessed |  |
| Guild master | Not yet assessed |  |

### Villages

| Feature | Status | Note |
|---|---|---|
| Buying from villages | Partly works | Village trade works, but the server does not yet check the prices the game reports, and a looted or bandit-held village still sells. |
| Recruiting volunteers | Partly works | Recruiting volunteers works from the village menu, but prices and who may recruit differ from single player, and asking the elder does nothing yet. |
| Village menu and elder | Partly works | Villages can be visited and the elder talked to, but a looted or bandit-held village is not closed off yet. |
| Buying cattle from the elder | Known issue | Buying cattle from a village elder does not work yet. |
| Bandits infesting villages | Planned | Villages overrun by bandits cannot be freed yet. |
| Cattle herds | Planned | Cattle herds you own cannot be driven, stopped or slaughtered yet. |

### Quests

| Feature | Status | Note |
|---|---|---|
| Guild master quest offers | Works | Eight guild jobs have co-op handlers. See the individual entries for limitations and outstanding tests. |
| Guild master: deal with looters | Works |  |
| Guild master: deal with night bandits | Works |  |
| Guild master: move a cattle herd | Works |  |
| Guild master: ransom a kidnapped girl | Works | The quest and its party are now saved together, and she returns to you if you are captured on the way. Verify both in play. |
| Quest log and quest timers | Works |  |
| Failed guild master quests: debts and penalties | In testing | Losing a cattle herd or a wine cargo puts you in debt to the merchants' guild, at 1% interest a week, and guild masters give no work until you pay. Built and waiting for a test. |
| Guild master: hunt down troublesome bandits | In testing | Only beating your own band counts; if someone else kills it, the quest is called off without a penalty. Built and waiting for a test. |
| Village elder: deliver grain | In testing | Giving the quest up at the elder now cancels it for good, with native's relation penalty. |
| Guild master: deliver wine | Partly works | Wine delivery works, and a short or lost cargo is now owed to the guild (waiting for a test). The quest title may still show the wrong amount and names. |
| Guild master: escort a merchant caravan | Partly works | Escorting a caravan works, but you can't talk to the caravan on the map to make it wait or follow. |
| Guild master: persuade two lords to make peace | Partly works | Persuading lords to make peace is in, but untested, and turning down the reward gives no honour. |
| Save a village from bandits (tavern farmer's plea) | Known issue | A farmer in the tavern can give you a quest to save his village, but it can't be completed yet. |
| Guild master bounties: track down bandits, retaliate for a border incident | Planned | Guild masters don't offer bandit bounties or border-retaliation jobs yet. |
| The merchant's brother (opening quest) | Planned | The opening quest with the merchant's brother isn't in coop; new characters start directly on the map. |
| Village elder quests: deliver cattle, train peasants | Planned | Village elders only ask for grain; the cattle and peasant-training quests aren't in yet. |

### Lords, ladies & companions

| Feature | Status | Note |
|---|---|---|
| Starting companion shared between players | Works |  |
| Companions | In testing | Tavern recruitment has a server handler. Verify payment and party membership after reconnecting. Equipment and dialogue are tracked separately. |
| Relations and renown | Partly works | Relations and renown are kept per player, but renown never slowly fades the way it does in single player. |
| Companion complaints and departures | Planned | Companions never complain, quarrel or leave the party. |
| Honor | Planned | Honor is not kept yet: gains and losses are forgotten and lords do not take it into account. |
| Talking to companions in your party | Planned | Talk in the party window opens the character sheet in co-op. Companion dialogue still needs a multiplayer path. |

### Reports & screens

| Feature | Status | Note |
|---|---|---|
| Date and money texts | In testing |  |
| Game concepts pages | In testing |  |
| Notes and encyclopedia | Known issue | The Notes screen shows outdated or empty information about lords, towns and kingdoms. |
| Reports | Known issue | The Reports menu shows placeholder values instead of your own renown, honor, party size, morale and companions. |
| Game log | Not yet assessed |  |
| Map right-click menu | Not yet assessed |  |

### Meta

| Feature | Status | Note |
|---|---|---|
| Character saving (per player) | Works | Separate character files and previous versions were readable for both local players. Verify recovery, Steam identity and simultaneous joins separately. |
| Saving and loading | Works | The server autosaves characters and the world after 300 campaign hours (75 in debug). The last departure schedules a world save. Three successful world writes were logged in WTLocalTest. |
| Pausing the campaign (host) | Known issue | The host's pause command does not actually pause the campaign. |
| Options and controls | Not yet assessed |  |

### Coop features

| Feature | Status | Note |
|---|---|---|
| Debug launcher (map reveal, teleport) | Works |  |
| Direct connect | Works |  |
| Steam invites and the Steam tunnel | Works |  |
| Joining and rejoining the campaign | In testing | Local reconnects restored position and XP, including a reused player slot. Concurrent logins and Steam fallback still need testing. |
| Warning when Steam is not running | In testing |  |
| Hosting and the server password | Partly works | On a passworded server, players must also put the password in their own coop.ini or they cannot join battles. |
| Recovering the Steam tunnel | Partly works | When the host is offline or Steam restarts, the connection gives up or recovers without telling the player what happened. |
| A Steam player's character forked under the username | Known issue | Rarely, a Steam player can join with a fresh character instead of their own when Steam is slow to report in. |
| Host tunnel crash when joiners connect early | Known issue | If friends connect before the host is fully up, the host's Steam connection can drop and restart; start the host first. |
| Choosing where to start on the map | Planned | New characters cannot choose where they start on the map. |

### Stability

| Feature | Status | Note |
|---|---|---|
| Connection stability | Works |  |
| Developer analysis tools kept current | Works | Internal tooling fix, no player-visible effect. |
| Developer build and test tools | Works | Internal developer tooling, no effect on play. |
| Network tuning (bandwidth floor, packet size) | Works |  |
| Timed server jobs run on schedule (autosave, quest tick) | Works |  |
| Catch-up speed for a lagging player | In testing |  |
| Character backup recovery | In testing | The server validates the primary and restores a verified backup. WTLocalTest also checks binary files before launch. Repeat with both players connected. |
| Consistent world and character recovery | In testing | Local campaign switching passed the reported test. Restore an older save with a captive player, a pending offer and an offline participant. |
| Manual campaign save | In testing | campaign_save now verifies connected characters before requesting the world save. Check the host log and reload both profiles after a restart. |
| Server performance | In testing |  |
| Pending visit changes after a disconnect | In testing | Each visit has a number in the character file. The server applies the whole batch in one save, and the client keeps its queue until that is confirmed. Engine tests cover interrupted, repeated and foreign batches. Verify a visit with a disconnect on return. |
| Server hang reports show the game's own thread | Known issue | Internal: a server hang report records the wrong thread, so it takes longer to diagnose. |
| Internal cleanup: unused start-location message | Planned | Internal cleanup: an unused network message is still defined. |
| Internal code cleanup | Planned | Internal cleanup, no effect on play. |
| Internal engine-hook cleanup | Planned | Internal code cleanup, no player-visible effect. |
| Map parties a player missed on join reappear | Not yet assessed |  |
| Public build on a clean machine | Not yet assessed |  |
| Server path-finding patch check | Not yet assessed |  |

## Phase 2. Military campaign

Make battle outcomes consistent for every participant. Complete encounter choices, lord quests, village raids and both sides of a siege.

### Travel & world map

| Feature | Status | Note |
|---|---|---|
| Bandit lairs | Works | Hideouts appear on the map when a player rides within sight of one, and can be attacked with Fight in Multiplayer Battle. |
| Retreat with a rearguard or surrender on the map | In testing | Hostile pursuit offers a Tactics-based rearguard when enough fit regulars remain, plus explicit surrender. Verify both confirmations. |

### Combat

| Feature | Status | Note |
|---|---|---|
| Assaulting a castle or town | Works | Launch a direct local or dedicated assault against the garrison. Preparation, defense and ownership are tracked separately. |
| Battle XP for each participant | Works | Two players received XP after victory. Exact parity with the native XP roll remains a separate issue. |
| Battle loot | Works | Return worked across three consecutive battles. Both players also closed their loot screens in the same field battle. Interrupted claims are tracked separately. |
| Bringing troops with B | Works | The second player joined with B and brought the expected party. Check duplicate stacks after a mid-battle reconnect. |
| Casualties by party owner | Works | Two players reported the expected losses for their own parties. Test identical troops, surgery and repeated reconnects separately. |
| Choosing prisoners after a shared victory | Works | Players chose regular prisoners from one pool. The server checks free capacity. Test simultaneous claims on the last prisoner and interrupted claims. |
| Commanding your own troops | Works | Both players issued independent orders in a shared field battle. Repeat with identical troop types. |
| Map of the battlefield | In testing | Backspace shows native's battle map with players, allies and enemies, and how many are on the field. It is read-only: orders keep their keys. Seen working in play. Verify sieges and the color of your own soldiers. |
| Equipped weapons on battle entry | Works | All eight weapon slots matched across two players, including one empty slot. Check duplicate quivers, modifiers and sieges. |
| Field battles | Works | Fight locally or request a dedicated battle from the map. Bandit lairs require the battle server. |
| Battle results across server restarts | In testing | Startup retains completed battles and replays staged files. Verify both return orders and check losses and rewards after restart. |
| Captivity after joining with B | In testing | Dedicated losses check each participant after casualties and surgery. Test solo, mixed survivors, both wiped and failed assaults in both return orders. |
| Enemy party held during a player's battle | In testing | The game now marks parties in local and dedicated battles to keep them in place. Retest the reported movement during combat and check that parties resume moving afterward. |
| Faction receiving a conquest | In testing | The captor's kingdom takes the center. Independent players use the shared player faction. If the initiator is offline, the returning participant can determine ownership. Test with two kingdoms. |
| Garrison losses counted as yours after a local siege | In testing | Local missions filter allied losses by originating party. Check both siege scenes with identical troop types. |
| Interrupted loot selection | In testing | The saved offer stays available until Return commits the inventory. Reconnect before and after confirmation. |
| Interrupted prisoner claims | In testing | The campaign journals the character and shared pool together. Test two players taking the last prisoner and reconnecting. |
| Local battles with many troop types | In testing | Local reports include every recorded owner stack with killed and wounded counts. A synthetic WSE check processed twelve types exactly once. Verify with a live client. |
| Capturing or releasing a beaten lord | Partly works | Beaten lords are captured or escape automatically; you cannot choose to let them go. |
| Losses after total defeat | Partly works | Check equipment, money, companions and prisoners after defeat. Full quest and political parity depends on the corresponding campaign systems. |
| Battle XP roll matches native's range | Known issue | Internal: battle XP can come out up to 1 percent higher than in single player. |
| Besieging: siege camp, ladders, towers and parley | Planned | Sieges start straight away: there is no siege camp, no ladders or towers to build and no talks with the defenders. |
| Defending a besieged castle or town | Planned | You cannot help defend a castle or town under siege. |
| Joining a battle between AI armies | Planned | Intervening in a fight between two AI armies is still missing. The B key lists battles opened by players. |
| Lords defending a castle in a local siege | Planned | In a siege you lead yourself, lords stationed in the castle do not take part in the defense. |
| Raiding villages | Planned | You cannot raid villages yet. |
| Sending your troops in without you | Planned | You cannot order your troops to fight a battle without you. |
| Troops fleeing a lost battle | Planned | Troops on a battle server never flee, however badly the battle goes. |

### Towns

| Feature | Status | Note |
|---|---|---|
| Sneaking into enemy towns | Planned | Sneaking into enemy towns is not available yet. |

### Quests

| Feature | Status | Note |
|---|---|---|
| Lord quests for letters, troops and lairs | Works | Deliver messages, raise troops and destroy bandit lairs. Hand over letters and troops in a hall or on the map. |
| Further lord assignments | Planned | Adapt tasks such as tax collection, fugitive hunts, debt collection and espionage. |

### Lords, ladies & companions

| Feature | Status | Note |
|---|---|---|
| Talking to lords | Partly works | Talk to lords in halls. On the map you can deliver letters and trained troops, but general conversations are missing. Some hall outcomes, including prisoner sales to lords, do not persist. |
| Relation gains from battles | Planned | Helping a lord win a battle does not improve your relation with him yet. |

### Reports & screens

| Feature | Status | Note |
|---|---|---|
| Kill statistics | Not yet assessed |  |

### Coop features

| Feature | Status | Note |
|---|---|---|
| A battle nobody reaches is called off | Works | If nobody manages to join a battle, it is called off after about a minute and the enemy party moves on. |
| Returning to the campaign after a battle | Works | Both participants returned to the campaign and received their rewards after a normal victory. Interrupted returns are tracked separately. |
| Battle servers and the battle chooser | In testing | B worked with one battle server. Choosing between simultaneous battles still needs a test. |
| In-battle menus (Esc menu, game rules, troop choice, admin panel) | In testing |  |
| Only an admin can end a battle | In testing | The battle server checks administrator rights and round state. Verify both roles when a round is ending. |
| Retreat when the battle's leader disconnects | In testing | The host has priority. The earliest registered participant still present takes over on disconnect. Recheck the returning host and a simultaneous order. |
| Several battles at once | In testing |  |
| Freeing a captured player | In testing | The captive's escape deadline waits while a player fights the captor. Engine tests cover local victories and stormings, AI victories, changes of fortress owner and failed rescues. In play, an AI victory and a shared-battle victory each freed a captive. Verify a local victory and a storming with two clients. |
| LAN joiners reach the battle server | Known issue | On a LAN, joining players must set the host's address as HostIP in coop.ini or battles will not start for them. |
| Rescuing an offline player | In testing | Beating the captor or any change of the fortress owner frees an absent captive, even if the fortress is retaken before they return. Tested in the engine. Play R2 and R3 with a saved world. |
| Battle chooser when no battle is open | Planned | Pressing B when no battle is running does nothing instead of saying so. |
| Finding a captured ally | In testing | H on the map lists captured players, absent ones included, and was confirmed in play. The captor shows who it holds beside its name, only while you can see it. Verify that label with two clients. |
| Changing equipment before spawning in a battle | Not yet assessed |  |
| Joining a server battle right after a local fight | Not yet assessed |  |

### Stability

| Feature | Status | Note |
|---|---|---|
| Defeat on a delayed return | In testing | Delayed returns now stage losses and capture before committing. Test a restart between applying casualties and release of the battle slot. |
| Local results after a disconnect | In testing | A verified WSE report follows a campaign branch and a character ticket. Retest interrupted sends, duplicate receipts and switching profiles. |
| Players inside a besieged center keep their troops | In testing | The simulation checks attachments and the active visitor lock. Verify visits during an AI siege. |
| Battle names pushed to players (faction, troop classes, heroes) | Not yet assessed |  |

## Phase 3. Mercenary and vassal

Verify contracts and oaths across reconnects. Join marshal campaigns, earn land and manage garrisons, taxes and improvements.

| Feature | Area | Status | Note |
|---|---|---|---|
| Claiming a conquered castle or town | Combat | Planned | A conquest changes faction. Players cannot yet petition for a captured center as a personal fief. |
| Army and kingdom quests | Quests | Planned | Serving a kingdom has been implemented. Army orders and kingdom assignments still need co-op quest handling. |
| Lords reacting to each player | Lords, ladies & companions | Planned | Lords do not yet act on how much they like you: they will not ride to your aid or invite you to feasts. |
| Mercenary contracts | Politics & kingdoms | In testing | A lord's mercenary contract is kept by the server: you get his advance, weekly pay on payday, and each month a choice to renew or leave. Engine tests cover reloads, payday and renewal. Verify in play. |
| Serving a kingdom (per-player faction) | Politics & kingdoms | In testing | Each player can serve their own kingdom. Your party joins that kingdom's side on the map: its lords are friendly, its enemies attack you and close their gates, and castles you lead the storming of go to it, whoever returns first. Marshal campaigns, fiefs and kingdom quests are not in yet. Engine tests passed. Verify in play. |
| Swearing fealty | Politics & kingdoms | In testing | An oath sworn to a king is kept by the server, and the king can release you from it. Fiefs offered with an oath are not given yet. Engine tests cover reloads, release and a fallen kingdom. Verify in play. |
| AI wars, peace and lord politics | Politics & kingdoms | Partly works | AI kingdoms wage war and make peace. Lords held in castle prisons still lack escape behavior. Player diplomacy is tracked separately. |
| Awarding and holding personal fiefs | Politics & kingdoms | Planned | Individual ownership and management are missing, including grants offered when swearing fealty. |
| Banners | Politics & kingdoms | Planned | Your multiplayer banner does not show on your party yet. |
| Fief income and improvements | Politics & kingdoms | Planned | Collect rents and taxes, pay expenses and build improvements. |
| Managing garrisons | Politics & kingdoms | Planned | Allow owners to station and withdraw troops and retain the garrison across saves. |
| Marshals and kingdom campaigns | Politics & kingdoms | Planned | Kingdom campaigns run without you: marshals never call on players yet. |
| Politics as a vassal (favours, prisoners for the liege, truces) | Politics & kingdoms | Not yet assessed |  |
| Lord relations report | Reports & screens | Partly works | The lord relations list can be slightly off: your honor is not taken into account correctly and lords who changed status may be missing. |
| Faction relations report | Reports & screens | Known issue | The faction relations report shows outdated relations. |
| News of wars, peace, sieges and raids | Reports & screens | Planned | You are not told about world events such as wars, sieges and raids. |

## Phase 4. Nobility and economy

Invest in enterprises, marry, host feasts, send companions on missions and influence other lords.

| Feature | Area | Status | Note |
|---|---|---|---|
| Enterprises | Towns | Planned | Enterprises are not available yet. |
| Courtship and marriage | Lords, ladies & companions | Known issue | You can talk to ladies, but courting and marriage progress is not saved yet. |
| Companion missions | Lords, ladies & companions | Planned | Companions cannot be sent on missions yet. |
| Feasts | Lords, ladies & companions | Planned | Feasts are not available yet: you are never invited and cannot host one. |
| Political intrigue | Politics & kingdoms | Planned | Support disputes, gifts and political assignments between nobles. |

## Phase 5. Sovereignty

Found a kingdom or back a claimant. Recruit vassals, govern territory, conduct diplomacy and resolve conflicts between players.

| Feature | Area | Status | Note |
|---|---|---|---|
| Claimants | Politics & kingdoms | Planned | Claimants to the thrones cannot be found or supported yet. |
| Founding a kingdom | Politics & kingdoms | Planned | Players can serve existing kingdoms. Founding an independent kingdom is still missing. |
| Governing a kingdom | Politics & kingdoms | Planned | Run the court, appoint officials and distribute conquered territory among vassals. |
| Player diplomacy | Politics & kingdoms | Planned | Let rulers negotiate peace and declare war on behalf of their kingdoms. |
| Recruiting vassals | Politics & kingdoms | Planned | Persuade lords to join a player kingdom and track allegiance. |
| Battles between players of enemy kingdoms | Coop features | Planned | Players on opposite sides of a war cannot fight each other yet. |

## Outside the five phases

These entries are marked **Not in coop** and have no milestone in the JSON file.

| Feature | Area | Status | Note |
|---|---|---|---|
| Sea travel | Travel & world map | Not in coop | Sea travel is a cheat-only option in native Warband and is not part of coop. |
| Zendar, the inn, the salt mine and Dhorak Keep | Towns | Not in coop | Places that native Warband never shows on the map are not part of coop. |
| Center reports (cheat) | Reports & screens | Not in coop | Cheat-only report pages are not part of coop. |
| Achievements | Meta | Not in coop | Steam achievements are not unlocked in the coop campaign. |
| Cheats and debug menus | Meta | Not in coop | Native cheats are not available in coop; hosts have a separate debug mode. |
| Custom and quick battles | Meta | Not in coop | Custom battles are a single-player mode and are not part of the coop campaign. |
| Retirement and game end | Meta | Not in coop | Retirement is not part of coop; your character stays saved on the server. |
| Tutorial | Meta | Not in coop | The tutorial is single-player only; learn the basics there before joining a coop campaign. |
| Unused native content | Meta | Not in coop | Leftover content that native Warband never uses is not part of coop. |
| Checking a player's Steam identity | Coop features | Not in coop | Steam ids are not verified by the host; protect your server with a password. |
| In-game server address menu | Coop features | Not in coop | Join through the server browser or a Steam invite. |
| Native multiplayer modes | Out of scope | Not in coop | Native Warband's multiplayer modes are not part of the coop campaign. |
