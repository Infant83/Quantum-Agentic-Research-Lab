# 수학적 주장과 계산 결과를 나눠 검증하기

원고의 정수 명제를 직접 확인하거나 같은 판본을 재실행하려면 [설치본 검증 명령](check-paper.md)을 쓴다. 아래 `check_demo.py`는 동봉한 네 정리 전용이다.

## 검증할 명세

명제 하나에 식별자를 붙이고 원고 문장, 수식, 정의역, 양화 순서, 값의 범위, 엄격·비엄격 부등식, 단위, 표본 공유 조건을 적는다. 같은 이름의 정리라도 두 언어의 명세를 직접 대조한다. 실수 명제를 정수 배율로 옮겼다면 동치가 성립하는 범위와 변환 근거를 제시한다. 자연수 뺄셈, 분모 0, 부호, 극단값, 반올림 방향과 누락 자료를 확인한다.

| 검증 범위 | 적합한 검사 | 검증 후에도 남는 질문 |
|---|---|---|
| 일반 명제 | Lean과 Rocq에서 명세에 맞는 증명, 공리 및 의존성 검사 | 전제가 실제 시스템을 설명하는가 |
| 저장된 유한표 | 정확한 정수·유리수 판정, 원자료 해시, 독립적인 행별 대조 | 추출 코드와 관측 과정이 정확한가 |
| 통계량 | 분석 단위, 대조군, 시드, 비용, 부트스트랩 재계산 | 선택 편향이나 일반화 문제가 있는가 |
| 현실 적용 | 독립 표본 또는 실제 장치에서 별도 검증 | 어느 모집단과 조건까지 적용되는가 |

각 단계의 상태를 별도로 적는다. 실행하지 않았으면 NOT_RUN, 실패는 FAILED, 일부만 확인했으면 해당 정리와 도구만 열거한다. 가정이 늘어나거나 명제가 더 약해졌다면 원고도 고친다.

## 이 스킬의 구성 예제

[Lean 원본](../assets/demo/Joint.lean)과 [Rocq 원본](../assets/demo/Joint.v)은 같은 네 정리를 다룬다. j는 동시 통과, a와 b는 각각 한 가지만 통과, d는 둘 다 미통과한 수다. 모든 변수는 자연수다.

- joint_floor에서 A 통과 수가 x 이상이고 B 통과 수가 y 이상이면, 전체 수와 k의 합이 x+y 이하인 모든 k에 대해 j는 k 이상이다.
- ten_units는 같은 10개 표본, A가 9개 이상, B가 8개 이상이면 j가 7 이상이라는 특수화다.
- sharp_case의 (7,2,1,0)은 하한을 8로 높일 수 없다는 구성적 반례다.
- missing_b의 (6,3,1,0)은 B 전제를 빼면 7이 보장되지 않음을 보인다.

각 증명은 숫자 사이의 명제를 다룬다. CSV 판독, 표본 추출, 그림 생성 코드는 증명 밖이다. 두 언어가 같은 잘못된 가정을 채택할 가능성도 있다.

## 실행과 재검

각 도구가 설치돼 있을 때 쓰기 가능한 복사본에서 다음 명령을 사용한다. 프로젝트에 기존 빌드 설정이 있으면 그 설정을 우선한다. 설치 경로와 컴파일러 버전을 먼저 기록한다.

~~~sh
lean --version
lean Joint.lean
rocq --version
rocq compile Joint.v
~~~

Lean은 각 정리의 #print axioms 출력을 확인한다. Rocq는 모든 목표의 Qed.와 Print Assumptions 출력을 확인한다. 편의상 묶어서 출력한다면 대상 정리가 빠지지 않았는지 확인한다. sorry, sorryAx, admit, Admitted, 추가된 Axiom, Parameter나 우회된 검사를 조사한다. 편집기 완료 표시와 종료 코드만으로는 부족하다. 실제 범위와 신뢰한 공리, 사용한 라이브러리 버전 및 명세 차이를 남긴다. 검사법은 [Lean 문서](https://lean-lang.org/doc/reference/latest/Axioms/)와 [Rocq 문서](https://rocq-prover.org/refman/proof-engine/vernacular-commands.html)에 근거한다.

거짓임을 알고 있는 명제를 별도 복사본에서 시험한다. 예제의 sharp_case에서 8이 7 이하라는 절 앞의 부정을 제거한다. 두 컴파일러 모두 그 절 때문에 실패하는지 확인한다. 파일 없음, 미설치, 시간 초과, 구문 오류는 음성 대조의 성공이 아니다. 특정 증명 시도의 실패로 명제 자체가 거짓이라고 단정하지 않는다.

## 검수한 로컬 실행 경로

제공한 check_demo.py는 동봉한 예제 전용이다. Lean 4.20.0, Node.js 22.14.0, [coq-lsp 0.2.4 공개 VSIX](https://open-vsx.org/api/ejgallego/coq-lsp/0.2.4/file/ejgallego.coq-lsp-0.2.4.vsix)에 포함된 Rocq 9.1.0 WebAssembly 실행기를 사용했다. 스크립트는 고정한 SHA-256과 로컬 파일이 일치할 때만 임시 폴더에 실행기를 푼다. 자동 다운로드는 없다. 다른 환경에서는 실제 경로를 사용한다.

~~~sh
S="${CODEX_HOME:-$HOME/.codex}/skills/paper-workflow"
python3 "$S/scripts/check_demo.py" \
  --lean "$HOME/.cache/bisi-proof/lean-4.20.0-darwin/bin/lean" \
  --rocq-vsix "$HOME/.cache/bisi-proof/rocq/ejgallego.coq-lsp-0.2.4.vsix" \
  --out example-proof.json
~~~

2026-12-19에 이 경로로 네 명제와 음성 대조를 확인했다. Lean의 일반 정리 두 개에는 propext와 Quot.sound가 표시됐다. 두 반례는 공리 의존성이 없었다. Rocq는 묶은 증명에 Closed under the global context를 출력했다. 독립 설치형 Rocq 명령은 이 실행에서 사용하지 않았다.

새 연구에서는 새 명세와 증명 파일, 실행 기록을 그 프로젝트 안에 둔다. 예제 검사기를 해당 논문의 인증 도구로 재사용하지 않는다. 형식화가 필요 없는 주장에는 해당 근거에 맞는 점검을 적용한다.
