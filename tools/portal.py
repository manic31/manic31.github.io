"""공공데이터포털(apis.data.go.kr) 호출 공통 부분. fetch_tide.py·fetch_weather.py가 같이 쓴다.

GitHub가 그때그때 빌려주는 컴퓨터 중 일부는 포털에 아예 연결되지 않는다(2026-12 실행 기록으로 확인).
그 컴퓨터에서는 아무리 기다려도 안 되므로 빨리 멈추고 종료 코드 75로 알린다.
그러면 워크플로(.github/workflows/update-data.yml)가 새 컴퓨터에서 다시 시도한다.
"""
import json
import time
import urllib.error
import urllib.request

TIMEOUT = 15          # 요청 하나를 기다리는 초
TRIES = 2             # 요청 하나당 시도 횟수
PAUSE = 2             # 다시 시도하기 전 쉬는 초
GIVE_UP_AFTER = 2     # 한 번도 성공 못 하고 이만큼 연결에 실패하면 멈춘다
STOP_AFTER = 5        # 받다가 이만큼 연달아 연결에 실패하면 나머지는 기존 자료로 채운다
EXIT_UNREACHABLE = 75


class Unreachable(RuntimeError):
    """연결 실패·시간 초과·서버 오류(5xx). 다른 컴퓨터에서는 될 수 있다."""


def get_json(url, label):
    for attempt in range(TRIES):
        try:
            with urllib.request.urlopen(url, timeout=TIMEOUT) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            kind, err = (Unreachable if e.code >= 500 else RuntimeError), e
        except OSError as e:      # 시간 초과·연결 끊김
            kind, err = Unreachable, e
        except Exception as e:    # 키 오류 등은 JSON이 아닌 답으로 온다
            kind, err = RuntimeError, e
        if attempt < TRIES - 1:
            time.sleep(PAUSE)
    raise kind(f"{label}: {err}")
