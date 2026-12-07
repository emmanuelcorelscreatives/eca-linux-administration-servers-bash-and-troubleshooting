# Linux Administration: Servers, Bash and Troubleshooting

Emmanuel Corels Academy

Move beyond memorizing commands and learn how Linux administrators make safe, evidence-based operational decisions. This beginner-friendly course follows one training server from its initial filesystem and access baseline through package management, service recovery, storage analysis, SSH hardening, Bash automation, web-server configuration, backup testing and incident response. Each stage produces reviewable evidence, so you will learn not only how to make a server work, but also how to prove that it is secure, observable, maintainable and recoverable. The course culminates in a complete Linux web-server project with restricted access, scheduled backups, monitoring checks, an incident report and a practical recovery guide. You need basic computer literacy, a willingness to use the terminal and access to a disposable Linux VM or cloud lab; no previous Linux administration experience is required. Official Linux manual pages, systemd documentation and the Bash Reference Manual are used as continuing reference resources.

## Using these materials

Work through the modules in order. Each lesson page identifies its objective and supplied resources. Read setup instructions in each resource before running commands; examples can be lesson-specific rather than parts of one runnable application. Use an isolated practice environment and synthetic data, not production credentials or systems. Cloud and hosted-service exercises may incur charges; review prerequisites and cleanup instructions first.

Start with the [bring-your-own Ubuntu lab baseline](practice/lab-baseline/README.md). No VM image or hosted lab is included.

Expected results in exercises are expectations, not a claim that a test was executed on your machine. Retain your observations and compare them with the stated checks.

## Curriculum

### 1. Welcome to Linux Administration

- [1. Course Introduction and Landing-Page Video](modules/01/lessons/01-course-introduction-and-landing-page-video/README.md)
- [2. What a Linux Administrator Actually Does](modules/01/lessons/02-what-a-linux-administrator-actually-does/README.md)
- [3. Meet the Training Server](modules/01/lessons/03-meet-the-training-server/README.md)
- [4. Set Up a Safe Practice Environment](modules/01/lessons/04-set-up-a-safe-practice-environment/README.md)
- [5. Define Operational Success](modules/01/lessons/05-define-operational-success/README.md)
- [6. Create the Administration Notebook](modules/01/lessons/06-create-the-administration-notebook/README.md)

### 2. Linux Files, Paths and Editors

- [1. Navigate the Filesystem](modules/02/lessons/01-navigate-the-filesystem/README.md)
- [2. Read and Create Files](modules/02/lessons/02-read-and-create-files/README.md)
- [3. Edit Configuration Safely](modules/02/lessons/03-edit-configuration-safely/README.md)
- [4. Search and Compare Content](modules/02/lessons/04-search-and-compare-content/README.md)
- [5. Understand Links and File Metadata](modules/02/lessons/05-understand-links-and-file-metadata/README.md)
- [6. Milestone 1: Build a Service Inventory](modules/02/lessons/06-milestone-1-build-a-service-inventory/README.md)

### 3. Permissions, Users and Groups

- [1. Read Permission Bits and Modes](modules/03/lessons/01-read-permission-bits-and-modes/README.md)
- [2. Create Users and Groups](modules/03/lessons/02-create-users-and-groups/README.md)
- [3. Ownership and Shared Directories](modules/03/lessons/03-ownership-and-shared-directories/README.md)
- [4. Special Permissions and Defaults](modules/03/lessons/04-special-permissions-and-defaults/README.md)
- [5. Sudo and Privilege Boundaries](modules/03/lessons/05-sudo-and-privilege-boundaries/README.md)
- [6. Milestone 2: Harden Local Access](modules/03/lessons/06-milestone-2-harden-local-access/README.md)

### 4. Packages, Processes and Services

- [1. Package Management and Repositories](modules/04/lessons/01-package-management-and-repositories/README.md)
- [2. Processes and Signals](modules/04/lessons/02-processes-and-signals/README.md)
- [3. Systemd Units and Service State](modules/04/lessons/03-systemd-units-and-service-state/README.md)
- [4. Environment and Service Dependencies](modules/04/lessons/04-environment-and-service-dependencies/README.md)
- [5. Resource Observation](modules/04/lessons/05-resource-observation/README.md)
- [6. Milestone 3: Recover a Failed Service](modules/04/lessons/06-milestone-3-recover-a-failed-service/README.md)

### 5. Storage, Filesystems and Logs

- [1. Disks, Partitions and Mounts](modules/05/lessons/01-disks-partitions-and-mounts/README.md)
- [2. Capacity and Inode Pressure](modules/05/lessons/02-capacity-and-inode-pressure/README.md)
- [3. Permissions on Mounted Data](modules/05/lessons/03-permissions-on-mounted-data/README.md)
- [4. System Logs and Journalctl](modules/05/lessons/04-system-logs-and-journalctl/README.md)
- [5. Log Rotation and Retention](modules/05/lessons/05-log-rotation-and-retention/README.md)
- [6. Milestone 4: Diagnose a Storage Alert](modules/05/lessons/06-milestone-4-diagnose-a-storage-alert/README.md)

### 6. Networking and SSH Access

