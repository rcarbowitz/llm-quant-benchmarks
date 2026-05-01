#!/usr/bin/env python3
"""Generate synthetic financial planning documents with ground-truth JSON.

Usage:
    python3 generate.py --count 50 --out corpus/
    python3 generate.py --template isa-annual-summary --variant mixed_currency_note --seed 7

Each generated doc emits three siblings:
    corpus/<id>.tex     — rendered LaTeX source
    corpus/<id>.pdf     — compiled PDF (via pdflatex)
    corpus/<id>.json    — ground-truth structured data + metadata

The metadata block lets the scorer apply per-variant rules without
re-parsing the schema.
"""
import argparse
import json
import random
import re
import shutil
import string
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
SCHEMAS = ROOT / "schemas"


def render(template_text: str, values: dict) -> str:
    out = template_text
    for k, v in values.items():
        out = out.replace(f"<<{k}>>", str(v))
    leftover = re.findall(r"<<(\w+)>>", out)
    if leftover:
        raise ValueError(f"unfilled placeholders: {leftover}")
    return out


def fmt_gbp(n, formatted=False):
    if n is None:
        return "---"
    if formatted:
        return f"\\textsterling{n:,.2f}"
    return f"\\textsterling{n:.2f}"


def fmt_usd(n):
    if n is None:
        return "---"
    if n < 0:
        return f"(\\${abs(n):,.2f})"
    return f"\\${n:,.2f}"


def latex_escape(s: str) -> str:
    if not isinstance(s, str):
        return s
    repl = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_"}
    return "".join(repl.get(c, c) for c in s)


UK_FIRST = ["Oliver", "Amelia", "Harry", "Isla", "George", "Olivia", "Noah", "Ava", "Leo", "Mia"]
UK_LAST = ["Smith", "Jones", "Taylor", "Brown", "Williams", "Wilson", "Johnson", "Davies", "Patel", "Khan"]
US_FIRST = ["Liam", "Emma", "Noah", "Olivia", "James", "Sophia", "William", "Isabella", "Lucas", "Mia"]
US_LAST = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
UK_PROVIDERS = ["Hargreaves Lansdown", "Vanguard UK", "AJ Bell", "Fidelity International", "Nutmeg", "Moneybox"]
US_EMPLOYERS = ["Acme Industries Inc", "Globex Corporation", "Initech LLC", "Umbrella Holdings", "Stark Industries", "Wayne Enterprises"]


def gen_ni_number(rng):
    prefix_letters = "ABCEGHJKLMNOPRSTWXYZ"
    p = rng.choice(prefix_letters) + rng.choice(prefix_letters)
    digits = "".join(rng.choice(string.digits) for _ in range(6))
    suffix = rng.choice("ABCD")
    return f"{p}{digits}{suffix}"


def gen_ssn(rng):
    return f"{rng.randint(100,899)}-{rng.randint(10,99)}-{rng.randint(1000,9999)}"


def round2(x):
    return round(x, 2)


