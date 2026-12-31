# Companion equipment, skills and points in a co-op campaign.
# A companion is one global troop. The campaign server's copy is the truth
# while its player is connected; the player's character file keeps a record
# of it beside the bag, so an item handed over leaves one and reaches the
# other in the same save. The world file may be older: the record wins when
# the player returns. Clients rebuild their copy on every connection, so
# the server pushes it.
#
# Everything travels and is stored as packed fields:
#   0-9    equipment slot: item | modifier << 16 (0 = empty)
#   10     attributes, 7 bits each
#   11-16  skills, seven per field, 4 bits each
#   17-19  proficiencies, three per field, 10 bits each
#   20     unspent points: attribute | skill << 8 | proficiency << 16
#   21     experience (record only)
# Scratch: reg56, reg57.
from header_common import *
from header_operations import *
from module_constants import *
from header_troops import ca_agility, ca_intelligence
from header_triggers import key_k

srv = multiplayer_event_multiplayer_campaign_server_events
cli = multiplayer_event_multiplayer_campaign_client_events

# ":first", ":count" and ":bits" of the values inside fields 10-19.
layout = [
    (try_begin),
        (eq, ":field", comp_field_attrs),
        (assign, ":first", 0),
        (assign, ":count", 4),
        (assign, ":bits", 7),
    (else_try),
        (lt, ":field", comp_field_profs),
        (store_sub, ":first", ":field", comp_field_skills),
        (val_mul, ":first", 7),
        (assign, ":count", 7),
        (assign, ":bits", 4),
    (else_try),
        (store_sub, ":first", ":field", comp_field_profs),
        (val_mul, ":first", 3),
        (store_sub, ":count", 7, ":first"),
        (val_min, ":count", 3),
        (assign, ":bits", 10),
    (try_end),
    (assign, ":mask", 1),
    (val_lshift, ":mask", ":bits"),
    (val_sub, ":mask", 1),
]

def level(var):
    # Current value number ":id" of the kind ":field" holds.
    return [
        (try_begin),
            (eq, ":field", comp_field_attrs),
            (store_attribute_level, var, ":troop", ":id"),
        (else_try),
            (lt, ":field", comp_field_profs),
            (store_skill_level, var, ":id", ":troop"),
        (else_try),
            (store_proficiency_level, var, ":troop", ":id"),
        (try_end),
    ]

def party_companions(body, player=":player_no"):
    # Runs body once per companion in the player's party, in ":troop".
    return [
        (player_get_party_id, ":cparty", player),
        (try_begin),
            (gt, ":cparty", 0),
            (party_is_active, ":cparty"),
            (party_get_num_companion_stacks, ":cstacks", ":cparty"),
            (try_for_range, ":cstack", 0, ":cstacks"),
                (party_stack_get_troop_id, ":troop", ":cparty", ":cstack"),
                (is_between, ":troop", companions_begin, companions_end),
    ] + body + [
            (try_end),
        (try_end),
    ]

