# Quantum Research Lab (QRL)

**연구 기획 · 검증 · 논문 집필 · 과학 도판 · 조판**

QRL은 연구 질문 하나를 설계서, 근거 기록, 원고와 인쇄용 PDF까지 연결하는 개인 연구 표준이다. 세 가지 Codex 스킬과 다른 환경에서 다시 만들 수 있는 예제를 함께 제공한다.

[한글 가이드 9쪽](docs/QRL-guide-ko.pdf) · [QRL 표준](skills/qrl/references/standard.md) · [연구 설계서](skills/qrl/assets/protocol.md) · [영문 조판 예제](examples/article.pdf)

## 이렇게 요청한다

> QRL 표준으로 손상 네트워크의 복구 전략을 비교하는 연구를 기획하고, 논문의 첫 그림과 캡션을 작성해 줘. 아직 실험 자료는 없어.

![세 지점 연결망에서 손상된 결합을 복원하는 전략과 1–3 우회로를 추가하는 전략](examples/three-site/fig1.png)

**연구 계획 예시 · NOT_RUN**　2–3 결합이 약해졌다. 같은 추가 결합 세기를 원래 위치에 쓸지, 1–3 사이에 쓸지 결정하려 한다. 어느 쪽이 유리한지는 판독 시점과 잔존 결합 세기를 바꿔 확인할 질문으로 남겨 두었다.

[실험 설계와 판정 기준](examples/three-site/protocol.md) · [그림 PDF](examples/three-site/fig1.pdf) · [TikZ 원본](skills/qrl/assets/network-ko.tex) · [캡션](examples/three-site/caption.md) · [재생성](examples/three-site/README.md)

| 작업 | 요청 예문 |
|---|---|
| 연구 설계 | QRL 표준으로 이 가설을 반증할 수 있는 가장 작은 실험과 공정한 기준선을 설계해 줘. |
| 집필 | QRL 방식으로 논문을 작성해 줘. PaperOrchestra 역할별로 근거를 대조하고 독립 검토를 거쳐 개정해 줘. |
| 수식 검수 | QRL로 정리 2의 전제를 Lean과 Rocq에서 대조하고, 반례와 수치 검산 범위를 적어 줘. |
| 도판 | QRL로 그림 2를 다시 그려 줘. 원자료와 분모를 확인하고 흑백에서도 읽히도록 만들어 줘. |
| 조판 | QRL로 문장은 그대로 두고 이 저널 양식에 맞춰 조판해 줘. 편집 원본과 PDF를 남겨 줘. |
| 심사 | QRL로 주장과 근거가 어긋나는 곳을 편집자 관점에서 검토해 줘. 파일은 수정하지 마. |

## 설치와 호출

Python 3.9 이상에서 저장소 루트를 기준으로 실행한다. 새 기기에서는 이 저장소에 접근할 수 있는 계정으로 복제한다.

```sh
gh repo clone Infant83/Quantum-Research-Lab
cd Quantum-Research-Lab
python3 tools/install.py
python3 tools/install.py --check
```

기본 위치는 `$CODEX_HOME/skills`이며 환경변수가 없으면 `~/.codex/skills`를 쓴다. 별도 폴더는 `--dest 경로`로 지정한다. 같은 파일은 유지하고, 기존 스킬과 내용이 다르면 쓰기 전에 멈춘다. 이때 별도 폴더에 설치해 차이를 비교할 수 있다. 개인 자료와 진행 중인 원고는 각 연구 프로젝트에 둔다.

| 진입점 | 역할 |
|---|---|
| [`$qrl`](skills/qrl/SKILL.md) | QRL 표준 전체. 요청한 단계들을 골라 실행한다. |
| [`$paper-workflow`](skills/paper-workflow/SKILL.md) | 문헌·주장 관리, 절별 작성, 수학 검증과 개정 |
| [`$paper-figures`](skills/paper-figures/SKILL.md) | 수치 검산, Matplotlib·TikZ 도판 제작과 인쇄 교정 |

새 대화에서 “QRL 표준으로 …”라고 시작하거나 `$qrl`을 명시한다. 기존 프로젝트가 별도 집필 하네스를 제공하면 그 프로젝트의 입력·판본 규칙을 따른다.

## 조판과 검증을 따라 해 보기

[구성한 사례 세 가지](skills/paper-workflow/assets/demo/tables.csv)에서 같은 열 개 중 A를 아홉 개 이상, B를 여덟 개 이상이 통과하면 모두 통과한 사례가 최소 일곱 개임을 보인다. 이 실습은 위의 네트워크 연구와 별개다.

```sh
python3 -m unittest discover -s tests -v
python3 tools/rehearse.py --out .build/note
```

두 번째 명령은 Matplotlib 3.7 이상, pdfLaTeX와 Poppler가 필요하다. `.build/note/study/article.pdf`와 원본, 아홉 파일의 해시 기록, 도판·페이지별 컬러와 흑백 교정본을 만든다. `--guide`를 더하면 한글 가이드도 만든다. 기존 출력은 보존하므로 재실행할 때 새 경로를 쓴다. [환경과 재현 절차](docs/REPRODUCE.md)

[PaperOrchestra](https://github.com/google-research/paper-orchestra)의 역할 분담을 로컬 작업에 적용했다. 설치와 예제 실행은 공식 Google 프로그램이나 외부 모델 API를 호출하지 않는다. [Lean과 Rocq 실습](skills/paper-workflow/references/formal.md)은 별도 실행하며 [검증 기록](examples/example-proof.json)은 동봉한 네 개의 산술 명제에 한정된다. 연구 결과의 타당성, 저자 승인과 투고 여부는 별도로 판단한다.
