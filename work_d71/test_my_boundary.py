from lesson_data import example_pair, DEFAULT_RULES
from release_policy import evaluate_gate


def test_my_boundary():
    base, candidate = example_pair()
    # 원본은 10 GiB입니다. '45% 이하'에는 정확히 4.5 GiB인 후보도 포함됩니다.
    for weight, expected in [(4.5, True), (4.51, False)]:
        candidate['startup']['weights_gib'] = weight
        result = evaluate_gate(base, candidate, DEFAULT_RULES)
        assert result['ok'] == expected
