from ortools.sat.python import cp_model

# ---------------------------------------------------------------------------
# 1. DATA -- pulled from the "Data" and "Week A/B Cabins" sections of the sheet
# ---------------------------------------------------------------------------

CERTS = {
    'Alex': {'R'}, 'Bailey': {'HR'}, 'Casey': {'LG', 'HR'}, 'Drew': {'HR'}, 'Emery': {'R'},
    'Finley': set(), 'Gray': {'LG', 'HR'}, 'Harper': set(), 'Indigo': {'R', 'LG'},
    'Jordan': {'LG', 'HR'}, 'Kendall': set(), 'Logan': {'HR'}, 'Morgan': {'P', 'LG'},
    'Noor': {'HR'}, 'Oakley': set(), 'Robin H': set(),
    'Parker': {'B', 'LG', 'HR'}, 'Robin T': set(),
    'Quinn': {'B'}, 'Reese': set(),
    'Sage': {'B', 'LG', 'HR'},
    'Taylor': set(), 'Val': set(),
}

# 'ranch' / 'photographer' -> cannot solo an activity
# 'day_camp' -> unavailable during CC1 and CC2
TAGS = {
    'Alex': {'ranch'}, 'Emery': {'ranch'}, 'Indigo': {'ranch'},
    'Bailey': {'day_camp'}, 'Morgan': {'photographer'},
}

# 'gender' is None for LIT/CIT (not called out as boys- or girls-only).
# 'min_age' is the lower end of each cabin's age range from the sheet (e.g. "Chip 6
# (8-11)" -> 8) -- used for the Giant's Ladder "older cabin first" priority and the
# Paintball age cutoff below.
# 'campers' is the camper headcount from the sheet -- used only for the
# campers-per-activity *count* below (not part of any constraint or the objective).
WEEK_A_CABINS = {
    'Chip 6': {'counselors': ['Alex', 'Bailey', 'Casey', 'Drew', 'Emery'], 'lit_cit': False, 'gender': 'girls', 'min_age': 8, 'campers': 6},
    'Chip 5': {'counselors': ['Finley', 'Gray', 'Harper', 'Indigo'],             'lit_cit': False, 'gender': 'girls', 'min_age': 11, 'campers': 6},
    'Chip 4': {'counselors': ['Jordan', 'Kendall', 'Logan', 'Morgan'],        'lit_cit': False, 'gender': 'girls', 'min_age': 12, 'campers': 6},
    'Ott 8':  {'counselors': ['Noor', 'Oakley', 'Robin H'],           'lit_cit': False, 'gender': 'boys', 'min_age': 8, 'campers': 6},
    'Ott 7':  {'counselors': ['Parker', 'Robin T'],                      'lit_cit': False, 'gender': 'boys', 'min_age': 10, 'campers': 7},
    'Ott 10': {'counselors': ['Quinn', 'Reese'],                          'lit_cit': False, 'gender': 'boys', 'min_age': 12, 'campers': 6},
    'LIT':    {'counselors': ['Sage'],                                    'lit_cit': True,  'gender': None, 'min_age': 15, 'campers': 9},
    'CIT':    {'counselors': ['Taylor', 'Val'],                        'lit_cit': True,  'gender': None, 'min_age': 16, 'campers': 10},
}

# Week B's own roster from the "Data" tab. Confirmed with the instructor: Week B has no
# separate LIT/CIT cabins -- those counselors (including Val and Taylor) just get
# assigned as regular cabin counselors instead, which is why they're on Chip 7/Ranch here.
WEEK_B_CABINS = {
    'Chip 7':   {'counselors': ['Alex', 'Val'],                 'lit_cit': False, 'gender': 'girls', 'min_age': 9, 'campers': 7},
    'Chip 6':   {'counselors': ['Drew', 'Finley', 'Gray'],             'lit_cit': False, 'gender': 'girls', 'min_age': 11, 'campers': 7},
    'Chip 5':   {'counselors': ['Casey', 'Indigo', 'Harper'],            'lit_cit': False, 'gender': 'girls', 'min_age': 12, 'campers': 9},
    'Chip 4':   {'counselors': ['Jordan', 'Bailey'],                   'lit_cit': False, 'gender': 'girls', 'min_age': 12, 'campers': 9},
    'Chip 3':   {'counselors': ['Morgan', 'Logan', 'Emery', 'Kendall'], 'lit_cit': False, 'gender': 'girls', 'min_age': 14, 'campers': 6},
    'Ott 10':   {'counselors': ['Parker', 'Quinn'],                  'lit_cit': False, 'gender': 'boys', 'min_age': 8, 'campers': 10},
    # Confirmed with the instructor: Ranch and Canadian are mixed (not boys- or
    # girls-only), so they're never eligible for Paintball/Jugger and never incur the
    # Karaoke boys-cabin penalty -- same treatment as gender=None, just spelled out.
    'Ranch':    {'counselors': ['Reese', 'Oakley', 'Taylor'],              'lit_cit': False, 'gender': 'mixed', 'min_age': 12, 'campers': 10},
    'Canadian': {'counselors': ['Noor', 'Robin T', 'Robin H'], 'lit_cit': False, 'gender': 'mixed', 'min_age': 14, 'campers': 10},
}

