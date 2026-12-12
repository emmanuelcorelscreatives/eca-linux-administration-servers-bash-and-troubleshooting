"""Offline lifecycle decisions only; no package tools, I/O or system changes."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Baseline:
    observed_installed: bool | None
    # True if prior package/config/dependency state must be retained even if
    # no installed binary was observed. None means not yet established.
    protected_state: bool | None
    candidate_present: bool | None
    refresh_ok: bool | None


def initial(state):
    if state.observed_installed is None or state.protected_state is None:
        return 'HOLD: baseline unknown'
    if state.observed_installed or state.protected_state:
        return 'PRESERVE: inspect only or use another disposable snapshot'
    if state.refresh_ok is not True or state.candidate_present is not True:
        return 'HOLD: refresh failed or candidate unavailable'
    return 'REVIEW INSTALL: fresh absent package, not yet installed'


def upgrade(*, still_owned_install, comparison, plan_only_tree):
    # comparison must come from dpkg --compare-versions, not string order.
    if not still_owned_install or comparison not in ('newer', 'equal', 'older'):
        return 'HOLD: install provenance or candidate unknown'
    if comparison != 'newer':
        return 'SKIP: no newer candidate'
    if not plan_only_tree:
        return 'HOLD: transaction outside approved scope'
    return 'REVIEW UPGRADE'


def removal(state, *, installed_by_this_run, same_approved_version, plan_only_tree):
    if initial(state) != 'REVIEW INSTALL: fresh absent package, not yet installed':
        return 'PRESERVE: prior status is not safe to remove'
    if not installed_by_this_run or not same_approved_version or not plan_only_tree:
        return 'HOLD: provenance, version or planned removal unverified'
    return 'REVIEW REMOVE: verify final state separately'
