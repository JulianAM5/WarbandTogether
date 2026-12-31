#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>
#include "asi_gvars.h"
#include "modglobals.h"

extern void coop_log(const char *fmt, ...);

void asi_gvars_resolve(asi_gvars *g, const char *vars_path) {
    enum { N_ALL = 5 };
    const char *names[N_ALL];
    int *dest[N_ALL];
    int idxs[N_ALL];
    int n = 0, ci;

    names[n] = "g_encountered_party";          dest[n] = &g->encountered_party;   n++;
    names[n] = "g_coop_asi_local_mission";     dest[n] = &g->asi_local_mission;   n++;
    names[n] = "g_coop_my_steam_acctid";       dest[n] = &g->my_steam_acctid;     n++;
    names[n] = "g_coop_steam_missing";         dest[n] = &g->steam_missing;       n++;
    names[n] = "g_coop_return_to_campaign";    dest[n] = &g->return_to_campaign;  n++;
    modglobals_resolve(vars_path, names, idxs, n);
    for (ci = 0; ci < n; ci++) *dest[ci] = idxs[ci];
    coop_log("modglobals: resolved %d ids (encountered_party=%d)\n", n, g->encountered_party);
}
