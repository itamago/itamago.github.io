"""The days per season put to 9 in the Dev page : the same moment of a season held through a day (hours 96 + h)."""
import g, time, sys
def items(): return g.T("gui_gather_items", ref="MainWindow", depth=-1)["items"]
def item(l): L = [i for i in items() if i["label"].endswith(l)]; return L[0] if L else None
g.T("goban_photo", on=False); g.T("app_take_control", leaseSeconds=300); g.T("goban_look", final=False); g.T("goban_layout", panel="open"); time.sleep(1.2)
g.T("gui_click", id=item("###GobanEditorTab4")["id"]); g.T("gui_wait_idle"); time.sleep(0.6)
st = g.T("app_get_status")["window"]; x0, y0 = st["pos"]; hw = st["size"][1]; found = None
for d in (3, -3):
    for _ in range(90):
        found = item("##GobanAmbienceDaysPerSeason")
        if found: break
        g.T("gui_mouse_move", x=int(x0 + 280), y=int(y0 + hw * 0.6)); g.T("gui_mouse_wheel", dy=d); g.T("gui_wait_idle")
    if found: break
print("found", bool(found))
if found: print(g.T("gui_set_value", id=found["id"], value=9.0)); g.T("gui_wait_idle")
else: print([i["label"] for i in items()][:60])
g.T("gui_click", id=item("###GobanEditorTab0")["id"]); g.T("goban_look", final=True, statusBar=False); g.T("goban_layout", panel="folded"); g.T("app_release_control")
g.T("goban_moment", season="Autumn", hours=97.0, minutesDay=1440); time.sleep(1.0); print({k: v for k, v in g.T("goban_moment").items() if k in ("season","hour","progress","cycleDay","hoursSeason")})
