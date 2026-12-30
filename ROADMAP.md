# Warband Together roadmap

Follow a character from their first recruits to ruling a kingdom. Each phase includes the co-op work needed to support it. Development can overlap across phases.

Based on the [campaign code review in Spanish](docs/estado-campana-cooperativa.md) at `0e946a8`. The review identified 12 quest types with co-op handling across eight guild jobs, one village job and three lord jobs. Their individual limitations appear below.

## Progress by phase

| Phase | Works | In testing | Partly works | Known issue | Planned | Not yet assessed | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Phase 1. Adventurer](#phase-1-adventurer) | 33 | 16 | 20 | 13 | 24 | 9 | 115 |
| [Phase 2. Military campaign](#phase-2-military-campaign) | 6 | 10 | 2 | 5 | 13 | 5 | 41 |
| [Phase 3. Mercenary and vassal](#phase-3-mercenary-and-vassal) | 0 | 3 | 2 | 1 | 9 | 1 | 16 |
| [Phase 4. Nobility and economy](#phase-4-nobility-and-economy) | 0 | 0 | 0 | 1 | 4 | 0 | 5 |
| [Phase 5. Sovereignty](#phase-5-sovereignty) | 0 | 0 | 0 | 0 | 6 | 0 | 6 |
| **All phases** | 39 | 29 | 24 | 20 | 56 | 15 | 183 |

Only **Works** counts toward `done` in [roadmap.json](roadmap.json). **In testing** means the implementation needs gameplay verification. **Partly works** identifies missing behavior. **Known issue** records a specific defect or inconsistency. **Planned** and **Not yet assessed** distinguish intended work from open questions.

Counts include gameplay, networking and maintenance tasks of different sizes. The 12 exclusions are listed separately.

## Next multiplayer checks

1. Have two players bring the same troop types to a battle using B. Verify command, casualties and captivity after defeat, then reverse the order in which players return.
2. Assault a center with players serving different kingdoms. Disconnect the initiator and check which kingdom receives the center.
3. Have another player defeat a quest target. Check cancellation, penalties and rewards after reconnecting.
4. Check equipment, gold and settlement access after trading, equipping a companion and reconnecting. Use a disposable save because companion items can be lost.
5. Follow a mercenary and a vassal through payday, renewal and a server restart. Verify allegiance and access to hostile centers.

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
| Taking and keeping prisoners | Works |  |
| Weekly wages | Works | Your troops cost weekly wages, paid from your gold; unpaid wages become debt. |
| Wounded troops and surgery | Works |  |
| Bookseller | In testing |  |
| Ransom offers for captured lords | In testing | Kingdoms now offer ransom for lords and ladies you hold, at most once a day; refusing costs relation with the prisoner. Built and waiting for a test. |
| Selling prisoners to ransom brokers | In testing | Sell prisoners to a town's ransom broker in the tavern, all at once or group by group, at native's prices. Built and waiting for a test. |
| Character creation | Partly works | Character creation applies your background's stats and gold, but not its renown or honor, and you cannot pick a starting town yet. |
| Healing over time | Partly works | Wounds heal over time, but resting does not speed it up yet and lame horses stay lame. |
| Party and troop upgrades | Partly works | Recruiting and upgrading work, but party size is not limited by leadership yet. |
| Companion equipment and skill points | Known issue | Items you hand to a companion can be lost; don't give companions equipment yet. |
| Item modifiers trusted from the client | Known issue | Closing the inventory right as food spoils can undo the spoiling. |
| Low-morale desertion | Planned | Troops never desert when your party's morale is low. |
| Reading books | Planned | You can buy books but cannot read them yet. |
| Recruiting prisoners | Planned | You cannot recruit your prisoners yet. |
| Permanent injuries after defeat | Not yet assessed |  |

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
| Defeat, captivity and escape | Partly works | Losing a battle can make you a prisoner: the camera follows your captor until you escape, are ransomed or rescued by another player. |
| A captive player shows in the captor's party as a prisoner | Planned | Captured players will show up as prisoners when you look at the party holding them. |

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
| Guild master: ransom a kidnapped girl | Works |  |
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
| Character saving (per player) | Works |  |
| Saving and loading | Works | The campaign server saves the shared world every 20 minutes of play and when the last player leaves, and continues it on the next start. |
| Pausing the campaign (host) | Known issue | The host's pause command does not actually pause the campaign. |
| Options and controls | Not yet assessed |  |

### Coop features

| Feature | Status | Note |
|---|---|---|
| Debug launcher (map reveal, teleport) | Works |  |
| Direct connect | Works |  |
| Steam invites and the Steam tunnel | Works |  |
| Joining and rejoining the campaign | In testing |  |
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
| Server performance | In testing |  |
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
| Retreat with a rearguard or surrender on the map | Planned | The encounter menu still allows leaving without a rearguard or surrender. The initiator can order a retreat during a dedicated battle. |

### Combat

| Feature | Status | Note |
|---|---|---|
| Assaulting a castle or town | Works | Launch a direct local or dedicated assault against the garrison. Preparation, defense and ownership are tracked separately. |
| Battle loot | Works | Picking up loot and returning to the map worked in three consecutive battles. Equipment layout after reconnecting and simultaneous looting by multiple players still need verification. |
| Field battles | Works | Fight locally or request a dedicated battle from the map. Bandit lairs require the battle server. |
| Bringing troops with B | In testing | During battle setup, a joining player can bring healthy troops from their saved party. Check that reconnecting adds no duplicates. |
| Captivity after joining with B | In testing | After a loss, each participant with no fit troops faces capture. Check field and siege captors, solo players and both return orders. Retreat must never trigger captivity. |
| Casualties by party owner | In testing | Each party receives its casualties before sharing victory XP. Kill XP stays with the hero. Verify identical troop types, surgery and repeated reconnects. |
| Commanding your own troops | In testing | The battle server matches players to their allied parties. Check orders for both players when they bring identical troop types. |
| Enemy party held during a player's battle | In testing | The game now marks parties in local and dedicated battles to keep them in place. Retest the reported movement during combat and check that parties resume moving afterward. |
| Faction receiving a conquest | In testing | The captor's kingdom takes the center. Independent players use the shared player faction. If the initiator is offline, the returning participant can determine ownership. Test with two kingdoms. |
| Capturing or releasing a beaten lord | Partly works | Beaten lords are captured or escape automatically; you cannot choose to let them go. |
| Battle XP roll matches native's range | Known issue | Internal: battle XP can come out up to 1 percent higher than in single player. |
| Garrison losses counted as yours after a local siege | Known issue | After a siege you lead yourself, you can lose troops of the same type as the defenders. |
| Besieging: siege camp, ladders, towers and parley | Planned | Sieges start straight away: there is no siege camp, no ladders or towers to build and no talks with the defenders. |
| Defending a besieged castle or town | Planned | You cannot help defend a castle or town under siege. |
| Joining a battle between AI armies | Planned | Intervening in a fight between two AI armies is still missing. The B key lists battles opened by players. |
| Lords defending a castle in a local siege | Planned | In a siege you lead yourself, lords stationed in the castle do not take part in the defense. |
| Raiding villages | Planned | You cannot raid villages yet. |
| Sending your troops in without you | Planned | You cannot order your troops to fight a battle without you. |
| Troops fleeing a lost battle | Planned | Troops on a battle server never flee, however badly the battle goes. |
| Local battles with many troop types | Not yet assessed | The local result carries up to ten casualty stacks. Check losses across more than ten troop types against the saved roster. |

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
| Battle servers and the battle chooser | In testing | The initiator connects automatically. Other players can press B to choose an available battle. Verify selection with multiple active slots. |
| In-battle menus (Esc menu, game rules, troop choice, admin panel) | In testing |  |
| Returning to the campaign after a battle | In testing | Participants are recorded on entry. Results wait for offline characters and can reach players already back on the map. Verify a disconnect during combat and a second reconnect after payout. |
| Several battles at once | In testing |  |
| LAN joiners reach the battle server | Known issue | On a LAN, joining players must set the host's address as HostIP in coop.ini or battles will not start for them. |
| Only an admin can end a battle | Known issue | Any player in a battle can end it early through a hidden request; only the host should be able to. |
| Battle chooser when no battle is open | Planned | Pressing B when no battle is running does nothing instead of saying so. |
| Retreat when the battle's leader disconnects | Planned | If the player who started a battle disconnects, the others cannot retreat and must fight it out. |
| Changing equipment before spawning in a battle | Not yet assessed |  |
| Joining a server battle right after a local fight | Not yet assessed |  |

### Stability

| Feature | Status | Note |
|---|---|---|
| Players inside a besieged center keep their troops | Known issue | A player waiting inside a town or castle that comes under AI assault can lose troops without being asked. |
| Battle names pushed to players (faction, troop classes, heroes) | Not yet assessed |  |

## Phase 3. Mercenary and vassal

Verify contracts and oaths across reconnects. Join marshal campaigns, earn land and manage garrisons, taxes and improvements.

| Feature | Area | Status | Note |
|---|---|---|---|
| Claiming a conquered castle or town | Combat | Planned | A conquest changes faction. Players cannot yet petition for a captured center as a personal fief. |
| Army and kingdom quests | Quests | Planned | Serving a kingdom has been implemented. Army orders and kingdom assignments still need co-op quest handling. |
| Lords reacting to each player | Lords, ladies & companions | Planned | Lords do not yet act on how much they like you: they will not ride to your aid or invite you to feasts. |
| Mercenary contracts | Politics & kingdoms | In testing | A lord's mercenary contract is kept by the server: you get his advance, weekly pay on payday, and each month a choice to renew or leave. Built and waiting for a test. |
| Serving a kingdom (per-player faction) | Politics & kingdoms | In testing | Each player can serve their own kingdom. Your party joins that kingdom's side on the map: its lords are friendly, its enemies attack you and close their gates, and castles you take go to it. Marshal campaigns, fiefs and kingdom quests are not in yet. Built and waiting for a test. |
| Swearing fealty | Politics & kingdoms | In testing | An oath sworn to a king is kept by the server, and the king can release you from it. Fiefs offered with an oath are not given yet. Built and waiting for a test. |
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
