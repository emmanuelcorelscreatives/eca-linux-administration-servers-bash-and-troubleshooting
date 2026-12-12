# Source in Bash; defines a decision sequence only. No default commands or paths.
# The operator supplies reviewed callbacks named below. Run in an explicit if.
lesson9_trial() {
    local step
    if ! baseline_check; then printf 'STOP baseline\n'; return 10; fi
    if ! candidate_check; then printf 'STOP candidate\n'; return 11; fi
    if ! preinstall_check; then printf 'STOP preinstall drift\n'; return 12; fi
    # Even a failed install operation may have touched the active path.
    for step in install_candidate active_check reload_candidate endpoint_check; do
        if ! "$step"; then
            printf 'TRIAL FAILED %s\n' "$step"
            if ! lesson9_restore; then return 30; fi
            printf 'ROLLED BACK (trial remains failed)\n'
            return 20
        fi
    done
    printf 'TRIAL PASSED; exercising required restore\n'
    if ! lesson9_restore; then return 30; fi
    printf 'TRIAL AND RESTORE PASSED\n'
}

lesson9_restore() {
    local step
    for step in restore_backup verify_restored_bytes active_check reload_restored endpoint_check; do
        if ! "$step"; then
            printf 'RECOVERY HOLD %s; use console, do not assume recovery\n' "$step"
            return 1
        fi
    done
}
