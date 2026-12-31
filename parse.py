from anthropic import Anthropic
from typing import Literal
from pydantic import BaseModel

DAY = Literal["M", "T", "W", "R", "F", "S", "U"]
CAMPUS = Literal["PO", "PZ", "HM", "CM", "SC"]

class Filters(BaseModel):
    topic: str | None
    only_days: list[DAY] | None
    exclude_days: list[DAY] | None
    earliest_start: str | None
    latest_end: str | None
    min_credits: float | None
    max_credits: float | None
    campus: list[CAMPUS] | None
    open_only: bool | None

INSTRUCTIONS = """
You turn a student's description of a class into search filters.
Use null for anything the student does not mention. Never guess.

topic: only the subject of the class, as a short phrase. Leave out days, times,
campus and credits. Use null if no subject is mentioned.

Days: M = Monday, T = Tuesday, W = Wednesday, R = Thursday, F = Friday,
S = Saturday, U = Sunday
- only_days: the class may meet only on these days ("Tuesday/Thursday classes")
- exclude_days: the class must not meet on these days ("no Fridays")

Times are 24-hour HH:MM.
- earliest_start: the class must not start before this time
- latest_end: the class must end by this time
- "morning" means latest_end 12:00
- "afternoon" means earliest_start 12:00 and latest_end 17:00
- "evening" means earliest_start 17:00
- If AM or PM is not given, choose the one that makes sense for a college class.
  "after 2" means 14:00, and "after 10" means 10:00.

Campus: PO = Pomona, PZ = Pitzer, HM = Harvey Mudd, CM = Claremont McKenna (CMC),
SC = Scripps

Credits: 1.0 is a normal full class at every campus, including Harvey Mudd.
A half-credit class is 0.5. For an exact amount, set min_credits and max_credits
to the same number.

open_only: true only if the student asks for open or available classes.
Otherwise null.

Ignore anything that does not fit a field, like "easy", "chill" or a professor's name.

Examples (every field not shown is null):

"chill stats class at Pitzer or Pomona, nothing before 10"
topic: "statistics", campus: ["PZ", "PO"], earliest_start: "10:00"

"anything open on just Tuesdays and Thursdays"
only_days: ["T", "R"], open_only: true

"half credit dance class, no Fridays, done by 3"
topic: "dance", exclude_days: ["F"], latest_end: "15:00", min_credits: 0.5, max_credits: 0.5
"""

client = Anthropic()


def parse_question(querey):
    response = client.messages.parse(
        model="claude-haiku-5-5",
        max_tokens=1024,
        system=INSTRUCTIONS,
        messages=[{"role": "user", "content": querey}],
        output_format=Filters,
    )
    if response.parsed_output is None:
        raise ValueError(f"No filters returned: {response.stop_reason}")
    return response.parsed_output.model_dump()