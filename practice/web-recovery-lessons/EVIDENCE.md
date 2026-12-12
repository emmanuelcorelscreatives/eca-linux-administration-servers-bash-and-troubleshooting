# Learner evidence and solution record

For each row retain **setup/input version, time/timezone, station, literal
command, stdout/stderr, exit, actual observed value, expected comparison,
decision, rollback and remaining limit**. Fill actual blank fields; expected
values below are an answer key, not observations. Use source pins from
SOURCE-CONTEXT.json. Never attach private keys, credentials or unrelated logs.

| Gate | Setup/input and learner sequence | Expected/solution | Failure/rollback | Actual evidence |
|---|---|---|---|---|
| 09.01 | WEB01, saved minimal Nginx sheet + original page | local and intended-client 200/marker, owned listener/root | stop on conflict; saved file/snapshot | NOT RUN: ___ |
| 09.02 | WEB02, separate Apache guest, original vhost/page, activate→post-enable configtest→map→reload/start→Host request→log | mapped training.example.test, 200/virtual-host marker, named log | never displace Nginx; undo only added site, validate then reload or snapshot | NOT RUN: ___ |
| 09.03 | WEB03 + localhost-https.conf, NEW unused cert/key and known root, inspect SAN/key→test/reload→trust/hostname→served fingerprint/checkend | root key600, SANlocalhost, explicit trust success/page, matching cert, actual expiry | restore preTLS file and HTTP; remove only new unused files | NOT RUN: ___ |
| 09.04 | WEB04 + original header sheet, selected localhost/trust path, inspect200 and404 | intended headers on both, version hidden but not complete security | restore header rollback file, test/reload | NOT RUN: ___ |
| 09.05 | WEB05 + original synthetic log practice, identify time/source/status and limits | four access failures, one correlated error; no error does not imply no request | do not replay evidence paths | fixture analysis: ___; guest NOT RUN |
| 09.06 | WEB06, known page→srv root, SANtraining.test→new named config→TLS/body/headers/404/log→separate clients/access→new WEB observation |301 to HTTPS,200/marker,404/curl22, expected headers, verified trust; approvedSSH works/deny client blocked; actual outputs | console/snapshot, retain site/link/policy prior state; no unseen rule deletion | NOT RUN: ___ |
| 10.01 | BACKUP01, original contract plus explicit source/exclusion/writers/targets/owner | targets and measured values distinct, no made-up RPO/RTO | missing prerequisite blocks dependent loss trial | contract: ___ |
| 10.02 | BACKUP02, original listing exercise vs NEW producer, fresh source/page/banner, supplied commands | original no-cache/two sums; NEW site/4entries/2file hashes, separate trusted completion pin | stop errors; keep failed generation; never rename narrative to per-file manifest | local: ___; guest NOT RUN |
| 10.03 | BACKUP03, existing two-connection SQLite practice | expected reader/archive2 while source3 postcommit, integrity evidence | application-aware consistency independent of stable tar | prior route available, not replayed: ___ |
| 10.04 | OFFHOST, two distinct verified hosts, stable selected archive, pipefail/private part→digest→mode→promotion→allow/deny | both pipeline statuses0, equal stable bytes,700dirs/600file, actual denied read, independent failure domain | error/mismatch/existing final means no promotion; retain part/evidence | stub decision: ___; real NOT RUN |
| 10.05 | BACKUP05 + NEW site/bundle restore, independent scope/metadata/pin, empty target, validation→content/mode/time comparison | all members/manifest pass, content expected; owner is fixture account NOT privileged restore | no output on invalid archive; partial staging on filesystem failure never cutover | local: ___; privileged metadata NOT RUN |
| 10.06 | RECOVERY, guarded original html/ installation, original control file and unused backup names, completed service generation→staging accepted→loss→single file→HTTP→clock | original saved digest/stat/body restored, unrelated files untouched, RPO separate from deletion-to-local-response RTO | no backup = no loss; bad trial retained; snapshot/checked file rollback | fixture: ___; actual timer/HTTP/ownership NOT RUN |

For original layouts supporting links, capture target/type and obtain explicit
approved restoration steps elsewhere; this bounded NEW bundle rejects all links.
No test here proves configuration, TLS private-key recovery, application recovery,
off-host deletion resistance, timer firing, firewall reachability, observed
recovery interval or independent operator acceptance. Completing a table by
copying expectations is not evidence. Save failures and unresolved gaps too.
