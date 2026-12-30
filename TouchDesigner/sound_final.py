# sound_final.py — 《띄움》 final (2026-12-16): sound_v11.py에서 엔딩 전환만 바꿈(고요 1초 없앰, 숨 계속, 가라앉힌 배의 음은 2.5초에 걸쳐 빠짐)
# sound_v11.py — 초안 11 (2026-12-16): 뜻(값의 규칙)은 v10-1 그대로, 소리의 결과 공간만 다듬음.
#   1) 배음마다 다른 아주 느린 숨(0.03–0.13 Hz)  2) 공간의 폭 = 해협(통항·전환점)  3) 관객 배·물방울의 좌우 자리 = 화면의 자리
#   4) 배가 화음에 합류하는 순간 잠깐 밝아짐, 닫힘 하강음의 윗배음(작은 스피커용)  5) 빠진 목소리: 바탕음이 빠질 때 더 깊게(0.5 → 0.12)
#   새 OSC 묶음 KEYS3(포트 +2): voices3(). 만든 법: 만들기_sound_v11.py
# sound_v10-1.py — 초안 10-1 (2026-12-15, 맥): sound_v10.py와 같고, 맨 끝에 화면과 함께 소리도 천천히 사라짐
# sound_v10.py — 초안 10: sound_v8-3.py와 같고, 엔딩 되감기 동안 화음의 숨이 수평선 날짜 빛의 남은 비율을 따라감 (2026-12-15)
# sound_v8-3.py — 《띄우다》 초안 8-3: 피해일 51일이 모두 소리로 나오게 (2026-12-15)
# 초안 8-2(sound_v8-2.py)에서 바꾼 것: 빠짐 길이 L = min(1.2 + 2.8 × 피해 크기, 0.9 × 다음 피해일까지의 간격), 최소 0.5초(부풂 0.2초 포함).
#   그래도 밀려 기다리던 사건은 L을 '남은 시간 ÷ 남은 사건 수'로 줄여 데이터 끝(t_data) 전에 모두 끝나게(지금 데이터에선 밀림이 76.8초에 끝나 줄일 일 없음).
#   7월 이후 띄엄띄엄한 피해일은 원래 길이 그대로. 바다 화음 값은 그대로 0.625배 → VCV는 띄우다_mvp_v8-3.vcv(화음 믹서 레벨을 올려 초안 8 크기로).
#   '살짝 위로 휘어 올라갔다 사라지게'는 못 함: 배음 VCO의 FM 입력은 유가(war)가 쓰고 있고 음마다 음높이를 따로 줄 OSC 채널이 없음 → 1.6배 부풂 유지.
# (아래는 초안 8-2 설명)
# sound_v8-2.py — 《띄우다》 초안 8-2: '빠진 목소리'를 또렷하게, 가라앉힌 배마다 다른 음 (2026-12-15)
# sound_v8.py(초안 8)는 그대로 두고 새로 만듦. clock은 그대로(op('sound8').module.voices2를 부름) — sound8 DAT의 파일 경로만 이 파일로.
# 초안 8에서 바꾼 것
#   3. 피해 = 빠진 목소리 → 피해 보고일을 '큐'로 차례로 처리: 한 번에 한 음만 빠지고, 다음 것은 앞 것이 끝난 뒤 시작.
#      큐는 데이터 끝(t_data)까지만. 한 번의 '빠짐'은 (1.2 + 2.8 × 피해 크기)초:
#        0–0.25초 그 음이 1.6배로 부풀고 → 0.25–0.40초 사라짐 → 끝나기 0.6초 전부터 돌아옴.
#      빠질 음은 그 순간 실제로 울리는(크기 0.3 이상) 위쪽 배음(3·4·5·6·8번) 중에서 고름. 하나도 없으면 바탕 110 Hz를 절반으로.
#   6. 엔딩 → 가라앉힌 배마다 서로 다른 음이 빠짐. 이미 빠진 음에 걸리면 아직 남은 음 중 가장 가까운 것(110 Hz는 끝까지 남김).
# 1.6배로 부풀려면 여유가 필요: VCV VCMixer 채널 CV는 10 V에서 멈춤(맥에서 시험: 16 V = 10 V와 같은 크기, 5 V ≈ 절반).
#   그래서 바다 화음 값은 전부 0.625배(가득 = 6.25 V)로 보내고, 부풀 때만 10 V까지 감. → 바다 화음이 초안 8보다 약 4 dB 작음.
import math, zlib
PART = [2, 3, 4, 5, 6, 8]                       # 바다 화음 배음 번호
TO_PART = {4: 4, 5: 5, 6: 6, 8: 8, 10: 5, 12: 6}   # 관객 배의 배음 → 화음 속 같은 음(옥타브 아래)
DROPS = [8, 10, 12, 16]
HEAD = 1 / 1.6
BREATH_F = [0.031, 0.047, 0.061, 0.079, 0.097, 0.127]      # Hz
BREATH_D = [0.08, 0.18, 0.22, 0.26, 0.30, 0.34]            # 가장 작아질 때 줄어드는 비율
KEYS2 = ['sea/h2', 'sea/h3', 'sea/h4', 'sea/h5', 'sea/h6', 'sea/h8', 'ship/pitch', 'master']
def _sm(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def _loss(age, L, floor):
    """빠짐 한 번의 배율: 부풂(0.2초, 1.6배) → 사라짐(0.08초) → 머묾 → 돌아옴(끝의 min(0.6, 0.25 L)초)."""
    R = min(0.6, 0.25 * L)
    if age < 0.2: return 1 + 0.6 * _sm(age / 0.16)
    if age < 0.28: return 1.6 + (floor - 1.6) * _sm((age - 0.2) / 0.08)
    if age < L - R: return floor
    return floor + (1 - floor) * _sm((age - (L - R)) / R)

def _lens(m, E):
    q = sorted([d for d in m['days'] if d['harm'] > 0], key=lambda d: d['t0'])
    L = []
    for i, d in enumerate(q):
        gap = (q[i + 1]['t0'] if i + 1 < len(q) else m['t_data']) - d['t0']
        L.append(max(0.5, min(1.2 + 2.8 * E.harm_level(d['harm']), 0.9 * gap)))
    return q, L

def voices2(m, t, s, events, E):
    """E = engine 모듈(상수 CLEAR, REWIND, HUSH, REF_HZ, harm_level). 값: 배음 크기 0–10 V, ship/pitch V/oct(55 Hz 기준), master 0–10 V."""
    S = m.setdefault('snd83', {'breath': 0.0, 't': t, 'drop': 3.0, 'qi': 0, 'cur': None, 'end': -1e9, 'log': []})
    if t < S['t'] - 0.5:                                                    # 처음부터 다시 재생하면 큐도 처음부터
        S.update(qi=0, cur=None, end=-1e9, log=[])
    dt = max(0.0, min(0.2, t - S['t'])); S['t'] = t
    if 'q' not in S:
        S['q'], S['L'] = _lens(m, E)
    e = t - m['t_data']
    if e < 0:
        target = min(1.0, s['T'] / E.REF_HZ)
    elif e < E.CLEAR + E.REWIND:
        target = E.lit_fraction(m, t) if hasattr(E, 'lit_fraction') else 0.0   # 초안 10: 수평선의 날짜 빛이 켜지면 화음이 차오르고, 닫힌 날 빛이 떨어질수록 걷힘
    else:
        target = min(1.0, m['days'][0]['T'] / E.REF_HZ)                     # 첫날의 숨
    a = 1 - math.exp(-dt / (0.6 if e < E.CLEAR + E.REWIND else 1.4)); S['breath'] += (target - S['breath']) * a   # final: 엔딩에서 첫날 화음으로 더 천천히 부풀어 오름
    n = 1 + 5 * S['breath']
    amp = [1.0] + [min(1.0, max(0.0, n - j)) for j in range(1, 6)]
    if True:                                                                # 초안 11: 배음마다 다른 속도의 숨 (final: 고요 1초에도 멈추지 않음 → 끊김 없음)
        amp = [v * (1 - BREATH_D[j] * (0.5 + 0.5 * math.sin(6.2832 * (BREATH_F[j] * t + 0.37 * j)))) for j, v in enumerate(amp)]
    # 피해 = 빠진 목소리 (큐, 한 번에 하나)
    cur = S['cur']
    if cur is not None and (e >= 0 or t >= cur['t'] + cur['L']):
        S['end'] = cur['t'] + cur['L']; S['cur'] = cur = None
    if cur is None and e < 0 and S['qi'] < len(S['q']):
        d = S['q'][S['qi']]
        if t >= max(d['t0'], S['end']):
            live = [j for j in range(1, 6) if amp[j] >= 0.3]
            h = zlib.crc32(d['date'].encode())
            k = live[h % len(live)] if live else 0
            L = S['L'][S['qi']]
            left = len(S['q']) - S['qi']
            if t > d['t0'] + 0.05:                                           # 밀려 기다리던 사건: 남은 시간에 맞춰 줄임
                L = max(0.3, min(L, (m['t_data'] - 0.2 - t) / left))
            S['cur'] = cur = {'t': t, 'L': L, 'k': k, 'date': d['date']}
            S['log'].append((round(t, 3), d['date'], PART[k], round(L, 3)))
            S['qi'] += 1
    if cur is not None:
        amp[cur['k']] *= _loss(t - cur['t'], cur['L'], 0.12 if cur['k'] == 0 else 0.0)
    # 엔딩: 가라앉힌 배마다 서로 다른 음이 빠짐(110 Hz는 끝까지 남김)
    if e >= E.CLEAR + E.REWIND:
        gone = set()
        for b in m.get('sunk', []):
            p = TO_PART.get(b.get('k'))
            if p not in PART: continue
            left = [j for j in range(1, 6) if j not in gone]
            if not left: break
            j = min(left, key=lambda j: (abs(PART[j] - p), PART[j]))
            gone.add(j); amp[j] *= 1 - _sm((e - E.CLEAR - E.REWIND) / 2.5)    # final: 한순간에 끊지 않고 2.5초에 걸쳐 빠짐
        S['gone'] = sorted(PART[j] for j in gone)
    # 물방울 음높이(게이트보다 먼저 바뀌도록, ship 사건마다 다음 음을 고름)
    if 'ship' in events:
        S['drop'] = math.log2(DROPS[zlib.crc32(str(round(t, 3)).encode()) % 4])
    # 전체 볼륨: 시작 2.5초 페이드인. final: 엔딩의 '고요 1초'(소리 0)를 없애고, 3초 동안 살짝(약 -2.5 dB) 숨을 내쉬듯 낮아졌다 돌아옴
    mst = min(1.0, t / 2.5)
    if e >= E.CLEAR + E.REWIND:
        q = e - E.CLEAR - E.REWIND
        mst = 1 - 0.25 * _sm(q / 1.0) * (1 - _sm((q - 1.0) / 2.0))
    if hasattr(E, 'FADEOUT'):                                               # 초안 10-1: 맨 끝 3.5초, 화면과 같은 곡선으로 사라짐(끝난 뒤엔 무음)
        z = min(1.0, max(0.0, (m['total'] - t) / E.FADEOUT)); mst *= _sm(z)
    out = {('sea/h%d' % p): min(10.0, 10 * HEAD * v) for p, v in zip(PART, amp)}
    out['ship/pitch'] = S['drop']; out['master'] = 10 * mst
    return out

# ---------- 초안 11: 공간 ----------
KEYS3 = ['space/width', 'boat/l', 'boat/r', 'ship/l', 'ship/r', 'boat/bright']
def _pan(p):                                                                # -1(왼쪽)…1(오른쪽) → 같은 크기로 들리는 좌우 전압
    a = (min(1.0, max(-1.0, p)) + 1) * math.pi / 4
    return 10 * math.cos(a), 10 * math.sin(a)

def width(m, t, E):
    """공간의 폭 0~1: 화면 수평선의 폭(turn_fx) × 그날의 통항. 빛의 문이 열리면 잠깐 활짝."""
    S = m['snd83']; door, w, _ = E.turn_fx(m, t)
    k = S.get('wb', S['breath']); dt = max(0.0, min(0.2, t - S.get('wt', t))); S['wt'] = t
    S['wb'] = k = k + (S['breath'] - k) * (1 - math.exp(-dt / 0.9))
    return max(door, min(1.0, w / 1.3) * math.sqrt(min(1.0, max(0.0, k))))

def voices3(m, t, s, events, E):
    """voices2 다음에 부름. 폭 0–5 V(5 V = 그대로, 0 = 가운데 한 점), 좌우 0–10 V, 밝기 0–10 V."""
    S = m['snd83']; e = t - m['t_data']
    bp, bright = 0.0, 0.0
    b = m.get('last_boat')
    close = next((t - a0 for a0, k in E.turns(m) if k == 'close' and 0 <= t - a0 < E.CLOSE_SEC + 0.5), None)
    if b is not None and e < 0 and (close is None or b['t'] >= t - close - 0.5):
        q = E.boat_pose(b, t)
        if q is not None: S['bp'] = max(-1.0, min(1.0, 2.2 * q['wx'] / q['z']))        # 화면의 좌우 자리(멀어지면 가운데로 모임)
        bp = S.get('bp', 0.0)
        a = t - b['t'] - 1.15                                                # 음이 배음에 거의 닿는 순간(합류)
        if b['ok'] and a > 0: bright = 10 * _sm(a / 0.18) * math.exp(-max(0.0, a - 0.18) / 0.7)
    elif close is not None and e < 0:
        bright = 7.0 * _sm(close / 0.3) * (1 - _sm((close - E.CLOSE_SEC + 0.4) / 0.8))     # 하강음의 윗배음: 55 Hz가 안 나오는 스피커에서도 내려감이 들리게
    if 'ship' in events:
        i = sum(1 for q in m['ships'] if q[0] <= t) - 1; L = m.get('lights') or []
        S['sp'] = 0.85 * (L[i]['x'] / E.W * 2 - 1) if 0 <= i < len(L) else 0.0
    if any(k == 'open' and 0 <= t - a0 < 1.0 for a0, k in E.turns(m)): S['sp'] = 0.0       # 문이 열리는 종은 한가운데
    bl, br = _pan(0.85 * bp); sl, sr = _pan(S.get('sp', 0.0))
    return {'space/width': 5 * width(m, t, E), 'boat/l': bl, 'boat/r': br, 'ship/l': sl, 'ship/r': sr, 'boat/bright': bright}
