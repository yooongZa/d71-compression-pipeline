import time
from pathlib import Path
from lesson_io import read,write,sha,pair_paths
from release_policy import evaluate_gate

def release(pair_file,rules_file,root,approved=False,purpose='rehearsal'):
    base_file,candidate_file=pair_paths(pair_file)
    base,candidate=read(base_file),read(candidate_file)
    root = Path(root)
    gate = evaluate_gate(base, candidate, read(rules_file))
    write(root / 'gate.json', gate)
    if not gate['ok']:
        return gate
    if not approved:
        raise PermissionError('출시 승인이 필요합니다.')
    if purpose not in ['rehearsal','measured']:
        raise ValueError('purpose는 rehearsal 또는 measured입니다.')
    if purpose == 'measured':
        if base['conditions']['mode'] != 'gpu' or candidate['conditions']['mode'] != 'gpu':
            raise ValueError('실측 출시에는 원본과 후보의 GPU 측정 자료가 필요합니다.')

    record={'release_id':purpose+'-'+sha(candidate_file)[:12]+'-'+sha(rules_file)[:8],
            'purpose':purpose,'candidate_model':candidate['model'],
            'candidate_sha256':sha(candidate_file),'baseline_sha256':sha(base_file),
            'rules_sha256':sha(rules_file),'source_mode':candidate['conditions']['mode'],
            'created_at':time.time()}
    current=root/'current.json'
    if current.exists():
        old = read(current)
        if old['release_id'] == record['release_id']:
            return {'ok': True, 'changed': False, 'release': old}
        write(root / 'previous.json', old)

    write(root / 'releases' / (record['release_id'] + '.json'), record)
    write(current, record)
    return {'ok': True, 'changed': True, 'release': record}


def rollback(root):
    root = Path(root)
    previous = read(root / 'previous.json')
    write(root / 'current.json', previous)
    return previous