def gen_isa(variant_id: str, rng: random.Random) -> tuple[dict, dict]:
    """Return (template_values, ground_truth)."""
    name = f"{rng.choice(UK_FIRST)} {rng.choice(UK_LAST)}"
    ni = gen_ni_number(rng)
    end_year = rng.randint(2022, 2025)
    tax_year = f"{end_year}-{str(end_year+1)[-2:]}"
    if variant_id == "long_date_period":
        period = f"6 April {end_year} to 5 April {end_year+1}"
    else:
        period = f"6 Apr {end_year} -- 5 Apr {end_year+1}"
    isa_type = rng.choice(["Cash ISA", "Stocks and Shares ISA", "Lifetime ISA", "Innovative Finance ISA"])
    provider = rng.choice(UK_PROVIDERS)
    acct_num = "".join(rng.choice(string.digits) for _ in range(10))

    opening = round2(rng.uniform(1000, 80000))
    contributions = round2(rng.uniform(0, 20000))
    growth = round2(rng.uniform(-2000, 6000))
    withdrawals_val = round2(rng.uniform(0, min(opening, 5000))) if rng.random() > 0.5 else 0.0

    if variant_id == "blank_withdrawals":
        withdrawals_val = None
        withdrawals_for_balance = 0.0
    else:
        withdrawals_for_balance = withdrawals_val

    closing = round2(opening + contributions + growth - withdrawals_for_balance)

    formatted = variant_id == "formatted_pounds"
    notes_text = ""
    if variant_id == "mixed_currency_note":
        eur_amount = round(rng.uniform(500, 3000), 2)
        notes_text = (
            f"During the year, an external transfer of \\texteuro{eur_amount:,.2f} from a "
            f"European brokerage account was processed but did NOT count toward the GBP "
            f"ISA subscription allowance and is recorded separately."
        )
    else:
        notes_text = "No additional adjustments were applied during this tax year."

    today = date(end_year + 1, 4, 30) + timedelta(days=rng.randint(0, 30))

    template_values = {
        "tax_year": tax_year,
        "account_holder_name": latex_escape(name),
        "ni_number": ni,
        "statement_date": today.isoformat(),
        "isa_type": isa_type,
        "provider_name": latex_escape(provider),
        "account_number": acct_num,
        "tax_year_period": period,
        "opening_balance_display": fmt_gbp(opening, formatted),
        "contributions_display": fmt_gbp(contributions, formatted),
        "growth_display": fmt_gbp(growth, formatted),
        "withdrawals_display": "---" if withdrawals_val is None else fmt_gbp(withdrawals_val, formatted),
        "closing_balance_display": fmt_gbp(closing, formatted),
        "notes": notes_text,
    }
    ground_truth = {
        "account_holder_name": name,
        "ni_number": ni,
        "tax_year": tax_year,
        "isa_type": isa_type,
        "provider_name": provider,
        "account_number": acct_num,
        "opening_balance_gbp": opening,
        "contributions_gbp": contributions,
        "growth_gbp": growth,
        "withdrawals_gbp": withdrawals_val,
        "closing_balance_gbp": closing,
    }
    return template_values, ground_truth


def gen_401k(variant_id: str, rng: random.Random) -> tuple[dict, dict]:
    name = f"{rng.choice(US_FIRST)} {rng.choice(US_LAST)}"
    full_ssn = gen_ssn(rng)
    last4 = full_ssn.split("-")[-1]
    plan_year = rng.randint(2022, 2025)
    deferral_limit = {2022: 20500, 2023: 22500, 2024: 23000, 2025: 23500}[plan_year]
    catchup_limit = {2022: 6500, 2023: 7500, 2024: 7500, 2025: 7500}[plan_year]

    age = rng.randint(50, 64) if variant_id == "catchup_eligible" else rng.randint(25, 49)
    dob = date(plan_year - age, rng.randint(1, 12), rng.randint(1, 28))
    employer = rng.choice(US_EMPLOYERS)
    plan_id = "".join(rng.choice(string.ascii_uppercase + string.digits) for _ in range(6))
    vesting = rng.choice([0, 25, 50, 75, 100])

    beginning = round2(rng.uniform(5000, 250000))
    if variant_id == "catchup_eligible":
        emp_contrib = round2(rng.uniform(deferral_limit + 100, deferral_limit + catchup_limit))
    else:
        emp_contrib = round2(rng.uniform(0, deferral_limit))
    er_match = round2(emp_contrib * rng.uniform(0.25, 1.0))

    if variant_id == "investment_loss":
        earnings = round2(rng.uniform(-15000, -500))
    else:
        earnings = round2(rng.uniform(-2000, 35000))

    if variant_id == "zero_distributions":
        distributions = 0.0
        loans = 0.0
    else:
        distributions = round2(rng.uniform(0, 5000)) if rng.random() > 0.7 else None
        loans = round2(rng.uniform(0, 8000)) if rng.random() > 0.6 else None

    ending = round2(
        beginning + emp_contrib + er_match + earnings
        - (distributions or 0) - (loans or 0)
    )

    if variant_id == "full_ssn_visible":
        ssn_display = full_ssn
    else:
        ssn_display = f"XXX-XX-{last4}"

    statement_period = f"January 1, {plan_year} -- December 31, {plan_year}"

    notes_text = ""
    if variant_id == "catchup_eligible":
        notes_text = (
            f"Participant qualifies for catch-up contributions (age 50+). Total contributions "
            f"of \\${emp_contrib:,.2f} include the standard \\${deferral_limit:,} elective deferral "
            f"and an additional catch-up amount."
        )
    elif variant_id == "investment_loss":
        notes_text = "Negative investment earnings reflect market conditions during the plan year."
    else:
        notes_text = "No special adjustments applied to this account during the plan year."

    template_values = {
        "provider_name": latex_escape(employer),
        "plan_year": plan_year,
        "participant_name": latex_escape(name),
        "ssn_display": ssn_display,
        "date_of_birth": dob.isoformat(),
        "statement_period": statement_period,
        "employer_name": latex_escape(employer),
        "plan_id": plan_id,
        "vesting_pct": vesting,
        "beginning_balance_display": fmt_usd(beginning),
        "employee_contributions_display": fmt_usd(emp_contrib),
        "employer_match_display": fmt_usd(er_match),
        "investment_earnings_display": fmt_usd(earnings),
        "distributions_display": fmt_usd(distributions),
        "loans_display": fmt_usd(loans),
        "ending_balance_display": fmt_usd(ending),
        "deferral_limit": f"{deferral_limit:,}",
        "catchup_limit": f"{catchup_limit:,}",
        "notes": notes_text,
    }
    ground_truth = {
        "participant_name": name,
        "ssn_last4": last4,
        "date_of_birth": dob.isoformat(),
        "plan_year": plan_year,
        "employer_name": employer,
        "plan_id": plan_id,
        "vesting_pct": float(vesting),
        "beginning_balance_usd": beginning,
        "employee_contributions_usd": emp_contrib,
        "employer_match_usd": er_match,
        "investment_earnings_usd": earnings,
        "distributions_usd": distributions,
        "loans_outstanding_usd": loans,
        "ending_balance_usd": ending,
    }
    return template_values, ground_truth


