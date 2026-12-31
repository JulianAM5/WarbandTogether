# Flow: Inventory Sync (equip pushes, bag sync, screen close-diff)

**Status:** AUDITED
**Validated against commit:** `7161f85` (doc refresh 2026-09-21, verdicts
unchanged). **Source anchors audited at `f2a639e`** (2026-11-18, not
runtime-validated): every section re-checked; consumable slot amounts (ch125
ev 66, `coop_inv_restore_amounts`) and the mirror-gated bag clear described.
Prior stamp `cfef13a` (visit scenes block the
inventory key; in-scene trade replays through the client outbox,
runtime-verified 2026-09-19 -- see Related docs; this flow's own events
and anchors are unchanged). Prior stamp `cc6242a` (PR #1 port plan 1:
rows 7-11 runtime-verified 2026-09-18, plus the trade drop-slot fix
`0f2855d`). Prior stamp `2923381` (line anchors re-verified in full static doc audit
2026-08-30; runtime-verified behavior unchanged since `ce0e287`). Prior stamp `ce0e287` (steamid persistence,
runtime-verified 2026-08-23: char-dict naming is sid-keyed for
Steam-identified players and the join-time pre-warm push now fires from
`coop_player_hydrate` (ch49 identify / 5 s fallback), not the join handler;
this flow's own events are unaffected. Prior stamp `9681486`: the join-time
char sync this dossier's sequence diagram references is now 5 packed
messages, ch125 ev 36-40, not the old per-value events 16-24 — see
`xp-sync.md` for the char-sync detail; this flow's own events (15/25/26,
ch49 13/14/15) are unaffected. Prior: `9558722`, B2 push-on-mutation + B3
receive-handler baseline runtime smoke passed 2026-07-25, incl. the
smoke-session trade-purchase fix `6c4db5c`; row 6 fix + join-push
ordering 2026-07-10, group-C rows 4/5 2026-07-11)

## Scope

How a player's equipment (slots 0–9) and bag (slots 10–105) stay in sync
between the campaign server's authoritative troop struct and the client's
native inventory screen, and how gear reaches the battle server. Entry
points: campaign join (pre-warm push), native inventory window open/close,
battle spawn. Exit state: server troop + the per-player char dict
(`coop_char_sid_<acctid>` / `coop_char_<name>`, see key-builders) reflect
client edits. The trade screen has its own synced flow (ch49 ev 20–22 /
ch125 ev 29–32) and is out of scope here.

Module paths relative to `wse2work/Native-Coop-master/`.

## Sequence diagram

```mermaid
sequenceDiagram
    participant C as Client
    participant CS as Campaign Server
    participant BS as Battle Server

    note over CS,C: Join: pre-warm push (char sync FIRST — see invariants)
    CS->>C: ch125 36-40 packed char_sync (attrs/skills/profs/points/xp/health/gold/renown -- see xp-sync.md)
    CS->>C: ch125 15 equip_slot x10 (slot,item,imod), each consumable slot followed by ch125 66 inv_slot_amount (slot,amount)
    CS->>C: ch125 25 inv_bag_slot: clear(-1) then non-empty slots (+ ev 66 per consumable)
    CS->>C: ch125 26 inv_sync_done → $g_coop_inv_sync_ready=1

    note over C: Native inventory opens (wse_window_opened)
    C->>CS: ch49 13 request_inv_sync
    CS->>C: full push (ev 15/25/66/26) — recv arms mirror the<br/>baseline into snap slots, ev 26 sets $g_coop_inv_snap_ready
    note over C: player edits, window closes,<br/>0.5s poller resumes on campaign map (snap_ready-gated)
    C->>CS: ch49 14 inv_change per changed slot (slot,item,imod)
    C->>CS: ch49 15 inv_sync_back_done
    CS->>CS: count-validate batch vs pre-edit dict (INV GUARD),<br/>commit or revert, re-derive amounts from the dict,<br/>save on commit, full re-push either way

    note over CS,BS: Battle: gear travels via char dicts
    BS->>BS: spawn: coop_equip_player_agent from campaign gear,<br/>round transitions: coop_player_agent_save_items
```

