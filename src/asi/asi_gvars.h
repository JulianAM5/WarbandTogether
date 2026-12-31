/* asi_gvars -- the module globals the client ASI reads and writes, resolved
 * to their variables.txt indices once per launch (indices shift on every
 * module rebuild).
 */

#ifndef COOP_ASI_GVARS_H
#define COOP_ASI_GVARS_H


typedef struct asi_gvars {
    int encountered_party;    /* $g_encountered_party */
    int asi_local_mission;    /* $g_coop_asi_local_mission: the kind requested before change_screen_mission */
    int my_steam_acctid;      /* $g_coop_my_steam_acctid: republished every 500 ms */
    int return_to_campaign;   /* $g_coop_return_to_campaign: "battle over", arm the return hop */
    int steam_missing;        /* $g_coop_steam_missing: 1 = a Steam role found no Steam */
} asi_gvars;

/* Resolves every field; a name missing from the file stays -1. */
void asi_gvars_resolve(asi_gvars *g, const char *vars_path);

#endif
