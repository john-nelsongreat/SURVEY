from dataclasses import dataclass


@dataclass
class SurveySection:
    name: str
    required: bool = True


SURVEY_FLOW = [
    SurveySection("personal"),
    SurveySection("participation"),
    SurveySection("learner_type"),
    SurveySection("program_details"),
    SurveySection("submission"),
]


def get_survey_flow():
    return SURVEY_FLOW
