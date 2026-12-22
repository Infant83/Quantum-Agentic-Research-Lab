# 현재 작업공간에서 원고 검증하기

현재 연구 폴더에서 실행한다. QARL 저장소나 별도 연구 폴더를 만들 필요가 없다. 자체 하네스가 있으면 그 절차와 판본을 먼저 확인한다. 원고 검토만 의뢰받았다면 원본을 바꾸지 않는다. 원장 없이 받은 PDF 등은 우선 문장별로 직접 검토하고, 재현 검사가 필요할 때 별도 작업 사본에서 확인한 주장만 등록한다. 증명 대상이 없는 실험에 산술 명제를 끼워 넣지 않는다.

## 언제 두 증명기를 쓰는가

사용자가 증명을 요청하거나 연구의 핵심 결론이 수학적 보장에 달려 있으면 에이전트가 먼저 검증할 문장을 선정한다. 원문, 단위, 가정, 변수의 범위와 양화 순서를 기록한다. 검토 전용 요청에서는 원본을 보존하고 작업 사본에서 진행한다.

| 주장 또는 작업 | 실행할 검사 |
|---|---|
| 모든 허용 정수에 대해 예산, 횟수, 여유의 상한이나 하한이 성립한다 | 아래 문법으로 표현할 수 있으면 `links.json`에 `kind: formal`로 등록한 뒤 두 증명기를 실행한다. |
| 실수 부등식, 연속 회전, 행렬의 유니터리성, 알고리즘 불변량 | [연구별 Lean·Rocq 증명](formal.md)에 같은 명세를 옮겨 프로젝트의 빌드로 검사한다. 정수로 반올림한 결과만 증명했다면 변환 이전의 주장은 미검증으로 남긴다. |
| DFT 계산의 수렴, 측정 오차, 통계·인용의 타당성 | 원자료·코드·문헌을 대조하고 계산을 재현한다. 별도의 수학적 귀결이 핵심이면 그 명제만 분리해 검증한다. |
| 문장 교정, 슬라이드 배치, 표기 수정 | 원래 증명과 인용 범위를 보존한다. 전제나 수식, 입력이 달라지면 해당 부분을 다시 실행한다. |

에이전트가 검증 대상을 고르고 실행기는 등록된 식만 처리한다. PDF나 자연어 설명만으로 자동 증명하지 않는다. 명세 작성에 필요한 정의가 빠지면 누락된 조건을 기록한다. 더 약한 명제로 바꾸어 원래 주장을 통과 처리하지 않는다.

**실행 후에는 종료 코드와 함께 `review.json`을 읽는다.** 종료 코드 0은 근거 대조만 성공한 경우도 포함한다. 증명을 요청한 각 ID의 `formal` 값이 `PROVED_FOR_SPEC`이고 두 도구가 모두 `CHECKED`인지 확인한다. 두 도구는 같은 입력과 생성기를 쓰므로 원고와 수식이 같은 뜻인지는 별도로 대조한다.

## 현재 판본과 저장된 판본

`S`에는 이 스킬 폴더를 지정한다. 아래는 독립 설치의 기본 경로다. 플러그인에서는 현재 로드한 `paper-workflow/SKILL.md`의 상위 폴더를 사용한다. `manuscripts/v1`은 `links.json`과 원고·근거가 들어 있는 폴더다. 실제 경로와 사용하지 않은 새 실행 ID로 바꾼다. 출력은 현재 연구의 비공개 실행 폴더에 둔다.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/paper-workflow"
python3 -B "$S/scripts/check_paper.py" manuscripts/v1 --out runs/check-01
```

기본 검사에는 Python 3.9 이상이 필요하다. 정수 증명은 Lean 4와 Node.js, 고정된 coq-lsp 0.2.4 VSIX 안의 Rocq 9.1.0 WebAssembly를 쓴다. [실행 환경과 공식 도구](formal.md)를 확인한다. `--lean`, `--rocq-vsix` 또는 환경변수 `LEAN_BIN`, `ROCQ_VSIX`로 지정할 수 있다. 기본값으로 PATH의 Lean과 기존 로컬 캐시를 찾는다. Elan 사용 시 `export LEAN_BIN="$(elan which lean)"`으로 실제 바이너리를 지정한다. 자동 다운로드나 외부 전송은 없다.

현재 원고가 이전과 동일한지 확인하려면 첫 입력 경로를 유지하고 `--verify runs/check-01/claims.json`과 새 출력 경로를 지정한다. 정수 증명에 성공한 판본 자체를 다시 실행하려면 다음 명령을 쓴다.

```sh
python3 -B "$S/scripts/check_paper.py" runs/check-01/packet \
  --verify runs/check-01/claims.json --out runs/replay-01
