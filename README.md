# Summer Camp Activity Scheduler

Builds a week-long activity schedule for summer camp cabins using Google OR-Tools (CP-SAT).

## The problem

Each cabin needs one activity in each of 15 slots (5 days, 3 periods a day). The schedule has to respect
counselor certifications, activity capacity, age and group restrictions, and fixed camp-wide events.
Our first attempt used Excel Solver, which could not handle a problem of this size.

## Approach

Every (cabin, activity, slot) choice is a yes/no variable.

**Hard rules** include one activity per cabin per slot, capacity limits, enough certified counselors on duty,
and restricted activities.

**Preferences** are weighted: avoid repeats, favor popular activities, keep cabins with their own counselors,
and apply priority rules for Karaoke and Giant's Ladder.

## Result

Two weeks with 8 cabins each, 240 cabin-slots in total. The solver found an optimal schedule for both weeks
under this model, with only 4 slots needing a counselor from another cabin.

## Run it

```bash
pip install ortools openpyxl
python script.py
```

The schedules are written to `camp_schedule.xlsx`.

## Limitations

Certification checks count qualified counselors across camp. They do not assign a specific person to each
activity, so one counselor could be counted twice in the same slot.

Counselor names in this repository are fictional.
