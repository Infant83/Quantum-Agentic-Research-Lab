# QARL 논문 조판과 인쇄 교정

**판형을 정한 뒤 그림과 수식을 그 폭에 맞춘다.** 목표 저널이 지정한 클래스, 엔진, 참고문헌 양식, 분량과 익명 심사 규정을 먼저 확인한다. 기존 원고의 빌드 방법과 저널 지침이 맞으면 그대로 쓴다. [영문 한 쪽 예제](../assets/article.tex)는 A4 단일 열에서 식과 그림을 연결하는 연습용이다.

[보충자료와 교차참조](../../paper-workflow/references/supporting-material.md)는 독자가 열 판본에서 점검한다. 통합 읽기본에서는 링크가 가리키는 절을 직접 열고, 별도 제출본에서는 통합본 없이도 표기한 문헌 번호와 절·표 번호로 찾을 수 있는지 확인한다.

## 원고에 도판을 넣을 때

1. **본문에서 독자의 질문을 먼저 쓴다.** 그림을 처음 언급하는 문장에 비교 대상과 확인할 차이를 명시한다. 캡션에는 분모, 축과 단위, 기호, 오차막대의 정의, 예외 조건을 필요한 만큼 적는다.
2. **열 너비를 확인한다.** 단일 열 그림은 현재 환경의 `\linewidth`, 두 열을 가로지르는 그림은 저널이 허용하는 `figure*`의 본문 폭을 사용한다. 이 예제는 도판과 본문이 모두 152 mm다. 폭 85 mm로 줄이면 9 pt 글자가 약 5 pt가 된다. 좁은 열에서는 그림 생성 코드에서 크기와 배치를 다시 정한다.
3. **번호는 조판기에 맡긴다.** 그림은 `\caption` 다음에 `\label{fig:examples}`를 두고 본문에서 `Figure~\ref{fig:examples}`로 부른다. 수식에는 `\label{eq:overlap}`과 `\eqref{eq:overlap}`을 쓴다. 실제 논문의 문헌은 원문과 대조한 항목을 `\cite`로 연결하고 저널이 요구하는 BibTeX 또는 Biber를 실행한다. 이 수학 예제에는 문헌 인용이 없다.
4. **변환한 원고를 따로 대조한다.** 원고의 기호, 조건, 반올림, 그림 번호, 보충자료 링크를 조판본에서 다시 읽는다. 한글 원고는 한글 글꼴과 필요한 엔진을 먼저 확인한다. 예제의 영문 pdfLaTeX 설정을 그대로 적용하면 한글이 깨질 수 있다.

## 한글이 들어간 네트워크 그림

[세 지점 결합 모형](../assets/network-ko.tex)은 XeLaTeX, koTeX, UnDotum.ttf를 쓴다. 새 폴더로 복사해 `xelatex -no-shell-escape -halt-on-error network-ko.tex`로 만든다. 글꼴이 없으면 해당 환경의 한글 글꼴로 바꾸고 기호와 글자 겹침을 다시 본다. 160 mm 폭의 모식도이므로 아래 도판 검사에서 너비를 160으로 바꾼다. 선의 굵기, 파선과 연결 위치가 흑백에서도 구별되는지 확인한다.

## 새 폴더에서 예제 재현

Python 3.9 이상과 Matplotlib 3.7 이상, pdfLaTeX가 포함된 TeX Live, Poppler가 필요하다. 사용자 스킬 세 개가 나란히 설치된 환경을 가정한다. 아래 명령은 현재 위치에 새로 만드는 `qarl-proof` 안에서만 빌드한다. 같은 이름의 폴더가 이미 있으면 중지한다.

~~~sh
(
  set -eu
  S="${CODEX_HOME:-$HOME/.codex}/skills"
  mkdir qarl-proof
  cp -R "$S/paper-workflow/assets/demo" qarl-proof/study
  cp "$S/qarl/assets/article.tex" qarl-proof/study/
  cd qarl-proof/study
  python3 plot.py
  python3 "$S/paper-workflow/scripts/packet.py" . --seal ../claims.json
  pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error article.tex
  pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error article.tex
  python3 "$S/paper-workflow/scripts/packet.py" . --verify ../claims.json
  python3 "$S/paper-figures/scripts/proof.py" joint.pdf --width-mm 152 --vector-only --out ../figure
  python3 "$S/paper-figures/scripts/proof.py" article.pdf --page 1 --vector-only --out ../page
)
~~~

Matplotlib이 없고 uv를 쓸 수 있다면 위의 `python3 plot.py` 한 줄을 `uv run --no-project --with 'matplotlib>=3.7,<4' python plot.py`로 바꾼다. 예제 외의 실측 사진에는 원본 해상도와 스케일 바를 확인하고 `--vector-only`를 생략한다.

## 교정 결과 확인

- **수치와 근거** — `study/article.pdf`의 식 (1)을 같은 표본 10개라는 전제와 대조한다. 그림 1에서 A, B, 동시 통과 수의 순서로 I은 (9, 8, 7), II는 (9, 8, 8), III은 (9, 7, 6)이다. III은 B의 전제를 벗어난다. 구성한 수치를 연구 결과로 옮기지 않는다.
- **판독성** — `figure`와 `page`에 있는 `color.png`, `gray.png`를 각각 연다. 실제 삽입 크기에서 잘림, 범례·기호의 겹침, 캡션 위치를 확인한다. 전체 페이지에는 원래 용지 폭을 유지한다. 여러 쪽이면 각 쪽에 별도 출력 폴더를 쓴다.
- **조판 기록** — 최종 `article.log`의 미해결 인용·참조, 글꼴 대체, 빠진 문자, 넘친 상자와 `proof.json`의 글꼴 내장 여부를 검토한다. 수정한 경우 다시 컴파일하고 새 교정본을 만든다.
- **범위** — `claims.json`은 예제 초안과 명시된 근거 파일을 기록한다. 추가한 `article.tex`와 `article.pdf`는 예제 원장에 포함되지 않는다. 실제 논문에는 최종 소스, 도판, 문헌, PDF의 판본과 해시를 함께 남긴다. 수학적 증명은 [별도 검증 절차](../../paper-workflow/references/formal.md)를 따른다.