## Code anchors

| # | Step | File | Line | Symbol |
|---|------|------|------|--------|
| 1 | Equip push on join (ev 15, ev 66 per consumable slot) | `module_coop_scripts.py` | 18136–18148 | `coop_send_equipment_to_client`; amounts via `coop_send_slot_amount` (18151–18164: non-empty slot with max amount > 1) |
| 2 | Bag push on join (ev 25/66/26, clear signal, non-empty only) | `module_coop_scripts.py` | 18166–18195 | `coop_send_inventory_to_client` |
| 3 | Push call sites (join) | `module_coop_scripts.py` | 9853 | `coop_player_hydrate` (def 9661) calls `coop_push_player_inventory` (18202–18207, equip then bag) after the char sync (9844) — the pushes live in the hydrate script, not the join handler |
| 4 | Client equip recv (troop struct + mirror) | `module_coop_scripts.py` | 15918–15935 | ev 15 arm (troop write gated by `coop_inv_recv_mirror_ok` 7387–7408; mirror always writes snapshot slots 160–179 via `slot_coop_inv_snap_equip_item/mod_begin` — see audit row 4) |
| 5 | Client bag/amount recv + sync-ready flag | `module_coop_scripts.py` | 7416–7482 | `coop_client_recv_inventory` (bag arm — clear signal wipes only slots `coop_inv_recv_mirror_ok` passes; done arm; ev 66 arm 7462–7482 sets the amount only while the live slot holds the snapshot item; the script continues with the trade arms) — `$g_coop_inv_sync_ready`, `$g_coop_inv_snap_ready` set 7459–7461 |
| 6 | Inventory-open re-sync request | `module_scripts.py` | 51336–51436 | `wse_window_opened` (window_inventory arms 51347–51382: visit-scene arm 51347–51360 promotes an armed trade only, map arm 51361–51382 flushes a still-open session 51363–51372 then sends ev 13) |
| 7 | Presentation-side baseline (coop item select) | `module_presentations.py` | 13643–13685 | on `$g_coop_inv_sync_ready` |
| 8 | Close-diff gate + send (equip then bag) | `module_simple_triggers.py` / `module_coop_scripts.py` | 4775–4781 / 10582–10605 | 0.5s poller gate calls `coop_inv_client_diff_and_send`, ev 14 per changed slot, ev 15 done; bag bound from `coop_inv_bag_cap` (10566–10576) |
| 9 | Server apply (validated) + save | `module_coop_scripts.py` | 16216–16220, 16233–16248 / 17931–18033, 18043–18132 | dispatcher arms (ev 13 / ev 14 with slot + item-id validation / ev 15) / `coop_inv_sync_back_validate_and_save`, `coop_inv_restore_amounts` |
| 10 | Char dict save/load carries imod + consumable amount | `module_coop_scripts.py` | 8111–8148 (save), 8535–8587 (load) | in `coop_save_character` (def 7956) / `coop_load_character` (def 8402); amount keys `@char_itm_amt_{N}` / `@char_bag_amt_{N}` |
| 11 | Battle server: pre-spawn inventory access | `module_coop_scripts.py` | 3074–3097 | `coop_player_access_inventory` |
| 12 | Battle server: spawn equip from campaign gear | `module_coop_scripts.py` | 3126–3144 | `coop_equip_player_agent` |
| 13 | Battle server: persist agent items at round transition | `module_coop_scripts.py` | 3103–3117 | `coop_player_agent_save_items` |
| 14 | Battle server: item-bug guard | `module_coop_scripts.py` | 3146–3181 | `coop_check_item_bug` |

## State & events

