"""Synthetic layer/incident decisions: no live CLI, connection or mutation."""
def web(curl_status, code, body, marker):
    if not marker:
        raise ValueError('known nonempty marker required')
    if curl_status or not isinstance(code, int) or not 100 <= code <= 599:
        return 'UNKNOWN for page: no usable captured response'
    if code != 200:
        return 'FAIL page; HTTP reached'
    return 'OK expected page' if marker in body else 'FAIL marker; HTTP reached'


def denied_ssh(*, ssh_reached, transport_failed, distinct_source, approved_reachable, rule_correlated):
    if ssh_reached:
        return 'FAIL filtering: SSH reached'
    if transport_failed and distinct_source and approved_reachable and rule_correlated:
        return 'consistent with intended block for this tested source'
    return 'UNKNOWN: insufficient correlated evidence'


def growth(before, after, *, comparable=True, scan_status=0):
    if not comparable or scan_status or before.keys() != after.keys() or not before:
        return None
    return {p: (after[p][0]-v[0], after[p][1]-v[1]) for p, v in before.items()}


def incident_cleanup_allowed(*, exact_mount, usage, write_status, enospc, captures_ok, copy_matches):
    return all((exact_mount, 90 <= usage <= 100, write_status != 0, enospc, captures_ok, copy_matches))
