# Character persistence for campaign and battle servers. Keep these scripts
# at the end of the script table. Scratch registers: reg59 and s51..s54.
from header_common import *
from header_operations import *
from module_constants import *


def require_columns(prefix, size):
    return [
        (try_for_range, reg59, 0, size),
            (neg|dict_has_key, ":d", "@char_" + prefix + "_{reg59}"),
            (assign, ":bad", 1),
        (try_end),
    ]


def require_stacks(prefix, regular):
    return [
        (dict_get_int, ":n", ":d", "@char_" + prefix + "_stacks", -1),
        (is_between, ":n", 0, "trp_oil_array"),
        (try_for_range, reg59, 0, ":n"),
            (try_begin),
                (dict_get_int, ":troop", ":d", "@char_" + prefix + "_troop_{reg59}", -1),
                (is_between, ":troop", 1, "trp_oil_array"),
                (dict_get_int, ":count", ":d", "@char_" + prefix + "_count_{reg59}", 0),
                (gt, ":count", 0),
    ] + ([
                (dict_get_int, ":w", ":d", "@char_party_wound_{reg59}", -1),
                (ge, ":w", 0),
                (le, ":w", ":count"),
                (dict_get_int, ":up", ":d", "@char_party_upg_{reg59}", 0),
                (ge, ":up", 0),
                (le, ":up", ":count"),
    ] if regular else []) + [
            (else_try),
                (assign, ":bad", 1),
            (try_end),
        (try_end),
    ]


persistence_scripts = [
    ("cf_coop_valid_character", [
        (store_script_param, ":d", 1),
        (dict_get_int, ":level", ":d", "@char_level", -1),
        (gt, ":level", 0),
        (dict_get_int, ":xp", ":d", "@char_xp", -1),
        (ge, ":xp", 0),
        (dict_has_key, ":d", "@char_gold"),
        (dict_has_key, ":d", "@char_spawn_x"),
        (dict_has_key, ":d", "@char_spawn_y"),
        (dict_has_key, ":d", "@char_pts_attr"),
        (dict_has_key, ":d", "@char_pts_skl"),
        (dict_has_key, ":d", "@char_pts_prof"),
        (assign, ":bad", 0),
    ] + require_columns("attr", num_coop_attrs) + require_columns("skl", num_coop_skills)
      + require_columns("wp", 7) + require_stacks("party", True)
      + require_stacks("party_pris", False) + [
        # Slot 9 did not exist in early saves. Empty equipment is -1 or 0.
        (try_for_range, reg59, 0, 10),
            (this_or_next|lt, reg59, 9),
            (dict_has_key, ":d", "@char_itm_{reg59}"),
            (try_begin),
                (dict_get_int, ":item", ":d", "@char_itm_{reg59}", -2),
                (is_between, ":item", -1, coop_new_items_end),
                (dict_has_key, ":d", "@char_imd_{reg59}"),
            (else_try),
                (assign, ":bad", 1),
            (try_end),
        (try_end),
        (try_for_range, reg59, 10, 106),
            (dict_has_key, ":d", "@char_bag_{reg59}"),
            (try_begin),
                (dict_get_int, ":item", ":d", "@char_bag_{reg59}"),
                (is_between, ":item", 1, coop_new_items_end),
                (dict_has_key, ":d", "@char_bag_mod_{reg59}"),
            (else_try),
                (assign, ":bad", 1),
            (try_end),
        (try_end),
        (eq, ":bad", 0),
    ]),

    # File name in s54. Read a fresh object and check every field, including
    # pending rewards and optional quest keys, before reporting success.
    ("cf_coop_write_verified", [
        (store_script_param, ":source", 1),
        (dict_create, ":copy"),
        (assign, ":ok", 0),
        (try_begin),
            (dict_save, ":source", s54),
            (dict_load_file, ":copy", s54),
            (dict_get_size, ":n", ":source"),
            (dict_get_size, ":m", ":copy"),
            (eq, ":m", ":n"),
            (assign, ":matched", 0),
            (try_for_dict_keys, s51, ":source"),
                (dict_has_key, ":copy", s51),
                (dict_get_str, s52, ":source", s51),
                (dict_get_str, s53, ":copy", s51),
                (str_equals, s52, s53),
                (val_add, ":matched", 1),
            (try_end),
            (eq, ":matched", ":n"),
            (assign, ":ok", 1),
        (try_end),
        (dict_free, ":copy"),
        (eq, ":ok", 1),
    ]),

    # s11 primary and s12 backup. reg0 = 1 loaded, 0 new, -1 unusable.
    ("coop_read_character", [
        (store_script_param, ":d", 1),
        (assign, reg0, -1),
        (try_begin),
            (call_script, "script_coop_char_read_current", ":d"),
        (try_end),
        (try_begin),
            (call_script, "script_cf_coop_valid_character", ":d"),
            (assign, reg0, 1),
        (else_try),
            (dict_get_size, ":primary_size", ":d"),
            (dict_clear, ":d"),
            (try_begin),
                (dict_load_file, ":d", s12),
            (try_end),
            (try_begin),
                (call_script, "script_cf_coop_valid_character", ":d"),
                (str_store_string, s54, s11),
                (call_script, "script_cf_coop_persist", ":d"),
                (assign, reg0, 1),
                (display_message, "@[CHAR RECOVERY] Restored and verified {s11} from backup."),
            (else_try),
                (eq, ":primary_size", 0),
                (dict_is_empty, ":d"),
                (assign, reg0, 0),
            (try_end),
        (try_end),
        (try_begin),
            (lt, reg0, 0),
            (display_message, "@[CHAR RECOVERY] BLOCKED {s11}. Check primary and backup."),
        (try_end),
    ]),

    # Incremental updates already contain the full character. Preserve the
    # caller's reg0 and leave the previous full checkpoint untouched.
    ("coop_char_update", [
        (store_script_param, ":d", 1),
        (try_begin),
            (call_script, "script_cf_coop_valid_character", ":d"),
            (str_store_string, s54, s11),
            (call_script, "script_cf_coop_persist", ":d"),
        (else_try),
            (assign, "$g_delivery_error", 1),
            (display_message, "@[CHAR SAVE] FAILED incremental update for {s11}"),
        (try_end),
    ]),
]
