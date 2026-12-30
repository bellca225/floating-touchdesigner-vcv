# clock_v11.py — 초안 11: 화면 멈춤(Pause)·소리 끄기(Mute) 따로, voices3(공간·좌우) (2026-12-16)
# clock_mvp — 《띄우다》 MVP의 Execute DAT 'clock', 초안 7 (2026-12-15)
# 초안 5 + 카메라 손(맥에서 만든 clock_mvp_손.py)을 바탕으로: 엔딩은 소리 게이트 없이(긴 사인음은 engine.voices가 맡음),
# 화면은 GPU 바다(sea GLSL TOP)에 data·over를 넘김. Float 페이지 Gpu를 끄면 예전 numpy 화면(viz)으로.
# 초안 5: 민 방향(각도)과 세기를 재서 배에 넘김, 끝 글자 없음, 되감기 때 가라앉음 게이트(0.2초 간격), OSC 2번 = boat/pitch
# 매 프레임: 재생 시각 진행 → 마우스 '밀기' 감지 → 사건(소식·불빛·밀기·뜸/가라앉음) → OSC 전압 송신 → 글자·화면 갱신
# OSC: 파이썬 UDP, 값이 바뀐 채널만, 채널마다 초당 최대 25번(게이트는 바로) + 2초마다 전체 재전송 (v1에서 VCV가 꺼졌던 경험 때문)
import socket, struct, random, math
FAST = ('news/gate', 'ship/gate', 'boat/push', 'boat/float', 'boat/sink', 'sea/h2', 'sea/h3', 'sea/h4', 'sea/h5', 'sea/h6', 'sea/h8', 'master', 'boat/pitch', 'harm/level', 'sea/war', 'space/width', 'boat/l', 'boat/r', 'ship/l', 'ship/r', 'boat/bright')   # 초안 8-3: 화음 값은 매 프레임 보냄(짧은 빠짐이 뭉개지지 않게)
MIN_INTERVAL, KEEPALIVE, EPS = 0.04, 2.0, 1e-4
LOOP_GAP = 2.0                        # 초안 10-3: 반복 사이의 완전한 어둠·고요(초)
HAND_WIN, HAND_LOST = 0.45, 0.25      # 초안 10-3: 밀기를 재는 시간 창(예전 0.35), 추적이 이만큼 끊겨도 동작을 잊지 않음
_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def _s(x):
    b = x.encode('ascii') + b'\x00'
    return b + b'\x00' * (-len(b) % 4)
def _osc(addr, v): return _s(addr) + _s(',f') + struct.pack('>f', float(v))
def _send(C, host, port, name, v, now):
    sent = C.setdefault('sent', {}); pv, pt = sent.get(name, (None, -1e9))
    changed = pv is None or abs(v - pv) > EPS
    if (changed and (name in FAST or now - pt >= MIN_INTERVAL)) or now - pt >= KEEPALIVE:
        try:
            _sock.sendto(_osc('/' + name, v), (host, port)); sent[name] = (v, now)
        except Exception as e:
            C['send_error'] = str(e)
def _rows(t):
    hdr = [c.val for c in t.row(0)]
    return [{h: t[r, j].val for j, h in enumerate(hdr)} for r in range(1, t.numRows)]
def _ch(chop, name, default=0.0):
    try: return float(chop[name].eval())
    except Exception: return default

