from logcheck import new_messages, pattern


def test_changing_parts_are_masked():
    a = pattern("Order 4512 sent to 10.0.0.12:443 from /srv/app/run-7.sh")
    b = pattern("Order 98 sent to 10.0.0.9:443 from /srv/app/run-11.sh")
    assert a == b == "Order <*> sent to <*> from <*>"


def test_known_message_with_another_number_is_not_new():
    assert new_messages(["Order 12 saved"], ["Order 99 saved"]) == {}


def test_new_message_is_grouped_and_counted():
    before = ["Order 12 saved", "User logged in"]
    after = ["Order 13 saved", "Price missing for security 77", "Price missing for security 81"]
    found = new_messages(before, after)
    assert list(found) == ["Price missing for security <*>"]
    assert len(found["Price missing for security <*>"]) == 2


def test_same_words_with_another_name_is_the_same_message():
    before = ["Portfolio view opened by user martin in window main with default filter"]
    after = ["Portfolio view opened by user keller in window main with default filter"]
    assert new_messages(before, after) == {}
