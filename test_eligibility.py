from eligibility import check_all


def status(profile):
    return {r["scheme"]: r["status"] for r in check_all(profile)}


def test_student_gets_atal_pension():
    p = dict(age=21, gender="female", occupation="student", has_land=False,
             is_poor=False, has_lpg=True, has_bank=True, taxpayer=False)
    s = status(p)
    assert s["Atal Pension Yojana"] == "eligible"
    assert s["PM-KISAN"] == "not_eligible"


def test_farmer_gets_pm_kisan():
    p = dict(age=45, gender="male", occupation="kisan", has_land=True)
    assert status(p)["PM-KISAN"] == "eligible"


def test_missing_info_is_maybe():
    s = status({"age": 30, "gender": "female"})
    assert s["PM Ujjwala Yojana"] == "maybe"


def test_senior_gets_ayushman():
    assert status({"age": 72})["Ayushman Bharat PM-JAY"] == "eligible"


def test_girl_child_sukanya():
    assert status({"age": 7, "gender": "female"})["Sukanya Samriddhi Yojana"] == "eligible"


def test_jan_dhan_only_without_bank():
    assert status({"age": 30, "has_bank": False})["PM Jan Dhan Yojana"] == "eligible"
    assert status({"age": 30, "has_bank": True})["PM Jan Dhan Yojana"] == "not_eligible"


def test_insurance_age_limits():
    s = status({"age": 60, "has_bank": True})
    assert s["PM Suraksha Bima Yojana"] == "eligible"
    assert s["PM Jeevan Jyoti Bima Yojana"] == "not_eligible"


def test_mudra_and_fasal_bima():
    assert status({"has_business": True})["PM Mudra Yojana"] == "eligible"
    assert status({"occupation": "kisan"})["PM Fasal Bima Yojana"] == "eligible"
