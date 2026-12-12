"""Strict profile reader. No interpolation, shell sourcing, or executable values."""
import ipaddress
import json
import re
from pathlib import Path

PROFILE = 'm12-build-v1'
MARKER = b'Training site ready\n'
ROOT = Path('/mnt/backup/training')
STATE = Path('/var/lib/training-route')
CONFIG = Path('/etc/training-route/profile.json')
CERT = '/etc/ssl/certs/training-route.crt'
KEY = '/etc/ssl/private/training-route.key'
CA = '/etc/training-route/lab-ca.crt'
SCOPE = ('etc/nginx', 'var/www/html')
PAGE = 'var/www/html/index.html'


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f'duplicate JSON field: {k}')
        result[k] = v
    return result


def json_bytes(path, maximum=262144):
    with path.open('rb') as f:
        data = f.read(maximum + 1)
    if len(data) > maximum:
        raise ValueError('JSON input exceeds bound')
    return json.loads(data.decode('utf-8'), object_pairs_hook=unique)


def matching(value, expression):
    return type(value) is str and re.fullmatch(expression, value) is not None


def in_scope(p):
    return any(p == root or p.startswith(root + '/') for root in SCOPE)


def safe_member(p):
    return matching(p, r'[A-Za-z0-9_.+@/-]{1,240}') and all(
        part not in ('', '.', '..') for part in p.split('/'))


RFC1918 = tuple(ipaddress.IPv4Network(n) for n in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16'))


def assigned_address(value):
    addr = ipaddress.IPv4Address(value)
    return any(addr in net and addr not in (net.network_address, net.broadcast_address) for net in RFC1918)


def validate(c):
    fields = set('profile_id ssh_user ssh_alias ssh_port server_ip admin_source denied_source lab_network web_networks site_host local_ip mount_uuid inode_limit freshness_seconds rpo_seconds rto_seconds retained_generations notification_operator excluded_links'.split())
    if type(c) is not dict or set(c) != fields or c['profile_id'] != PROFILE:
        raise ValueError('unexpected/missing fields or profile ID')
    for k in ('ssh_user', 'notification_operator'):
        if not matching(c[k], r'[a-z_][a-z0-9_-]{0,31}') or c[k] == 'root':
            raise ValueError(f'expected named non-root identity: {k}')
    if not matching(c['ssh_alias'], r'[a-z][a-z0-9-]{0,39}'):
        raise ValueError('invalid SSH alias')
    if not matching(c['site_host'], r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+test') or len(c['site_host']) > 150:
        raise ValueError('expected lab-only .test hostname')
    if c['local_ip'] != '127.0.0.1':
        raise ValueError('local probe is IPv4 loopback only')
    for k in ('server_ip', 'admin_source', 'denied_source'):
        if not matching(c[k], r'[0-9.]{7,15}'):
            raise ValueError(f'expected literal IPv4: {k}')
        if not assigned_address(c[k]):
            raise ValueError(f'expected isolated non-loopback IPv4: {k}')
    if len({c[k] for k in ('server_ip','admin_source','denied_source')}) != 3:
        raise ValueError('server, approved and denied sources must be distinct')
    if not matching(c['lab_network'], r'[0-9.]{7,15}/[0-9]{1,2}'):
        raise ValueError('expected observed IPv4 lab subnet')
    lab = ipaddress.IPv4Network(c['lab_network'])
    if not 16 <= lab.prefixlen <= 29 or not any(lab.subnet_of(net) for net in RFC1918):
        raise ValueError('expected an RFC1918 lab subnet (/16 through /29)')
    for k in ('server_ip','admin_source','denied_source'):
        addr = ipaddress.IPv4Address(c[k])
        if addr not in lab or addr in (lab.network_address,lab.broadcast_address):
            raise ValueError('expected usable assigned address inside declared lab subnet: '+k)
    nets = c['web_networks']
    if type(nets) is not list or not 1 <= len(nets) <= 8 or any(not matching(n, r'[0-9.]{7,15}/[0-9]{1,2}') for n in nets):
        raise ValueError('expected explicitly scoped IPv4 CIDRs')
    networks = [ipaddress.IPv4Network(n) for n in nets]
    if len(set(networks)) != len(networks) or any(not n.subnet_of(lab) for n in networks):
        raise ValueError('web CIDRs must be distinct and inside declared lab subnet')
    if not any(ipaddress.IPv4Address(c['admin_source']) in n for n in networks):
        raise ValueError('approved admin client must also be permitted for web')
    if not matching(c['mount_uuid'], r'[A-Fa-f0-9]{8}(?:-[A-Fa-f0-9]{4}){3}-[A-Fa-f0-9]{12}'):
        raise ValueError('expected explicit filesystem UUID')
    for k, lo, hi in [('ssh_port',1,65535),('inode_limit',1,100),('freshness_seconds',1,93600),('rpo_seconds',1,604800),('rto_seconds',1,86400),('retained_generations',1,30)]:
        if type(c[k]) is not int or not lo <= c[k] <= hi:
            raise ValueError(f'invalid integer {k}')
    if c['ssh_port'] in (80,443):
        raise ValueError('SSH port collides with web')
    if c['freshness_seconds'] > c['rpo_seconds']:
        raise ValueError('freshness limit exceeds RPO; resolve the contract before activation')
    links = c['excluded_links']
    if type(links) is not dict or len(links) > 64:
        raise ValueError('expected bounded path-to-link-target exclusion map')
    for path, dest in links.items():
        # Targets are documentary strings, never resolved or executed by capture.
        if not safe_member(path) or not in_scope(path) or path in (*SCOPE, PAGE) or not matching(dest, r'[A-Za-z0-9_./+@-]{1,240}'):
            raise ValueError('invalid explicit symlink exclusion')
    return c


def load(path=CONFIG):
    return validate(json_bytes(path, 16384))