- [1. IP Addresses, Routes and DNS](modules/06/lessons/01-ip-addresses-routes-and-dns/README.md)
- [2. Test Connectivity by Layer](modules/06/lessons/02-test-connectivity-by-layer/README.md)
- [3. SSH Keys and Profiles](modules/06/lessons/03-ssh-keys-and-profiles/README.md)
- [4. SSH Server Configuration](modules/06/lessons/04-ssh-server-configuration/README.md)
- [5. Host Firewall Basics](modules/06/lessons/05-host-firewall-basics/README.md)
- [6. Milestone 5: Restrict Remote Administration](modules/06/lessons/06-milestone-5-restrict-remote-administration/README.md)

### 7. Bash Foundations and Safe Scripting

- [1. Command Composition and Exit Status](modules/07/lessons/01-command-composition-and-exit-status/README.md)
- [2. Conditions and Loops](modules/07/lessons/02-conditions-and-loops/README.md)
- [3. Functions and Arguments](modules/07/lessons/03-functions-and-arguments/README.md)
- [4. Input Validation and Temporary Files](modules/07/lessons/04-input-validation-and-temporary-files/README.md)
- [5. Error Handling and Logging](modules/07/lessons/05-error-handling-and-logging/README.md)
- [6. Milestone 6: Build a Health Check](modules/07/lessons/06-milestone-6-build-a-health-check/README.md)

### 8. Scheduled Maintenance and Automation

- [1. Cron and Systemd Timers](modules/08/lessons/01-cron-and-systemd-timers/README.md)
- [2. Design a Maintenance Job](modules/08/lessons/02-design-a-maintenance-job/README.md)
- [3. Automate Updates Carefully](modules/08/lessons/03-automate-updates-carefully/README.md)
- [4. Log and Observe Scheduled Work](modules/08/lessons/04-log-and-observe-scheduled-work/README.md)
- [5. Idempotence and Safe Re-runs](modules/08/lessons/05-idempotence-and-safe-re-runs/README.md)
- [6. Milestone 7: Schedule Maintenance](modules/08/lessons/06-milestone-7-schedule-maintenance/README.md)

### 9. Web Server Configuration and Hardening

- [1. Install and Serve a Minimal Site](modules/09/lessons/01-install-and-serve-a-minimal-site/README.md)
- [2. Virtual Hosts and Configuration Layout](modules/09/lessons/02-virtual-hosts-and-configuration-layout/README.md)
- [3. TLS and Certificate Handling](modules/09/lessons/03-tls-and-certificate-handling/README.md)
- [4. Security Headers and Safe Defaults](modules/09/lessons/04-security-headers-and-safe-defaults/README.md)
- [5. Web Logs and Request Evidence](modules/09/lessons/05-web-logs-and-request-evidence/README.md)
- [6. Milestone 8: Harden the Training Web Server](modules/09/lessons/06-milestone-8-harden-the-training-web-server/README.md)

### 10. Backups, Restore and Recovery Planning

- [1. What a Backup Must Prove](modules/10/lessons/01-what-a-backup-must-prove/README.md)
- [2. Archive and Verify Data](modules/10/lessons/02-archive-and-verify-data/README.md)
- [3. Database or Application-Aware Backup](modules/10/lessons/03-database-or-application-aware-backup/README.md)
- [4. Off-Host and Permission Considerations](modules/10/lessons/04-off-host-and-permission-considerations/README.md)
- [5. Restore to a Clean Location](modules/10/lessons/05-restore-to-a-clean-location/README.md)
- [6. Milestone 9: Test a Full Recovery](modules/10/lessons/06-milestone-9-test-a-full-recovery/README.md)

### 11. Systematic Troubleshooting and Monitoring

- [1. Start with Symptom, Scope and Time](modules/11/lessons/01-start-with-symptom-scope-and-time/README.md)
- [2. Use a Layered Troubleshooting Model](modules/11/lessons/02-use-a-layered-troubleshooting-model/README.md)
- [3. Read Status, Logs and Metrics Together](modules/11/lessons/03-read-status-logs-and-metrics-together/README.md)
- [4. Build Lightweight Monitoring Checks](modules/11/lessons/04-build-lightweight-monitoring-checks/README.md)
- [5. Preserve Evidence Before Changes](modules/11/lessons/05-preserve-evidence-before-changes/README.md)
- [6. Milestone 10: Resolve a Seeded Incident](modules/11/lessons/06-milestone-10-resolve-a-seeded-incident/README.md)

### 12. Final Project: Configure, Monitor and Recover

- [1. Project Brief and Acceptance Contract](modules/12/lessons/01-project-brief-and-acceptance-contract/README.md)
- [2. Implement the Hardened Web Server](modules/12/lessons/02-implement-the-hardened-web-server/README.md)
- [3. Break the Service Deliberately](modules/12/lessons/03-break-the-service-deliberately/README.md)
- [4. Restore and Validate](modules/12/lessons/04-restore-and-validate/README.md)
- [5. Present the Administration Decisions](modules/12/lessons/05-present-the-administration-decisions/README.md)
- [6. Project 12: Final Demonstration and Handover](modules/12/lessons/06-project-12-final-demonstration-and-handover/README.md)
