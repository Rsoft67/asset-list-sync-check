from sync import compare


def r(code, type="valve", serial="", location="B01"):
    return dict(code=code, type=type, serial=serial, location=location)


def test_same_serial_is_a_new_name():
    x = compare([r("PV2", serial="S1", location="B02")], [r("PV1", serial="S1")])
    assert x["renamed"] == [("PV2", "PV1")] and not x["missing_in_cmms"]


def test_other_serial_at_same_place_is_a_new_device():
    x = compare([r("PV2", serial="S2")], [r("PV1", serial="S1")])
    assert x["replaced"] == [("PV2", "PV1")] and not x["renamed"]


def test_without_serial_a_person_decides():
    assert compare([r("PV2")], [r("PV1", serial="S1")])["to_confirm"] == [("PV2", "PV1")]


def test_two_candidates_are_not_paired():
    x = compare([r("PV2"), r("PV3")], [r("PV1")])
    assert not x["to_confirm"] and sorted(x["missing_in_cmms"]) == ["PV2", "PV3"]


def test_different_field():
    assert compare([r("PV1", location="B02")], [r("PV1")])["different"] == [("PV1", "location", "B02", "B01")]


def test_open_order_on_unknown_equipment():
    o = [dict(order="W1", code="PV9", status="open"), dict(order="W2", code="PV9", status="closed")]
    assert compare([r("PV1")], [r("PV1")], o)["orders_on_unknown"] == ["W1"]
