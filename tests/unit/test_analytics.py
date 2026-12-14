from types import SimpleNamespace

from app.analytics_service import summarize_calculations


def sample_records():
    return [
        SimpleNamespace(id=1, a=20, b=10, type="add", result=30),
        SimpleNamespace(id=2, a=5, b=5, type="add", result=10),
        SimpleNamespace(id=3, a=10, b=5, type="multiply", result=50),
    ]


def test_total_calculations():
    assert summarize_calculations(sample_records())[
        "total_calculations"
    ] == 3


def test_average_result():
    assert summarize_calculations(sample_records())[
        "average_result"
    ] == 30


def test_average_operand():
    assert summarize_calculations(sample_records())[
        "average_operand"
    ] == 9.17


def test_favorite_operation():
    assert summarize_calculations(sample_records())[
        "favorite_operation"
    ] == "add"


def test_operation_breakdown():
    assert summarize_calculations(sample_records())[
        "operation_breakdown"
    ] == {
        "add": 2,
        "sub": 0,
        "multiply": 1,
        "divide": 0,
    }


def test_recent_calculations():
    recent = summarize_calculations(sample_records())[
        "recent_calculations"
    ]
    assert [item.id for item in recent] == [3, 2, 1]


def test_recent_calculations_limit():
    records = [
        SimpleNamespace(id=i, a=1, b=1, type="add", result=2)
        for i in range(1, 11)
    ]
    recent = summarize_calculations(records)["recent_calculations"]
    assert [item.id for item in recent] == [10, 9, 8, 7, 6]


def test_empty_history():
    report = summarize_calculations([])
    assert report["total_calculations"] == 0
    assert report["average_result"] is None
    assert report["average_operand"] is None
    assert report["favorite_operation"] is None
    assert report["recent_calculations"] == []
    assert all(v == 0 for v in report["operation_breakdown"].values())
