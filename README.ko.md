# Quantum Agentic Research Lab (QARL)

[English](README.md) · [설치 안내](INSTALL.md) · [연구 가이드 PDF](docs/QARL-guide-ko.pdf)

퀄(QARL)은 연구 설계, 문헌 검토, 논문과 기술 보고서 작성, 도판 제작, 발표 준비를 돕는 Codex 스킬 모음입니다. 에이전트가 작업을 나눠 맡고 각 주장을 뒷받침하는 근거를 추적합니다.

이름의 *Quantum*은 양자 재료와 물질의 양자적 특성, 양자컴퓨팅, 밀도범함수이론(DFT)과 양자화학 계산에서 왔습니다. 연구 분야에 관계없이 같은 절차를 쓸 수 있습니다.

## 설치

Codex에 아래 문장을 보내면 여러 프로젝트에서 쓸 수 있도록 한 번만 설치합니다.

> https://github.com/Infant83/Quantum-Agentic-Research-Lab 에서 INSTALL.md를 읽고 퀄을 설치해 줘. 스킬 네 개를 확인하고, 기존 파일과 충돌하면 덮어쓰지 말고 알려 줘.

직접 설치할 때는 Python 3.9 이상과 저장소에 접근할 수 있는 계정으로 로그인한 GitHub CLI를 사용합니다.

```sh
gh repo clone Infant83/Quantum-Agentic-Research-Lab
cd Quantum-Agentic-Research-Lab
python3 tools/install.py --json
```

설치기가 복사한 파일을 원본과 대조합니다. 설치 상태만 확인하려면 `python3 tools/install.py --check --json`을 실행하세요.

플러그인으로 사용하려면 [로컬 Codex 플러그인 설치](INSTALL.md#codex-plugin-alternative) 또는 [Claude 플러그인 설치](INSTALL.md#claude-plugin)를 따르세요. 같은 네 스킬을 포함합니다. 스킬이 중복 표시되지 않도록 설치 방식은 하나만 선택하세요.

## 사용법

Codex에서 연구 폴더를 열고 필요한 일을 요청하세요.

| 작업 | 요청 예시 |
| --- | --- |
| 연구 설계 | `$qarl` 이 가설을 반증할 수 있는 가장 작은 실험을 설계해 줘. |
| 논문 검토 | `$qarl` 초록의 핵심 주장을 원자료까지 추적해 줘. 원고는 그대로 두고 근거가 부족한 부분을 알려 줘. |
| 세미나 준비 | `$qarl` 이 논문을 15분 발표로 구성해 줘. 이 방법을 고른 이유와 한계가 드러나도록 발표자 노트도 써 줘. |

## 활용 예시

- [양자 네트워크 복구 전략을 비교하는 실험 설계하기](examples/three-site/protocol.md)
- 두 쪽짜리 논문 [코끼리를 냉장고에 넣는 법](examples/elephant/elephant.pdf)의 [계산 재현하기](examples/elephant/README.md)
- [수학 노트](examples/article.pdf)의 정수 명제와 [Lean·Rocq 검증 기록](examples/example-proof.json) 대조하기

[연구 설계서](skills/qarl/assets/protocol.md) · [원고 검증](docs/paper-verification-ko.md) · [도판 제작](skills/paper-figures/SKILL.md) · [행사별 발표 준비](docs/research-talks-ko.md) · [예제 재현](docs/REPRODUCE.md)