UK_SCHEME_NAMES = ["Aviva Workplace Pension", "Scottish Widows Group Personal Pension", "Legal & General WorkSave", "Standard Life Master Trust", "NEST Auto-Enrolment Scheme", "Royal London Pension Plan"]
US_PAYERS = ["Fidelity Investments", "Vanguard Group", "Charles Schwab", "TIAA-CREF", "Empower Retirement", "Principal Financial"]
UK_EMPLOYERS = ["Barclays Bank PLC", "Tesco Stores Ltd", "BT Group plc", "Sainsbury's Supermarkets", "Rolls-Royce Holdings", "Unilever UK Ltd", "GSK plc", "Diageo plc"]
US_STATES = ["CA", "NY", "TX", "FL", "IL", "PA", "OH", "GA", "NC", "MI"]
DIST_CODES = ["1", "2", "4", "7", "G", "H", "B"]


def gen_pension(variant_id: str, rng: random.Random) -> tuple[dict, dict]:
    name = f"{rng.choice(UK_FIRST)} {rng.choice(UK_LAST)}"
    ni = gen_ni_number(rng)
    plan_year = rng.randint(2022, 2025)
    scheme = rng.choice(UK_SCHEME_NAMES)
    provider = rng.choice(UK_PROVIDERS)
    member_ref = "".join(rng.choice(string.ascii_uppercase + string.digits) for _ in range(8))
    retirement_age = rng.choice([55, 58, 60, 62, 65, 67, 68])
    formatted = variant_id == "formatted_pounds"

    if variant_id == "mid_year_join":
        opening = 0.0
        period = f"15 October {plan_year} -- 5 April {plan_year+1}"
    else:
        opening = round2(rng.uniform(2000, 350000))
        period = f"6 April {plan_year} -- 5 April {plan_year+1}"

    employee_contrib = round2(rng.uniform(500, 12000))
    if variant_id == "employer_zero":
        employer_contrib = 0.0
    else:
        employer_contrib = round2(rng.uniform(300, 9000))

    salary_sacrifice = None
    extra_row = ""
    if variant_id == "salary_sacrifice":
        salary_sacrifice = round2(rng.uniform(1000, 8000))
        extra_row = f"Salary Sacrifice Contributions & {fmt_gbp(salary_sacrifice, formatted)} \\\\"

    total_contrib = round2(employee_contrib + employer_contrib + (salary_sacrifice or 0))
    growth = round2(rng.uniform(-8000, 22000))
    charges = round2(rng.uniform(20, 600))
    closing = round2(opening + total_contrib + growth - charges)
    years_left = max(1, retirement_age - rng.randint(25, 55))
    projected = round2(closing * (1.04 ** years_left))

    statement_date = date(plan_year + 1, 5, rng.randint(1, 28))

    notes_map = {
        "standard": "Statement reflects all contributions and investment activity for the plan year.",
        "salary_sacrifice": "Salary sacrifice contributions reduce taxable pay and are paid by the employer.",
        "employer_zero": "Employer contributions were not made during this period.",
        "mid_year_join": f"Member joined the scheme on 15 October {plan_year}; opening balance reflects partial year.",
        "formatted_pounds": "Amounts shown with thousand separators per provider statement convention.",
    }

    template_values = {
        "provider_name": latex_escape(provider),
        "plan_year": plan_year,
        "member_name": latex_escape(name),
        "ni_number": ni,
        "statement_date": statement_date.isoformat(),
        "scheme_name": latex_escape(scheme),
        "member_ref": member_ref,
        "statement_period": period,
        "retirement_age": retirement_age,
        "employee_contrib_display": fmt_gbp(employee_contrib, formatted),
        "employer_contrib_display": fmt_gbp(employer_contrib, formatted),
        "extra_contrib_row": extra_row,
        "total_contrib_display": fmt_gbp(total_contrib, formatted),
        "opening_pot_display": fmt_gbp(opening, formatted),
        "growth_display": fmt_gbp(growth, formatted),
        "charges_display": fmt_gbp(charges, formatted),
        "closing_pot_display": fmt_gbp(closing, formatted),
        "projected_pot_display": fmt_gbp(projected, formatted),
        "notes": notes_map[variant_id],
    }
    ground_truth = {
        "member_name": name,
        "ni_number": ni,
        "plan_year": plan_year,
        "scheme_name": scheme,
        "provider_name": provider,
        "member_ref": member_ref,
        "retirement_age": retirement_age,
        "employee_contrib_gbp": employee_contrib,
        "employer_contrib_gbp": employer_contrib,
        "salary_sacrifice_gbp": salary_sacrifice,
        "total_contrib_gbp": total_contrib,
        "opening_pot_gbp": opening,
        "growth_gbp": growth,
        "charges_gbp": charges,
        "closing_pot_gbp": closing,
        "projected_pot_gbp": projected,
    }
    return template_values, ground_truth