- **Events:** ch125: `equip_slot`=15, `inv_bag_slot`=25, `inv_sync_done`=26, `inv_slot_amount`=66;
  ch49: `request_inv_sync`=13 (re-added deliberately by B3 `2f2f2bc` per
  the C7 note — client sends on screen open, server replies with the full
  push), `inv_change`=14, `inv_sync_back_done`=15 (`header_common.py`).
- **Client globals:** `$g_coop_inv_screen_open` (0 idle / 1 open / 2 close
  processed; set by `wse_window_opened`), `$g_coop_inv_sync_ready`,
  `$g_coop_inv_snap_ready` (baseline mirrored — close-diff may run; set by
  ev 26, cleared when the diff fires or a trade close suppresses it).
- **Snapshot slots** on `trp_temp_troop`: equip items 160–169, equip mods
  170–179, bag items 180–275, bag mods 276–371
  (`module_constants.py:1987–1990`).
- **Dict:** equipment + bag with imods (and consumable amounts) persisted per player in the char
  dict (`coop_char_sid_<acctid>.wsedict` for Steam-identified players,
  `coop_char_<name>.wsedict` otherwise — naming owned by the
  `coop_char_store_dict_name[_raw]` key-builders since `ce0e287`) by
  `coop_save_character`.

## Invariants

- Slots 0–9 are equipment, 10–105 bag; the bag push sends a clear signal
  (slot −1) before non-empty slots to purge stale client state without
  overflowing the send buffer (`:18172–18191`).
- A validated `inv_sync_back_done` triggers a char-dict save + full re-push; a
  rejected batch is reverted from the baseline dict and re-pushed (`:17984–18030`:
  save `:17987`, revert + re-push `:17989–18029`); both re-derive amounts first.
- Simple triggers pause during native windows, so `open==1` observed by the
  poller means "the screen just closed" (`module_simple_triggers.py:4775–4781`).
- Item modifiers travel with every hop: ev 14/15/25 payloads and the char
  dict all carry imod. Amounts ride ev 66 and the dict, never ev 14.
- **Join push order: char sync before inventory.** The engine bounds
  `troop_set_inventory_slot` by `getNumInventorySlots()+10` — skill-derived
  (`30 + 6*IM` for hero troops), silent no-op out of range
  (`patches/Warband_WSE2/findings.md` "troop inventory slot bounds"). If bag
  slots arrive before the skill push raises the client troop's IM, the
  IM-bonus slots (e.g. 40–45 at IM 1) are dropped client-side — items
  "disappear on rejoin" while remaining in the server dict. Fixed by
  ordering the join pushes (now in `coop_player_hydrate`: char sync →
  equipment → inventory), mirroring `coop_load_character`'s skills-before-bag
  order; runtime-verified 2026-07-10.

## Audit: ours vs. native