```

## 입력

[주장과 근거 연결 방법](orchestration.md)에 맞춰 원고에 `{C001}` 같은 번호를 쓴다. `links.json`의 `schema`는 `paper-workflow-local-v1`, `draft`는 원고 상대 경로, `claims`는 주장 목록이다. [기본 원장 예시](../assets/demo/links.json)를 참고한다. `packet.py`의 근거와 해시 검사만으로 증명을 인정하지 않는다.

다음은 정수 주장 한 항목의 예다. 원고가 “같은 열 번의 시행에서 실패가 두 번 이하이면 성공은 여덟 번 이상이다”라고 할 때 성공과 실패가 모든 시행을 중복 없이 나누는지 먼저 확인한다. `protocol.txt`의 해당 행과 아래 수치는 형식 예시다. 실제 원고에는 확인한 근거만 넣는다.

```json
{
  "id": "C001", "kind": "formal",
  "statement": "At least eight of ten trials succeed if at most two fail.",
  "limits": "The two counts partition the same ten trials.",
  "evidence": [{"path": "protocol.txt", "anchor": "trials 10", "whole_line": true}],
  "theorem": "qarl_success", "run_report": "proofs.json",
  "formula": {
    "variables": ["passed", "failed"],
    "assume": ["0 <= passed", "0 <= failed", "passed + failed = 10", "failed <= 2"],
    "claim": "8 <= passed",
    "witness": {"passed": 8, "failed": 2},
    "counterclaim": "9 <= passed"
  }
}
```

변수는 정수이며 음수가 불가능하면 직접 가정에 넣는다. 변수 이름은 소문자로 시작하고 소문자, 숫자와 밑줄을 사용한다. 합 양쪽을 `<=`, `<`, `=`로 한 번 비교한다. 음의 정수 상수도 가능하다. 정리마다 `qarl_`로 시작하는 고유한 이름을 쓴다. `witness`는 전제와 결론을 만족하고 `counterclaim`을 깨야 한다. 이 사례와 보편 명제를 각 증명기에서 따로 검사한다. 첫 사례의 거짓 비교를 따로 실행해 의도한 이유로 거부되는지도 확인한다. 실수·행렬 등은 [프로젝트별 형식 증명](formal.md)으로 검토한다.

## 결과를 원고에 연결하기

`review.md`의 주장별 한계, `review.json`의 명령·버전·해시, `Proof.lean`과 `Proof.v`의 전제와 결론을 읽는다. 저장된 `proofs.json`은 재실행해 대조한다.

- `LINKS_ONLY`이면 원고의 표시와 근거 위치, 파일 해시만 확인했다. 증명기는 실행하지 않았다.
- `PROVED_FOR_SPEC`이면 등록된 정수 명제와 사례의 검증 결과를 주장별로 보고한다. 원고의 의미와 식이 일치하는지 양화 범위, 단위, 경계, 누락한 조건을 다시 읽는다.
- `FAILED`이면 입력 차이, 도구 부재, 증명 실패와 진단 불일치를 구분한다. 개별 도구가 `NOT_RUN`이면 결과를 인용하지 않는다. 실패만으로 명제의 거짓을 결론짓지 않는다.

사람 또는 독립 검토자가 확인한 범위와 자체 검토를 구별한다. 통계, 수치 오차, 인용 타당성, 모형 선택과 실제 적용은 따로 점검한다. 원고·그림·발표에서 결론의 조건을 동일하게 유지한다.