# cert requirement is (certification, number of certified counselors needed); None = no cert needed.
# 'restrict': 'boys_only' means only cabins with gender == 'boys' can be assigned it.
# 'min_age' (where present) means only cabins whose min_age is at least that high are eligible.
ACTIVITIES = {
    'Horses':          {'cert': ('R', 1),  'max_cabins': 1, 'lit_cit_only': False},
    'Zipline':         {'cert': ('HR', 2), 'max_cabins': 1, 'lit_cit_only': False},
    "Giant's Ladder":  {'cert': ('HR', 2), 'max_cabins': 1, 'lit_cit_only': False},
    'Statics Course':  {'cert': ('HR', 2), 'max_cabins': 1, 'lit_cit_only': True},
    'Rock Wall':       {'cert': ('HR', 1), 'max_cabins': 1, 'lit_cit_only': False},
    'Leap of Faith':   {'cert': ('HR', 1), 'max_cabins': 1, 'lit_cit_only': False},
    'Boating':         {'cert': ('LG', 1), 'max_cabins': 3, 'lit_cit_only': False},
    'Tubing':          {'cert': ('B', 1),  'max_cabins': 1, 'lit_cit_only': False},
    'Waterslide':      {'cert': None,      'max_cabins': 1, 'lit_cit_only': False},
    "Team's Course":   {'cert': None,      'max_cabins': 1, 'lit_cit_only': False},
    'Archery':         {'cert': None,      'max_cabins': 1, 'lit_cit_only': False},
    'Arrow Tag':       {'cert': None,      'max_cabins': 1, 'lit_cit_only': False},
    'Arts & Crafts':   {'cert': None,      'max_cabins': 1, 'lit_cit_only': False},
    'Sports Court':    {'cert': None,      'max_cabins': 4, 'lit_cit_only': False},
    'Karaoke':         {'cert': None,      'max_cabins': 1, 'lit_cit_only': False},
    'Disc Golf':       {'cert': None,      'max_cabins': 1, 'lit_cit_only': False},
    'Paintball':       {'cert': None,      'max_cabins': 1, 'lit_cit_only': False, 'restrict': 'boys_only', 'min_age': 12},
    'Jugger':          {'cert': None,      'max_cabins': 1, 'lit_cit_only': False, 'restrict': 'boys_only'},
    'Activity Field':  {'cert': None,      'max_cabins': 4, 'lit_cit_only': False},

    # Camp-wide blackout events -- see BLACKOUT_SLOTS below. 'max_cabins' is set high
    # enough to cover every cabin in either week, since all of them are forced into
    # these at once rather than competing for a spot. 'cert' is left as None for the
    # swim blocks even though the sheet lists a lifeguard-level requirement for them
    # (e.g. "LG (4/5)") -- the model only has one tier of LG certification, not the
    # finer WSI levels the sheet distinguishes, so that detail isn't captured.
    'Camp Out':    {'cert': None, 'max_cabins': 100, 'lit_cit_only': False},
    'Regatta':     {'cert': None, 'max_cabins': 100, 'lit_cit_only': False},
    'Swim Test':   {'cert': None, 'max_cabins': 100, 'lit_cit_only': False},
    'Island Swim': {'cert': None, 'max_cabins': 100, 'lit_cit_only': False},
}

# All the certifications any activity actually requires -- used by the camp-wide
# cert-availability check below.
CERT_TYPES = {'R', 'HR', 'LG', 'B'}

# Per the team: these are campers' favorite activities. Rewarded in the objective below.
FAVORITE_ACTIVITIES = {'Horses', 'Zipline', 'Tubing'}

DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
PERIODS = ['CC1', 'CC2', 'CC3']
SLOTS = [(d, p) for d in DAYS for p in PERIODS]

