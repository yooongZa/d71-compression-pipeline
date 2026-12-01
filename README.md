# D71 경량화 파이프라인 실습

2026년 12월 1일 · AIFFEL 개인 미니프로젝트 · yooongZa



## 원본과 경량화 모델 비교

가중치 크기는 원본이 10 GiB, 경량화 모델이 4 GiB였다. 이번 기준은 원본의 45% 이하였으니 크기는 충분히 줄었다. 
| 케이스                  | ① 같은 조건·문항  | ② 요청 실패 0건 | ③ 정답 수 유지 | ④ 새로 틀린 문제 0개 | ⑤ 가중치 45% 이하 | ⑥ 한자 섞인 답 0% | ⑦ 첫 응답 2초 이하 | ⑧ 응답 간격 0.1초 이하 | 최종 결과     |
| -------------------- | ----------- | ---------- | --------- | ------------- | ------------ | ------------ | ------------ | --------------- | --------- |
| pass                 | ○           | ○          | ○ 6→6     | ○             | ○ 40%        | ○            | ○ 1.2초       | ○ 0.04초         | 통과        |
| same\_total\_flip    | ○           | ○          | ○ 6→6     | ✕ Q1          | ○ 40%        | ○            | ○ 1.2초       | ○ 0.04초         | ④에서 차단    |
| missing\_weight      | ○           | ○          | ○ 6→6     | ○             | ✕ 측정값 누락     | ○            | ○ 1.2초       | ○ 0.04초         | ⑤에서 차단    |
| different\_questions | ✕ 질문 묶음 불일치 | —          | —         | —             | —            | —            | —            | —               | ①에서 비교 중단 |
| slow                 | ○           | ○          | ○ 6→6     | ○             | ○ 40%        | ○            | ✕ 3.0초       | ○ 0.04초         | ⑦에서 차단    |
| next\_pass           | ○           | ○          | ○ 6→6     | ○             | ○ 40%        | ○            | ○ 1.2초       | ○ 0.04초         | 통과        |
[실행 결과](work_d71/observations.json)



![정상 버전 두 개가 통과하고 나머지 네 경우가 멈춘 화면](screenshots/01-gate.jpg)

원본이 맞힌 문제를 한 개까지 틀려도 되도록 기준을 바꿔 봤다. 같은 데이터로 다시 돌리니 이번에는 통과했다. 이때도 1번 답은 여전히 틀렸다. 사내 규정을 안내하는 모델이라면 일단 기존 기준을 유지하는 게 좋겠다. 1번이 어떤 질문인지 알아야 틀려도 괜찮은 답인지 판단할 수 있기 때문이다. [기준을 바꾼 결과](work_d71/policy_comparison.json)

## 이전 버전으로 되돌리기

v1을 승인한 다음 v2로 바꾸면 현재 버전 파일(`current.json`)에는 v2가, 이전 버전 파일(`previous.json`)에는 v1이 남는다. 그 상태에서 1번을 틀린 모델로 바꾸려고 했더니 현재 버전은 그대로 v2였다.

v2를 한 번 더 승인했을 때도 이전 버전은 v1로 남았다. 이전 버전 파일까지 v2로 덮어썼다면 v1으로 바로 돌아갈 수 없었을 것이다. 마지막으로 `rollback()`을 실행하고 파일을 다시 읽어 보니 처음 승인한 v1과 같았다. [복구 전후의 파일 내용](work_d71/rehearsal_evidence.json)

![교체에 실패한 뒤 v2가 유지되고 마지막에 v1으로 복구된 화면](screenshots/02-rollback.jpg)

| 이번 실행에서 한 일     | 현재 버전 | 직전 버전 | 확인한 동작                          |
| --------------- | ----- | ----- | ------------------------------- |
| 정상 후보 v1 승인     | v1    | 없음    | 첫 출시를 기록합니다.                    |
| 다음 정상 후보 v2 승인  | v2    | v1    | 현재 버전을 교체하기 전에 v1을 보관합니다.       |
| Q1을 틀린 후보 승인 시도 | v2    | v1    | 실패 이유를 기록하고 중단합니다.              |
| 같은 v2 재승인       | v2    | v1    | `changed=False`이며 직전 기록이 유지됩니다. |
| `rollback()` 실행 | v1    | v1    | 직전 기록을 현재 파일에 복사합니다.            |

‘45% 이하’에서 정확히 45%인 경우가 통과하는지 확인했다. 원본을 10 GiB로 두고 4.50 GiB와 4.51 GiB를 넣었다. 예상대로 4.50 GiB는 통과했고 4.51 GiB는 막혔다. 코드에서 `>`를 `>=`로 잘못 쓰면 첫 번째 경우에서 바로 알 수 있다.

수업에서 제공한 테스트 14개에 이 테스트를 더해 15개가 모두 통과했다.

![4.50 GiB와 4.51 GiB로 작성한 테스트와 15 passed 출력](screenshots/03-boundary.jpg)

같은 테스트 명령을 CI 설정에 넣고 로컬에서 다시 실행했다. 여기서도 15개가 통과했다. 이어서 `--check-only`로 정상 데이터를 검사했을 때는 `ok: true`가 나왔고 실패 이유는 비어 있었다. [로컬 CI 실행 기록](work_d71/ci_rehearsal.json)

![로컬에서 테스트와 정상 데이터 검사를 차례로 실행한 결과](screenshots/04-ci.jpg)

이번에 확인한 건 합성 데이터로 모델 교체 여부를 정하고 이전 버전 기록을 복구하는 데까지다. GPU 성능 측정, 원격 GitHub Actions 실행, 실제 서버 배포는 하지 않았다. 실제 배포 때는 모델 경로와 읽기 권한을 먼저 확인해야 한다. 복구 후에는 `/health` 응답과 로드된 모델 ID를 확인하고 예시 질문도 보내 봐야 한다.

## 실행 방법

Apple Silicon Mac에서 Docker(Linux ARM64), Python 3.12.16, JupyterLab 4.6.6을 사용했다. 노트북 파일은 `D71_Compression_Pipeline.ipynb`다. 저장된 데이터로 테스트만 다시 돌리려면 저장소 폴더에서 아래 명령을 실행하면 된다.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install 'pytest==9.2.0'
cd work_d71
python -m pytest -q test_contracts.py test_my_boundary.py
python release_cli.py --pair cases/pass/pair.json --rules rules.json --check-only
```

<details>
<summary>Docker에서 노트북 전체 실행하기</summary>

Docker를 켜고 저장소 폴더에서 실행한다. 첫 명령이 이 컴퓨터에서 사용할 접속 주소와 토큰을 만든다.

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

출력된 주소에서 노트북을 열고 `Kernel → Restart Kernel and Run All Cells`를 선택한다. 실습을 마치면 `local_d71` 폴더에서 `docker compose stop`으로 종료한다.

</details>
