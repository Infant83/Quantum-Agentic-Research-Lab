# Quantum Agentic Research Lab 1.3.0

2026-12-23 · 공개 설치와 선택적 수학 검증

- GitHub 로그인 없이 HTTPS로 복제한다. Codex 독립 스킬, Codex 플러그인, Claude 플러그인은 같은 스킬 원본을 참조한다. 같은 클라이언트에 중복 설치하지 않는다.
- 코드와 플러그인, 공통 스킬에 [MIT](LICENSE)를 적용한다. 예제와 논문은 [적용 범위](LICENSING.md)에서 제외한다.
- [공통 검증 지침](skills/paper-workflow/references/check-paper.md)은 핵심 결론에 수학적 보장이 필요한 경우와 명시적인 증명 요청을 구분해 다룬다. 증명기 실행과 근거 대조의 판정 기준은 그대로 유지한다.

2026-12-22 · Claude 플러그인

- 기존 네 스킬을 그대로 묶는 `.claude-plugin/plugin.json`과 마켓플레이스 `qarl-lab`을 추가했다. [설치 안내](INSTALL.md#claude-plugin)에 Claude Code 로컬 등록과 Claude 계정 추가 절차를 정리했다.
- `claude plugin validate`를 통과했다. 아이콘 없음 경고는 공개 디렉터리 제출에만 해당한다. 격리한 설정 폴더에서 로컬 마켓플레이스 등록·설치와 네 스킬 인식을 확인했다. Claude 앱의 마켓플레이스 추가와 새 대화의 스킬 호출은 확인 범위 밖이다.

2026-12-22 · Codex 플러그인 기여

- 기존 네 스킬을 그대로 묶는 루트 `plugin.json`, Codex 호환 매니페스트와 저장소용 로컬 마켓플레이스를 추가했다. 기존 Python 설치 방식도 유지한다.
- 독립된 임시 `CODEX_HOME`에서 CLI 등록·설치·활성 상태를 확인했다. 파일 설치 확인과 실제 대화의 스킬 인식은 구별한다. 데스크톱 UI, 새 대화의 카탈로그 인식과 공개 디렉터리 배포는 확인 범위 밖이다.
- 다음 유지 관리자는 [플러그인 설치 안내](INSTALL.md#codex-plugin-alternative)에 따라 기존 스킬과 중복되지 않는 설치 방식을 선택한다. 연구 예제와 설치 스킬의 내용은 변경하지 않았다.

2026-12-20 · 설치와 첫 사용

- [English](README.md)와 [한국어](README.ko.md)에서 설치, 연구 요청, 예제 순서로 소개한다. 예제 논문과 계산은 각 예제 폴더에서 관리한다.
- [설치 안내](INSTALL.md)에 에이전트가 실행할 명령과 결과 해석을 정리했다. 설치 후 파일 대조, 읽기 전용 검사, 재실행, 충돌 시 사용자 수정본 보존과 QRL 백업을 격리 환경에서 확인했다. 스킬 네 개의 내용은 1.2.0과 같다.

2026-12-20 · 작업공간 공통 설치본

- [퀄 발표 지침](skills/qarl/references/research-talks.md)과 [원고 검증기](skills/paper-workflow/references/check-paper.md)를 스킬에 포함했다. 설치한 네 스킬만으로 기존 프로젝트에서 사용할 수 있다. 별도 설치 폴더에서 원고 검증과 이전 증명 기록 재실행을 확인했다. 정수 명제를 실행할 때는 로컬 증명 도구가 필요하다.

2026-12-19 · QARL(퀄) 개인 연구 표준과 재현용 예제

- [연구 발표](docs/research-talks-ko.md)와 [논문 검증](docs/paper-verification-ko.md) 안내, `tools/review.py`를 저장소에 추가했다. [산술 부록](examples/elephant-check/paper.md)의 두 명제와 두 사례를 양쪽 증명기로 확인하고 같은 판본에서 재실행했다. 전제를 바꿔 생기는 반례와 불일치하는 증명 기록도 거부했다. 원래 논문의 기하학과 수치 오차는 형식 증명 범위 밖이다. 기존 릴리스와 설치되는 스킬은 유지했다.

- [코끼리를 냉장고에 넣는 법](examples/elephant/README.md)을 소개용 예제로 추가했다. 고정된 평면 윤곽의 배치와 회전에 관한 영문 2쪽이다. 별도 폴더에서 계산과 조판을 반복해 두 그림과 논문 PDF가 각각 일치했다. 기존 v1.1.0 배포물과 설치 스킬은 그대로다.
- [QARL](skills/qarl/SKILL.md)에서 기획, 집필, 형식 검증, 도판, 조판, 원고 검수를 선택한다. 호출명은 `$qarl`이다. 이전 `$qrl`과 집필 및 도판 스킬의 독립 호출을 유지한다.
- [가이드](docs/QARL-guide-ko.pdf) 9쪽과 [예제 노트](examples/article.pdf) 1쪽을 렌더링해 검수했다. 두 번의 로컬 빌드에서 영문 노트와 수치 도판이 각각 일치했다.
- 별도 폴더에서 설치·충돌 검사를 진행했다. 예제의 산술 명제 4개와 거짓 비교에 대한 거부를 Lean 4.20.0, Rocq 9.1.0 WebAssembly로 확인했다.
- [네트워크 설계 예제](examples/three-site/protocol.md)는 NOT_RUN이다. 세 가지 손상 조건과 두 전략의 설계, 인쇄용 도판 재현 범위만 확인했다.
- Google 공식 PaperOrchestra 실행, 장치 실험, 과학적 결과 검증이나 학술지 투고는 이 패키지의 실행 기록에 포함되지 않는다.
