# QARL 유지 관리

## 1.3.3 · 2026-12-23

[공통 지침](../skills/paper-workflow/references/supporting-material.md)의 예시를 격리 설치에서 대조한다. 입력 행 누락과 보충자료 또는 발표만 바뀐 경우를 따로 검사한다. 파일이 일치해도 독자가 올바른 판본의 표를 찾을 수 있는지, 그 표로부터 결론이 나오는지 따로 읽는다. 실제 연구 자료와 검토용 배포본은 각 연구의 관리 범위에 둔다.

## 1.3.2 · 2026-12-23

[연구 표준](../skills/qarl/references/standard.md)의 7개 보장과 8개 보장 불가에 각각 어떤 근거가 필요한지 확인한다. [발표 예문](../skills/qarl/references/research-talks.md)의 두 길이는 평면 모형의 배치와 반 바퀴 회전 결과에 대조한다.

## 1.3.1 · 2026-12-23

격리 설치에서 퀄·원고·도판·발표 진입점이 [같은 지침](../skills/paper-figures/references/context.md)을 가리키는지 확인한다. 같은 그림과 대상을 두고 검토 안건만 바꿔 본다. 재현 조건을 묻는 자리에서 근거가 사라지거나, 시범 적용을 검토하는 자리에서 성능이 이미 확인된 것처럼 들리지 않는지 살핀다. 원문 인용의 경우 판본, 패널, 권리 표시, 변경 내용과 최종 공유 경로를 대조한다. 링크 검사는 실제 청중 평가와 구별한다.

## 1.3.0 · 2026-12-23

배포 ZIP에서 숨김 마켓플레이스 폴더, 각 스킬의 라이선스와 배포 목록을 검사한다. 임시 설정에서 두 플러그인을 각각 설치하고 네 스킬이 보이는지 확인한다. Claude Code의 `plugin validate . --profile directory`는 디렉터리 제출 전 로컬 검사다. 공개 디렉터리 등록이나 승인 여부는 별도로 다룬다.

[설치 안내](../INSTALL.md#optional-lean-and-rocq-checks)의 두 실행을 비교한다. 본문은 `LINKS_ONLY`, 부록 C102·C103은 두 도구 실행 후에만 `PROVED_FOR_SPEC`이다. 이전 스킬의 내용이 달라지므로 독립 설치에서는 기존 사본을 보존한 뒤 갱신한다.

## Codex 플러그인 · 2026-12-22

- [설치 안내](../INSTALL.md#codex-plugin-alternative)의 세 CLI 명령은 새 임시 `CODEX_HOME`에서 실행한다. 설치 경로에 네 스킬이 있고 원본과 일치하는지 대조한다. 일반 사용자 설정을 시험에 사용하지 않는다.
- `tests/test_plugin.py`는 마켓플레이스와 두 매니페스트의 연결, 네 스킬의 구성과 상대 참조를 검사한다. 전체 unittest도 실행한다. 이 변경은 예제 소스·도판·PDF를 바꾸지 않으므로 조판 재생성은 하지 않았다.
- 원본 저장소는 `Infant83/Quantum-Agentic-Research-Lab`, 기여 계정은 `Infant83Classiq`이다. 새 대화의 스킬 인식과 데스크톱 UI는 별도로 확인해야 한다.

1. [연구 표준](../skills/qarl/references/standard.md)과 [설계서](../skills/qarl/assets/protocol.md)를 기준으로 변경 범위를 정한다. 1.2에는 연구 발표와 원고 검증기까지 포함한다.
2. 저장소에서 `python3 -m unittest discover -s tests -v`와 `python3 tools/install.py --dest .build/test-user/skills`를 실행해 새 폴더에서 시험한다. 같은 대상에 `--check`로 설치를 대조한다.
3. [재현 절차](REPRODUCE.md)에 따라 예제와 가이드를 빌드한다. [한글 도판](../examples/three-site/README.md)의 텍스트, 흑백, 캡션을 따로 본다. 실험은 수행하지 않은 상태다. 형식 검증은 산술 예제에 한정했다.
4. 배포 전 [배포 목록](../publication/README.md)을 검토한다. 설치 파일의 내용이 달라졌으면 기존 수정 사항을 대조하고 보존한다. 새 논문의 원본과 결과는 해당 연구 폴더에서 관리한다.

## 설치기 점검 · 1.2.1

[설치 안내](../INSTALL.md)의 명령을 새 임시 폴더에서 실행한다. 설치 전후에 같은 대상에 `--check --json`을 쓰면 상태가 `missing`에서 `current`로 바뀐다. 첫 설치는 `installed`, 재실행은 `current`다. 파일 대조와 Codex의 실제 스킬 인식은 별도로 확인한다. 이전 판본의 사용자 수정본이 있으면 보존한다.

## 독립 작업공간 설치 · 2026-12-20

격리 설치한 `paper-workflow/scripts/check_paper.py`를 다른 연구 폴더에서 실행한다. [설치본 지침](../skills/paper-workflow/references/check-paper.md)의 명령을 사용한다. 저장소의 `tools/review.py`도 같은 실행기를 호출한다. 실행기 이동 전의 검증 기록은 핵심 코드와 도구가 일치할 때 그대로 대조할 수 있다. 발표 가이드의 설치용 사례와 저장소 상세판에서 수치와 적용 범위를 함께 확인한다.

## 발표와 원고 검증 · 2026-12-19

[행사별 사례](research-talks-ko.md)의 수치와 자료 위치는 기존 코끼리 예제에서 가져왔다. 발표 시간이 실측인지 목표인지 밝힌다. [검증 안내](paper-verification-ko.md)의 세 명령은 새 출력 폴더에서 실행한다. 기대 순서는 `LINKS_ONLY`, `PROVED_FOR_SPEC`, `PROVED_FOR_SPEC`다. 생성기·판정기 변경 뒤에는 임시 사본의 C102 전제에서 14643을 14642로 바꿔 두 도구의 거부도 점검한다. 임의로 바꾼 `proofs.json`도 거부해야 한다.

## 코끼리 예제 · 2026-12-19

[논문과 재현 절차](../examples/elephant/README.md)를 확인한다. 코드 변경 시 별도 빌드에서 수치와 PDF를 재생성한다. 문헌, 해시 대상, 주장 또는 원고가 바뀌면 기존 판본을 보존하고 근거 위치와 표·캡션을 대조한 뒤 새 기록을 만든다. [LinkedIn 소개 기획안](elephant-linkedin-plan.md)은 기획 단계다. 기존 v1.1.0 릴리스에는 이 예제가 포함되지 않는다.

## 1.1 버전 이전 기록

기존 QRL의 일곱 파일이 1.0.0과 일치하는지 확인하고 백업한 후 QARL을 설치했다. `$qrl`은 `$qarl`로 연결된다. 두 이름 모두 별도의 작업공간에서 인식됐다. 사용자 수정이 있는 기존 스킬은 새 설치가 덮어쓰지 않는다.