# Camp-wide blackout events -- every cabin is forced into these instead of being left
# open to the solver. Camp Out/Regatta are taken from the spreadsheet's own schedule
# tab. Swim Test and Island Swim are per the instructor: both are run early in the week
# (Monday and Tuesday) so the camp can assess who can swim before anything else depends
# on it -- the exact single period (CC1) is an assumption, since that level of detail
# wasn't specified.
BLACKOUT_SLOTS = {
    ('Mon', 'CC1'): 'Swim Test',
    ('Tue', 'CC1'): 'Island Swim',
    ('Wed', 'CC3'): 'Camp Out',
    ('Fri', 'CC3'): 'Regatta',
}

# ASSUMPTION -- confirm with the team: the sheet just says Team's Course is for
# "LIT/CIT/TRIPS... early in week," without defining "early." Taken here as Monday or
# Tuesday. (There's no modeled "TRIPS" group, so this only applies to LIT/CIT.)
EARLY_WEEK_DAYS = {'Mon', 'Tue'}


def age_rank(cabins, cabin):
    """0 = the oldest cabin this week, rising by 1 for each cabin with a strictly
    younger minimum age. Used only for the Giant's Ladder priority below."""
    this_age = cabins[cabin]['min_age']
    return sum(1 for info in cabins.values() if info['min_age'] > this_age)


def cert_supply(cabins, cert, period):
    """How many counselors camp-wide (for this week's roster) hold `cert` and are on
    duty during `period`."""
    count = 0
    for info in cabins.values():
        for name in info['counselors']:
            if cert not in CERTS.get(name, set()):
                continue
            if 'day_camp' in TAGS.get(name, set()) and period in ('CC1', 'CC2'):
                continue
            count += 1
    return count


def cabin_eligible(cabins, cabin, activity):
    """Gender and minimum-age restrictions, on top of the lit_cit_only check."""
    info = ACTIVITIES[activity]
    restrict = info.get('restrict')
    if restrict == 'boys_only' and cabins[cabin]['gender'] != 'boys':
        return False
    min_age = info.get('min_age')
    if min_age is not None and cabins[cabin]['min_age'] < min_age:
        return False
    return True


def home_can_cover(cabins, cabin, activity, period):
    """Can this cabin's own on-duty counselors satisfy the activity's cert requirement?"""
    req = ACTIVITIES[activity]['cert']
    if req is None:
        return True
    cert, need = req
    on_duty = [n for n in cabins[cabin]['counselors']
               if not ('day_camp' in TAGS.get(n, set()) and period in ('CC1', 'CC2'))]
    qualified = [n for n in on_duty if cert in CERTS.get(n, set())]
    if len(qualified) < need:
        return False
    solo_restricted = {'ranch', 'photographer'}
    if len(on_duty) < 2 and any(TAGS.get(n, set()) & solo_restricted for n in qualified):
        return False
    return True


# ---------------------------------------------------------------------------
# 2. MODEL
# ---------------------------------------------------------------------------

