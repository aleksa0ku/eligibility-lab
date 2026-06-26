# CLAUDE.md

## Project: Eligibility Lab

Eligibility Lab is a hackathon prototype for privacy-preserving clinical trial triage.

The product helps a patient, caregiver, or clinician turn an anonymized patient summary into a ranked shortlist of clinical trials to investigate. It must always be framed as a discussion aid for a human clinician, not as medical advice, a diagnosis, or an enrollment recommendation.

The Daytona sandbox is the hero of the product:

> One anonymized patient record enters one ephemeral isolated sandbox. Candidate trial eligibility checkers run in parallel inside that sandbox. A ranked, plain-language shortlist comes out. The raw patient record, generated checker code, and temporary working files are destroyed with the sandbox.

## Core Pitch

Patients and clinicians cannot manually read every potentially relevant trial protocol. Eligibility criteria are long, ambiguous, and full of edge cases. Eligibility Lab casts a smart first net: it screens a curated candidate set, runs deterministic eligibility checks, and returns explainable matches, exclusions, and uncertainties for a human to review.

Say this clearly:

- "Trials to investigate with your clinician."
- "A smart first net, not a verdict."
- "Explainable triage, not automated enrollment."
- "Synthetic/anonymized data only for the hackathon demo."

Do not say:

- "You are eligible."
- "This is the right trial."
- "We recommend enrolling."
- "We process real protected health information in this hackathon prototype."

## Users

### Patient or Caregiver

The patient is the emotional center of the demo.

They upload or paste an anonymized medical summary into their own ephemeral sandbox.

They receive:

- A ranked shortlist of trials worth investigating.
- Plain-language reasons why each trial might fit.
- Plain-language reasons why it might not fit.
- Missing information needed for a clinician to decide.
- Trial status, location, and source link.

How they use it:

They bring the shortlist to their oncologist or specialist as a discussion aid.

### Clinician

The clinician is the credibility center.

They receive the auditable version, not just a "match" label.

They need:

- The exact eligibility logic that passed or failed.
- Which patient facts were used.
- Which criteria were matched.
- Which criteria were uncertain.
- Which criteria require clinician judgment.

How they use it:

As triage. It collapses hours of protocol reading into a reviewable list, then the clinician exercises judgment.

### Trial Coordinator or Site

The trial site is the B2B angle.

Sites struggle to find qualified patients, and recruitment delays can damage or kill trials.

They receive:

- A way to surface candidate patients against their eligibility criteria.
- Explainable match evidence.
- Missing-data prompts that improve referral quality.

How they use it:

For faster recruitment triage. This answers "who pays?" without distracting from the patient demo.

## Architecture

### The Winning Shape

1. Ingest an anonymized patient record.
2. Start one Daytona sandbox for that patient.
3. Structure the patient profile inside the sandbox.
4. Coarsely pre-filter trial candidates using public trial metadata.
5. For each strong candidate trial, generate deterministic eligibility-checker logic.
6. Run candidate checkers in parallel inside the patient's sandbox.
7. Aggregate pass/fail/uncertain results.
8. Rank and explain the shortlist.
9. Emit only the shortlist and audit summary.
10. Destroy the sandbox.

### Two Kinds of Parallelism

Be precise in the pitch. There are two parallel axes, and they do different jobs.

Axis 1: one isolated sandbox per patient.

This is about privacy and tenant isolation, not speed. Each patient's record enters its own ephemeral box, walled off from every other patient and destroyed afterward. Many patients can be processed concurrently, but pitch this as isolation per patient.

Axis 2: parallel eligibility execution inside each patient's sandbox.

This is about speed and selection. Within one patient's sandbox, generated trial checkers run in parallel against the structured profile. This is where parallel execution earns its keep: the candidate trial grid resolves quickly and visibly.

In the demo, show both:

- The patient's box spins up.
- A grid of trial checkers lights up and resolves in parallel.
- The ranked shortlist appears.
- The sandbox is destroyed.

## Data Flow

Do not claim to execute 400,000 trial checkers. The truthful funnel is:

1. Ingest and structure inside the patient sandbox.
   - Raw record or summary comes in.
   - Claude extracts a structured profile: age, diagnosis, stage, biomarkers, prior treatments, labs, performance status, location, and constraints.
   - Raw text does not leave the sandbox in the intended architecture.

2. Coarse pre-filter.
   - Query public trial metadata by condition, recruiting status, geography, and basic demographics.
   - This narrows a very large public registry to a few dozen or few hundred plausible candidates.
   - No eligibility-code execution yet. This is just narrowing.

3. Parallel eligibility execution.
   - For the curated candidate set, generate deterministic eligibility logic per trial.
   - Run those checkers in parallel inside the Daytona sandbox.
   - Each checker returns:
     - matched criteria
     - exclusion concerns
     - uncertain criteria
     - missing patient facts
     - plain-language explanation

4. Rank and explain.
   - Aggregate checker outputs into a shortlist.
   - Rank by matched criteria, severity of exclusions, missing information, recruiting status, and location fit.

5. Emit and destroy.
   - Only the shortlist leaves the sandbox.
   - The raw record, generated code, temporary files, and intermediate artifacts are deleted with the sandbox.

