# 집필 분업과 근거 관리

기본은 현재 작업공간 안에서 수행하는 PaperOrchestra 방식의 분업이다. [Google Research 공개 구현](https://github.com/google-research/paper-orchestra)에서 개요, 문헌, 집필, 도판, 교정의 역할을 가져왔다. 근거 원장, 두 증명기로 검수하는 단계, 독립 검산은 개인 워크플로에 더한 절차다.

## 어떤 경로를 사용할지

1. 프로젝트가 이미 집필 스킬이나 실행 도구를 제공하면 그 근거 형식과 판본 규칙을 따른다. 작업공간에 paper-orchestra-research가 있으면 해당 SKILL.md와 integrations/paper-orchestra/README.md를 읽는다. 프로젝트의 현재 상태와 설정에서 활성 원고를 다시 확인한다. 이전 원고 경로를 복사하지 않는다.
2. 그런 도구가 없다면 현재 세션에서 아래 역할을 수행한다. 필요할 때만 이 스킬의 작은 원장 도구를 사용한다. 기존 원고를 다른 형식으로 변환할 필요는 없다.
3. Google 공식 프로그램을 실행하는 경우에만 실제 저장소 판본, 환경, 제공자, 모델, 허용 입력, 비용과 실행 로그를 별도 기록한다. 외부 전달 범위와 권한을 먼저 확인한다. 초기화, 구문 검사, 도구 도움말, 로컬 검수로 공식 프로그램 실행이나 논문 생성을 주장하지 않는다.

## 역할별 전달물

| 역할 | 받아야 하는 자료 | 다음 사람에게 넘길 것 |
|---|---|---|
| 기획 | 연구 질문, 독자, 연구 단계, 저널 기준 | 조건부 중심 주장 한 문장, 기준선, 실패 조건, 절별 주장 ID |
| 선행 연구 | 주장 ID와 비교하려는 방법 | 근접한 원문, 실제 지지 문장 위치, 상충 근거, 날짜와 제한 |
| 수학 및 수치 | 정의, 계약, 프로토콜, 원자료의 허용 부분 | 명세, 증명 가정, 반례, 독립 검산, 일치하지 않은 값 |
| 그림 | 단위와 비교 규칙, 확인한 수치 | 도판, 캡션, 생성 코드, 입력 기록, 인쇄 크기 검수 |
| 집필 | 위에서 합의된 근거와 한계 | 주장 ID가 붙은 원고, 보충자료, 미해결 목록 |
| 독립 검토 | 초안과 동일 근거 묶음 | 반증 시도, 중요도, 원문 위치, 수정 후 재검 결과 |

개요를 확정한 뒤 서로 의존하지 않는 작업을 병렬화한다. 검수자에게 희망 판정은 전달하지 않는다. 별도 검수자가 없으면 자체 검수임을 밝힌다. 추정값이 서로 다르면 원자료 버전, 분석 단위, 제외 조건, 반올림 순으로 원인을 찾는다.

같은 결과를 원고, 부록과 발표에 쓰면 [근거와 보충자료 안내](supporting-material.md)에 따라 기존 주장 ID로 연결한다. 수정 검토자는 자료에서 시작해 바뀐 결과가 쓰인 곳을 찾고, 최종 독자용 사본에서도 해당 근거까지 되짚는다.

## 기존 하네스가 있는 경우

작업공간 루트에서 실제 프로젝트 ID와 그 프로젝트 기준의 설정 파일 경로를 지정한다. 아래 환경변수는 프로젝트에 맞게 정한다. validate 결과를 보고 통과한 판본에만 prepare를 사용한다. RUN_ID에는 방금 발급된 값을 쓴다.

~~~sh
python3 tools/paper_orchestra.py --project "$PROJECT_ID" --config "$PAPER_CONFIG" validate
python3 tools/paper_orchestra.py --project "$PROJECT_ID" --config "$PAPER_CONFIG" prepare
python3 tools/paper_orchestra.py --project "$PROJECT_ID" --config "$PAPER_CONFIG" verify "$RUN_ID"
~~~

이 하네스의 verify는 보존본을 검사한다. 현재 편집 파일이 보존본과 같은지는 별도로 대조한다. 지원되지 않는 실험 계약을 다른 계약으로 바꾸어 통과시키지 않는다.

## 일반 작업공간에서 연습하기

새 폴더에서 실행한다. 설치 경로가 다르면 S와 F를 실제 위치에 맞춘다. Python 3.9 이상, Matplotlib 3.7 이상, 도판 검사에는 Poppler가 필요하다. 프로젝트 환경에 Matplotlib이 없다면 설치된 uv에서 다음 예처럼 독립적으로 실행할 수 있다.

~~~sh
S="${CODEX_HOME:-$HOME/.codex}/skills/paper-workflow"
F="${CODEX_HOME:-$HOME/.codex}/skills/paper-figures"
mkdir rehearsal && cp -R "$S/assets/demo" rehearsal/study
uv run --no-project --with 'matplotlib>=3.7,<4' python rehearsal/study/plot.py
python3 "$F/scripts/proof.py" rehearsal/study/joint.pdf --width-mm 152 --vector-only --out rehearsal/proof
python3 "$S/scripts/packet.py" rehearsal/study --seal rehearsal/v1.json
python3 "$S/scripts/packet.py" rehearsal/study --verify rehearsal/v1.json
~~~

그림이 생성된 뒤에만 예제 원장이 완성된다. 인쇄 교정 이미지 두 장을 눈으로 확인한다. [별도의 형식 검증](formal.md)을 수행할 때는 그 결과를 분리하여 검토한다. 예제 원고는 수식 유도와 구성 사례로만 분류되어 있다.

## 실원고에 선택적으로 적용하기

[설계 양식](../assets/brief.md)을 작업 폴더에 복사하고 새 원고를 만든다. [예제 원장](../assets/demo/links.json)의 구조만 이용하고 예제 주장이나 숫자를 실원고에 이식하지 않는다.

- 내부 초안의 문장이나 캡션 뒤에 {C001} 또는 {C001,C002}를 붙인다. 최종 배포본을 만들 때 내부 표식을 제거하고 인용과 본문 교차참조를 유지한다.
- links.json의 draft는 초안의 상대 경로다. claims의 각 항목에 id, kind, statement, limits와 evidence를 둔다. 각 근거에는 같은 폴더 아래의 UTF-8 파일 path와 실제로 찾을 수 있는 짧은 anchor를 둔다. CSV 행처럼 한 줄 전체가 같아야 할 때는 근거에 `"whole_line": true`를 넣는다. 초안이나 원장 자체는 근거와 실행 보고서로 사용할 수 없다.
- kind는 plan, source, record, derivation, illustration, formal 중 하나다. 계획은 evidence가 빈 목록일 수 있다. source는 url, checked, access를 추가하고 원문 판본과 위치를 별도 근거에 남긴다. formal은 theorem과 run_report를 추가하고 실제 검증 출력과 명세를 대조한다. 원자료와 별도 실행 기록이 있는 결과만 record로 둔다.
- 정수 명제를 두 증명기에서 실행할 때는 [원고 검증 절차](check-paper.md)에 따라 `formula`를 작성하고 `run_report`를 `proofs.json`으로 지정한다. 다른 증명 체계나 프로젝트 고유의 기록은 그 프로젝트의 검사기로 확인한다.
- artifacts에는 그림 등 추가로 해시를 남길 로컬 파일만 나열한다. 예제처럼 초안에 `![설명](joint.pdf)` 형태로 삽입한 단순 경로는 등록 여부를 검사한다. 공백이나 괄호가 든 경로, 참조식과 LaTeX의 도판 연결은 직접 대조한다. 상위 경로, 숨김 파일과 심볼릭 링크는 지원하지 않는다. 허용 범위를 확인하고 비공개 원본은 해당 프로젝트의 접근 통제 아래 보관한다.
- packet.py는 ID, 위치, 짧은 근거 문자열과 파일 해시를 검사한다. --seal은 새 기록만 작성한다. --verify는 저장된 해시와 **현재 파일**을 비교한다. 이 기능은 복사본 보관, 의미 일치, 서명, 인용의 타당성, 증명 실행 또는 투고 심사가 아니다. 새 판본은 별도 기록으로 남긴다.
