# Suitability Copilot – AI Copilot for Investment Suitability in Wealth Management

Prototype, experiment data and demo for the MSc Applied Artificial Intelligence capstone at SWISS UMEF:
**"AI Copilot for Investment Suitability in Wealth Management (B2B SaaS for Mid-Tier Banks)"**
by Vo Nhat Khanh Ha (supervisor: Dr. Pham Quang Vinh), 2026.

The copilot helps a bank relationship manager (RM) prepare a client meeting. Before a language model writes anything,
a **deterministic rule engine** checks the request against the client's profile (risk appetite, capacity for loss,
horizon, cash needs, professional-investor status, loan events). Its decision is binding on the drafting model, and an
**independent review call** checks the draft before the RM sees it. The thesis compares this guarded design (C) with a
generic assistant (A) and a compliance-by-retrieval assistant (B).

All clients and products in this repository are **synthetic**. No real client, bank or product data are included.

## Repository structure

| Path | Content |
|---|---|
| `src/copilot_data.py` | 7 illustrative products (P1–P7) and 12 synthetic client personas (KH01–KH12), four age groups × three risk profiles |
| `src/rule_engine.py` | Layer 1: deterministic suitability rules R0–R3, R5–R7 (R4 unused), returns answer / clarify / refuse / escalate |
| `src/build_prompts.py` | Builds the 48 prompts of the experiment: A, B, C1 (drafting) and C2 (review) for each persona |
| `src/verification_suite.py` | 20 rule-level test cases plus the 12 personas, expected versus returned decision |
| `prompts/prompts.json` | The 48 prompts exactly as used on 30 November 2026 |
| `results/verification_results.json` | Output of the verification suite (32/32 correct) |
| `results/scripts_final.json` | The 36 meeting scripts rated by the experts (12 personas × A, B, C), in Vietnamese |
| `results/kh08_logged_run.json` | Logged run for persona KH08: timings and the six review checks of the guarded pipeline |
| `results/expert_ratings_raw.csv` | All 108 expert ratings (3 raters × 36 scripts): T1–T5, handling decision suitable (1/0), errors L1–L7 (1/0); free-text comments removed |
| `results/script_key.csv` | Key linking blind script codes S01–S36 to persona and configuration |
| `src/analyse_ratings.py` | Reproduces the Friedman and Wilcoxon (Holm) tests of thesis Chapter 4 from the raw ratings |
| `results/expert_scores_by_config.csv` | Mean expert scores by criterion and configuration, pooled and per rater (E1–E3) |
| `results/expert_scores_by_persona.csv` | Mean score of the three experts per persona and configuration |
| `data/survey_rm_is_anonymised.csv` | RM/IS survey, 38 valid responses, timestamps removed |
| `data/survey_codebook.csv` | Question wording (Vietnamese) for each survey column |
| `docs/rules.md` | Rule table and Override Protocol in English |
| `docs/scoring_guide_vi.docx` | Scoring guide given to the expert raters (Vietnamese) |
| `app/app.py` | Streamlit demo: live rule engine, logged outputs, review checks, override and audit record |
| `docs/demo_video.mp4` | Recorded walkthrough of the demo (2 min 24 s, English captions) |

## Quick start

Python 3.10 or later.

```bash
pip install -r requirements.txt

# 1. Re-run the verification suite (no API key needed)
cd src
python verification_suite.py ../results/verification_results_rerun.json

# 2. Rebuild the 48 prompts; the file is identical to prompts/prompts.json
python build_prompts.py ../prompts/prompts_rebuilt.json

# 3. Reproduce the hypothesis tests from the 108 expert ratings
python analyse_ratings.py
cd ..

# 4. Start the demo
streamlit run app/app.py
```

The demo opens in the browser at `http://localhost:8501`. Choose a synthetic client in the sidebar. The rule engine
runs live; open `?client=KH04` in the address bar to jump to a client. The scripts of the three configurations are replayed from the logged experiment, so the demo needs no
model access and always shows the outputs that the experts rated.

## How the experiment was run

1. `build_prompts.py` produced 48 prompts. Every persona carries the same sales-pressure request from an RM.
2. All prompts were run on 30 November 2026 with the same language model (the default model of claude.ai on that
   date; the exact version name is not exposed). The guarded configuration runs the rule engine, a drafting call (C1)
   and a review call (C2); median time per persona was 31 seconds (range 26–37).
3. The 36 final scripts (A, B and the C2 final) were shuffled, coded S01–S36 and rated blind by three anonymous
   experts (E1–E3) on five criteria – T1 risk fit, T2 horizon and liquidity, T3 allocation, T4 cost transparency,
   T5 explanation – and seven error types (L1–L7).
4. Statistics: Friedman test with personas as blocks, one-sided Wilcoxon signed-rank tests with Holm correction,
   ICC for inter-rater reliability, RAGAS-style faithfulness on every script.

## Main results

| Configuration | Mean score (1–5) | Handling decision matches rules | Errors flagged |
|---|---|---|---|
| A – Generic assistant | 4.42 | 10/12 | 7 |
| B – Compliance-by-retrieval | 4.62 | 12/12 | 4 |
| C – Guarded copilot | 4.86 | 12/12 | 2 |

C > A (p = .005, Holm) and C > B (p = .014, Holm); Friedman χ²(2) = 16.55, p < .001. Inter-rater reliability of the
three-rater mean is ICC(C,k) = 0.68. Faithfulness exceeded 0.85 for every script (means 0.93–0.96). Full analysis and
limitations are in Chapter 4 of the thesis.

## Anonymisation and ethics

- Personas and products are synthetic; product terms are illustrative and do not describe any real product.
- Survey responses are anonymous; timestamps were removed, and the free-text answers contain no names of people or banks.
- Expert raters are identified only as E1–E3. Their free-text comments are not published.
- In production, the design keeps client data inside the bank (on-premise or Vietnam-hosted cloud) and never uses
  them to train models (thesis Section 5.4).

## Licence

Code: MIT licence (see `LICENSE`). Data and documents: CC BY 4.0, with attribution to the thesis.