| # | Behavior | Ours (anchor) | Native ground truth (evidence) | Verdict |
|---|----------|---------------|--------------------------------|---------|
| 1 | Server-side inventory mutations (quest rewards, script grants) are pushed to the client only on join/rejoin — there is no push-on-mutation path | pre-fix: join-only push; now `coop_push_player_inventory` (`:18202–18207`), hydrate call site `:9853` | The mod's own documented authority model ("clients receive pushes") implies server mutations should reach a live client; in native SP the question doesn't arise (single process). | OK (fixed B2 `87f4c82`: `coop_push_player_inventory` = single push-on-mutation contract, unified join/creation/INV-GUARD call sites; trade purchases applied server-side + pushed at trade_done `6c4db5c`; runtime smoke 2026-07-25) |
| 2 | Close-diff baseline is an **open-time snapshot of the client troop**, ungated | was `module_scripts.py` `wse_window_opened` snapshot loops, ungated poller diff | The char-sync flow implements the documented lesson ("baseline must come from receive handlers, not client troop") with a `snap_ready` gate; the inventory flow predated/skipped it. | OK (fixed B3 `75e9a57`: open sends ev 13, recv arms 15/25 mirror the baseline into the snap slots, ev 26 sets `$g_coop_inv_snap_ready`, poller diff gated char-sync-style; runtime smoke 2026-07-25) |
| 3 | Battle equip: gear rebuilt from campaign state on spawn; consumables not decremented in campaign inventory after battle | `module_coop_scripts.py:3150–3144`, `:3103–3117` | Native refills ammo/consumables after battles (campaign inventory is not charge-tracked) — rebuilding from campaign state yields the same net behavior | OK |
| 4 | Orphaned raw-slot 0–19 mirror deleted from the ev-15 recv arm (`1dc8fec`); the troop-struct writes that feed the native inventory screen remain. Smoke passed 2026-07-11 | ev-15 recv arm, `module_coop_scripts.py` | The actual diff baseline lives at slots 160–179 (`module_constants.py:1987–1988`), written by `wse_window_opened`/presentation — nothing read the raw-slot mirror | OK |
| 5 | ch49 ev 13 `request_inv_sync` constant + handler deleted (`1dc8fec`) — no sender existed; inventory is pre-warmed on join. Project-state row corrected (ID 13 marked free). Smoke passed 2026-07-11. **Note:** ev 13 was re-added by B3 (`2f2f2bc`) and is now live as the inventory-open re-sync request (row 6/9 above); this row's verdict describes the state at the time of that audit and is not flipped by the later re-add | `header_common.py` (ID 13 free note) | If B2 (push-on-mutation) ever needs a client re-request, add one deliberately in that design | OK |
| 6 | Server applies `inv_change` verbatim — any item/imod a client names lands in the server troop and is persisted | ev 14 arm, now `module_coop_scripts.py:16274–16243` (slot + item-id checked since row 11) | Violates the mod's server-authoritative design statement; a buggy or malicious client can mint arbitrary items (contrast: battle drops are slot-guarded server-side, `coop_generate_item_drop:18237` "we hold the item in a slot, server-side, to prevent funny business") | OK (fixed `50f4ac1`: `coop_inv_sync_back_validate_and_save` count-validates each batch against the pre-edit dict baseline, commits or reverts whole batch; runtime-verified 2026-07-10 — legit edits stick, no false `[INV GUARD]` rejects) |
| 7 | Equip slot 9 (`ek_food`) pushed and diffed but not saved/loaded | `coop_save_character`/`coop_load_character`/`coop_inv_sync_back_validate_and_save` | Native persists all 10 equipment slots | OK (fixed `332ecfb`+`872353d`, runtime-verified 2026-09-18: slot 9 survives rejoin; pre-fix dicts leave the slot alone) |
| 8 | Bag diff/guard loops read slots above the IM-derived capacity (`40+6*IM`), reporting phantom clears every close | `coop_inv_client_diff_and_send`, `coop_inv_sync_back_validate_and_save`, `coop_inv_bag_cap` | Engine bounds `troop_get/set_inventory_slot` at `getNumInventorySlots()+10` | OK (fixed `de99f67`+`7f7e6e8`+`636da0d`, runtime-verified 2026-09-18: IM-0 character closes with no guard rejections; clamp is client-diff only, the server guard covers the full 106-slot array). Diagnosed in WarbandTogether PR #1 (Sirparabaran) |
| 9 | ev 15/25 receive arms overwrote the live edit surface while the screen was open | ev 15 arm, `coop_client_recv_inventory`, `coop_inv_recv_mirror_ok` | Native has no async push; the screen owns the troop while open | OK (fixed `adef0f9`+`6368c97`, runtime-verified 2026-09-18: equip before the baseline reply lands survives close; guard arms only after `snap_ready`). Diagnosed in PR #1 |
| 10 | Fast close-then-reopen skipped the poller tick that runs the close diff | `module_scripts.py` `wse_window_opened` | Native closes synchronously | OK (fixed `0ec78f0`+`6368c97`, runtime-verified 2026-09-18: fast close-then-reopen keeps the equip; flush skipped while a trade session is open). Root cause found in PR #1 |
| 11 | `inv_change` accepted any item id | ev 14 arm | Load already validates `1..coop_new_items_end` | OK (fixed `332ecfb`, runtime-verified 2026-09-18 as part of the inventory gate) |

