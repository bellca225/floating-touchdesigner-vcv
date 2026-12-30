# 작품 창(F1)에서만: 스페이스 = 화면 멈춤/이어가기, M 또는 0 = 소리 끄기/켜기
def onKey(dat, key, character, alt, lAlt, rAlt, ctrl, lCtrl, rCtrl, shift, lShift, rShift, state, time, cmd, lCmd, rCmd):
    if not state: return
    c = parent(); k = str(key).lower()
    if k in ('space', ' '): c.par.Pause = not c.par.Pause.eval()
    elif k in ('m', '0'): c.par.Mute = not c.par.Mute.eval()
    return

def onShortcut(dat, shortcutName, time):
    return