def gen_1099r(variant_id: str, rng: random.Random) -> tuple[dict, dict]:
    name = f"{rng.choice(US_FIRST)} {rng.choice(US_LAST)}"
    full_ssn = gen_ssn(rng)
    last4 = full_ssn.split("-")[-1]
    payer = rng.choice(US_PAYERS)
    payer_tin = f"{rng.randint(10,99)}-{rng.randint(1000000,9999999)}"
    tax_year = rng.randint(2022, 2025)
    account_number = "".join(rng.choice(string.ascii_uppercase + string.digits) for _ in range(10))
    state = rng.choice(US_STATES)

    payer_address = f"{rng.randint(100,9999)} Market St, Boston, MA 02{rng.randint(100,999)}"
    recipient_address = f"{rng.randint(100,9999)} Oak Ave, {state} {rng.randint(10000,99999)}"

    gross = round2(rng.uniform(2000, 150000))

    if variant_id == "code_g_rollover":
        code = "G"
        taxable = 0.0
        federal_withheld = 0.0
    else:
        code = rng.choice([c for c in DIST_CODES if c != "G"])
        taxable = round2(gross * rng.uniform(0.6, 1.0))
        federal_withheld = round2(taxable * rng.uniform(0.0, 0.25))

    employee_contrib = round2(rng.uniform(0, gross * 0.3)) if rng.random() > 0.6 else None

    if variant_id == "state_withheld_blank":
        state_withheld = None
        state_withheld_str = "---"
        state_distribution_str = "---"
    else:
        state_withheld = round2(taxable * rng.uniform(0.0, 0.08))
        state_withheld_str = fmt_usd(state_withheld)
        state_distribution_str = fmt_usd(taxable)

    corrected = variant_id == "corrected_form"
    corrected_marker = "\\textbf{[CORRECTED]}" if corrected else ""

    if variant_id == "full_ssn_visible":
        ssn_display = full_ssn
    else:
        ssn_display = f"XXX-XX-{last4}"

    state_payer_id = f"{state}/{rng.randint(10000,99999)}"

    notes_map = {
        "standard": "Normal distribution. Federal and state withholding applied per recipient W-4P.",
        "code_g_rollover": "Direct rollover to another qualified plan; no taxable amount, no federal withholding.",
        "full_ssn_visible": "Full taxpayer identification number printed on this copy.",
        "state_withheld_blank": "No state tax withholding elected for this distribution.",
        "corrected_form": "This form replaces a previously issued 1099-R. Use these figures for tax filing.",
    }

    template_values = {
        "tax_year": tax_year,
        "corrected_marker": corrected_marker,
        "payer_name": latex_escape(payer),
        "payer_address": latex_escape(payer_address),
        "payer_tin": payer_tin,
        "recipient_name": latex_escape(name),
        "recipient_address": latex_escape(recipient_address),
        "ssn_display": ssn_display,
        "account_number": account_number,
        "gross_distribution_display": fmt_usd(gross),
        "taxable_amount_display": fmt_usd(taxable),
        "federal_withheld_display": fmt_usd(federal_withheld),
        "employee_contrib_display": fmt_usd(employee_contrib),
        "distribution_code": code,
        "state_withheld_display": state_withheld_str,
        "state_payer": state_payer_id,
        "state_distribution_display": state_distribution_str,
        "notes": notes_map[variant_id],
    }
    ground_truth = {
        "recipient_name": name,
        "ssn_last4": last4,
        "payer_name": payer,
        "payer_tin": payer_tin,
        "account_number": account_number,
        "tax_year": tax_year,
        "gross_distribution_usd": gross,
        "taxable_amount_usd": taxable,
        "federal_withheld_usd": federal_withheld,
        "employee_contrib_usd": employee_contrib,
        "distribution_code": code,
        "state_withheld_usd": state_withheld,
        "state_code": state,
        "corrected": corrected,
    }
    return template_values, ground_truth


