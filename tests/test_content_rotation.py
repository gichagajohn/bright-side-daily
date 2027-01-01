from agents.content_agent import ContentAgent


def test_cinematic_quotes_do_not_reset_when_inventory_is_low():
    agent = ContentAgent.__new__(ContentAgent)
    agent._get_remaining = lambda category: list(range(29))
    reset = []
    agent._regenerate_category = lambda category: reset.append(category)

    agent._check_low_inventory("cinematic_quotes")

    assert reset == []


def test_other_categories_keep_existing_low_inventory_reset():
    agent = ContentAgent.__new__(ContentAgent)
    agent._get_remaining = lambda category: list(range(29))
    reset = []
    agent._regenerate_category = lambda category: reset.append(category)

    agent._check_low_inventory("motivational_quotes")

    assert reset == ["motivational_quotes"]
