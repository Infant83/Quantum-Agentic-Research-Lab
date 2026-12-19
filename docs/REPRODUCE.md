# 예제 재현과 검증 범위

저장소 루트에서 실행한다. 설치 단계는 Python 3.9 이상과 표준 라이브러리만 사용한다. 중복 설치, 읽기 전용 검사, 충돌 시 기존 파일 보존, 심볼릭 링크 거부는 `python3 -m unittest discover -s tests -v`로 확인한다.

## 코끼리 논문

[필요 패키지와 검증 범위](../examples/elephant/README.md)를 확인한다. 매번 새 출력 폴더를 지정한다.

```sh
python3 skills/paper-workflow/scripts/packet.py examples/elephant --verify examples/elephant/claims.json
uv run --no-project --with 'matplotlib>=3.7,<4' python examples/elephant/reproduce.py --out .build/elephant-01
```

## 한글 가이드와 조판 예제

```sh
python3 tools/rehearse.py --out .build/edition1 --guide
```

- 영어 예제에는 Matplotlib 3.7 이상, TeX Live의 pdfLaTeX, lmodern, amsmath, graphicx, geometry, microtype, caption 및 Poppler의 pdfinfo, pdffonts, pdfimages, pdftoppm이 필요하다. 한글 가이드에는 Pandoc, XeLaTeX, koTeX, TikZ, standalone, UnBatang·UnDotum과 Latin Modern 글꼴도 필요하다.
- Python에 Matplotlib이 없고 uv가 있다면 `uv run --no-project --with 'matplotlib>=3.7,<4' python tools/rehearse.py --out .build/edition2 --guide`로 실행할 수 있다. 의존성 설치에는 네트워크가 필요할 수 있다.
- `study/`에는 작업 복사본과 [영문 조판 예제](../examples/article.pdf)가 생성된다. `claims.json`은 두 주장과 아홉 파일의 연결 및 해시를 확인한다. 조판 원본과 최종 PDF는 작업 복사본의 원장에 추가한다. 원고의 의미가 근거와 일치하는지는 직접 검수한다.
- `figure/`와 `article/`에서 각각 color.png와 gray.png를 연다. 그림은 폭 152 mm, 원고는 A4 한 쪽이다. 그림의 세 묶음을 CSV와 대조하고 식 (1), 그림 1과 캡션의 위치를 확인한다.
- `QARL-guide-ko.pdf`는 [QARL 전용 원고](guide-ko.md)와 [집필 가이드](../skills/paper-workflow/references/handbook.md)를 결합한 9쪽짜리 교재다. 한글 네트워크 도판과 결합 모형은 TikZ로, 막대그림은 Matplotlib으로 다시 만든다. 각 쪽을 실제로 열어 본다.
- 구조 검사에서 경고가 있으면 작업 폴더의 로그를 먼저 읽는다. 소스와 도구 버전을 함께 기록한다. 글꼴·빌드 시간·백엔드에 따라 PDF의 바이트는 달라질 수 있다.

## 원고와 정수 명제 재검증

[원고 검증 절차](paper-verification-ko.md)의 세 명령은 저장소의 `tools/review.py`를 쓴다. 본문과 근거만 대조할 때는 Python 3.9 이상이면 된다. 두 증명기를 실행하려면 다음 환경을 준비한다.

- `LEAN_BIN`에 Lean 4 실행 파일의 절대 경로를 설정한다. Elan을 쓰면 선택한 도구 모음에서 `export LEAN_BIN="$(elan which lean)"`으로 실제 실행 파일을 지정한다. 검사 중에는 임시 홈 폴더를 쓴다.
- `node`를 PATH에 두고 `ROCQ_VSIX`에 [coq-lsp 0.2.4 VSIX](https://open-vsx.org/api/ejgallego/coq-lsp/0.2.4/file/ejgallego.coq-lsp-0.2.4.vsix)의 로컬 파일 경로를 설정해 내보낸다. 포함된 Rocq 9.1.0 WebAssembly를 사용한다. 실행기는 자동 다운로드하지 않으며 SHA-256이 `39f682b7ba292509969e5327ff5a053b1f68266784c7c7e33a56e1c638618773`인 배포본만 받는다.
- Lean 4.20.0과 Node.js 22.14.0으로 확인했다. 진단 형식, 도구 또는 입력이 바뀌면 판본 일치 검사가 실패할 수 있다. 실패 기록을 보존하고 판본 차이를 조사한다. 테스트 모음은 입력과 진단 판정 로직을 확인한다. 실제 증명은 별도로 실행한다.

## 기존 네 명제 실습

[형식화 지침](../skills/paper-workflow/references/formal.md)을 따른다. 예제 전용 검사기는 로컬의 Lean, Node.js와 지정 버전의 coq-lsp VSIX가 필요하다. 환경변수에는 이 환경에 실제 존재하는 실행 파일과 VSIX의 경로를 지정한다.

```sh
python3 skills/paper-workflow/scripts/check_demo.py \
    --lean "$LEAN_BIN" --rocq-vsix "$ROCQ_VSIX" --out example-proof-local.json
```

[예제 실행 기록](../examples/example-proof.json)에는 Lean 4.20.0, Rocq 9.1.0 WebAssembly, Node.js 22.14.0의 출력과 입력 해시가 있다. 두 도구에서 동일한 네 명제를 확인하고, 8이 7 이하라는 거짓 비교를 넣은 사본을 거부하는지 검사했다. 두 증명기에 공통으로 들어간 전제가 적절한지, 표가 정확히 만들어졌는지, 새 연구에 적용할 수 있는지는 별도 검토한다. 함께 제공한 [네트워크 설계 예제](../examples/three-site/README.md)는 시뮬레이션하지 않았다.
