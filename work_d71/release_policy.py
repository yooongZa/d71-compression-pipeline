from lesson_io import finite_number
from result_checks import compare_results


def measurement(report, section, key):
    values = report.get(section)
    if isinstance(values, dict):
        return values.get(key)
    return None


def evaluate_gate(base, candidate, rules):
    result = compare_results(base, candidate)
    if not result['comparable']:
        return {'ok': False, 'reasons': result['reasons']}

    reasons = []
    for name, report in [('원본', base), ('후보', candidate)]:
        failed = report.get('요청 실패')
        if not finite_number(failed) or failed != 0:
            reasons.append(f'{name} 요청 실패 건수를 확인하세요: {failed}')

    drop = result['base_correct'] - result['candidate_correct']
    if drop > rules['max_correct_drop']:
        reasons.append(f'정답이 {drop}개 줄었습니다.')
    if len(result['flips']) > rules['max_flips']:
        reasons.append('맞음 → 틀림: ' + ', '.join(result['flips']))

    old_weight = measurement(base, 'startup', 'weights_gib')
    new_weight = measurement(candidate, 'startup', 'weights_gib')
    if not finite_number(old_weight) or old_weight <= 0:
        reasons.append('원본 가중치 크기가 없거나 잘못됐습니다.')
    elif not finite_number(new_weight) or new_weight <= 0:
        reasons.append('후보 가중치 크기가 없거나 잘못됐습니다.')
    elif new_weight / old_weight > rules['max_weight_ratio']:
        reasons.append(f'후보 가중치 비율 초과: {new_weight / old_weight:.1%}')

    cjk = measurement(candidate, 'output', '한자 섞인 답 비율')
    if not finite_number(cjk) or not 0 <= cjk <= rules['max_cjk']:
        reasons.append(f'한자가 섞인 답의 비율을 확인하세요: {cjk}')

    # 같은 동시 요청 수에서 실패 건수와 두 시간 기준을 모두 확인합니다.
    timings = candidate.get('curve')
    time_ok = False
    if isinstance(timings, list):
        for row in timings:
            if not isinstance(row, dict):
                continue
            failed = row.get('실패')
            first = row.get('ttft_p99')
            gap = row.get('chunk_gap_p99')
            if not all(finite_number(value) for value in (failed, first, gap)):
                continue
            if failed == 0 and 0 <= first <= rules['slo_ttft'] and 0 <= gap <= rules['slo_itl']:
                time_ok = True
                break
    if not time_ok:
        reasons.append('실패 건수와 응답 시간 기준을 모두 만족한 운용 조건이 없습니다.')

    return {'ok': not reasons, 'reasons': reasons}
