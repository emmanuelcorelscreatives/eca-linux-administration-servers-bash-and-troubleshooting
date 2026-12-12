"""Teaching-only POSIX bits. No OS users, ACLs, privileges or system calls."""
def bits(mode, owner, group, user, groups):
    return (mode >> 6) & 7 if user == owner else (mode >> 3) & 7 if group in groups else mode & 7


def permitted(*, user, groups, ancestors, node, operation):
    if operation not in ('read', 'write', 'enter'):
        raise ValueError('unknown operation')
    if any(not bits(mode, owner, group, user, groups) & 1 for mode, owner, group in ancestors):
        return False
    mode, owner, group = node
    return bool(bits(mode, owner, group, user, groups) & {'read': 4, 'write': 2, 'enter': 1}[operation])


def creation(requested, mask):
    if requested not in (0o666, 0o777) or not 0 <= mask <= 0o777:
        raise ValueError('use ordinary requested mode/umask')
    return requested & ~mask