def build_and_solve(cabins):
    model = cp_model.CpModel()
    x = {}

    for cabin in cabins:
        for act in ACTIVITIES:
            # HARD: LIT/CIT-only activities (Statics Course) never even get a variable
            # for a regular cabin -- the solver has no way to pick an invalid option.
            if ACTIVITIES[act]['lit_cit_only'] and not cabins[cabin]['lit_cit']:
                continue
            # HARD: boys-only activities (Paintball, Jugger) never get a variable for a
            # non-boys cabin, and Paintball's 12+ age cutoff never gets a variable for a
            # too-young cabin -- same idea, the option just doesn't exist.
            if not cabin_eligible(cabins, cabin, act):
                continue
            for slot in SLOTS:
                # HARD: LIT/CIT must do Team's Course early in the week, if at all --
                # no variable exists for a LIT/CIT cabin doing it outside EARLY_WEEK_DAYS.
                if act == "Team's Course" and cabins[cabin]['lit_cit'] and slot[0] not in EARLY_WEEK_DAYS:
                    continue
                x[cabin, act, slot] = model.NewBoolVar(f'x_{cabin}_{act}_{slot}')

    # HARD 1: each cabin does exactly one activity per slot
    for cabin in cabins:
        for slot in SLOTS:
            options = [x[cabin, act, slot] for act in ACTIVITIES if (cabin, act, slot) in x]
            model.AddExactlyOne(options)

    # HARD 2: camp-wide blackout events (Swim Test, Island Swim, Camp Out, Regatta) are
    # forced for every cabin, not chosen by the solver -- see BLACKOUT_SLOTS.
    for slot, act in BLACKOUT_SLOTS.items():
        for cabin in cabins:
            if (cabin, act, slot) in x:
                model.Add(x[cabin, act, slot] == 1)

    # HARD 3: activity capacity (max cabins that can run it at once)
    for act in ACTIVITIES:
        cap = ACTIVITIES[act]['max_cabins']
        for slot in SLOTS:
            users = [x[cabin, act, slot] for cabin in cabins if (cabin, act, slot) in x]
            if users:
                model.Add(sum(users) <= cap)

    # HARD 4: certification requirements, camp-wide. However many activities are running
    # in a slot that need (say) HR-certified counselors, the total number needed can never
    # exceed how many HR-certified, on-duty counselors actually exist at camp that period.
    for slot in SLOTS:
        _, period = slot
        for cert in CERT_TYPES:
            demand_terms = []
            for (cabin, act, s), var in x.items():
                if s != slot:
                    continue
                req = ACTIVITIES[act]['cert']
                if req is not None and req[0] == cert:
                    demand_terms.append(req[1] * var)
            if demand_terms:
                model.Add(sum(demand_terms) <= cert_supply(cabins, cert, period))

    # HARD 5: a favorite activity is only ever given to a cabin whose own on-duty
    # counselors can already cover it -- never worth borrowing a counselor just to
    # squeeze in a favorite.
    for (cabin, act, slot), var in x.items():
        if act in FAVORITE_ACTIVITIES and not home_can_cover(cabins, cabin, act, slot[1]):
            model.Add(var == 0)

    # SOFT: minimize repeated activities per cabin across the week (variety), minimize
    # "borrowed counselor" assignments (stay-with-cabin preference), maximize
    # favorite-activity assignments (Horses, Zipline, Tubing), prefer girls cabins for
    # Karaoke, and prefer older cabins for Giant's Ladder. Hard constraint #4 above
    # guarantees a certified counselor exists *somewhere* at camp for every assignment;
    # the borrow term here only tracks (and minimizes) how often it isn't the cabin's
    # own counselor, meaning someone else's counselor would have to be pulled away to
    # cover it. Weights (variety 3 > favorites 2 > borrowed-counselor/Karaoke-priority 1,
    # Giant's-Ladder-priority scales by age_rank) are a judgment call, not something
    # derived from the sheet.
    penalty_terms = []

    for cabin in cabins:
        for act in ACTIVITIES:
            occurrences = [x[cabin, act, slot] for slot in SLOTS if (cabin, act, slot) in x]
            if not occurrences:
                continue
            excess = model.NewIntVar(0, len(occurrences), f'excess_{cabin}_{act}')
            model.Add(excess >= sum(occurrences) - 1)
            penalty_terms.append(3 * excess)

    for (cabin, act, slot), var in x.items():
        if not home_can_cover(cabins, cabin, act, slot[1]):
            penalty_terms.append(var)

    for (cabin, act, slot), var in x.items():
        if act in FAVORITE_ACTIVITIES:
            penalty_terms.append(-2 * var)  # bonus (negative penalty) per favorite assigned

    # Karaoke: girls cabins get priority, but boys cabins can still do it if needed --
    # a soft preference, not a hard restriction. A small cost on a boys cabin taking it
    # makes the solver prefer a girls cabin whenever one is available for that slot.
    for (cabin, act, slot), var in x.items():
        if act == 'Karaoke' and cabins[cabin]['gender'] == 'boys':
            penalty_terms.append(var)

    # Giant's Ladder: "older cabin first, younger if needed." Cost = that cabin's
    # age_rank (0 for the oldest cabin this week, rising for each younger one), so the
    # oldest cabin is free to take it and every step younger costs more -- a strong but
    # not absolute preference, since a young cabin can still get it if that's the only
    # option left (e.g. everyone older is already busy or ineligible).
    for (cabin, act, slot), var in x.items():
        if act == "Giant's Ladder":
            rank = age_rank(cabins, cabin)
            if rank:
                penalty_terms.append(rank * var)

    model.Minimize(sum(penalty_terms))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 15
    solver.parameters.num_search_workers = 8
    status = solver.Solve(model)
    return model, solver, x, status


# ---------------------------------------------------------------------------
# 3. REPORT
# ---------------------------------------------------------------------------

