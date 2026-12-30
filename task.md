# DWH İzleme Sistemi — Görev Listesi

Durum simgeleri: ⬜ Yapılmadı · 🔄 Devam ediyor · ✅ Tamamlandı · 🔴 Bloker

---

## Faz 0 — Temel altyapı

| # | Görev | Öncelik | Not |
|---|---|---|---|
| F0-01 | ✅ `preflight_check.py` | 🔴 Bloker | Tamamlandı |
| F0-02 | ✅ `dwh_health_log` DDL | 🔴 Bloker | PostgreSQL 16, monitor schema, 24 aylık partition (2025-01 … 2026-12, `sql/dwh_health_log.sql`). 2027 partition'ı aylık retention cron'u ile eklenir (`core/retention_manager.py` `_ensure_next_partition`) |
| F0-04 | ✅ `docker-compose.yml` | Yüksek | dq-postgres + dwh-monitor, port 8005 |
| F0-05 | ✅ CI pipeline — lint + test + docker build | Orta | Tamamlandı (PR #7, `.github/workflows/ci.yml`) |

---

## Faz 1 — Core Engine

| # | Görev | Dosya | Durum |
|---|---|---|---|
| F1-01 | ✅ `DBAdapter` ABC | `core/base_adapter.py` | Tamamlandı |
| F1-02 | ✅ `MetricSchema` Pydantic + Prometheus + log_row | `core/metric_schema.py` | Tamamlandı |
| F1-03 | ✅ `AdapterRegistry` — YAML + importlib | `core/adapter_registry.py` | Tamamlandı |
| F1-04 | ✅ `CollectorEngine` — APScheduler + circuit breaker | `core/collector_engine.py` | Tamamlandı. K-01 → APScheduler seçildi |
| F1-05 | ✅ `Notifier` — SMTP + Slack + PagerDuty + Teams | `core/notifier.py` | Tamamlandı, 3 kural yüklü |
| F1-06 | 🔄 `RetentionManager` — 24 ay + cold storage | `core/retention_manager.py` | Kısmi: yalnızca yerel arşiv. S3/Azure export stub, K-06 açık. Tek ifadede arşivleme ve `batch_size` doğrulaması PR #2 ile main'de (`b0c0e5c`, 2026-11-25). Gerçek PostgreSQL'de doğrulandı (25 arşiv, 5 kalan, dry-run değişiklik yapmıyor). CI birim testleri: `tests/test_retention_manager.py` (6 test). JSONL export yalnızca bu turda arşive yazılan satırları alıyor (PR #20, `main`'de; gerçek PostgreSQL'de aynı saatteki iki turda tekrar yoktu). Açık: export tüm turu belleğe alıyor; `arsiv_tarihi` indeksi yok |

---

## Faz 2 — Referans adapter (PostgreSQL)

| # | Görev | Durum |
|---|---|---|
| F2-01..F2-12 | ✅ PostgreSQLAdapter — 8 FR kontrolü | Tamamlandı. Saatlik çalışıyor, `dwh_health_log` + `/metrics` doğrulandı |

**Çalışan FR kontrolleri:** FR-COST-01/02/03, FR-DQ-01/02, FR-PIPE-01, FR-SEC-01, FR-USER-01

---

## Faz 3 — API katmanı

| # | Görev | Durum |
|---|---|---|
| F3-01 | ✅ FastAPI app — `api/main.py` | Tamamlandı, port 8005 |
| F3-02 | ✅ `GET /health` | Tamamlandı |
| F3-03 | ✅ `GET /metrics` — Prometheus format | Tamamlandı, doğrulandı |
| F3-04 | ✅ `GET /logs` — JSON filtreli | Tamamlandı (PR #6, `api/logs.py`) |
| F3-05 | ✅ `GET /logs/summary` | Tamamlandı (`api/main.py:150`) |
| F3-06 | ✅ `GET /adapters` | Tamamlandı (`api/main.py:201`) |
| F3-07 | ✅ API auth — `X-API-Key` | Tamamlandı (PR #6, `api/auth.py`). `API_KEY` boşsa kapalı; `/health` hariç hepsi korunur |

---

## Faz 4 — MSSQL adapter

| # | Görev | Durum |
|---|---|---|
| F4-01..F4-09 | ✅ MSSQLAdapter — 8 FR kontrolü | Tamamlandı. `enabled: false`, gerçek bağlantı bilgisi bekliyor. Mantık düzeltmeleri PR #3'te (taslak; CI geçti, gerçek SQL Server testi yapılmadı) |

**Çalışan FR kontrolleri:** FR-COST-01/03, FR-DQ-04, FR-PIPE-01/04, FR-USER-04, FR-SEC-01/03  
**Driver:** ODBC Driver 18 for SQL Server — host + Docker image'a kuruldu  
**Not:** Gerçek MSSQL bilgileri gelince `databases.yaml`'da host/user/pass güncelle → `enabled: true` → restart

---

## Faz 5 — Diğer adapter'lar

| # | Adapter | Durum | Not |
|---|---|---|---|
| F5-01 | ✅ Oracle | Tamamlandı | K-03 → AWR yok, sadece V$/DBA_* kullanılıyor. `enabled: false` |
| F5-02 | ⬜ IBM DB2 | Yapılmadı | Rakip analizi sonrası değerlendirilecek |
| F5-03 | ✅ MySQL | Tamamlandı | K-04 → Community edition. `enabled: false` |
| F5-04 | ✅ MariaDB | Tamamlandı | mysql_adapter.py paylaşılıyor, `db_type: mariadb`. `enabled: false` |
| F5-05 | ⬜ MongoDB | Yapılmadı | Rakip analizi sonrası değerlendirilecek |
| F5-06 | ⬜ Teradata | Yapılmadı | Rakip analizi sonrası değerlendirilecek |
| F5-07 | ✅ Generic ODBC | Tamamlandı | 3 FR kontrolü (COST-03, DQ-02, SEC-01). ANSI INFORMATION_SCHEMA. `enabled: false` |

---

## Faz 6 — Production hazırlık

| # | Görev | Öncelik | Durum |
|---|---|---|---|
| F6-01 | Kubernetes Helm chart | Yüksek | ✅ PR #8 main'de (merge `66c3d48`, CI commit `55c6c2c`). CI'da `helm lint` ve `helm template` geçiyor; varsayılan `DB_USER` `apache`. Kümede (`helm install --dry-run`) test edilmedi |
| F6-02 | 🔄 Secrets yönetimi — Vault | Yüksek | 🔄 Düz metin git'ten çıktı (PR #18, `587146d`); compose parolaları `.env`'den okuyor (2026-11-25 dağıtım). Vault dev modda, sunucuda durdurulmuş; prod Vault kararı (K-02) ve döndürme bekliyor. F0-03 ile birleştirildi (tekrar eden satır). |
| F6-03 | Grafana dashboard JSON | Orta | ⬜ Deferred |
| F6-04 | ✅ Prometheus alert rules | Orta | ✅ Tamamlandı (6 alert rule, Alertmanager UP). Kurallar değere göre ve pencereli (`last_over_time(...[70m])`, `absent_over_time`); PR #11 (MERGED), `config/prometheus/rules/dwh-health.yml` |
| F6-05 | Horizontal scaling — Redis koordinasyon | Düşük | ⬜ Yapılmadı |
| F6-06 | ✅ Dokümantasyon | Orta | ✅ Tamamlandı (7 YAML config + SQL + README) |

---

## Rakip analizi (sonraki oturum)

DB2, MongoDB, Teradata adapter öncelikleri rakip analizine göre yeniden belirlenecek.
Karşılaştırılacak ürünler: Datadog, Grafana, SolarWinds, OpsRamp ve diğerleri.

---

## Açık kararlar

| # | Karar | Durum | Not |
|---|---|---|---|
| K-01 | APScheduler mi, Celery mi? | ✅ APScheduler | Seçildi, çalışıyor |
| K-02 | Secrets yönetimi | 🔄 Kısmi | Git'te düz metin kalmadı (PR #18, `587146d`); sunucuda `.env` (mod 600). Açık: geçmişteki parolaların döndürülmesi, prod Vault kararı (Vault dev modda, sunucuda durdurulmuş). PR #5 kapatıldı (#18 ile değiştirildi) |
| K-03 | Oracle AWR/ASH lisansı | ✅ Yok | Sadece V$/DBA_* kullanılıyor |
| K-04 | MySQL edition | ✅ Community | INFORMATION_SCHEMA + performance_schema |
| K-05 | Teradata BRD | ⬜ Açık | Rakip analizi sonrası |
| K-06 | Cold storage backend | ⬜ Açık | S3, Azure Blob, yerel |
| K-07 | /metrics endpoint auth | ✅ API Key | PR #6 (MERGED): `API_KEY` tanımlıysa `X-API-Key` zorunlu (`api/auth.py`). PR #32 ile Prometheus `dwh-metrics` job'ı `http_headers` ile anahtarı `config/secrets/api_key` (mod 400) dosyasından okur. Sunucuda 2026-12-14 kontrolü: `API_KEY` dolu, anahtarsız `/metrics` 401, `/health` 200, Prometheus hedefleri up. Bearer JWT / IP whitelist yapılmadı |

---

## Açık PR'lar (taslak) ve birleşenler

| PR | Dal | İçerik | Not |
|---|---|---|---|
| #3 | `fix/mssql-check-logic` | MSSQL DDM filtresi, yetki hatası, dinamik SQL | DRAFT. CI geçti (`5582b78`). Gerçek MSSQL ile test gerekli |

Kapatıldı: #5 (`chore/config-secrets-env`, yerine #18 birleşti). #15 (`chore/agent-scope-layer`, alt ajan kapsam koruyucusu): kapatıldı, CI başarısızdı ve doğrulayıcı FAIL verdi; dal korunuyor.

Birleşenler (main'de, 2026-11-25 `gh pr list --state merged`): #1, #2, #4, #6, #7, #8, #9, #10, #11, #12, #13, #14, #16, #17, #18, #19, #20, #21, #22, #23 (#21–#23: 2026-11-27).

---

## Sonraki oturumda yapılacaklar

1. **Döndürme (öncelik 1):** `apache` ✅ döndürüldü (2026-11-30); uygulama `dwh_app` rolüne geçti (`DB_USER=dwh_app`). Kalanlar: `superbi_ro` (SuperBI parolası ve UI bağlantısı birlikte), `etl_svc` (DBA işi; uzak DB'ler), SMTP (değer yok, kanal kararı bekliyor). Geçmiş commit'lerdeki eski parolalar "ele geçirilmiş" sayılmalı.
1a. **`dwh_monitor_reader` / `dwh_monitor_writer` kararı:** `log_connections = on` (2026-11-30). 1–2 hafta sonra loga bakılır; kullanım yoksa `NOLOGIN`'e çevrilir, sonra kaldırma değerlendirilir. `reader` 29, `writer` 2 tabloya yetkili, sadeleştirme gerekebilir.
1b. **Eski `apache` oturumu:** 27 Kasım'dan boşta kalmış, uygulama dışı oturum. Sonlandırma kararı bekliyor.
1c. **1 Aralık 01:00 retention:** dwh_app ile ilk gerçek ay sonu çalışması; logdan doğrulanacak (`Archive batch` satırları, hata yok).
2. **Geri alma imajları (güncel, 2026-12-15):** Sunucudaki `dwh-db-monitor-dwh-monitor` rollback imajları kaldırıldı (`rollback-20261128`, `rollback-20261214`, `rollback-notifier-20261214`; `rollback-20261125` 2026-12-14 kontrolünde zaten yoktu). Geri dönüş noktası yerine güncel imajın yedeği tutuluyor: `/mnt/d/YEDEK1T/dwh-monitor-imajlar-20261215/dwh-monitor-latest.tar.gz`. Yeni sürüm çıkınca eski yedek, yeni yedek alınmadan kaldırılmaz (CLAUDE.md silme kuralı).
3. **PR #3:** gerçek SQL Server (staging) testi, sonra birleştirme.
4. **Helm kümede test:** `helm install --dry-run` bir Kubernetes kümesinde yapılmalı (CI'da yok).
5. **`arsiv_tarihi` indeksi:** export sorgusu tam tarama yapabilir (PR #20 doğrulayıcı notu). Veri büyüdükçe indeks değerlendirilmeli.
6. **Kalan `10.0.0.x` referansları:** `tests/` (fixture) ve `scripts/vault-init.py` (kod). Ayrı karar gerekir; düşük öncelik.
7. **K-02 kararı:** kalıcı üretim Vault mı, Vault'u kaldırmak mı (Vault dev modda, sunucuda durdurulmuş).
8. ~~**Alertmanager alıcısı**~~ ✅ **E-posta tamamlandı (2026-12-01, PR #27 `8de9694`):** `default-receiver` `dwhmonitor@powerbi.com.tr` adresine SMTP (`mail.powerbi.com.tr:587`, STARTTLS) ile gönderiyor. Parola sunucuda `config/secrets/smtp_password` (mod 600, `nobody` sahibi), repo'da yok. Test alarmı: 1 gönderildi, 0 hata. Slack/webhook kanalları sırada (webhook adresi bekleniyor).
9. **Disk (%92, 17 GB boş):** restic politikası mevcut (`/opt/yedek/restic_yedek.sh`, gece `forget --keep-daily 14 --keep-weekly 8 --keep-monthly 12 --prune`). Disk baskısının kaynağı başka projelerin verileri ve imajları; onlara dokunulmaz.
10. Uzak DB'lerde `etl_svc` hesaplarının şifrelerini değiştir (DBA işi) ve adapter'ları `enabled: true` yap.
11. Harici disk kopyasının (Windows, aylık) çalıştığını doğrula; sunucudan doğrulanamıyor.
12. Rakip analizi → DB2 / MongoDB / Teradata önceliklerini belirle.
13. F6-03 Grafana panoları, F6-05 yatay ölçekleme (düşük öncelik).
14. ~~**origin/main → sunucu senkronu (onay bekliyor)**~~ ✅ **Tamamlandı (2026-11-28):** Sunucu `b0c0e5c` → `900068f`, 28 dosya. Yedek `/root/yedekler/pre-sync-20261128/`, `rollback-20261128` etiketi. `dwh-monitor` yeni imajla (`7efce8cdd8cc`) çalışıyor, `/health` ok. `notifications.yaml` yer tutucuda (SMTP gerçek değerleri yalnızca yedekte; gerçek değerlerin nereye konacağı açık karar).

---

## Tamamlanan görevler özeti

| Tarih | Görev | Karar |
|---|---|---|
| 2026-08 | GitHub araştırması | datachecks, metREx, query-exporter bulundu |
| 2026-08 | Genel mimari | 5 katman belirlendi |
| 2026-08 | Plugin mimarisi | DBAdapter ABC + Registry + YAML config |
| 2026-08 | BRD analizi | 7 platform × 5 kategori matrisi |
| 2026-08 | Core engine | base_adapter, metric_schema, registry, collector, notifier, retention |
| 2026-08 | PostgreSQL adapter | 8 FR kontrolü, saatlik çalışıyor, log + /metrics doğrulandı |
| 2026-08 | MSSQL adapter | 8 FR kontrolü, ODBC Driver 18 kuruldu |
| 2026-08 | MySQL/MariaDB adapter | 8 FR kontrolü, pymysql, tek adapter çift platform |
| 2026-08 | Oracle adapter | 8 FR kontrolü, oracledb Thin mode, AWR yok |
| 2026-08 | Generic ODBC adapter | 3 FR kontrolü, ANSI INFORMATION_SCHEMA fallback |
| 2026-08 | Docker altyapısı | dq-postgres + dwh-monitor, build, end-to-end doğrulama |
| 2026-08 | Vault integration (F6-02) | HashiCorp Vault dev mode, credentials YAML backup |
| 2026-08 | Prometheus alerts (F6-04) | 6 alert rule, Alertmanager, dwh-health.yml |
| 2026-08-16 | Dokümantasyon (F6-06) | 7 YAML config, SQL schema, README, GitHub push |

---

## Tamamlanan görevler (ek)

| Tarih | Görev | Detay |
|---|---|---|
| 2026-08-26 | GitHub README.md | 389 satır (o commit), kapsamlı proje dokümantasyonu, commit e7a1183 (commit tarihi `git log`; önceki 08-16 kaydı hatalıydı) |
| 2026-11-09 | CI (F0-05) | PR #7: ruff, py_compile + pytest, docker build |
| 2026-11-24 | Doküman durum güncellemesi | PR #10 (`1301be4`), PR #16 (`12402de`) birleşti; 6 md dosyası origin/main 12402de'ye göre güncellendi |
| 2026-11-09 | `GET /logs` ve API anahtarı (F3-04, F3-07) | PR #6 |
| 2026-11-08..09 | Sunucu ↔ GitHub senkronu, güvenlik düzeltmeleri | PR #1: sabit şifre varsayılanları kaldırıldı, portlar 127.0.0.1'e bağlandı |
| 2026-11-09 | Md çelişkileri giderildi | PR #4 |
| 2026-11-09 | Sunucuda DB şifresi döndürüldü, kullanıcı `apache` yapıldı | Repoda PR #9 (2026-11-13 birleşti). Dosya izinleri 600, `.bak` kopyaları silindi |
| 2026-11-25 | PR #2 retention (tek CTE) | `b0c0e5c`: birim testleri (`tests/test_retention_manager.py`), `batch_size` doğrulaması, gerçek PostgreSQL doğrulaması. Doğrulayıcı PASS_WITH_NOTES |
| 2026-11-25 | PR #18 sır dosyaları | `587146d`: `config/databases.yaml` git'ten çıktı, örnek ve dokümanlar yer tutucu, `tests/test_config_example.py` |
| 2026-11-25 | Sunucu dağıtımı (`origin/main` `b0c0e5c`) | Dağıtım öncesi yedek `/root/yedekler/pre-deploy-20261125-1308`; `.env`'e `DQ_DB_PASSWORD`; yalnızca `dwh-monitor` yeniden build; `persist_ok: true`; Prometheus 3/3 up; 6 kural yüklü; firing alarm 0. Parolalar değişmedi |
| 2026-11-27 | F14 partition 2027 | `dwh_health_log_2027_01`…`_12` eklendi (`add_monthly_partition`, idempotent); transaction içi yazma testi geri alındı |
| 2026-11-30 | PR #25 `DB_USER` değişkeni | `docker-compose.yml`: `DB_USER=${DB_USER:-apache}` (`b0bcb24`) |
| 2026-11-30 | Uygulama rolü ayrıştırma | `monitor_owner` (NOLOGIN) sahibi; `dwh_app` (LOGIN) yetkili; `add_monthly_partition` SECURITY DEFINER; `DB_USER=dwh_app`; collector 8 metrik, hata yok. Yedek `/root/yedekler/app-role-20261130/` |
| 2026-11-30 | `apache` parola döndürme ve `dwh_admin` | `dwh_admin` yönetici rolü; `apache` parolası döndürüldü; eski parola reddediliyor; `apache` süper kullanıcılıktan çıkarılamadı (bootstrap) |
| 2026-11-30 | `log_connections` | `on` (`ALTER SYSTEM`); rol kullanım denetimi için |
| 2026-11-28 | origin/main → sunucu senkronu | `b0c0e5c` → `900068f` (fast-forward, 28 dosya); yedek `/root/yedekler/pre-sync-20261128/`; `rollback-20261128` etiketi; `dwh-monitor` yeni imajla (`7efce8cdd8cc`) yeniden oluşturuldu; `/health` ok, 3/3 hedef up, 6/6 kural ok |
| 2026-11-27 | PR #23 `.dockerignore` | Gerçek yapılandırma ve `.claude/` imaja girmiyor (`900068f`); sunucuda yalnızca imaj yeniden build edildi (mevcut kod, `d2d51d13`) |
| 2026-11-25 | PR #3 / #8 CI ve düzeltmeler | Dallar `origin/main` ile birleştirilip CI tetiklendi (`5582b78`, `ddea741`); helm `DB_USER` `apache` (`df64bce`); PR açıklamalarına doğrulama eksikleri yazıldı |
| 2026-11-25 | PR #5 kapatıldı | PR #18 ile değiştirildi |
| 2026-11-25 | PR #8 Helm chart | merge `66c3d48` (CI commit `55c6c2c`: `helm lint` + `helm template`); doğrulayıcı PASS_WITH_NOTES |
| 2026-11-25 | PR #20 JSONL export düzeltmesi | Aynı saatteki turlarda satır tekrarı giderildi (gerçek PostgreSQL: 53 → 28); doğrulayıcı PASS_WITH_NOTES |
| 2026-11-25 | Doküman durumu (PR #19) | Md dosyaları `b0c0e5c` durumuna göre güncellendi, doğrulayıcı PASS_WITH_NOTES |
| 2026-12-01 | Alertmanager e-posta alıcısı (PR #27) | `default-receiver` e-posta (`mail.powerbi.com.tr:587`, STARTTLS); parola `config/secrets/` (sunucu, mod 600, gitignore'lu); test alarmı gönderildi, `alertmanager_notifications_failed_total{email}` = 0 |
| 2026-11-25 | İç adres temizliği | `docs/config`, `helm/files/config`, `README.md`, `config/databases.example.yaml`, `config/notifications.yaml`: IP ve kurumsal adresler yer tutucuya çevrildi |
| 2026-12-13..14 | FR-SEC-01 kapsam kontrolü (PR #30, #31) | `sensitive_schemas` (şema filtresi) ve `sensitive_check: false` (DB bazlı kapatma); `smtp_pass` kolon adı kuralı; PostgreSQL ve MySQL adapter'ları |
| 2026-12-14 | API anahtarı zorunluluğu (PR #32) | `X-API-Key` zorunlu; Prometheus `dwh-metrics` job `http_headers` ile anahtarı dosyadan okur (`config/secrets/api_key`, mod 400) |
| 2026-12-14 | Konteyner root değil (PR #33) | `dwh-monitor` uid 10001 (`app`) ile çalışır; `docker compose up -d --force-recreate` ile yüklendi |
| 2026-12-14 | Notifier `eval` kaldırma (PR #34) | `core/notifier.py` threshold ifadesi için izinli AST değerlendiricisi; `eval` yok |
| 2026-12-14 | FR-SEC-01 bilinen bulgu muafiyeti (PR #35) | `sensitive_exclude: ["şema.tablo.kolon"]`; sunucuda mysql-ortak için `dq.users.password` ve `dq.alert_settings.smtp_pass` muaf (tablo boş, değer yok). 16:00–22:00 çalışmaları `OK`. Yedek `/root/yedekler/databases-pre-smtp-exclude-*.yaml` |
| 2026-12-14 | DQ PR #27 (DQ deposu) | PII anahtar kelime düzeltmesi birleşti (`3603c41`); `dq-web` yeniden derlendi ve çalışıyor; `/login` 200 |
| 2026-12-14 | Silme kuralı (PR #36) | CLAUDE.md: silmeden önce yedek ve onay zorunlu (`bda9ce5`) |
| 2026-12-15 | Notifications sır kuralı (PR #38, #40) | `config/notifications.yaml` ve Helm `files/config/notifications.yaml` git'ten çıkarıldı, `.gitignore`'a eklendi; `*.example.yaml` şablonları takipli; Helm configmap örneğe düşer (`eb12b74`) |
| 2026-12-15 | smtp_pass haftalık kontrol (PR #39) | `scripts/kontrol_smtp_pass.sh` salt okunur; `/etc/cron.d/dwh-smtp-pass-kontrol` Pazartesi 08:00 UTC, log `/var/log/dwh-smtp-pass-kontrol.log` |
| 2026-12-15..17 | dq-web izleme ve auditd (sunucu) | `/usr/local/sbin/dq_web_watch.sh` 15 dk'da bir kontrol eder, yalnızca `UYARI` yazar, yeniden başlatmaz. auditd kuralları: `dq-docker`, `dq-docker-sock`, `dq-connect` (sock-connect gürültülü). `dq-web` 08:08, 09:25, 09:55, 10:11 UTC'de manuel durdu (kaynak kanıtlanamadı); 10:33 UTC'de `docker start` ile açıldı, `/login` 200 |
| 2026-12-30 | Contabo md eşitleme, auditd ve dq-web (sunucu) | Depo `a85348c` ile eşitlendi (yedek `/root/yedekler/dwh-db-monitor-pre-sync-20261230/`). `dq-web` açıldı. auditd `sock-connect` kuralı istemci bazlı daraltıldı, günlük 20 MB x 10; yedek `/root/yedekler/auditd-pre-20261230/`. Sunucu `main` ile eşitlendi (`c8a9c45`). `docs/README.md` (yalnızca sunucuda, eski) yedeklenip silindi (`/root/yedekler/docs-readme-20261230/`, SHA256 doğrulu) |
| 2026-12-30 | dq-web ikinci durma (sunucu) | `dq-web` 09:56:25 UTC'de durdu (`exit 0`). auditd kaydı: etkileşimsiz root süreci `docker inspect` ve `docker stop -t 30 dq-web` çalıştırdı, ardından ~12 konteynerin durumuna baktı ve `docker compose -p nexmeet-test build` çalıştırdı. Durduran: AutoSleep (`/opt/autosleep/autosleep.py`, 5 dk'da bir, `docker stop -t 30 dq-web`); journal zamanı 10:56:24 yerel = 09:56:24Z. Aynı dakikadaki `docker compose -p nexmeet-test build` AutoSleep'te yok, kaynağı açık. Açık karar: DQ AutoSleep ile uyusun mu, hep açık mı kalsın |
| 2026-12-30 | Doküman denetimi (architect.md, README.md, CLAUDE.md) | architect.md: PR #8/#27/#32–#35 sonrası durum, FR-SEC-01 ayarları, notifier AST, root olmayan konteyner, sunucu dağıtım notu. README.md: Helm bitti, `sensitive_*` ayarları, notifications.yaml git dışı notu. CLAUDE.md: test listesi, durum (PR #41), Vault bölümü başlığı |
| 2026-12-15 | Rollback imajları temizliği | `dwh-db-monitor-dwh-monitor:rollback-notifier-20261214`, `rollback-20261214`, `rollback-20261128` ve `dq-web:rollback-20261214` sunucudan kaldırıldı (ID ile, prune yok). Yalnızca `dq-web` yedeği D:'de doğrulandı (`/mnt/d/YEDEK1T/dq-imajlar-20261215/`); dwh-monitor silinmeden önce yedeklenmedi (hata). Güncel dwh-monitor imajı `/mnt/d/YEDEK1T/dwh-monitor-imajlar-20261215/` altında (SHA256 doğrulu) |
