# -*- coding: latin-1 -*-
"""One wall mission. A sortie uses real soldiers from the opening deployment."""
from header_common import *
from header_operations import *
from header_mission_templates import grc_archers, mordr_charge
from module_constants import *

pool = "p_coop_local_enemy_cas"

wall_scripts = [
    # Apply Native's siege scaling to the troop-count advantage used by
    # the cooperative writer. Human defenders keep command of their men.
    ("coop_wall_plan", [
        (store_script_param, ":c", 1),
        (store_script_param, ":attack", 2),
        (store_script_param, ":defense", 3),
        (assign, reg0, 0),
        (party_set_slot, ":c", wall_sortie_pending, 0),
        (try_begin),
            (party_slot_eq, ":c", wall_sortie_used, 0),
            (ge, ":defense", 8),
            (gt, ":attack", 0),
            (store_mul, ":adv", ":attack", 15),
            (val_div, ":adv", ":defense"),
            (val_sub, ":adv", 15),
            (val_mul, ":adv", 2),
            (val_div, ":adv", 3),
            (le, ":adv", -4),
            (store_div, reg0, ":defense", 4),
            (val_min, reg0, 6),
            (party_set_slot, ":c", wall_sortie_pending, reg0),
        (try_end),
    ]),

    # Consume the sortie only on settlement. An aborted ticket or an
    # unavailable battle server must leave the next assault intact.
    ("coop_wall_settle", [
        (store_script_param, ":c", 1),
        (store_script_param, ":id", 2),
        (try_begin),
            (gt, ":id", 0),
            (party_slot_eq, ":c", slot_center_siege_attempt, ":id"),
            (party_slot_ge, ":c", wall_sortie_pending, 1),
            (party_set_slot, ":c", wall_sortie_used, 1),
            (party_set_slot, ":c", wall_sortie_pending, 0),
        (try_end),
    ]),

    ("coop_wall_arm", [
        (store_script_param, ":size", 1),
        (val_clamp, ":size", 0, 7),
        (party_set_slot, pool, wall_sortie_size, ":size"),
        (party_set_slot, pool, wall_sortie_since, -1),
        (party_set_slot, pool, wall_sortie_left, ":size"),
        (party_set_slot, pool, wall_spawn_checks, 0),
        (party_set_slot, pool, wall_last_count, -1),
    ]),

    # Entry 3 is the Native sortie position in castle and town wall scenes.
    # Keep the original party, agent and casualty tag. Never pull a player,
    # hero, archer or later reinforcement out of formation.
    ("coop_wall_sortie", [
        (store_script_param, ":agent", 1),
        (try_begin),
            (party_get_slot, ":left", pool, wall_sortie_left),
            (gt, ":left", 0),
            (agent_is_human, ":agent"),
            (agent_is_non_player, ":agent"),
            (agent_get_team, ":team", ":agent"),
            (eq, ":team", 0),
            # A dedicated scene can wait for clients for longer than ten
            # seconds. Measure the window from the first defender instead.
            (store_mission_timer_a, ":seconds"),
            (party_get_slot, ":since", pool, wall_sortie_since),
            (try_begin),
                (lt, ":since", 0),
                (assign, ":since", ":seconds"),
                (party_set_slot, pool, wall_sortie_since, ":since"),
            (try_end),
            (val_sub, ":seconds", ":since"),
            (lt, ":seconds", 10),
            (agent_get_class, ":class", ":agent"),
            (neq, ":class", grc_archers),
            (agent_get_troop_id, ":t", ":agent"),
            (neg|troop_is_hero, ":t"),
            (neg|entry_point_is_auto_generated, 3),
            (entry_point_get_position, pos60, 3),
            (entry_point_get_position, pos61, 0),
            (get_distance_between_positions, ":gap", pos60, pos61),
            (gt, ":gap", 500),
            (party_get_slot, ":size", pool, wall_sortie_size),
            (store_sub, ":index", ":size", ":left"),
            (store_mod, ":x", ":index", 3),
            (val_sub, ":x", 1),
            (val_mul, ":x", 100),
            (store_div, ":y", ":index", 3),
            (val_mul, ":y", 110),
            (position_move_x, pos60, ":x"),
            (position_move_y, pos60, ":y"),
            (position_set_z_to_ground_level, pos60),
            (agent_clear_scripted_mode, ":agent"),
            (agent_set_position, ":agent", pos60),
            (agent_set_division, ":agent", 8),
            (agent_ai_set_always_attack_in_melee, ":agent", 1),
            (val_sub, ":left", 1),
            (party_set_slot, pool, wall_sortie_left, ":left"),
            (team_give_order, 0, 8, mordr_charge),
        (try_end),
    ]),

    # A local reinforcement request has no return value. Count actual
    # spawns, and stop retrying after two full empty waves on a scene
    # whose entry cannot place the remaining troops.
    ("coop_wall_request_wave", [
        (store_script_param, ":active", 1),
        (party_get_slot, ":left", pool, wall_reserves),
        (party_get_slot, ":prev", pool, wall_last_count),
        (party_get_slot, ":misses", pool, wall_spawn_checks),
        (try_begin),
            (eq, ":active", 0),
            (eq, ":left", ":prev"),
            (val_add, ":misses", 1),
        (else_try),
            (assign, ":misses", 0),
        (try_end),
        (party_set_slot, pool, wall_last_count, ":left"),
        (party_set_slot, pool, wall_spawn_checks, ":misses"),
        (assign, reg0, 0),
        (try_begin),
            (gt, ":left", 0),
            (lt, ":misses", 2),
            (assign, reg0, 1),
        (try_end),
    ]),
]
