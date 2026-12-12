from .models import HOUSES, SubmissionRequest

def parse_submission(data):
    request = SubmissionRequest.model_validate(data)
    if set(request.houses) != set(HOUSES):
        raise ValueError("Exactly houses A, B, C, and D must be included.")
    return request