## MVP Scope for a 5-Hour Build

Keep the demo narrow and credible.

Build:

- A simple web or CLI flow that accepts an anonymized patient profile.
- A small built-in demo patient profile.
- A curated local JSON file with 8-12 representative trial records.
- A Daytona sandbox run that executes eligibility checkers.
- Parallel execution inside the sandbox.
- A ranked plain-language report.
- An audit section showing which criteria passed, failed, or were uncertain.

Stub:

- Full ClinicalTrials.gov scale.
- Real PHI handling.
- Clinician authentication.
- Production compliance.
- Full LLM-generated protocol parsing.

Optional if time allows:

- Query ClinicalTrials.gov API for candidate metadata, then still execute only a curated subset.
- Let Claude generate checker code from simplified criteria text.
- Show sandbox lifecycle events in the UI.

## Demo Data Rules

Use synthetic or anonymized records only.

The demo should include a visible label:

> Demo uses synthetic/anonymized patient data. Not medical advice.

Do not store real patient data in the repo, logs, screenshots, analytics, or terminal output.

Do not put real PHI in `.env`, sample files, fixtures, or screenshots.

## Eligibility Output Contract

Every trial result should use this shape:

```json
{
  "trial_id": "NCT-DEMO-001",
  "title": "Example HER2+ Breast Cancer Trial",
  "status": "Recruiting",
  "location": "Berlin, Germany",
  "score": 78,
  "classification": "Worth clinician review",
  "matched": [
    "HER2-positive disease",
    "ECOG performance status 0-1",
    "Prior trastuzumab allowed"
  ],
  "exclusion_concerns": [
    "Protocol excludes untreated brain metastases"
  ],
  "uncertain": [
    "Recent liver function labs not provided"
  ],
  "missing_information": [
    "Number of prior therapy lines",
    "Current AST/ALT/bilirubin values"
  ],
  "plain_language_summary": "This trial may be relevant, but a clinician needs recent lab values and brain metastasis status before deciding whether it is worth contacting the site.",
  "source_url": "https://clinicaltrials.gov/study/NCT-DEMO-001"
}
```

Use classifications like:

- "Worth clinician review"
- "Possible fit, missing information"
- "Likely not a fit"
- "Unclear from available record"

Never use:

- "Eligible"
- "Approved"
- "Recommended"
- "Safe to enroll"

## Scoring Guidance

Use transparent, conservative scoring.

Start at 0, then add:

- Strong diagnosis/condition match.
- Recruiting or active status.
- Location fit.
- Biomarker match.
- Stage match.
- Prior treatment compatibility.
- Performance status compatibility.
- Lab criteria satisfied.

Subtract:

- Clear exclusion concern.
- Missing critical data.
- Trial not recruiting.
- Location impracticality.
- Ambiguous eligibility wording.

Always preserve uncertainty instead of hiding it. "Unknown" should be a first-class result.

## Honest Caveats to Say Out Loud

These caveats strengthen the pitch:

- This is not medical advice.
- Eligibility checking is genuinely hard.
- Real criteria have ambiguity that even coordinators debate.
- The system will have false positives and false negatives.
- The tool casts a smart first net; a human vets the candidates.
- Demo records are synthetic or anonymized.
- The executed set is curated, not the whole registry.
- The privacy architecture is the point, so model it correctly.

## Daytona Requirements

Use Daytona for the patient-analysis sandbox. The sandbox must do real work in the demo.

Good Daytona moments:

- Create one sandbox for a patient.
- Write the anonymized profile and candidate trials into the sandbox.
- Execute eligibility checkers inside it.
- Run checkers in parallel.
- Return only the ranked shortlist.
- Destroy or discard the sandbox.

Avoid using Daytona decoratively. If the same demo could happen entirely in the local process with no loss of meaning, revise it so the sandbox is doing the sensitive and risky work.

## Implementation Notes

This repo currently uses Python and the Daytona SDK.

Prefer a small Python app first:

- `main.py` can orchestrate the demo.
- Keep synthetic trial data in a local JSON file.
- Generate deterministic checker functions from simplified trial criteria.
- Use `concurrent.futures` inside the sandbox code for parallel candidate execution.
- Print or render the final shortlist as JSON/Markdown.

If adding a UI, keep it simple:

- One patient-profile text area.
- One "Run private eligibility lab" button.
- Sandbox lifecycle timeline.
- Trial-checker grid.
- Ranked shortlist with expandable evidence.

## Pitch Script

Use this as the short version:

> Clinical trial matching is too important to be a black-box recommendation. Eligibility Lab creates a private Daytona sandbox for one anonymized patient record, screens a curated candidate set, runs deterministic eligibility programs in parallel, and returns an auditable shortlist for a clinician to review. The raw record and generated code die with the sandbox. The output is not "you are eligible"; it is "here are trials worth investigating, here is why, and here is what is uncertain."

## Build Priority

1. Make Daytona run a real eligibility analysis.
2. Make the output explainable and conservative.
3. Make the demo data synthetic and realistic.
4. Show the sandbox lifecycle.
5. Polish the story and caveats.

Do not optimize for broad medical coverage. Optimize for a credible, narrow, ethical demo.
