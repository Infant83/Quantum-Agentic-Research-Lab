# Quantum Agentic Research Lab (QARL)

[English](README.md) · **한국어**

**“이 논문, 퀄 좀 올려 줘.”**

QARL(**퀄**)은 연구 설계와 근거 검토, 논문 집필과 발표 준비를 돕는 Codex 스킬 모음이다. 이름의 *Agentic*은 AI 에이전트들이 문헌 검토, 수치 검증, 도판 제작을 나눠 맡는 방식을 뜻한다.

## 왜 이름에 ‘Quantum’을 붙였을까?

‘Quantum’에는 퀄의 출발점이 된 세 가지 연구 관심사를 담았다.

- **양자 재료** — 물질의 전자적·자기적 특성과 수송 특성이 양자역학적으로 어떻게 나타나는지 연구한다.
- **양자컴퓨팅** — 양자 알고리즘과 회로를 설계하고 같은 문제를 푸는 고전적 방법과 비교한다.
- **양자화학과 전자구조** — 밀도범함수이론(DFT) 등을 이용해 분자와 고체의 성질을 양자역학적으로 계산한다.

퀄은 어느 분야에서나 쓸 수 있다. 머신러닝 모델을 비교할 때도, 설문 자료를 분석할 때도 논문 속 한 문장을 골라 이렇게 물어보자. **“이 문장을 뒷받침하는 결과는 무엇이고, 어떤 결과가 나오면 결론이 바뀔까?”**

[한글 가이드 9쪽](docs/QARL-guide-ko.pdf) · [QARL 표준](skills/qarl/references/standard.md) · [연구 설계서](skills/qarl/assets/protocol.md) · [영문 조판 예제](examples/article.pdf)

## 예제 논문 · 코끼리를 냉장고에 넣는 법

**[Fitting an Elephant into a Refrigerator](examples/elephant/elephant.pdf)** · 영문 2쪽 · REVTeX의 PRL 2단 형식

[![윤곽의 표본 11개는 모두 안에 있지만 코끝은 밖에 있다. 같은 코끼리를 6.521도 기울이면 들어간다.](examples/elephant/fridges.png)](examples/elephant/elephant.pdf)

한 변이 150인 냉장고에는 코끼리를 어느 한쪽을 향하게 넣을 수도, 정반대로 넣을 수도 있다. **그런데 안에서 방향을 바꿀 수 있을까?** 푸리에 계수로 코끼리를 다시 그리고, 배치와 회전에 필요한 공간을 따로 계산했다. 직접 확인할 수 있는 두 수치는 약 146.43과 171.69다.

[한글 해설과 재현 방법](examples/elephant/README.md) · [LaTeX 원고](examples/elephant/elephant.tex) · [계산](examples/elephant/clearance.py) · [도판](examples/elephant/figures.py) · [주장별 근거](examples/elephant/links.json)

## 연구 발표와 원고 검증

