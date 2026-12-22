# 코끼리를 냉장고에 넣는 법 · LinkedIn 소개 기획안

2026-12-19 · 기획 단계 · 게시물과 캐러셀 제작 전

[영문 논문](../examples/elephant/elephant.pdf) · [한글 해설](../examples/elephant/README.md) · [계산 결과](../examples/elephant/results.txt)

## 이야기의 출발점

“냉장고 문을 연다. 코끼리를 넣는다. 문을 닫는다.” 물리학자가 두 번째 단계에 의문을 품었다고 가정한다. 첫 그림으로 호기심을 끌고, 독자가 직접 판정해 본 뒤에 퀄이 그 답을 어떻게 검토했는지 보여 준다.

영문 제목 후보는 *Can You Fit an Elephant into a Refrigerator?* 부제 후보는 *An Unnecessarily Rigorous Investigation*.

## 영문 PDF 캐러셀 7장 구성

| 장 | 제목 후보 | 그림과 전달할 내용 |
|---|---|---|
| 1 | Can You Fit an Elephant into a Refrigerator? | [그림 1](../examples/elephant/fridges.png)의 왼쪽 냉장고로 시작한다. 코끝이 살짝 나와 있다. |
| 2 | The Three-Step Solution | 세 단계 중 두 번째를 강조한다. 인쇄 설정으로 해결하지 못하도록 그림의 크기를 고정한다. |
| 3 | Enter von Neumann | 다이슨이 회고한 농담과 Mayer 등의 푸리에 윤곽을 소개한다. 복소수 네 개에 실수 계수 여덟 개가 들어 있다. |
| 4 | The Model Fits. The Elephant Doesn't. | 한 변이 150인 정사각형에 표본점 11개는 들어간다. 연속 윤곽의 폭은 약 154.52다. |
| 5 | The Magic Angle | 같은 코끼리를 약 6.521도 기울이면 필요한 길이가 약 146.43으로 줄어든다. |
| 6 | One More Problem… | [그림 2](../examples/elephant/turn.pdf)로 반 바퀴 회전에 약 171.69가 필요한 이유를 설명한다. 넣기 전에 코끼리에게 어느 쪽을 보고 싶은지 물어본다. |
| 7 | Meet QARL | 문헌의 계수표에서 출발해 [계산](../examples/elephant/clearance.py), 독립 검산, [도판](../examples/elephant/figures.py), [원고](../examples/elephant/elephant.tex)와 [주장별 근거](../examples/elephant/links.json)를 연결한 과정을 보여 준다. |

## 공유 범위와 후속 주제

- 공유 후보는 직접 만든 그림과 논문이다. 평면 모형을 다루는 PRL 형식의 교육용 예제임을 밝히고 AI 에이전트가 맡은 작업과 검증 범위를 설명한다.
- 향후 공유할 때는 [공개 교육용 예제](../examples/elephant/README.md)의 판본과 링크를 확인한다. 별도 연구 원고와 저자 정보는 공개 범위를 따로 정한다.
- 후속 시리즈 *The Elephant Papers* 후보로 퀄의 집필 과정, 양자·고전 계산 비교 설계, 재료 탐색 연구로의 확장을 검토한다. 이번 예제의 계산은 고전 컴퓨터에서 수행했다.
