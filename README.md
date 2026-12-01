# D71 경량화 파이프라인 수행 기록

2026년 12월 1일 · AIFFEL 개인 미니프로젝트 · 작성자 [yooongZa](https://github.com/yooongZa) · [제출용 저장소](https://github.com/yooongZa/d71-compression-pipeline)

원본과 후보가 모두 8문제 중 6개를 맞혀도 후보가 기존에 맞히던 질문을 놓칠 수 있다. 이번 실습에서는 두 보고서의 문항별 정오를 비교하고, 기준을 통과해 승인을 받은 후보만 현재 버전으로 기록했다. 여섯 합성 사례 가운데 두 개가 기본 기준을 통과했다. 테스트 15개와 로컬 CI 검사 두 단계도 통과했다. [출력을 저장한 노트북](D71_Compression_Pipeline.ipynb)

## 이전 수업에서 가져온 코드

| 구현한 함수 | 참고한 코드 | 이번 실습에서 바꾼 부분 |
|---|---|---|
| `compare_results()` | D66 Step 2 `count_flips()`, D69 1절 문항별 채점 | 두 보고서의 측정 조건과 문항 ID를 먼저 확인했다. 같은 문항에서 원본만 맞힌 경우 그 ID를 남겼다. |
| `evaluate_gate()` | D68 1.1절 `decide_promotion()`과 `gate()` | 비교할 수 없는 이유를 먼저 반환했다. 비교 가능한 후보는 정답, 요청 실패, 가중치, 한자 혼입률, 응답 시간을 검사하고 실패 이유를 모았다. |
| `release()`와 `rollback()` | D66 Step 4 중복 기록 방지·Step 6 버전 복구, D68 3.3절 실패 이후 처리 | 승인된 버전을 `current.json`에, 직전 버전을 `previous.json`에 보관했다. 이미 승인한 출시 ID는 재기록하지 않고, 복구 시 직전 기록을 현재 파일로 복사했다. |

## 여섯 후보의 판정

기본 기준은 정답 감소 0개, 맞음→틀림 0개, 후보 가중치 비율 45% 이하, 한자가 섞인 답 0%다. 원본과 후보 모두 요청 실패가 0건이어야 한다. 후보의 운용 조건 중 적어도 한 곳에서 실패 0건, 첫 응답 p99(99백분위수) 2초 이하, 응답 조각 간격 p99 0.1초 이하를 동시에 만족해야 한다. [검사 기준](work_d71/rules.json)

| 사례 | 기대 판정 | 실제 판정과 이유 |
|---|---|---|
| `pass` | 통과 | 양쪽 모두 같은 6개 문항을 맞혔다. 후보 가중치는 원본 10 GiB의 40%인 4 GiB였다. |
| `same_total_flip` | 차단 | 둘 다 6/8이지만 후보는 원본이 맞힌 Q1을 틀렸다. 새로 맞힌 Q7이 총점 차이를 상쇄했다. |
| `missing_weight` | 차단 | 후보의 가중치 측정값이 없어 비율을 계산할 수 없었다. 빈 값을 0으로 채우고 상한만 검사하면 측정하지 않은 후보가 통과할 수 있다. |
| `different_questions` | 비교 불가·차단 | 질문 묶음의 식별값이 달랐다. 정답 수와 바뀐 문항은 `null`로 기록했다. |
| `slow` | 차단 | 유일한 운용 조건에서 첫 응답 p99가 3초로 기준인 2초를 넘었다. |
| `next_pass` | 통과 | 두 번째 정상 후보인 v2도 같은 품질·가중치·응답 시간 기준을 충족했다. |

아래는 노트북의 `In [12]`에서 여섯 사례를 실행한 화면이다. 각 줄의 `gate.ok`와 `reasons`에서 판정과 이유를 확인할 수 있다. [실제 판정 파일](work_d71/observations.json)

![여섯 사례의 출시 판정과 Q1·가중치 누락·질문 불일치·응답 지연 차단 이유](screenshots/01-gate.jpg)

## 실패와 중복 승인 뒤의 버전 복구

v1을 먼저 승인한 뒤 v2로 바꿨다. 이어 Q1을 틀린 후보를 넣었을 때 현재 기록이 v2로 유지되는지 파일을 다시 읽어 비교했다. 같은 v2를 재승인하고 복구하는 순서까지 확인했다. [단계별 파일 기록](work_d71/rehearsal_evidence.json)

| 작업 | 현재 기록 | 직전 기록 |
|---|---|---|
| v1 승인 | v1 | 없음 |
| v2 승인 | v2 | v1 |
| Q1을 틀린 후보 시도 | v2 | v1 |
| 같은 v2 재승인 | v2 | v1 |
| 직전 기록으로 복구 | v1 | v1 |

`In [14]`의 세 비교 결과는 모두 `True`다. 같은 후보를 재승인했을 때도 직전 기록에 v1이 남아 있어 첫 승인 버전으로 돌아갈 수 있었다.

![실패 전후 현재 기록, 중복 승인 뒤 직전 기록, 복구된 첫 버전을 대조한 결과](screenshots/02-rollback.jpg)

## 직접 추가한 경계 테스트와 로컬 CI

가중치 기준은 ‘45% 이하’이므로 정확히 45%인 후보도 통과해야 한다. 원본을 10 GiB로 두고 후보를 4.50 GiB와 4.51 GiB로 바꿨다. 4.50 GiB는 통과하고 4.51 GiB는 차단됐다. 이 테스트는 정확히 45%인 경우까지 차단하는 비교 연산자 오류를 잡는다. [경계 테스트 코드](work_d71/test_my_boundary.py)

`In [17]`에서 공개 검사 14건과 직접 작성한 테스트 1건이 모두 통과했다. 두 경계값은 테스트 함수 한 개 안에서 검사한다. [테스트 출력](work_d71/ci_test.log) · [검사한 파일과 실행 명령](work_d71/test_status.json)

![4.50 GiB와 4.51 GiB 경계 테스트 및 pytest 15개 통과](screenshots/03-boundary.jpg)

`In [18]`에서는 같은 테스트 명령을 다시 실행하고, 저장된 정상 후보에 `--check-only`를 적용했다. 두 단계의 종료 코드는 모두 0이었다. 정상 후보의 판정은 `ok: true`, 실패 이유는 빈 목록이었다. [로컬 CI 실행 기록](work_d71/ci_rehearsal.json) · [검사 명령을 담은 워크플로](work_d71/.github/workflows/release.yml)

![로컬 CI에서 테스트와 저장된 정상 후보 검사에 성공한 결과](screenshots/04-ci.jpg)

## 기준을 바꿨을 때의 판단

같은 `same_total_flip` 자료에 맞음→틀림 허용치를 0개에서 1개로 바꾸자 차단됐던 후보가 통과했다. 두 번 모두 Q1은 오답이고 Q7은 정답이었다. 달라진 것은 허용하는 오류 수다. [같은 자료에 두 기준을 적용한 결과](work_d71/policy_comparison.json)

이 초안에서는 규정 안내 업무에 맞음→틀림 0개 유지를 제안한다. 1개를 허용하면 더 작은 후보를 채택할 기회가 늘지만, 기존에 정확했던 안내 한 건이 잘못될 수 있다. 합성 자료에는 Q1의 질문 본문이 없어 그 영향을 판단하기 어렵다. 실제 도입이라면 Q1의 내용과 잘못 안내했을 때의 영향을 검토한 뒤 예외를 결정하겠다.

## 배포 준비와 검증 범위

확인한 범위는 합성 평가 자료를 사용한 CPU 출시 판정, 로컬 CI 명령, 파일로 기록한 버전의 복구다. 운영 배포 전에는 검증한 이미지와 모델 경로를 확인하고 서버 계정에 모델 읽기 권한을 부여한다. 모델을 복구한 뒤에는 `/health`, 로드된 모델 ID, 예시 질문의 실제 응답을 확인한다. 운영 주소·이미지와 모델 경로는 미확인이다. 실제 모델 품질·GPU 성능 측정, 원격 GitHub Actions 실행, 운영 서버 배포는 미수행이다. [배포 명세](work_d71/onprem_deployment.json)

## 재현 방법

실행 환경은 Apple Silicon Mac의 Docker, Linux ARM64 CPU, Python 3.12.16, JupyterLab 4.6.6, pytest 9.2.0, PyYAML 6.0.4다.

### 저장된 입력으로 검사하기

저장소 루트에서 Python 3.12 가상환경을 만든 뒤 아래 명령을 실행한다.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install 'pytest==9.2.0'
cd work_d71
python -m pytest -q test_contracts.py test_my_boundary.py
python release_cli.py --pair cases/pass/pair.json --rules rules.json --check-only
```

### Apple Silicon에서 노트북 전체 실행하기

Docker를 켜고 저장소 루트에서 아래 명령을 실행한다. 첫 명령은 노트북의 환경 준비 셀을 실행해 로컬 접속 토큰을 만들고 접속 주소를 출력한다.

```sh
python3 - <<'PY'
import json
from pathlib import Path
notebook = json.loads(Path('D71_Compression_Pipeline.ipynb').read_text())
cell = next(c for c in notebook['cells'] if c['metadata'].get('lesson_role') == 'docker_bootstrap')
exec(''.join(cell['source']))
PY
cd local_d71
docker build --platform linux/arm64 -t course-d71-notebook:arm64 .
docker compose up --no-build -d --wait
```

출력된 주소로 JupyterLab을 열고 `Kernel → Restart Kernel and Run All Cells`를 선택한다. 20개 셀의 실행이 끝나면 `In [12]`의 사례별 판정, `In [14]`의 복구 결과, `In [17]`과 `In [18]`의 검사 결과, `In [20]`의 기준 변경 결과를 확인할 수 있다. 실습 종료 시 `local_d71`에서 `docker compose stop`을 실행한다.