## Fix list

| # | From audit row | What diverges | Suggested owner/layer |
|---|----------------|---------------|------------------------|
| 1 | 1 | ~~No push-on-mutation~~ **Done** (B2 `87f4c82` + trade-side `6c4db5c`, smoke 2026-07-25): `coop_push_player_inventory` contract — any server-side mutation ends with the push. | `module_coop_scripts.py` ECONOMY/MISC push helpers |
| 2 | 2 | ~~Open-time snapshot baseline~~ **Done** (B3 `75e9a57`, smoke 2026-07-25): baseline mirrored in recv arms + `snap_ready` gate, char-sync pattern. | `module_scripts.py` `wse_window_opened` + `module_coop_scripts.py` recv arms |
| 3 | 4 | ~~Orphaned raw-slot 0–19 mirror~~ **Done** (`1dc8fec`, smoke 2026-07-11): deleted; troop-struct writes kept. | `module_coop_scripts.py` ev-15 recv arm |
| 4 | 5 | ~~Dead ev 13~~ **Done** (`1dc8fec`, smoke 2026-07-11): constant + handler removed, project-state row corrected. B2 re-adds a re-request only if its design needs one. | `header_common.py` + `module_coop_scripts.py` + workbench project-state doc |
| 5 | 6 | ~~Validate `inv_change` server-side~~ **Done** (`50f4ac1`, runtime-verified 2026-07-10): batch count-validation against the pre-edit dict baseline in `coop_inv_sync_back_validate_and_save`, whole-batch revert + re-push on violation. | `module_coop_scripts.py` ev-14/15 arms |
| 6 | 7 | ~~Equip slot 9 not saved/loaded~~ **Done** (`332ecfb`, `872353d`; runtime-verified 2026-09-18). | `coop_save_character`/`coop_load_character`/`coop_inv_sync_back_validate_and_save` |
| 7 | 8 | ~~Bag diff read past the IM-derived visible capacity~~ **Done** (`de99f67`, `7f7e6e8`, `636da0d`; runtime-verified 2026-09-18). Client-diff only; the server guard stays at the full 106-slot array. | `coop_inv_client_diff_and_send`, `coop_inv_sync_back_validate_and_save`, `coop_inv_bag_cap` |
| 8 | 9 | ~~ev 15/25 receive arms clobbered the live edit surface while the screen was open~~ **Done** (`adef0f9`, `6368c97`; runtime-verified 2026-09-18). | ev 15 arm, `coop_client_recv_inventory`, `coop_inv_recv_mirror_ok` |
| 9 | 10 | ~~Fast close-then-reopen skipped the poller tick that runs the close diff~~ **Done** (`0ec78f0`, `6368c97`; runtime-verified 2026-09-18). | `module_scripts.py` `wse_window_opened` |
| 10 | 11 | ~~`inv_change` accepted any item id~~ **Done** (`332ecfb`; runtime-verified 2026-09-18). | ev 14 arm |

## Open questions

None — all audit rows resolved module-side (native screen internals were
already covered by `docs/archive/RE_NATIVE_SCREENS.md`; no new engine RE required).

## Post-battle loot

On 2026-12-30 the player confirmed three consecutive successful battles.
The campaign log recorded three Return messages (02:02:44, 02:05:20 and
02:10:59). The last client trace reached stage 6. Stage 7 and equipment
layout persistence after reconnecting remain unverified.

Native rolls loot after a won battle (`mnu_total_victory` ->
`script_party_calculate_loot`) and opens `change_screen_loot`. Coop
(`module_coop_scripts.py` POST-BATTLE LOOT section):

