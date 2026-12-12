"""Synthetic transfer/promote decision exercise; never calls SSH or reads hosts."""
def decision(*, source_status, ssh_status, before, received, after, final_exists, owner_mode_ok):
    if source_status or ssh_status:
        return 'STOP: pipeline error; retain .part, never promote'
    if not (before == received == after) or len(before) != 64 or any(c not in '0123456789abcdef' for c in before):
        return 'STOP: digest/source stability mismatch'
    if final_exists:
        return 'STOP: preserve existing final generation'
    if not owner_mode_ok:
        return 'STOP: investigate owner/modes'
    return 'ELIGIBLE: isolated copy may be promoted; deny-read/off-host proof still NOT RUN'
