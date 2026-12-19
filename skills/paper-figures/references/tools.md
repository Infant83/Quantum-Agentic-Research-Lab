# 복사해서 쓰는 도판 예제와 PDF 검수

아래 셸의 변수 S는 설치된 paper-figures 스킬의 실제 경로로 맞춘다. 새 작업 폴더에서 실행한다. 예제 도구는 기존 출력 폴더를 덮어쓰지 않는다.

~~~sh
S="${CODEX_HOME:-$HOME/.codex}/skills/paper-figures"
python3 "$S/assets/paired.py" --demo --out paired-example
python3 "$S/scripts/proof.py" paired-example/paired.pdf --out paired-proof --width-mm 160 --vector-only
~~~

## 수치 그래프

Python 3.9 이상과 Matplotlib 3.7 이상이 필요하다. 프로젝트 환경에 라이브러리가 없으면 지원되는 독립 환경을 활용한다. 예를 들어 uv가 설치된 환경에서 다음 명령을 쓸 수 있다.

~~~sh
uv run --no-project --with 'matplotlib>=3.7,<4' python "$S/assets/paired.py" --demo --out isolated-example
~~~

[paired.py](../assets/paired.py)의 합성 예제에는 표식이 들어간다. 실자료의 경우 독립 표본 한 개당 한 행이며 열 이름이 unit,before,after인 CSV를 받는다. unit은 고유한 표본 키다. --unit은 측정 단위다. 결측, 중복 키와 무한값은 계산 전에 해결한다. 명령을 그대로 쓰려면 두 값이 같은 척도여야 한다.

~~~sh
python3 "$S/assets/paired.py" --input pairs.csv --unit ms --out paired-result
~~~

왼쪽은 전후 점수와 동일값 선이고 동좌표의 기호 면적은 건수에 비례한다. 오른쪽은 표본별 사후 값에서 사전 값을 뺀 관측 차이의 도수다. 관측 분포는 평균의 불확실성과 다르다. 같은 개체의 반복을 독립 표본처럼 입력하지 않는다. checks.json에 입력 해시, 표본 수, 서로 다른 좌표 수, 도수와 경계, 평균 차이가 남는다. 범위가 35 이하인 정수 차이는 각각의 도수로 표시한다. 연속형 자료는 구간을 나누므로 구간과 동점 수를 따로 확인한다. 변수가 다르면 프로젝트에 코드를 복사해 축, 추정량, 캡션과 검산을 함께 바꾼다. 예제의 STIX는 영문 수식용이므로 한글 축에는 설치된 한글 글꼴을 지정하고 실제 글리프를 검수한다.

## 조건별 통과 건수

[모듈 counts.py](../assets/counts.py)의 draw_counts 함수에 두 개의 행렬을 준다. 첫째는 통과 건수, 둘째는 해당 평가 대상 건수다. 행은 아래에서 위로, 열은 왼쪽에서 오른쪽으로 증가한다. 색은 분모 크기를 표시하며 개별 건수는 셀 안에 남는다. 분모 0은 대시, 두 값 모두 결측이면 NA, 실패가 관측됐으면 0/n이다. 이 규칙과 조건별 표본 중복을 캡션에 명시한다. 원자료를 집계할 때는 분모의 정의와 독립 표본 수를 먼저 검산한다.

~~~sh
python3 "$S/assets/counts.py" --demo --out count-example
python3 "$S/scripts/proof.py" count-example/counts.pdf --out count-proof --width-mm 85 --vector-only
~~~

## 구조도와 시간 파형

[apparatus.tex](../assets/apparatus.tex)는 세 지점의 결합과 순차 제어를 나타내는 설명용 TikZ 원본이다. 사각 펄스와 우물의 모양은 예시다. 데이터에 적용할 때 원고의 실제 위상, 활성 구간, 단위와 공통 시간축을 맞춘다. pdflatex, standalone, TikZ가 필요하다.

~~~sh
mkdir -p schematic-example
pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=schematic-example "$S/assets/apparatus.tex"
python3 "$S/scripts/proof.py" schematic-example/apparatus.pdf --out schematic-proof --width-mm 160 --vector-only
~~~

## 인쇄용 PDF 확인

[proof.py](../scripts/proof.py)는 Python 표준 라이브러리와 Poppler의 pdfinfo, pdftoppm, pdffonts, pdfimages를 쓴다. 경로가 다르면 --poppler-bin으로 네 실행 파일이 있는 폴더를 지정한다. --page는 1부터 시작한다. --width-mm는 선택한 PDF 페이지 전체를 몇 mm로 놓을지 지정한다. 본문 PDF를 검수할 때는 페이지 원래 폭을 유지하고, 개별 도판에 대해서만 해당 삽입 폭을 적용한다.

~~~sh
python3 "$S/scripts/proof.py" manuscript.pdf --page 4 --dpi 200 --out page-4-proof
~~~

출력 폴더의 color.png, gray.png를 모두 열어 본다. proof.json에는 원본 해시, 페이지 크기, 삽입 배율, 글꼴, 이미지 객체 수와 경고가 남는다. 최종 글자 크기는 원본 pt에 삽입 배율을 곱해 판단한다. 종료 코드 0은 구조상 경고가 없다는 뜻이다. 1이면 출력 기록 또는 오류를 확인하고 2이면 입력이나 실행 환경을 확인한다. Type 3, 미내장 글꼴, 글꼴 없는 도판은 별도 점검한다. --vector-only는 이미지 객체가 있을 때 추가로 경고한다. 현미경 사진처럼 래스터가 필요한 자료에는 이 옵션을 생략하고 유효 해상도와 스케일 바를 점검한다. 스크립트는 판독성, 과학적 타당성이나 투고 승인을 판정하지 않는다.
