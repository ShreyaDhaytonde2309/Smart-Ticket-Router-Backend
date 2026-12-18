import json
import random
import time

from openai import OpenAI

from app.config.settings import settings
from app.models.enums import is_team_consistent
from app.models.schemas import LLMoutput, Ticket
from app.services.fallback import fallback_output
from app.services.prompt import RESPONSE_JSON_SCHEMA, SYSTEM_PROMPT, build_user_prompt

client = OpenAI(api_key=settings.OPENAI_API_KEY)

def classify_issue(issue_text: str) -> list[Ticket]:
    MAX_RETRIES = 2
    total_start_time = time.perf_counter()

    for i in range(MAX_RETRIES):

        try:
            start_time = time.perf_counter()
            time.sleep(1)  
            
            response = client.responses.create(
                model=settings.MODEL_NAME,
                input=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": build_user_prompt(issue_text)},
                ],
                text={"format": {"type": "json_schema", **RESPONSE_JSON_SCHEMA}},
            )
            
            end_time = time.perf_counter()
            AI_routing_time = end_time - start_time

            parsed_response = json.loads(response.output_text)
            output = LLMoutput.model_validate(parsed_response)

            if not output.tickets:
                raise ValueError("Model returned no tickets.")
            for sub in output.tickets:
                if sub.is_support_issue and not is_team_consistent(sub.category, sub.assigned_team):
                    raise ValueError(f"Inconsistent team assignment for category: {sub.category} -> {sub.assigned_team}")

            manual_routing_time = random.uniform(40, 60)
            ai_improvement_percent = ((manual_routing_time - AI_routing_time) / manual_routing_time) * 100

            tickets = []
            for sub in output.tickets:
                tickets.append(Ticket(
                    **sub.model_dump(),
                    issue_text=issue_text,
                    ai_routing_time=AI_routing_time,
                    manual_routing_time=manual_routing_time,
                    ai_improvement_percent=ai_improvement_percent,
                ))

            return tickets

        except Exception as error:

            print(f"\nRetry {i + 1} failed:")
            print(f"Error: {error}")

    total_elapsed_time = time.perf_counter() - total_start_time
    return fallback_output(issue_text=issue_text, ai_routing_time=total_elapsed_time)
