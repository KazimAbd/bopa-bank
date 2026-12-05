# 🏦 Bopa Bank — DevOps lab

İşdəki stack-in kiçik nüsxəsi: developer bank saytı yazır, biz DevOps kimi deploy edirik.

| Hissə | Burada |
|---|---|
| Mikroservislər | `services/` — account (Java 21, PostgreSQL), transaction (Java 17, Oracle), notification (Java 21, MongoDB). Spring Boot 3.4 |
| Frontend | `frontend/` — React + TypeScript, Micro Frontend (Vite Module Federation): `shell` + `mfe-accounts` + `mfe-transfers` |
| API Gateway | Kong (DB-less) — `infra/kong/kong.yml`, rate-limit + prometheus plugin |
| Messaging | Kafka (KRaft) — `transfer.requested` → account-service → `transfer.result` → transaction + notification |
| Konteyner platforması | OpenShift — `infra/openshift/` (Deployment, Service, Route) |
| CI/CD | GitLab — `.gitlab-ci.yml`: test → Kaniko image → `oc apply` |
| Monitorinq | Prometheus + Grafana (`infra/monitoring/`), Spring `/actuator/prometheus` |

## Köçürmə axını (saga)
1. UI → Kong → `POST /api/transfers` → transaction-service Oracle-a `PENDING` yazır, Kafka-ya `transfer.requested` göndərir
2. account-service balansları yoxlayır/dəyişir (PostgreSQL), `transfer.result` göndərir (COMPLETED / FAILED)
3. transaction-service statusu yeniləyir, notification-service MongoDB-yə bildiriş yazır

## Mərhələlər
1. **Bir VM-də hamısı** (Oracle Cloud Always Free ARM, 24 GB): `cd infra && docker compose up -d --build` → http://VM:8000 (sayt), :3000 Grafana, :9090 Prometheus
2. **GitLab CI/CD**: repo GitLab.com-a, runner VM-də (limitsiz CI)
3. **OpenShift** (Red Hat Developer Sandbox): CI dəyişənləri `OPENSHIFT_SERVER`, `OPENSHIFT_TOKEN`, `OPENSHIFT_PROJECT`, `ORACLE_JDBC_URL` + `oracle-db` secret
4. Sonra: Dynatrace (15 gün trial), Argo CD (GitOps), HPA, NetworkPolicy, chaos testləri

## Qeydlər
- Java 11 Spring Boot 3 ilə işləmir (min. 17) — ona görə 17 və 21 istifadə olunur.
- Sandbox-da operator yoxdur → Kafka/Postgres/Mongo sadə Deployment (ephemeral). Oracle → OCI Autonomous DB (Always Free).