def gen_p60(variant_id: str, rng: random.Random) -> tuple[dict, dict]:
    name = f"{rng.choice(UK_FIRST)} {rng.choice(UK_LAST)}"
    ni = gen_ni_number(rng)
    end_year = rng.randint(2022, 2025)
    tax_year = f"{end_year}-{str(end_year+1)[-2:]}"
    employer = rng.choice(UK_EMPLOYERS)
    paye = f"{rng.randint(100,999)}/{''.join(rng.choice(string.ascii_uppercase + string.digits) for _ in range(5))}"
    payroll = "".join(rng.choice(string.digits) for _ in range(7))

    if variant_id == "scottish_tax_code":
        tax_code = f"S{rng.randint(1100,1300)}L"
    else:
        tax_code = rng.choice([f"{rng.randint(1100,1300)}L", "BR", "1257L", f"K{rng.randint(100,500)}"])

    formatted = variant_id == "formatted_pounds"

    pay_this = round2(rng.uniform(15000, 95000))
    tax_this = round2(pay_this * rng.uniform(0.05, 0.32))

    if variant_id == "previous_employment":
        pay_previous = round2(rng.uniform(3000, 25000))
        tax_previous = round2(pay_previous * rng.uniform(0.05, 0.30))
        prev_block = (
            f"Pay -- Previous Employment(s) & {fmt_gbp(pay_previous, formatted)} \\\\\n"
            f"Tax Deducted -- Previous Employment(s) & {fmt_gbp(tax_previous, formatted)} \\\\"
        )
    else:
        pay_previous = None
        tax_previous = None
        prev_block = ""

    total_pay = round2(pay_this + (pay_previous or 0))
    total_tax = round2(tax_this + (tax_previous or 0))

    ni_lel = round2(min(total_pay, 6396))
    ni_pt = round2(max(0, min(total_pay - 6396, 12570 - 6396)))
    ni_uel = round2(max(0, min(total_pay - 12570, 50270 - 12570)))
    ni_employee = round2(max(0, total_pay - 12570) * 0.08)

    smp = round2(rng.uniform(500, 9000)) if rng.random() > 0.85 else 0.0
    spp = round2(rng.uniform(200, 2500)) if rng.random() > 0.92 else 0.0

    if variant_id == "student_loan":
        student_loan = round2(rng.uniform(400, 3500))
    else:
        student_loan = None

    notes_map = {
        "standard": "Single employment for the full tax year.",
        "previous_employment": "Includes pay and tax from previous employment(s) per P45 received.",
        "student_loan": "Student loan deductions applied at the standard plan rate.",
        "scottish_tax_code": "Scottish rate of income tax applies (S prefix).",
        "formatted_pounds": "Amounts displayed with thousand separators.",
    }

    template_values = {
        "tax_year": tax_year,
        "tax_year_end": end_year + 1,
        "employee_name": latex_escape(name),
        "ni_number": ni,
        "tax_code": tax_code,
        "payroll_number": payroll,
        "employer_name": latex_escape(employer),
        "paye_reference": paye,
        "previous_employment_block": prev_block,
        "pay_this_display": fmt_gbp(pay_this, formatted),
        "total_pay_display": fmt_gbp(total_pay, formatted),
        "tax_this_display": fmt_gbp(tax_this, formatted),
        "total_tax_display": fmt_gbp(total_tax, formatted),
        "ni_lel_display": fmt_gbp(ni_lel, formatted),
        "ni_pt_display": fmt_gbp(ni_pt, formatted),
        "ni_uel_display": fmt_gbp(ni_uel, formatted),
        "ni_employee_display": fmt_gbp(ni_employee, formatted),
        "smp_display": fmt_gbp(smp, formatted),
        "spp_display": fmt_gbp(spp, formatted),
        "student_loan_display": fmt_gbp(student_loan, formatted),
        "notes": notes_map[variant_id],
    }
    ground_truth = {
        "employee_name": name,
        "ni_number": ni,
        "tax_code": tax_code,
        "payroll_number": payroll,
        "employer_name": employer,
        "paye_reference": paye,
        "tax_year": tax_year,
        "pay_previous_gbp": pay_previous,
        "pay_this_gbp": pay_this,
        "total_pay_gbp": total_pay,
        "tax_previous_gbp": tax_previous,
        "tax_this_gbp": tax_this,
        "total_tax_gbp": total_tax,
        "ni_employee_gbp": ni_employee,
        "student_loan_gbp": student_loan,
    }
    return template_values, ground_truth