스킬을 설치하면 기존 작업공간에서 “퀄로 이 논문을 대학원 세미나 15분 발표로 구성하고 노트를 써 줘”라고 요청할 수 있다. [발표 구성](skills/qarl/references/research-talks.md)과 [원고 검증](skills/paper-workflow/references/check-paper.md)은 설치본에 포함된다. 직접 실행할 때는 현재 프로젝트에 있는 `links.json` 폴더와 새 실행 경로를 지정한다.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/paper-workflow"
python3 -B "$S/scripts/check_paper.py" manuscripts/v1 --out runs/check-01
```

[행사별 발표 가이드](docs/research-talks-ko.md)는 같은 코끼리 논문을 학회·세미나·워크숍에서 다르게 설명하는 방법과 발표 기획서, 리허설 점검표를 제공한다. [짧은 산술 부록](examples/elephant-check/paper.md)은 원논문의 수치 경계를 전제로 여유와 회전 부족분을 따진다.

```sh
python3 -B tools/review.py examples/elephant --verify examples/elephant/claims.json --out .build/paper-01
python3 -B tools/review.py examples/elephant-check --out .build/check-01
```

첫 명령은 원고와 근거 위치, 파일 해시를 대조한다(`LINKS_ONLY`). 둘째 명령은 [실행 환경](docs/REPRODUCE.md)을 준비한 뒤 두 증명기로 정수 명제와 사례를 확인한다(`PROVED_FOR_SPEC`). 저장소에서 새 출력 폴더를 지정하고 `review.md`와 `review.json`을 읽는다. [원고 검증 가이드](docs/paper-verification-ko.md)에서 반례와 재실행 방법, 사람이 검토할 범위를 확인할 수 있다.

## 이렇게 요청한다

> QARL 표준으로 손상 네트워크의 복구 전략을 비교하는 연구를 기획하고, 논문의 첫 그림과 캡션을 작성해 줘. 아직 실험 자료는 없어.

![세 지점 연결망에서 손상된 결합을 복원하는 전략과 1–3 우회로를 추가하는 전략](examples/three-site/fig1.png)

**연구 계획 예시 · NOT_RUN**　2–3 결합이 약해졌다. 같은 추가 결합 세기를 원래 위치에 쓸지, 1–3 사이에 쓸지 결정하려 한다. 어느 쪽이 유리한지는 판독 시점과 잔존 결합 세기를 바꿔 확인할 질문으로 남겨 두었다.

[실험 설계와 판정 기준](examples/three-site/protocol.md) · [그림 PDF](examples/three-site/fig1.pdf) · [TikZ 원본](skills/qarl/assets/network-ko.tex) · [캡션](examples/three-site/caption.md) · [재생성](examples/three-site/README.md)

| 작업 | 요청 예문 |
|---|---|
| 원고 개선 | 이 논문 퀄을 올려 줘. 핵심 주장에 영향을 주는 문제부터 찾아 고치고 변경 근거와 한계를 남겨 줘. |
| 연구 설계 | QARL 표준으로 이 가설을 반증할 수 있는 가장 작은 실험과 공정한 기준선을 설계해 줘. |
| 집필 | QARL 방식으로 논문을 작성해 줘. PaperOrchestra 역할별로 근거를 대조하고 독립 검토를 거쳐 개정해 줘. |
| 수식 검수 | QARL로 정리 2의 전제를 Lean과 Rocq에서 대조하고, 반례와 수치 검산 범위를 적어 줘. |
| 도판 | QARL로 그림 2를 다시 그려 줘. 원자료와 분모를 확인하고 흑백에서도 읽히도록 만들어 줘. |
| 조판 | QARL로 문장은 그대로 두고 이 저널 양식에 맞춰 조판해 줘. 편집 원본과 PDF를 남겨 줘. |
| 심사 | QARL로 주장과 근거가 어긋나는 곳을 편집자 관점에서 검토해 줘. 파일은 수정하지 마. |

## 설치와 호출

Python 3.9 이상에서 저장소 루트를 기준으로 실행한다. 새 기기에서는 이 저장소에 접근할 수 있는 계정으로 복제한다.

```sh
gh repo clone Infant83/Quantum-Agentic-Research-Lab
cd Quantum-Agentic-Research-Lab
python3 tools/install.py
python3 tools/install.py --check
```

기존 QRL v1.0.0에서 옮길 때는 새 판본의 저장소에서 `python3 tools/install.py --migrate-qrl`을 사용한다. 배포 당시와 같은 QRL만 백업하고 기존 호출명은 QARL로 연결한다. 기본 백업 위치는 `~/.codex/qrl-backup-v1.0.0/qrl`이다. 사용자 수정이 감지되면 기존 파일을 유지한다.

기본 위치는 `$CODEX_HOME/skills`이며 환경변수가 없으면 `~/.codex/skills`를 쓴다. 별도 폴더는 `--dest 경로`로 지정한다. 같은 파일은 유지하고, 기존 스킬과 내용이 다르면 쓰기 전에 멈춘다. 이때 별도 폴더에 설치해 차이를 비교할 수 있다. 개인 자료와 진행 중인 원고는 각 연구 프로젝트에 둔다.

| 진입점 | 역할 |
|---|---|
| [`$qarl`](skills/qarl/SKILL.md) | QARL 표준 전체. 요청한 단계들을 골라 실행한다. |
| [`$paper-workflow`](skills/paper-workflow/SKILL.md) | 문헌·주장 관리, 절별 작성, 수학 검증과 개정 |
| [`$paper-figures`](skills/paper-figures/SKILL.md) | 수치 검산, Matplotlib·TikZ 도판 제작과 인쇄 교정 |

새 대화에서 “QARL 표준으로 …”, “퀄로 논문을 …”이라고 시작하거나 `$qarl`을 명시한다. 이전 호출명 [`$qrl`](skills/qrl/SKILL.md)도 같은 표준을 사용한다. 기존 프로젝트가 별도 집필 하네스를 제공하면 그 프로젝트의 입력·판본 규칙을 따른다.

## 조판과 검증을 따라 해 보기

[구성한 사례 세 가지](skills/paper-workflow/assets/demo/tables.csv)에서 같은 열 개 중 A를 아홉 개 이상, B를 여덟 개 이상이 통과하면 모두 통과한 사례가 최소 일곱 개임을 보인다. 이 실습은 위의 네트워크 연구와 별개다.

```sh
python3 -m unittest discover -s tests -v
python3 tools/rehearse.py --out .build/note
```

두 번째 명령은 Matplotlib 3.7 이상, pdfLaTeX와 Poppler가 필요하다. `.build/note/study/article.pdf`와 원본, 아홉 파일의 해시 기록, 도판·페이지별 컬러와 흑백 교정본을 만든다. `--guide`를 더하면 한글 가이드도 만든다. 기존 출력은 보존하므로 재실행할 때 새 경로를 쓴다. [환경과 재현 절차](docs/REPRODUCE.md)

[PaperOrchestra](https://github.com/google-research/paper-orchestra)의 역할 분담을 로컬 작업에 적용했다. 설치와 예제 실행은 공식 Google 프로그램이나 외부 모델 API를 호출하지 않는다. [Lean과 Rocq 실습](skills/paper-workflow/references/formal.md)은 별도 실행하며 [검증 기록](examples/example-proof.json)은 동봉한 네 개의 산술 명제에 한정된다. 연구 결과의 타당성, 저자 승인과 투고 여부는 별도로 판단한다.
