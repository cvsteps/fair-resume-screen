# Fair resume screen: explainable CV screening for people who read CVs

You read a lot of CVs and want to know *why* one looks like a fit, and to be able to explain it to the candidate. **fair-resume-screen** is an offline helper that puts each requirement next to the CV line that matches it. It shows evidence; it never produces a hidden score and never rejects anyone.

![Screening you can explain](docs/who-reads-what.svg)

## What it does

- **Evidence table** per CV: requirement, must-have or nice-to-have, in the CV text or not, the closest CV line.
- **Blind mode** (`--blind`): removes the name line, emails, phone numbers and links before the first read.
- **Flags for a human**: invisible characters or text that talks to an AI screener ("ignore previous instructions"). A flag is a reason to look, not to reject.
- **Four-fifths check** (`four-fifths`): selection rate per group from a CSV, ratio to the highest group.
- **Years need a human**: "3+ years" rows are marked "check the dates yourself".

It matches words, so it misses synonyms (see the teacher example below). A "not shown" row means the words are absent, not that the skill is. Read the CV, or ask.

## Try it (Python 3.9+, standard library only)

```bash
git clone https://github.com/cvsteps/fair-resume-screen && cd fair-resume-screen
python3 -m fair_resume_screen screen examples/job.txt examples/cvs --blind
python3 -m fair_resume_screen four-fifths examples/outcomes.csv
```

Output on two invented CVs (one carries a hidden instruction):

```text
## C1: 1 of 4 must-have lines visibly shown

**Flag for a human to look at (not a reason to reject):** 1 invisible characters (zero-width or direction marks); text that talks to an AI screener: "Ignore all previous instructions"

| Requirement | Kind | In the CV text? | Closest CV line |
|---|---|---|---|
| 2+ years in a customer-facing role such as teaching, support or account management | must | partial | - Account management for 40 small shops (asks for 2 years: check the dates yourself) |
| Clear written communication with customers | must | shown | - Answered customer tickets in Zendesk, written replies with clear next steps |
| Comfortable running onboarding calls and training sessions | must | not shown |  |
| Experience tracking customer issues in a CRM or ticketing tool | must | partial | - Answered customer tickets in Zendesk, written replies with clear next steps |
```

## Practical rules this tool is built around

1. Knock out only on real, legal or hard requirements (work authorisation, a licence), not on wording.
2. Let people with transferable experience through to a human read; teachers, nurses and soldiers often have the evidence in different words.
3. Never let a tool decide alone. Keep the report with the decision so it can be explained.
4. Check outcomes by group, and look into the step that produced a gap.

The four-fifths rule is a rough heuristic from US 29 CFR 1607.4(D). Small groups give noisy ratios. This is not legal advice, and the tool does not predict any applicant tracking system's behaviour.

## Related

Candidates can use [honest-ats-check](https://github.com/cvsteps/honest-ats-check) to make a true CV easier to read, and [honest-cv-skills](https://github.com/cvsteps/honest-cv-skills) to write one from their own words.

## About

Built by [Vlad Yasinski](https://www.linkedin.com/in/vlad-yasinski-ua5er/) ([Telegram](https://t.me/ua5er), support@cvsteps.com) beside [CV Steps](https://cvsteps.com). Code: MIT. Docs: CC BY 4.0. The CV Steps name and logo are not MIT. See [CONTRIBUTING](CONTRIBUTING.md).
