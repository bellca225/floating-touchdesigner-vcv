# 띄움 (Floating)

![빛의 문과 붉은 물 앞에 뜬 종이배](docs/gate.jpg)

검은 바다 앞에서 손을 위로 쓸어 올려 종이배를 띄우는 인터랙티브 오디오비주얼 작품입니다. 배는 호르무즈 해협이 실제로 열려 있던 날에만 수평선으로 나아가고, 그 외의 날에는 아무리 세게 밀어도 가라앉습니다.
2026년 2월 20일부터 12월 9일까지 293일의 기록이 2분 10초 동안 흐릅니다.

화면과 손 추적은 TouchDesigner, 소리는 VCV Rack 2로 만들었습니다. 이 저장소에는 두 프로그램에서 바로 열 수 있는 원본 파일이 있습니다.

**설치 없이 브라우저로 보기: [띄움 (웹 버전)](https://bellca225.github.io/floating-web/)** · [웹 버전 코드](https://github.com/bellca225/floating-web)

| 전쟁 전. 수평선의 흰 불빛은 지나간 배 | 끝. 피해가 보고된 51일마다 유등 하나 |
| --- | --- |
| ![흰 불빛이 떠 있는 밤바다](docs/open.jpg) | ![밤바다에 뜬 유등](docs/lanterns.jpg) |

## 준비물

| 필요한 것 | 메모 |
| --- | --- |
| [TouchDesigner](https://derivative.ca/download) 2025.33230 이상 | 무료(Non-Commercial)판으로 됨 |
| [VCV Rack 2](https://vcvrack.com/Rack) | 무료판으로 됨. 2.6.6에서 만듦 |
| VCV 플러그인 [Fundamental](https://library.vcvrack.com/Fundamental), [trowaSoft](https://library.vcvrack.com/trowaSoft), [Valley](https://library.vcvrack.com/Valley) | VCV Library에서 설치. VCV 계정 필요 |
| [MediaPipe TouchDesigner v0.6.1](https://github.com/torinmb/mediapipe-touchdesigner/releases/tag/v0.6.1) | 아래 `setup.sh`가 받아 줌 |
| 카메라 | 없으면 마우스로도 배를 띄울 수 있음 |

macOS(MacBook Air)에서 만들었고 Windows에서는 열어 보지 않았습니다.

## 설치

```bash
git clone https://github.com/bellca225/floating-touchdesigner-vcv.git
cd floating-touchdesigner-vcv
./setup.sh
```

`setup.sh`는 손 추적 플러그인(약 188 MB)을 받아 `lib/`에 풉니다. 직접 하려면 [release.zip](https://github.com/torinmb/mediapipe-touchdesigner/releases/download/v0.6.1/release.zip)을 받아 아래 자리에 오도록 풀면 됩니다.

```
lib/mediapipe_v0.6.1/unpacked/toxes/MediaPipe.tox
lib/mediapipe_v0.6.1/unpacked/toxes/hand_tracking.tox
```

폴더 구조와 파일 이름은 바꾸지 마세요. `.toe`가 `lib/`와 `sound_final.py`를 상대 경로로 찾습니다.

## 실행

1. VCV Rack에서 `VCV/Floating_final.vcv`를 **먼저** 엽니다.
2. 맨 아랫줄 오른쪽 끝 AUDIO 모듈의 노란 글자를 클릭해 내 스피커를 고르고, Block size를 1024로 맞춥니다. 파일에는 만든 컴퓨터의 스피커가 저장되어 있습니다.
3. TouchDesigner에서 `TouchDesigner/Floating_final.toe`를 엽니다. 카메라 사용을 허용하고 손 추적이 켜질 때까지 1분쯤 기다립니다.
4. `F1`을 누르면 전체 화면으로 처음부터 시작합니다. 끝나면 2초 어둠 뒤 저절로 반복됩니다.
5. 카메라에서 50–80 cm 떨어져 손바닥을 펴고, 가슴 높이에서 위로 한 번 빠르게 쓸어 올립니다. 물 위에 옅은 고리가 보이면 손이 인식된 것입니다.

두 프로그램은 같은 컴퓨터에서 하나씩만 띄웁니다. 낮은 종(41 Hz)은 노트북 스피커로 거의 들리지 않으니 헤드폰을 권합니다.

| 키 | 하는 일 |
| --- | --- |
| `F1` | 전체 화면, 처음부터 재생 |
| 스페이스 | 화면 멈춤 / 이어 가기 (소리는 그 순간의 화음으로 계속) |
| `M` 또는 `0` | 소리 끄기 / 켜기 |
| `Esc` | 전체 화면에서 나오기 |
| 마우스를 누른 채 위로 끌기 | 손 대신 배 띄우기 |

## 안될 때

| 증상 | 할 일 |
| --- | --- |
| 검은 화면, 소리 없음 | `Esc` 뒤 다시 `F1` |
| 소리만 없음 | `M`을 한 번 눌러 보고, VCV AUDIO 모듈의 출력 장치를 확인 |
| 소리가 끊김 | Block size 1024 확인, 저전력 모드와 다른 앱 끄기 |
| 손이 안 잡힘 | `/project1/MediaPipe`의 Webcam에서 카메라를 다시 고름 |
| 고리는 보이는데 배가 안 뜸 | `/project1/ttuiuda_v7`의 Float 탭에서 Handmin을 0.12에서 0.08로 |
| 가만히 있어도 배가 뜸 | Handmin을 0.16으로 |
| 키가 안 먹음 | 같은 Float 탭의 버튼(처음부터, 화면 멈춤, 소리 끄기, 배 띄우기)을 사용 |
| VCV에 빠진 모듈이 있다고 나옴 | 위의 세 플러그인을 설치한 뒤 Rack을 다시 시작 |

## 구조

```
카메라 → MediaPipe 손 추적 ─┐
293일 데이터 표 ────────────┼→ TouchDesigner(시계 · 엔진 · GLSL 바다) → 화면
마우스(예비) ───────────────┘            │
                                         └→ OSC 7001 · 7002 · 7003 → VCV Rack → 소리
```

| 파일 | 하는 일 |
| --- | --- |
| `TouchDesigner/Floating_final.toe` | 작품 본체. 데이터, 엔진, 바다 셰이더가 모두 들어 있음. 최종판은 `/project1/ttuiuda_v7`이고 나머지 상자는 이전 시안 |
| `TouchDesigner/sound_final.py` | 데이터를 소리 값으로 바꾸는 규칙. `.toe`가 열릴 때 읽음 |
| `TouchDesigner/clock_v11.py`, `keys_callbacks.py` | `.toe` 안에 든 시계·손 판정 코드와 키 코드를 읽기 쉽게 꺼내 둔 것 |
| `VCV/Floating_final.vcv` | 소리 패치. 묶음마다 영어 설명(Notes)이 있음 |
| `setup.sh` | MediaPipe 플러그인 내려받기 |

![VCV Rack 패치 전체](docs/vcv-patch.png)

### OSC

| 포트 | 주소 | 내용 |
| --- | --- | --- |
| 7001 | `/sea/war` `/harm/level` `/news/gate` `/ship/gate` `/boat/push` `/boat/float` `/boat/sink` `/boat/pitch` | 유가, 피해, 소식, 지나간 배, 관객의 배 |
| 7002 | `/sea/h2` `/sea/h3` `/sea/h4` `/sea/h5` `/sea/h6` `/sea/h8` `/ship/pitch` `/master` | 바다 화음 여섯 음, 물방울 음높이, 전체 크기 |
| 7003 | `/space/width` `/boat/l` `/boat/r` `/ship/l` `/ship/r` `/boat/bright` | 공간의 폭, 좌우 자리, 밝기 |

## 소리의 규칙

바다의 바탕 화음은 모두 55 Hz의 정수배(110·165·220·275·330·440 Hz)입니다. 배음 열에 맞으면 함께 지나가던 바다, 벗어나면 전쟁의 흔적입니다.

- **지나간 배가 많을수록** 아래에서부터 음이 차오릅니다. 해협이 닫히면 110 Hz 한 음만 남습니다.
- **유가가 오르면** 조율이 어긋나고 110 Hz 옆의 쌍둥이 음이 떨립니다.
- **민간인 피해가 보고된 날**에는 화음에서 한 음이 빠졌다 돌아옵니다.
- **열린 날에 띄운 배**는 화음에 합류하고, **닫힌 날에 띄운 배**는 1.5옥타브 아래로 미끄러지며 사라집니다.
- **마지막 화음**에서는 관객이 가라앉힌 배만큼 음이 빠져 있어 매번 다르게 끝납니다.

## 자료와 한계

- 통항 수: [IMF PortWatch](https://portwatch.imf.org). 12월 7–9일은 12월 6일 값을 이어 씀
- 유가: [미국 에너지정보청(EIA)](https://www.eia.gov/dnav/pet/hist/rbrteD.htm) 브렌트유 현물 가격. 주말은 직전 값을 이어 씀
- 피해가 보고된 51일: [HRANA](https://www.en-hrana.org)와 언론 보도. 4월 8일 이후는 날마다의 기록이 끊겨, 표시가 없는 날이 피해가 없던 날은 아님
- 하루 15척 이상을 열린 날로 본 기준은 작품에서 정함
- 유가와 전쟁의 인과를 주장하지 않음

## 만든 사람

우나영. 손 추적은 torinmb의 [MediaPipe TouchDesigner](https://github.com/torinmb/mediapipe-touchdesigner)(MIT)를 씁니다.
