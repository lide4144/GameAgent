from game_agent.domain import Phase, Role, TaskResult, GamePrompt, GDD


def test_phase_enum_values():
    assert Phase.DESIGN.value == "design"
    assert Phase.RED.value == "red"
    assert Phase.GREEN.value == "green"


def test_role_enum_values():
    assert Role.DESIGNER.value == "designer"
    assert Role.PROGRAMMER.value == "programmer"


def test_task_result_defaults():
    result = TaskResult(success=True, output="gdd written")
    assert result.success is True
    assert result.output == "gdd written"
    assert result.error is None


def test_game_prompt_creation():
    prompt = GamePrompt(text="make a pong game")
    assert prompt.text == "make a pong game"


def test_gdd_creation():
    gdd = GDD(title="Pong", description="A paddle game", mechanics=["ball bounces"])
    assert gdd.title == "Pong"
    assert gdd.mechanics == ["ball bounces"]
