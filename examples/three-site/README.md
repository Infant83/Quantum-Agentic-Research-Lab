# QARL로 연구 계획과 첫 그림을 만드는 예제

[연구 계획](protocol.md) · [그림 1](fig1.pdf) · [캡션](caption.md) · [편집 원본](../../skills/qarl/assets/network-ko.tex)

계획 상태는 **NOT_RUN**이다. 이 예제는 세 지점에서 결합의 위치를 바꾸었을 때 무엇을 비교할지 보여 준다. 그림의 굵은 선은 개입 위치를 나타낸다. 개입이 더 좋은 결과를 냈다는 뜻으로 읽을 수 없다.

재현에는 XeLaTeX, standalone, TikZ, koTeX, UnDotum.ttf와 Python 3.9 이상, Poppler가 필요하다. 저장소 루트에서 다음 명령을 실행한다.

```sh
(
  set -eu
  root="$PWD"
  mkdir -p .build
  out="$(mktemp -d .build/three-site.XXXXXX)"
  cp skills/qarl/assets/network-ko.tex "$out/fig1.tex"
  cp examples/three-site/check_design.py "$out/"
  cd "$out"
  xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error fig1.tex
  python3 "$root/skills/paper-figures/scripts/proof.py" fig1.pdf --width-mm 160 --vector-only --out proof
  python3 check_design.py
)
```

`check_design.py`는 계획한 조건 수, 추가한 결합 세기, 생성한 그림과 교정본의 해시 및 출력 폭을 확인한다. 동역학은 계산하지 않는다. 글꼴과 빌드 시각에 따라 새 PDF의 해시는 달라질 수 있다. 160 mm 크기의 컬러·흑백 이미지에서 파선, 선 굵기, 입력 및 판독 기호, 캡션의 결합 위치를 직접 대조한다.
