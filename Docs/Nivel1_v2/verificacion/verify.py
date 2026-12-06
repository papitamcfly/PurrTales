# -*- coding: utf-8 -*-
import sys, traceback
import tas as T
import salas  # noqa: F401  (registra las salas)
from plano import ROOMS

only = sys.argv[1:]
ok_all = True
for r in ROOMS:
    if only and r.id not in only:
        continue
    s = r.make_sim()
    try:
        T.run(s, r.solution, 60)
        err = ""
    except Exception as e:
        err = str(e)
    gems = sum(1 for g in s.gems if g[2])
    status = "OK " if s.exited and not s.dead else "FALLA"
    if status != "OK ":
        ok_all = False
    print("%s %s %-24s t=%5.2fs  portales=%d  gemas=%d/%d  %s%s" % (status, r.id, r.name, s.t, s.teleports, gems, len(s.gems),
          s.death_reason, (" | " + err) if err else ""))
print("TODO OK" if ok_all else "HAY FALLAS")