companion_scripts = [
    # reg0 = a field of the troop as it is now.
    ("coop_comp_pack", [
        (store_script_param, ":troop", 1),
        (store_script_param, ":field", 2),
        (assign, ":value", 0),
        (try_begin),
            (lt, ":field", comp_field_attrs),
            (troop_get_inventory_slot, ":item", ":troop", ":field"),
            (try_begin),
                (gt, ":item", 0),
                (troop_get_inventory_slot_modifier, ":value", ":troop", ":field"),
                (val_lshift, ":value", 16),
                (val_or, ":value", ":item"),
            (try_end),
        (else_try),
            (lt, ":field", comp_field_points),
    ] + layout + [
            (try_for_range, ":k", 0, ":count"),
                (store_add, ":id", ":first", ":k"),
    ] + level(":level") + [
                (val_max, ":level", 0),
                (val_min, ":level", ":mask"),
                (store_mul, ":shift", ":k", ":bits"),
                (val_lshift, ":level", ":shift"),
                (val_or, ":value", ":level"),
            (try_end),
        (else_try),
            (eq, ":field", comp_field_points),
            (troop_get_attribute_points, ":value", ":troop"),
            (val_clamp, ":value", 0, 256),
            (troop_get_skill_points, ":sp", ":troop"),
            (val_clamp, ":sp", 0, 256),
            (val_lshift, ":sp", 8),
            (val_or, ":value", ":sp"),
            (troop_get_proficiency_points, ":pp", ":troop"),
            (val_clamp, ":pp", 0, 4096),
            (val_lshift, ":pp", 16),
            (val_or, ":value", ":pp"),
        (else_try),
            (troop_get_xp, ":value", ":troop"),
        (try_end),
        (assign, reg0, ":value"),
    ]),

    # Set a field (not experience) to a packed value.
    ("coop_comp_apply", [
        (store_script_param, ":troop", 1),
        (store_script_param, ":field", 2),
        (store_script_param, ":value", 3),
        (try_begin),
            (lt, ":field", comp_field_attrs),
            (store_and, ":item", ":value", 0xFFFF),
            (assign, ":mod", ":value"), (val_rshift, ":mod", 16),
            (try_begin),
                (is_between, ":item", 1, coop_new_items_end),
                (troop_set_inventory_slot, ":troop", ":field", ":item"),
                (troop_set_inventory_slot_modifier, ":troop", ":field", ":mod"),
            (else_try),
                (troop_set_inventory_slot, ":troop", ":field", -1),
            (try_end),
        (else_try),
            (lt, ":field", comp_field_points),
    ] + layout + [
            (try_for_range, ":k", 0, ":count"),
                (store_add, ":id", ":first", ":k"),
                (store_mul, ":shift", ":k", ":bits"),
                (assign, ":delta", ":value"), (val_rshift, ":delta", ":shift"),
                (val_and, ":delta", ":mask"),
    ] + level(":level") + [
                (val_sub, ":delta", ":level"),
                (neq, ":delta", 0),
                (try_begin),
                    (eq, ":field", comp_field_attrs),
                    (troop_raise_attribute, ":troop", ":id", ":delta"),
                (else_try),
                    (lt, ":field", comp_field_profs),
                    (troop_raise_skill, ":troop", ":id", ":delta"),
                (else_try),
                    (troop_raise_proficiency_linear, ":troop", ":id", ":delta"),
                (try_end),
            (try_end),
        (else_try),
            (eq, ":field", comp_field_points),
            (store_and, ":ap", ":value", 0xFF),
            (troop_set_attribute_points, ":troop", ":ap"),
            (assign, ":sp", ":value"), (val_rshift, ":sp", 8),
            (val_and, ":sp", 0xFF),
            (troop_set_skill_points, ":troop", ":sp"),
            (assign, ":pp", ":value"), (val_rshift, ":pp", 16),
            (troop_set_proficiency_points, ":troop", ":pp"),
        (try_end),
    ]),

    # Character save: one record per companion in the party.
    ("coop_comp_save", [
        (store_script_param, ":dict", 1),
        (store_script_param, ":troop", 2),
        (try_for_range, ":field", 0, comp_fields),
            (call_script, "script_coop_comp_pack", ":troop", ":field"),
            (assign, reg56, ":troop"),
            (assign, reg57, ":field"),
            (dict_set_int, ":dict", "@char_comp_{reg56}_{reg57}", reg0),
        (try_end),
    ]),

    # Character load. No record (a file from before this) keeps the world's
    # companion. Skills only move forward with experience.
    ("coop_comp_load", [
        (store_script_param, ":dict", 1),
        (store_script_param, ":troop", 2),
        (assign, reg56, ":troop"),
        (assign, reg57, comp_field_xp),
        (try_begin),
            (dict_has_key, ":dict", "@char_comp_{reg56}_{reg57}"),
            (dict_get_int, ":xp", ":dict", "@char_comp_{reg56}_{reg57}"),
            (assign, ":last", comp_field_attrs),
            (troop_get_xp, ":live", ":troop"),
            (try_begin),
                (ge, ":xp", ":live"),
                (assign, ":last", comp_field_xp),
                (store_sub, ":left", ":xp", ":live"),
                (try_for_range, ":unused", 0, 100),
                    (gt, ":left", 0),
                    (assign, ":step", ":left"),
                    (val_min, ":step", 29999),   # engine limit per call
                    (add_xp_to_troop, ":step", ":troop"),
                    (val_sub, ":left", ":step"),
                (try_end),
            (try_end),
            (try_for_range, ":field", 0, ":last"),
                (assign, reg56, ":troop"),
                (assign, reg57, ":field"),
                (dict_get_int, ":value", ":dict", "@char_comp_{reg56}_{reg57}", 0),
                (call_script, "script_coop_comp_apply", ":troop", ":field", ":value"),
            (try_end),
        (try_end),
    ]),

    # Server: push fields first..end-1 of every companion in the party.
    ("coop_comp_push", [
        (store_script_param, ":player_no", 1),
        (store_script_param, ":from", 2),
        (store_script_param, ":to", 3),
    ] + party_companions([
                (try_for_range, ":field", ":from", ":to"),
                    (store_sub, ":odd", ":field", ":from"),
                    (val_mod, ":odd", 2),
                    (eq, ":odd", 0),
                    (call_script, "script_coop_comp_pack", ":troop", ":field"),
                    (assign, ":one", reg0),
                    (store_add, ":next", ":field", 1),
                    (call_script, "script_coop_comp_pack", ":troop", ":next"),
                    (store_mul, ":head", ":field", 65536),
                    (val_add, ":head", ":troop"),
                    (multiplayer_send_4_int_to_player, ":player_no", srv, coop_srv_comp, ":head", ":one", reg0),
                (try_end),
    ])),

    # Client: two consecutive fields of one companion.
    ("coop_comp_recv", [
        (store_script_param, ":head", 1),
        (store_script_param, ":one", 2),
        (store_script_param, ":two", 3),
        (store_and, ":troop", ":head", 0xFFFF),
        (assign, ":field", ":head"), (val_rshift, ":field", 16),
        (try_begin),
            (is_between, ":troop", companions_begin, companions_end),
            (call_script, "script_coop_comp_recv_field", ":troop", ":field", ":one"),
            (val_add, ":field", 1),
            (call_script, "script_coop_comp_recv_field", ":troop", ":field", ":two"),
        (try_end),
    ]),

    # The snapshot is what the server last said. The live copy follows it,
    # except for what the player is changing in an open window: the diff on
    # closing reports that, and the server's answer settles it.
    ("coop_comp_recv_field", [
        (store_script_param, ":troop", 1),
        (store_script_param, ":field", 2),
        (store_script_param, ":value", 3),
        (store_add, ":slot", slot_troop_coop_comp_snap, ":field"),
        (assign, ":write", 1),
        (try_begin),
            (ge, ":field", comp_field_xp),
            (assign, ":write", -1),
        (else_try),
            (ge, ":field", comp_field_attrs),
            (eq, "$g_coop_char_screen_open", 1),
            (eq, "$g_coop_char_snap_ready", 1),
            (assign, ":write", -1),
        (else_try),
            (lt, ":field", comp_field_attrs),
            (eq, "$g_coop_inv_screen_open", 1),
            (eq, "$g_coop_inv_snap_ready", 1),
            (call_script, "script_coop_comp_pack", ":troop", ":field"),
            (neg|troop_slot_eq, ":troop", ":slot", reg0),
            (assign, ":write", 0),
        (try_end),
        (try_begin),
            (ge, ":write", 0),
            (troop_set_slot, ":troop", ":slot", ":value"),
            (store_add, ":known", ":slot", comp_fields),
            (troop_set_slot, ":troop", ":known", 1),
        (try_end),
        (try_begin),
            (eq, ":write", 1),
            (call_script, "script_coop_comp_apply", ":troop", ":field", ":value"),
        (try_end),
    ]),

    # Client: report the fields that no longer match the snapshot, in
    # order, so the unspent points come last.
    ("coop_comp_diff_and_send", [
        (store_script_param, ":from", 1),
        (store_script_param, ":to", 2),
        (multiplayer_get_my_player, ":player_no"),
    ] + party_companions([
                (try_for_range, ":field", ":from", ":to"),
                    (store_add, ":slot", slot_troop_coop_comp_snap, ":field"),
                    (store_add, ":known", ":slot", comp_fields),
                    (troop_slot_eq, ":troop", ":known", 1),
                    (call_script, "script_coop_comp_pack", ":troop", ":field"),
                    (neg|troop_slot_eq, ":troop", ":slot", reg0),
                    (store_mul, ":head", ":field", 65536),
                    (val_add, ":head", ":troop"),
                    (multiplayer_send_3_int_to_server, cli, coop_cli_comp, ":head", reg0),
                (try_end),
    ])),

    # Server, ch49 coop_cli_comp. Equipment is part of the inventory batch:
    # coop_inv_sync_back_validate_and_save accepts or undoes all of it.
    # Skills are checked here against the companion's own unspent points.
    ("coop_ev_cli_comp", [
        (store_script_param, ":player_no", 1),
        (store_script_param, ":head", 2),
        (store_script_param, ":value", 3),
        (store_and, ":wanted", ":head", 0xFFFF),
        (assign, ":field", ":head"), (val_rshift, ":field", 16),
        (assign, ":mine", 0),
    ] + party_companions([
                (eq, ":troop", ":wanted"),
                (assign, ":mine", 1),
    ]) + [
        (try_begin),
            (eq, ":mine", 1),
            (player_slot_eq, ":player_no", slot_player_coop_char_state, coop_char_state_ready),
            (is_between, ":field", 0, comp_field_attrs),
            (player_set_slot, ":player_no", slot_player_coop_inv_batch, 1),
            (call_script, "script_coop_comp_apply", ":wanted", ":field", ":value"),
        (else_try),
            (eq, ":mine", 1),
            (player_slot_eq, ":player_no", slot_player_coop_char_state, coop_char_state_ready),
            (is_between, ":field", comp_field_attrs, comp_field_xp),
            (call_script, "script_coop_comp_spend", ":wanted", ":field", ":value"),
            (player_get_slot, ":dirty", ":player_no", slot_player_coop_char_dirty),
            (val_or, ":dirty", coop_char_dirty_points),
            (player_set_slot, ":player_no", slot_player_coop_char_dirty, ":dirty"),
        (else_try),
            (str_store_player_username, s0, ":player_no"),
            (assign, reg1, ":wanted"),
            (assign, reg2, ":field"),
            (display_message, "@[COMPANION] {s0}: change to troop {reg1} field {reg2} REJECTED"),
        (try_end),
    ]),

    # Levels only go up and never by more than the points left. As in
    # native, Intelligence brings a skill point and Agility five weapon
    # points. A proficiency point can cost more than one: the client's
    # engine knows the price, so its remaining total is taken, if lower.
    ("coop_comp_spend", [
        (store_script_param, ":troop", 1),
        (store_script_param, ":field", 2),
        (store_script_param, ":value", 3),
        (troop_get_attribute_points, ":ap", ":troop"),
        (troop_get_skill_points, ":sp", ":troop"),
        (troop_get_proficiency_points, ":pp", ":troop"),
        (try_begin),
            (eq, ":field", comp_field_points),
            (store_and, ":left", ":value", 0xFF),
            (val_min, ":ap", ":left"),
            (assign, ":left", ":value"), (val_rshift, ":left", 8),
            (val_and, ":left", 0xFF),
            (val_min, ":sp", ":left"),
            (assign, ":left", ":value"), (val_rshift, ":left", 16),
            (val_min, ":pp", ":left"),
        (else_try),
    ] + layout + [
            (assign, ":sum", 0),
            (assign, ":ok", 1),
            (assign, ":agi", 0),
            (assign, ":int", 0),
            (try_for_range, ":k", 0, ":count"),
                (store_add, ":id", ":first", ":k"),
                (store_mul, ":shift", ":k", ":bits"),
                (assign, ":delta", ":value"), (val_rshift, ":delta", ":shift"),
                (val_and, ":delta", ":mask"),
                (try_begin),
                    (is_between, ":field", comp_field_skills, comp_field_profs),
                    (gt, ":delta", 10),
                    (assign, ":ok", 0),
                (try_end),
    ] + level(":level") + [
                (val_sub, ":delta", ":level"),
                (try_begin),
                    (lt, ":delta", 0),
                    (assign, ":ok", 0),
                (try_end),
                (val_add, ":sum", ":delta"),
                (try_begin),
                    (eq, ":field", comp_field_attrs),
                    (eq, ":id", ca_agility),
                    (assign, ":agi", ":delta"),
                (else_try),
                    (eq, ":field", comp_field_attrs),
                    (eq, ":id", ca_intelligence),
                    (assign, ":int", ":delta"),
                (try_end),
            (try_end),
            (try_begin),
                (eq, ":field", comp_field_attrs),
                (assign, ":pool", ":ap"),
            (else_try),
                (lt, ":field", comp_field_profs),
                (assign, ":pool", ":sp"),
            (else_try),
                (assign, ":pool", ":pp"),
            (try_end),
            (try_begin),
                (eq, ":ok", 1),
                (le, ":sum", ":pool"),
                (call_script, "script_coop_comp_apply", ":troop", ":field", ":value"),
                (try_begin),
                    (eq, ":field", comp_field_attrs),
                    (val_sub, ":ap", ":sum"),
                    (val_add, ":sp", ":int"),
                    (val_mul, ":agi", 5),
                    (val_add, ":pp", ":agi"),
                (else_try),
                    (lt, ":field", comp_field_profs),
                    (val_sub, ":sp", ":sum"),
                (else_try),
                    (val_sub, ":pp", ":sum"),
                (try_end),
            (else_try),
                (str_store_troop_name, s1, ":troop"),
                (display_message, "@[COMPANION] {s1}: more points spent than earned -- REJECTED"),
            (try_end),
        (try_end),
        (troop_set_attribute_points, ":troop", ":ap"),
        (troop_set_skill_points, ":troop", ":sp"),
        (troop_set_proficiency_points, ":troop", ":pp"),
    ]),

    # Server, inventory window opened: an edit is judged against the file,
    # so every companion needs a record in it first.
    ("coop_comp_ensure_record", [
        (store_script_param, ":player_no", 1),
        (call_script, "script_coop_quest_dict_load", ":player_no"),
        (assign, ":missing", 0),
        (try_begin),
            (eq, reg0, 1),
    ] + party_companions([
                (assign, reg56, ":troop"),
                (assign, reg57, comp_field_xp),
                (neg|dict_has_key, "$coop_quest_dict", "@char_comp_{reg56}_{reg57}"),
                (assign, ":missing", 1),
    ]) + [
            (dict_free, "$coop_quest_dict"),
        (try_end),
        (try_begin),
            (eq, ":missing", 1),
            (player_slot_eq, ":player_no", slot_player_coop_char_state, coop_char_state_ready),
            (player_slot_eq, ":player_no", slot_player_coop_inv_batch, 0),
            (call_script, "script_coop_save_character", ":player_no"),
        (try_end),
    ]),

    # Inventory validation. reg0 = 1 if the player and the companions
    # together hold no more of any item than $coop_inv_base says.
    ("coop_inv_check_counts", [
        (store_script_param, ":player_no", 1),
        (player_get_troop_id, ":me", ":player_no"),
        (assign, ":ok", 1),
        (try_for_range, ":slot", 0, 106),
            (eq, ":ok", 1),
            (troop_get_inventory_slot, ":item", ":me", ":slot"),
            (gt, ":item", 0),
            (call_script, "script_coop_inv_check_item", ":player_no", ":item"),
            (assign, ":ok", reg0),
        (try_end),
    ] + party_companions([
                (try_for_range, ":slot", 0, comp_field_attrs),
                    (eq, ":ok", 1),
                    (troop_get_inventory_slot, ":item", ":troop", ":slot"),
                    (gt, ":item", 0),
                    (call_script, "script_coop_inv_check_item", ":player_no", ":item"),
                    (assign, ":ok", reg0),
                (try_end),
    ]) + [
        (assign, reg0, ":ok"),
    ]),

    ("coop_inv_check_item", [
        (store_script_param, ":player_no", 1),
        (store_script_param, ":item", 2),
        (player_get_troop_id, ":me", ":player_no"),
        (assign, ":spare", 0),   # base count - live count
        (try_for_range, ":slot", 0, 106),
            (try_begin),
                (troop_get_inventory_slot, ":live", ":me", ":slot"),
                (eq, ":live", ":item"),
                (val_sub, ":spare", 1),
            (try_end),
            (assign, reg57, ":slot"),
            (try_begin),
                (lt, ":slot", 10),
                (dict_get_int, ":base", "$coop_inv_base", "@char_itm_{reg57}", -1),
            (else_try),
                (dict_get_int, ":base", "$coop_inv_base", "@char_bag_{reg57}", -1),
            (try_end),
            (eq, ":base", ":item"),
            (val_add, ":spare", 1),
        (try_end),
    ] + party_companions([
                (try_for_range, ":slot", 0, comp_field_attrs),
                    (try_begin),
                        (troop_get_inventory_slot, ":live", ":troop", ":slot"),
                        (eq, ":live", ":item"),
                        (val_sub, ":spare", 1),
                    (try_end),
                    (assign, reg56, ":troop"),
                    (assign, reg57, ":slot"),
                    (dict_get_int, ":base", "$coop_inv_base", "@char_comp_{reg56}_{reg57}", 0),
                    (val_and, ":base", 0xFFFF),
                    (eq, ":base", ":item"),
                    (val_add, ":spare", 1),
                (try_end),
    ]) + [
        (assign, reg0, 0),
        (try_begin),
            (ge, ":spare", 0),
            (assign, reg0, 1),
        (try_end),
    ]),

    # Undo an inventory batch: player and companions as in $coop_inv_base.
    ("coop_inv_revert", [
        (store_script_param, ":player_no", 1),
        (player_get_troop_id, ":me", ":player_no"),
        # Equipment. An absent key is an old file, not an empty slot: leave
        # the live slot alone. An absent bag key is an empty slot.
        (try_for_range, ":slot", 0, 106),
            (assign, reg57, ":slot"),
            (try_begin),
                (lt, ":slot", 10),
                (dict_get_int, ":item", "$coop_inv_base", "@char_itm_{reg57}", -2),
                (dict_get_int, ":mod", "$coop_inv_base", "@char_imd_{reg57}", 0),
            (else_try),
                (dict_get_int, ":item", "$coop_inv_base", "@char_bag_{reg57}", -1),
                (dict_get_int, ":mod", "$coop_inv_base", "@char_bag_mod_{reg57}", 0),
            (try_end),
            (neq, ":item", -2),
            (troop_set_inventory_slot, ":me", ":slot", ":item"),
            (gt, ":item", 0),
            (troop_set_inventory_slot_modifier, ":me", ":slot", ":mod"),
        (try_end),
    ] + party_companions([
                (try_for_range, ":slot", 0, comp_field_attrs),
                    (assign, reg56, ":troop"),
                    (assign, reg57, ":slot"),
                    (dict_has_key, "$coop_inv_base", "@char_comp_{reg56}_{reg57}"),
                    (dict_get_int, ":value", "$coop_inv_base", "@char_comp_{reg56}_{reg57}"),
                    (call_script, "script_coop_comp_apply", ":troop", ":slot", ":value"),
                (try_end),
    ])),

    # The connection ended halfway through an inventory batch: the save on
    # leaving must not keep half an exchange.
    ("coop_inv_drop_open_batch", [
        (store_script_param, ":player_no", 1),
        (try_begin),
            (player_slot_eq, ":player_no", slot_player_coop_inv_batch, 1),
            (player_set_slot, ":player_no", slot_player_coop_inv_batch, 0),
            (call_script, "script_coop_char_store_dict_name", ":player_no"),
            (eq, reg0, 1),
            (dict_create, "$coop_inv_base"),
            (assign, ":read", 0),
            (try_begin),
                (call_script, "script_coop_char_read_current", "$coop_inv_base"),
                (dict_has_key, "$coop_inv_base", "@char_level"),
                (assign, ":read", 1),
            (try_end),
            (try_begin),
                (eq, ":read", 1),
                (call_script, "script_coop_inv_revert", ":player_no"),
                (player_get_troop_id, ":me", ":player_no"),
                (call_script, "script_coop_inv_restore_amounts", ":me"),
                (str_store_player_username, s0, ":player_no"),
                (display_message, "@[INV GUARD] {s0}: left during an inventory change -- undone"),
            (try_end),
            (dict_free, "$coop_inv_base"),
        (try_end),
    ]),

    # Client: back in the companion menu, so the equipment window it opened
    # has closed. The map poller that normally reports an inventory change
    # does not run under a menu. If the server's baseline has not arrived
    # yet, the poller does it once the menu is gone.
    ("coop_comp_flush_closed", [
        (try_begin),
            (eq, "$g_coop_inv_screen_open", 1),
            (eq, "$g_coop_inv_snap_ready", 1),
            (assign, "$g_coop_inv_screen_open", 2),
            (assign, "$g_coop_inv_snap_ready", 0),
            (call_script, "script_coop_inv_client_diff_and_send"),
        (try_end),
    ]),

    # Client map frame: K lists the companions.
    ("coop_comp_map_tick", [
        (try_begin),
            (key_clicked, key_k),
            (eq, "$g_coop_captive", 0),
            (eq, "$g_coop_inv_sync_ready", 1),
            (eq, "$g_coop_pending_menu_armed", 0),
            (jump_to_menu, "mnu_coop_companions"),
        (try_end),
    ]),

    ("cf_coop_my_companion", [
        (store_script_param, ":wanted", 1),
        (assign, ":mine", 0),
        (multiplayer_get_my_player, ":player_no"),
    ] + party_companions([
                (eq, ":troop", ":wanted"),
                (assign, ":mine", 1),
    ]) + [
        (eq, ":mine", 1),
    ]),
]