def onFrameStart(frame):
    import numpy as np
    c = parent(); E = op('engine').module; C = E.CACHE
    _win = bool(ui.performMode or op('outwin').isOpen)        # 초안 10-6: F1로 작품 창이 열리는 순간 처음부터 재생
    if _win and not C.get('win_open', False):
        c.par.Clock = 0.0; c.par.Play = True; c.par.Pause = False        # 소리 끄기는 그대로 둠
        for k in ('model', 'sent', 'pending', 'drag', 'hand_hist'): C.pop(k, None)
        C['loop_wait'] = 0.0
    C['win_open'] = _win
    if 'model' not in C:
        C['model'] = E.load(_rows(op('daily')), _rows(op('events')), _rows(op('heads')))
        E.make_ships(C['model'], random.Random(3))
        C['V'] = E.init_visual(np); C['ship_i'] = 0; C['last_day'] = -1; C['drag'] = None
        op('noise').cook(force=True)          # 잔무늬·유등 그림을 새로(파일을 막 열었을 때도 확실히)
    m = C['model']
    now = absTime.seconds; last = C.get('last_abs', now); C['last_abs'] = now
    dt = now - last
    if dt < 0 or dt > 0.5: dt = 0.0
    t_prev = float(c.par.Clock.eval()); t = t_prev
    paused = bool(c.par.Pause.eval())       # 초안 11: 화면 멈춤 = 시각만 멈춤(소리는 그 순간의 화음이 이어짐)
    if c.par.Play.eval() and not paused:
        t += dt * float(c.par.Speed.eval())
        if t >= m['total']:                  # 초안 10-3: 끝(화면·소리가 모두 꺼진 상태)에서 LOOP_GAP초 머문 뒤 처음부터. 반복을 끄면 예전처럼 멈춤
            t = m['total']
            if not c.par.Loop.eval(): c.par.Play = False
            else:
                C['loop_wait'] = C.get('loop_wait', 0.0) + dt
                if C['loop_wait'] >= LOOP_GAP:
                    C['loop_wait'] = 0.0; C['loops'] = C.get('loops', 0) + 1
                    for k in ('model', 'sent', 'pending', 'drag', 'hand_hist'): C.pop(k, None)   # 배·가라앉은 배·소리 큐(snd83)·게이트가 모두 model 안에 있음
                    c.par.Clock = 0.0; return                       # 다음 프레임에 새로 만들어 0초부터
        else: C['loop_wait'] = 0.0
        c.par.Clock = t
    if t < t_prev - 0.5:                     # 처음부터 또는 시각을 뒤로 옮김
        C['ship_i'] = 0; C['last_day'] = -1; m['boats'] = []; m['sunk'] = []; m.pop('last_boat', None)
        while C['ship_i'] < len(m['ships']) and m['ships'][C['ship_i']][0] < t: C['ship_i'] += 1
    C['t'] = t
    C['turn'] = bool(c.par.Turn.eval())     # 초안 10-4
    events = set()
    # --- 관객의 '밀기': 마우스를 누른 채 위로 끌어 올리면 그 자리에서 배를 밀어 띄운다
    ms = op('mouse'); press = _ch(ms, 'lselect') > 0.5
    tx, ty = _ch(ms, 'tx'), _ch(ms, 'ty')
    if c.par.Flipy.eval(): ty = -ty
    if press and C['drag'] is None: C['drag'] = (tx, ty, now, False)
    if press and C['drag'] is not None and not C['drag'][3]:
        x0, y0, t0, done = C['drag']
        if ty - y0 > float(c.par.Dragmin.eval()) and now - t0 < 1.5:
            x = min(0.8, max(0.2, (x0 + 1) / 2))      # Mouse In CHOP Output=normal: -1..1 → 0..1
            dx, dy = (tx - x0) * 16 / 9, ty - y0      # 화면 비율을 맞춘 손의 움직임
            head = math.atan2(dx, dy)                 # 위로 곧게 = 0, 오른쪽으로 비스듬히 = +
            power = min(1.0, math.hypot(dx, dy) / max(0.05, now - t0) / 2.5)   # 빠르게 밀수록 1에 가까움
            C.setdefault('pending', []).append((x, head, power)); C['drag'] = (x0, y0, t0, True)
    if not press: C['drag'] = None
    # --- 카메라 손: 손바닥을 0.35초 안에 화면 높이의 Handmin(기본 12%) 넘게 위로 밀면 배를 띄운다. 0.8초 안에 두 번은 안 뜸
    hc = op('hand'); hist = C.setdefault('hand_hist', [])
    if hc is not None and _ch(hc, 'hp') > 0.5:
        _h = (now, _ch(hc, 'hx', 0.5), _ch(hc, 'hy', 0.5))
        if hist and max(abs(_h[1] - hist[-1][1]), abs(_h[2] - hist[-1][2])) > 0.3: hist.clear()      # 초안 10-5: 다른 곳으로 순간이동한 값은 밀기로 치지 않음
        hist.append(_h)
        while hist and now - hist[0][0] > HAND_WIN: hist.pop(0)
        if len(hist) >= 3 and now - C.get('hand_fire', -9) > 0.8:
            j = min(range(len(hist)), key=lambda k: hist[k][2])          # 창 안에서 가장 낮았던 곳 = 밀기 시작
            t0, x0, y0 = hist[j]; _, hx, hy = hist[-1]
            if hy - y0 > float(c.par.Handmin.eval()) and now - t0 > 0.03:
                dx, dy = (hx - x0) * 16 / 9, hy - y0
                head = math.atan2(dx, dy)
                power = min(1.0, math.hypot(dx, dy) * 2 / max(0.05, now - t0) / 2.5)   # 마우스(-1..1)와 같은 눈금으로
                C.setdefault('pending', []).append((min(0.8, max(0.2, x0)), head, power))
                C['hand_fire'] = now; hist.clear(); m['handfire'] = (hx, hy, t)
    elif hist and now - hist[-1][0] > HAND_LOST:
        hist.clear()
    # 초안 10-3: 손 자리의 옅은 물결 고리(부드럽게 따라가고, 손이 사라지면 천천히 지워짐)
    hv = C.setdefault('hand_vis', [0.5, 0.5, 0.0]); seen = hc is not None and _ch(hc, 'hp') > 0.5
    if seen:
        f = 1.0 if hv[2] < 0.02 else 1 - math.exp(-dt / 0.08)
        hv[0] += (_ch(hc, 'hx', 0.5) - hv[0]) * f; hv[1] += (_ch(hc, 'hy', 0.5) - hv[1]) * f
    hv[2] += ((1.0 if seen and E.INTRO <= t < m['t_data'] else 0.0) - hv[2]) * (1 - math.exp(-dt / 0.35))
    m['hand'] = tuple(hv)
    pend = C.pop('pending', [])
    for x, head, power in ([] if paused else pend):      # 멈춘 동안의 밀기는 버림
        b = E.launch(m, t, x, head, power)
        if b: b['result_sent'] = False; events.add('push')
    for b in m['boats']:
        if not b.get('result_sent') and t - b['t'] >= b.get('wait', 0.5):
            events.add('float' if b['ok'] else 'sink'); b['result_sent'] = True
    # --- 데이터 사건: 소식 / 수평선 불빛
    s = E.state(m, t)
    if s['i'] != C['last_day'] and not s['ended']:
        if m['days'][s['i']]['news'] and t >= m['days'][s['i']]['t0']: events.add('news')
        C['last_day'] = s['i']
    while C['ship_i'] < len(m['ships']) and m['ships'][C['ship_i']][0] <= t:
        events.add('ship'); C['ship_i'] += 1
    # --- 소리
    A = E.voices(m, t, s, events)
    host, port = str(c.par.Host.eval()), int(c.par.Port.eval())
    for k in E.KEYS: _send(C, host, port, k, A[k], now)
    S8 = op('sound8').module; A2 = S8.voices2(m, t, s, events, E); A2.update(E.turn_voice2(m, t))
    A3 = S8.voices3(m, t, s, events, E)                          # 초안 11: 공간의 폭, 배·물방울의 좌우
    g = C.get('mute_g', 1.0); to = 0.0 if c.par.Mute.eval() else 1.0      # 소리 끄기: 0.5초에 걸쳐 꺼지고 켜짐
    step = min(0.1, max(0.0, now - last)) / 0.5; g = min(to, g + step) if to > g else max(to, g - step); C['mute_g'] = g
    A2['master'] *= g * g * (3 - 2 * g)
    for k in S8.KEYS3: _send(C, host, port + 2, k, A3[k], now)      # 자리를 먼저, 그다음 음높이·게이트가 울리게
    for k in S8.KEYS2: _send(C, host, port + 1, k, A2[k], now)
    # --- 글자
    y_, mo, d_ = s['date'].split('-')
    live = 1.0 if (E.INTRO <= t < m['t_data']) else 0.0
    td = op('t_date'); td.par.text = '%s. %d. %d' % (y_, int(mo), int(d_)); td.par.fontalpha = 0.75 * live
    if c.par.Gpu.eval():
        op('tick').par.const0value = frame          # 초안 v10-1: data·over가 이 값을 보고 한 프레임에 한 번만 계산
    else:
        op('viz').cook(force=True)
    return
