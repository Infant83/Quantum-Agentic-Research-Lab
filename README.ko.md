# Quantum Agentic Research Lab (QARL)

[English](README.md) · [설치 안내](INSTALL.md) · [연구 가이드 PDF](docs/QARL-guide-ko.pdf)

퀄(QARL)은 Codex와 Claude에서 연구 설계, 문헌 검토, 논문과 기술 보고서 작성, 도판 제작, 발표 준비를 돕습니다. 에이전트가 작업을 나눠 맡고 각 주장을 뒷받침하는 근거를 추적합니다.

이름의 *Quantum*은 양자 재료와 물질의 양자적 특성, 양자컴퓨팅, 밀도범함수이론(DFT)과 양자화학 계산에서 왔습니다. 연구 분야에 관계없이 같은 절차를 쓸 수 있습니다.

## 설치

Codex에 아래 문장을 보내면 여러 프로젝트에서 쓸 수 있도록 한 번만 설치합니다.

> https://github.com/Infant83/Quantum-Agentic-Research-Lab 에서 INSTALL.md를 읽고 퀄을 설치해 줘. 스킬 네 개를 확인하고, 기존 파일과 충돌하면 덮어쓰지 말고 알려 줘.

Codex에 독립 스킬로 설치할 때는 Git과 Python 3.9 이상을 사용합니다. 공개 저장소라 GitHub 로그인 없이 복제할 수 있습니다.

```sh
git clone https://github.com/Infant83/Quantum-Agentic-Research-Lab.git
cd Quantum-Agentic-Research-Lab
python3 tools/install.py --json
```

설치기가 복사한 파일을 원본과 대조합니다. 설치 상태만 확인하려면 `python3 tools/install.py --check --json`을 실행하세요.

플러그인으로 사용하려면 [Codex 설치 안내](INSTALL.md#codex-plugin-alternative) 또는 [Claude 설치 안내](INSTALL.md#claude-plugin)를 따르세요. 각 앱에서는 한 가지 방식만 선택하세요. Claude Code에서는 다음 명령으로 바로 설치할 수 있습니다.

```text
/plugin install qarl --marketplace Infant83/Quantum-Agentic-Research-Lab
```

## 사용법

연구 폴더에서 Codex는 `$qarl`, Claude Code 플러그인은 `/qarl:qarl`로 호출하세요.

| 작업 | 요청 예시 |
| --- | --- |
| 연구 설계 | `$qarl` 이 가설을 반증할 수 있는 가장 작은 실험을 설계해 줘. |
| 논문 검토 | `$qarl` 초록의 핵심 주장을 원자료까지 추적해 줘. 원고는 그대로 두고 근거가 부족한 부분을 알려 줘. |
| 수학 검증 | `$qarl` 결론이 의존하는 부등식을 Lean과 Rocq로 확인하고 가정과 증명 범위를 알려 줘. |
| 세미나 준비 | `$qarl` 이 논문을 15분 발표로 구성해 줘. 이 방법을 고른 이유와 한계가 드러나도록 발표자 노트도 써 줘. |

## 활용 예시

- [양자 네트워크 복구 전략을 비교하는 실험 설계하기](examples/three-site/protocol.md)
- 두 쪽짜리 논문 [코끼리를 냉장고에 넣는 법](examples/elephant/elephant.pdf)의 [계산 재현하기](examples/elephant/README.md)
- [수학 노트](examples/article.pdf)의 정수 명제와 [Lean·Rocq 검증 기록](examples/example-proof.json) 대조하기

[연구 설계서](skills/qarl/assets/protocol.md) · [원고 검증](docs/paper-verification-ko.md) · [근거와 보충자료](skills/paper-workflow/references/supporting-material.md) · [도판 제작](skills/paper-figures/SKILL.md) · [행사별 발표 준비](docs/research-talks-ko.md) · [예제 재현](docs/REPRODUCE.md)

[Lean·Rocq 실행 조건](skills/paper-workflow/references/check-paper.md) · [도구와 스킬의 MIT 라이선스](LICENSE) · [공개 예제·논문 등 제외 범위](LICENSING.md)