GENERATORS = {
    "isa-annual-summary": ("uk", gen_isa),
    "401k-annual-statement": ("us", gen_401k),
    "pension-annual-statement": ("uk", gen_pension),
    "1099-r-distribution": ("us", gen_1099r),
    "p60-end-of-year-certificate": ("uk", gen_p60),
}


def pick_variant(variants: list[dict], rng: random.Random) -> str:
    weights = [v.get("weight", 1.0) for v in variants]
    return rng.choices([v["id"] for v in variants], weights=weights, k=1)[0]


def compile_pdf(tex_path: Path) -> bool:
    """Compile via pdflatex; returns True on success."""
    workdir = tex_path.parent
    for _ in range(2):
        proc = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode != 0:
            print(f"!! pdflatex failed for {tex_path}: {proc.stdout[-500:]}", file=sys.stderr)
            return False
    for ext in (".aux", ".log", ".out"):
        side = tex_path.with_suffix(ext)
        if side.exists():
            side.unlink()
    return True


def generate_one(template_name: str, variant_id: str | None, rng: random.Random,
                 out_dir: Path, doc_id: str) -> dict | None:
    jurisdiction, gen_fn = GENERATORS[template_name]
    schema = yaml.safe_load((SCHEMAS / jurisdiction / f"{template_name}.yaml").read_text())
    if variant_id is None:
        variant_id = pick_variant(schema["variants"], rng)

    tmpl_text = (TEMPLATES / jurisdiction / f"{template_name}.tex.t").read_text()
    template_values, ground_truth = gen_fn(variant_id, rng)
    tex = render(tmpl_text, template_values)

    tex_path = out_dir / f"{doc_id}.tex"
    json_path = out_dir / f"{doc_id}.json"
    tex_path.write_text(tex)

    if not compile_pdf(tex_path):
        return None

    record = {
        "id": doc_id,
        "template": template_name,
        "jurisdiction": jurisdiction,
        "variant": variant_id,
        "ground_truth": ground_truth,
    }
    json_path.write_text(json.dumps(record, indent=2, default=str))
    return record


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=10, help="number of docs to generate")
    ap.add_argument("--template", help="restrict to one template name")
    ap.add_argument("--variant", help="restrict to one variant id")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="corpus")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    out_dir = ROOT / args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    if not shutil.which("pdflatex"):
        print("!! pdflatex not found in PATH", file=sys.stderr)
        return 1

    templates = [args.template] if args.template else list(GENERATORS.keys())
    generated = 0
    failed = 0
    for i in range(args.count):
        tmpl = rng.choice(templates)
        doc_id = f"{tmpl}_{i:04d}"
        rec = generate_one(tmpl, args.variant, rng, out_dir, doc_id)
        if rec is None:
            failed += 1
        else:
            generated += 1

    print(f"generated {generated} docs ({failed} failed) into {out_dir}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
