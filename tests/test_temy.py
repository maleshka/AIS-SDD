# SDD: generované z specification 0.4.0 · contract API-Temy 0.1.0 (approved) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""Acceptance testy pre spec/stories/features/US-003.feature (SC-003-01 … SC-003-06), BR-011…BR-013, QR-007, QR-009.
Ukážkové témy (nahrady.ukazkove_temy): T1 kapacita 1 voľná, T2 plná (2/2), T3 kapacita 2, T4 po termíne."""

import threading

STUDENT, STUDENT2, VYU = "t-student-1", "t-student-2", "t-vyucujuci-1"
T1, T2, T3, T4 = (f"6f1c3a52-0000-4000-8000-00000000000{i}" for i in range(1, 5))


def zvol(api, token, tema):
    return api.volaj("PUT", "/api/v1/temy/moja", token, json={"temaId": tema})


def obsadenost(api, tema):
    return next(t["obsadenost"] for t in api.volaj("GET", "/api/v1/temy", STUDENT).json()["polozky"] if t["id"] == tema)


def test_SC_003_01_student_sa_prihlasi_na_volnu_temu(api):
    assert obsadenost(api, T3) == 0
    r = zvol(api, STUDENT, T3)
    assert r.status_code == 200 and r.json()["tema"]["id"] == T3
    assert api.volaj("GET", "/api/v1/temy/moja", STUDENT).json()["tema"]["id"] == T3
    assert obsadenost(api, T3) == 1


def test_SC_003_02_na_obsadenu_temu_sa_nemozno_prihlasit(api):
    r = zvol(api, STUDENT, T2)
    assert r.status_code == 409 and r.json()["pravidlo"] == "BR-012"
    assert api.volaj("GET", "/api/v1/temy/moja", STUDENT).json()["tema"] is None


def test_SC_003_03_student_zmeni_temu(api):
    zvol(api, STUDENT, T1)
    assert obsadenost(api, T1) == 1
    r = zvol(api, STUDENT, T3)
    assert r.status_code == 200 and r.json()["tema"]["id"] == T3
    assert obsadenost(api, T1) == 0 and obsadenost(api, T3) == 1


def test_BR_011_opakovana_volba_tej_istej_temy_nic_nezmeni(api):
    zvol(api, STUDENT, T3)
    assert zvol(api, STUDENT, T3).status_code == 200
    assert obsadenost(api, T3) == 1


def test_SC_003_04_po_termine_sa_nemozno_prihlasit(api):
    r = zvol(api, STUDENT, T4)
    assert r.status_code == 409 and r.json()["pravidlo"] == "BR-013"
    tema4 = next(t for t in api.volaj("GET", "/api/v1/temy", STUDENT).json()["polozky"] if t["id"] == T4)
    assert tema4["otvorena"] is False


def test_SC_003_05_student_sa_odhlasi_z_temy(api):
    zvol(api, STUDENT, T1)
    assert api.volaj("DELETE", "/api/v1/temy/moja", STUDENT).status_code == 204
    assert api.volaj("GET", "/api/v1/temy/moja", STUDENT).json()["tema"] is None
    assert obsadenost(api, T1) == 0
    assert api.volaj("DELETE", "/api/v1/temy/moja", STUDENT).status_code == 404


def test_SC_003_06_o_posledne_miesto_rozhodne_prve_prihlasenie(api):
    vysledky = []
    vlakna = [threading.Thread(target=lambda t=t: vysledky.append(zvol(api, t, T1).status_code)) for t in (STUDENT, STUDENT2)]
    for v in vlakna:
        v.start()
    for v in vlakna:
        v.join()
    assert sorted(vysledky) == [200, 409]
    assert obsadenost(api, T1) == 1


def test_BR_013_nemozno_zmenit_ani_neexistujuca_tema(api):
    assert zvol(api, STUDENT, "6f1c3a52-0000-4000-8000-0000000000ff").status_code == 404


def test_QR_007_temy_iba_pre_studenta(api):
    assert api.volaj("GET", "/api/v1/temy").status_code == 401
    assert zvol(api, VYU, T3).status_code == 403


def test_QR_009_pri_nedostupnom_uis_503(api, uis):
    uis.nedostupny = True
    assert zvol(api, STUDENT, T3).status_code == 503
    uis.nedostupny = False
    assert api.volaj("GET", "/api/v1/temy/moja", STUDENT).json()["tema"] is None