def campers_per_activity(cabins, solver, x):
    """Total camper headcount assigned to each activity, summed across the whole week.
    This is just a count for looking at balance by eye -- it isn't a constraint and
    isn't part of the objective, so it has no effect on what the solver picks."""
    totals = {}
    for (cabin, act, _), var in x.items():
        if solver.Value(var):
            totals[act] = totals.get(act, 0) + cabins[cabin]['campers']
    return totals


def report(cabins, solver, x, status, label=""):
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print(f"{label}: No feasible schedule found -- constraints are too tight somewhere.")
        return

    print(f"{label}: Solve status: {solver.StatusName(status)}   "
          f"Objective (penalty) value: {solver.ObjectiveValue()}")

    borrow_count = 0
    for slot in SLOTS:
        _, period = slot
        for cabin in cabins:
            for act in ACTIVITIES:
                if (cabin, act, slot) in x and solver.Value(x[cabin, act, slot]):
                    if not home_can_cover(cabins, cabin, act, period):
                        borrow_count += 1

    print(f"{label}: Total slots needing a borrowed counselor: {borrow_count} "
          f"out of {len(cabins) * len(SLOTS)}")

    print(f"{label}: Campers per activity this week:")
    totals = campers_per_activity(cabins, solver, x)
    for act, count in sorted(totals.items(), key=lambda kv: -kv[1]):
        print(f"  {act:18s} {count}")

    # sanity check: confirm every cabin/slot really got exactly one activity
    for cabin in cabins:
        for slot in SLOTS:
            count = sum(solver.Value(x[cabin, act, slot])
                        for act in ACTIVITIES if (cabin, act, slot) in x)
            assert count == 1, f"BUG: {cabin} at {slot} has {count} activities assigned"
    print(f"{label}: Validity check passed -- every cabin has exactly one activity in every slot.")


def export_xlsx_sheet(cabins, solver, x, status, workbook, sheet_title):
    """Write a formatted cabin x slot grid into a new sheet of an existing workbook."""
    from openpyxl.styles import Font, PatternFill

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print(f"{sheet_title}: No feasible schedule to export.")
        return

    ws = workbook.create_sheet(title=sheet_title)

    header_font = Font(bold=True)
    borrow_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")

    header = ["Cabin"] + [f"{day} {period}" for day, period in SLOTS]
    ws.append(header)
    for cell in ws[1]:
        cell.font = header_font

    for cabin in cabins:
        row = [cabin]
        borrowed_flags = []
        for slot in SLOTS:
            day, period = slot
            assigned = None
            for act in ACTIVITIES:
                if (cabin, act, slot) in x and solver.Value(x[cabin, act, slot]):
                    assigned = act
                    break
            borrowed_flags.append(assigned is not None and not home_can_cover(cabins, cabin, assigned, period))
            row.append(assigned or "")
        ws.append(row)
        r = ws.max_row
        for i, borrowed in enumerate(borrowed_flags, start=2):
            if borrowed:
                ws.cell(row=r, column=i).fill = borrow_fill

    ws.column_dimensions['A'].width = 10
    for col_idx in range(2, 2 + len(SLOTS)):
        ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = 18

    # Campers-per-activity count, appended below the grid -- a plain count for looking
    # at balance by eye, not a rule, so it doesn't affect the schedule above it.
    ws.append([])
    ws.append(["Campers per activity (this week)"])
    ws.cell(row=ws.max_row, column=1).font = header_font
    ws.append(["Activity", "Campers"])
    for cell in ws[ws.max_row]:
        cell.font = header_font
    totals = campers_per_activity(cabins, solver, x)
    for act, count in sorted(totals.items(), key=lambda kv: -kv[1]):
        ws.append([act, count])


if __name__ == "__main__":
    try:
        from openpyxl import Workbook
    except ImportError:
        print("openpyxl isn't installed. Run: pip install openpyxl")
        raise SystemExit(1)

    wb = Workbook()
    wb.remove(wb.active)  # drop the default blank sheet; each week gets its own

    for label, cabins in [("Week A", WEEK_A_CABINS), ("Week B", WEEK_B_CABINS)]:
        model, solver, x, status = build_and_solve(cabins)
        report(cabins, solver, x, status, label=label)
        export_xlsx_sheet(cabins, solver, x, status, wb, label)
        print()

    path = "camp_schedule.xlsx"
    wb.save(path)
    print(f"Schedule written to {path} -- open directly in Excel, no import needed. "
          "Yellow cells mark 'borrowed counselor' slots. Week A and Week B are separate tabs.")
