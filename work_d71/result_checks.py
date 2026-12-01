def compare_results(base, candidate):
    reasons = []
    required = ['mode', 'question_hash', 'questions', 'levels', 'output_tokens']

    # 모델 식별값(fp)만 빼고 두 보고서의 측정 조건을 비교합니다.
    conditions = []
    for name, report in [('원본', base), ('후보', candidate)]:
        values = report.get('conditions')
        if not isinstance(values, dict):
            values = {}
        for key in required:
            if values.get(key) in (None, '', []):
                reasons.append(f'{name} 측정 조건 누락: {key}')
        comparable = values.copy()
        comparable.pop('fp', None)
        conditions.append(comparable)

    for key in sorted(conditions[0].keys() | conditions[1].keys()):
        if key not in conditions[0] or key not in conditions[1] or conditions[0][key] != conditions[1][key]:
            reasons.append(f'측정 조건 불일치: {key}')

    old = base.get('correct')
    new = candidate.get('correct')
    for name, answers in [('원본', old), ('후보', new)]:
        if not isinstance(answers, dict) or not answers:
            reasons.append(f'{name} 문항별 정오 기록 누락')
        elif not all(isinstance(value, bool) for value in answers.values()):
            reasons.append(f'{name} 문항의 정오 값은 True 또는 False여야 합니다.')

    if isinstance(old, dict) and isinstance(new, dict):
        if old.keys() != new.keys():
            reasons.append('문항 ID가 다릅니다.')
        elif len(old) != conditions[0].get('questions'):
            reasons.append('기록된 문항 수와 정오 기록 수가 다릅니다.')

    if reasons:
        return {'comparable': False, 'reasons': reasons, 'base_correct': None,
                'candidate_correct': None, 'flips': None}

    # D66 count_flips에서 개수를 세던 조건으로 이번에는 문항 ID를 모읍니다.
    flips = [q for q in old if old[q] and not new[q]]
    return {'comparable': True, 'reasons': [], 'base_correct': sum(old.values()),
            'candidate_correct': sum(new.values()), 'flips': flips}