- **Roll (server).** Dedicated battle won: `coop_loot_stash_dedicated`,
  called right after `coop_victory_consequences_dedicated` (once per
  battle, beaten parties still active), rolls every participant's loot
  with native's chance `30 x contribution% x (looting+10)/10 / shares`
  (contribution = the participant's share of `@battle_player_{i}_strength`;
  shares and looting from the participant's char dict) over the enemy
  dead + wounded, plus native's caravan / farmer / bandit-lair plunder.
  Local fight or local siege won: `coop_loot_stash_local` (contribution
  100, live party, the whole beaten roster).
- **Stash.** Items go into the char dict as `@char_loot_n` +
  `@char_loot_{i}_item/_imod` (cap `coop_loot_max_items`), preserved by
  `coop_save_character` like the other dict-only keys.
- **Offer.** `coop_loot_notify` sends ch125 ev 67 `loot_available` at the
  end of hydrate (after the inventory push), after a local fight result,
  and after a dedicated stash to participants already on the map. The
  client's 0.5 s poller asks with ch49 ev 42 `request_loot` once
  `$g_coop_inv_sync_ready`, the outbox is drained and no screen or menu
  jump is pending.
- **Serve.** The server keeps the saved offer and copies it into player slots
  `slot_player_coop_loot_item/imod_begin` + loot slot (bag slots 10-95),
  sends ch125 ev 68 `loot_slot` per item and ev 69 `loot_sync_done`; the
  client fills `trp_temp_troop` and opens `change_screen_loot` as a trade
  session. Loot uses the inventory snapshot received on the campaign map.
  The inventory window hook skips its normal refresh request. Equipment,
  bag and amount pushes are ignored while loot is open or returning.
  On Return, the menu calls `coop_loot_finish` before switching directly
  to the map. It changes `$g_coop_trade_screen_open` from 1 to 2 before
  sending, so reinitialization and the fallback button cannot submit twice.
  If the menu remains visible, its only option calls the same guarded
  finish and jumps to Native's `mnu_auto_return_to_map`.
- **Close.** The menu (or the map poller if the window closed directly
  to the map) diffs `trp_temp_troop` with
  `coop_trade_client_diff` (emit `coop_emit_send_loot` -> ch49 ev 43
  `loot_change`, trade_change layout) then sends ev 44 `loot_done`. The
  server buffers changes by session token. After validating the token and change count on Return, it clears the offer in the same save as the updated inventory. It applies each change through `coop_inv_exchange_apply` (shared
  with trade_change) against its own copy of the slot, so only rolled
  items reach the player; an item the player leaves in the loot troop is
  removed only if the player holds it. `loot_done` saves and pushes the
  inventory. What is left behind is lost, as in native; a disconnect with
  the screen open loses the untaken loot, never duplicates it (the dict
  pool is cleared when it is served).
- **One session at a time.** The loot screen shows `trp_temp_troop`, so
  its inventory must not change while the screen is armed or up. Two
  `loot_available` offers in a row (hydrate + dedicated stash) used to
  send two `request_loot`; the second answer's ev 68 clear wiped the
  troop under the open screen (crash on its Return button) and reset the
  server's open session. Now the client sends one request per session
  (`$g_coop_loot_requested`, cleared by the loot close or an ev 67 of 0),
  ev 68/69 are dropped while `$g_coop_loot_screen_pending` or
  `$g_coop_trade_is_loot` is set, and the server answers a request with
  an empty pool with ev 67 0 only, leaving an open session alone. A loot
  menu jump pushed out by another menu (`$g_coop_loot_displaced`) is
  offered again by the map poller (not yet runtime-validated).

### Diagnosing a freeze on Return

Repeat two dedicated victories without restarting the servers. Take items
into the bag on both, then repeat without moving anything. Check the bag
after reconnecting. The campaign log should contain one `[LOOT] Return
received` per close. The client overwrites a small WSE dictionary named
`coop_loot_trace` in INI format. WSE may replace underscores with spaces.
Read its last stage before opening another loot screen.

| Stage | Last action |
|---|---|
| 1 | Loot arrived and the menu was requested |
| 2 | The inventory window hook ran |
| 3 | The loot menu claimed the session for closing |
| 4 | The client started sending changes |
| 5 | The client sent loot_done |
| 6 | The client received the inventory sync completion |
| 7 | The map poller finished reconciling the layout |

## Loadout changes on the trade and loot screens (not yet runtime-validated)

The merchant and loot screens show the player's own inventory, and the
player can equip, unequip and move items there. Their close sends only
the merchant/loot troop's diff, and the trade-close block suppresses the
inventory diff (its baseline predates the trade). Before this fix any
loadout change made on those screens never reached the server: a looted
weapon equipped over the old one landed in the bag server-side
(`coop_inv_exchange_apply` honours the slot hint only when that slot is
empty), the old weapon stayed equipped in the server troop and char dict,
and so it was the one the battle server spawned with.

Now `coop_trade_client_diff_and_send` first stashes the player's slots
0-105 (`coop_inv_relayout_stash`, trp_temp_troop slots 400-611) and arms
`$g_coop_inv_relayout_pending`. For merchants, ev 26 runs the layout
check directly. For loot, ev 26 moves the pending state from 2 to 3 and
the next idle map tick runs the check outside the network callback.
`coop_inv_client_relayout` skips matching when the slots already agree.
Otherwise `coop_inv_restore_layout` matches
the server's items (the snapshot the push just mirrored) to the stashed
layout (same slot + modifier, then any slot + modifier, then any slot),
puts leftovers in their own or the first free bag slot, writes the result
to the client troop and sends the moves as a normal ev 14/15 batch (or
leaves them to the inventory close diff when that window is open). The
batch is a permutation of the server's own items, so the INV GUARD
passes against the dict the close just saved. Visit-scene trades (client
outbox) are not covered: the visit's reconnect rebuilds the client troop.

## Related docs

- `xp-sync.md` — shared snapshot-slot machinery on `trp_temp_troop`.
- Trade flow (ch49 20–22 / ch125 29–32): separate concern, no dossier yet.
  Interaction since `6c4db5c`: the server applies bought/sold items itself
  (`coop_ev_cli_trade_change` inverse) and `trade_done` ends with the full
  inventory push; a trade close suppresses the client's local inventory
  diff (trade-close poller block runs before the inventory-close block).
  The poller only runs on the campaign map, so a merchant screen closed
  back into a center menu is sent by `coop_trade_flush_closed` (menu
  init of `coop_town_trade` / `coop_center_encounter`, and before each
  `request_trade`), gated on `$g_coop_trade_window_up` from
  `wse_window_opened`; otherwise picking a second merchant in the same
  visit dropped the first trade (not yet runtime-validated).
  Inside a visit scene (`$g_coop_in_local_visit`) the inventory key is
  blocked (`coop_visit_inventory_block`,
  `module_coop_mission_templates.py:44`, `cfef13a`) and only the scene's
  merchants change the inventory: the trade diff is queued in the
  **client outbox** (`module_coop_scripts.py` CLIENT OUTBOX,
  `coop_outbox_push` / `coop_outbox_drain`) as ch49
  ev 28 `visit_trade_begin` + ev 21/22 and sent once per connection, as
  one numbered batch the server applies in a single delivery
  (`coop_ev_cli_visit_end`), by the map poller after
  `$g_coop_inv_sync_ready`
  (`module_simple_triggers.py:4788–4793`; the ev 28 arm at
  `module_coop_scripts.py:16335` names the merchant), so the server applies it on
  top of the loaded character and the inventory push that follows the
  replay is what the rebuilt client troop sees. Runtime-verified
  2026-09-19 (town weaponsmith, horse merchant, village elder).

Workbench documents (not part of the public export — see the citation
note in `README.md`):

- `docs/archive/RE_NATIVE_SCREENS.md`, `docs/archive/SP_SCREEN_RECREATION.md` — native
  window hook RE (source of the `wse_window_opened` mechanism).
- `docs/superpowers/plans/2026-04-14-native-inventory-screen.md` — the
  native-inventory-screen implementation plan.
