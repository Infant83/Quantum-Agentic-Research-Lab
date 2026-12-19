# QRL 유지 관리

1. [연구 표준](../skills/qrl/references/standard.md)과 [설계서](../skills/qrl/assets/protocol.md)를 기준으로 변경 범위를 정한다. 1.0은 연구 기획부터 논문 조판까지 지원한다.
2. 저장소에서 `python3 -m unittest discover -s tests -v`와 `python3 tools/install.py --dest .build/test-user/skills`를 실행해 새 폴더에서 시험한다. 같은 대상에 `--check`로 설치를 대조한다.
3. [재현 절차](REPRODUCE.md)에 따라 예제와 가이드를 빌드한다. [한글 도판](../examples/three-site/README.md)의 텍스트, 흑백, 캡션을 따로 본다. 실험은 수행하지 않은 상태다. 형식 검증은 산술 예제에 한정했다.
4. 배포 전 [배포 목록](../publication/README.md)을 검토한다. 설치 파일의 내용이 달라졌으면 기존 수정 사항을 대조하고 보존한다. 새 논문의 원본과 결과는 해당 연구 폴더에서 관리한다.
