# Teststrategie LeihBox

Testpyramide: viele schnelle Unit-Tests, darüber API- und Sicherheitstests, oben ein manueller
Durchlauf. Die automatischen Tests laufen bei jedem Push in GitHub Actions (`.github/workflows/ci.yml`).

## Automatische Tests

| Bereich | Datei | Was wird geprüft? |
|---|---|---|
| Unit | `backend/tests/test_units.py` | Token, Passwort-Hashing, erlaubte und verbotene Statuswechsel |
| Anmeldung | `backend/tests/test_auth.py` | Registrieren, Login, `/auth/me`, Duplikate, Rate Limit (429) |
| Geräte | `backend/tests/test_device.py` | Anlegen, Lesen, Ändern, Löschen, doppelte Inventarnummer |
| Ausleihen | `backend/tests/test_loan.py` | Anfragen, Genehmigen, Ablehnen, Überschneidungen |
| Rechte & Ablauf | `backend/tests/test_access_and_flow.py` | 401 ohne Login, 403 für Nicht-Admins, kompletter Ausleih-Zyklus |
| Eingabevalidierung | `backend/tests/test_validation.py` | Längen, Formate, ungültige Werte (422) |
| Sicherheit | `backend/tests/test_security*.py` | JWT-Manipulation, SQL-Injection, Argon2, Security-Header, CORS |
| Frontend | `frontend/tests/*.test.ts` | API-Client, Login-Ablauf, Open-Redirect-Schutz, Datumsfunktionen |

91 Backend-Tests (Abdeckung 95 %, CI bricht unter 80 % ab) und 38 Frontend-Tests.

Zusätzlich in der CI: Bandit (Sicherheitsfehler im Python-Code), pip-audit und npm audit
(bekannte Schwachstellen in Paketen), vue-tsc (Typprüfung).

## Bezug zum BSI IT-Grundschutz

| Baustein | Abgedeckt durch |
|---|---|
| APP.3.1 Authentisierung, Autorisierung | JWT-, 401/403- und Rate-Limit-Tests |
| CON.10 Eingabevalidierung | Validierungs- und SQL-Injection-Tests |
| APP.3.1.A21 Sichere HTTP-Konfiguration | Security-Header- und CORS-Tests |
| CON.8 Software-Entwicklung | CI mit Tests, Bandit, pip-audit, npm audit |

## Manueller Test

| # | Testfall | Erwartet |
|---|---|---|
| 1 | Seite ohne Anmeldung öffnen | Weiterleitung zur Anmeldung |
| 2 | Registrieren | Konto angelegt, automatisch angemeldet |
| 3 | Admin legt Gerät mit Icon an | Gerät mit Icon in der Liste |
| 4 | Admin legt Gerät mit vorhandener Inventarnummer an | Fehlermeldung |
| 5 | Schüler fragt Gerät an | „Angefragt“ unter „Meine Ausleihen“ |
| 6 | Admin genehmigt | Gerät zeigt „Ausgeliehen“ |
| 7 | Admin bucht Rückgabe | Gerät wieder „Verfügbar“ |
| 8 | Schüler ruft `/verwaltung` auf | Weiterleitung zur Startseite |
