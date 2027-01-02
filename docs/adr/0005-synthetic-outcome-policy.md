
# ADR-0005: Synthetic outcome data policy

- Status: Accepted (item 4 is Proposed; I will confirm it at S11 and S37)
- Date: 2026-12-30

## Context

I do not have internal IAC data (candidates, campaigns, applications, enrollments), yet
the Optimization Agent and the analytics views need outcome data to be built and
demonstrated. Two risks follow: circular evaluation (a system "discovers" only what my
simulator was programmed to contain) and misrepresentation (simulated results mistaken
for real performance).

## Options considered

1. **Show no outcomes, only public aggregates.** It is honest, but I could not demonstrate
   the agent loop.
2. **Generate synthetic outcomes with a documented, separate simulator.** I chose this.
3. **A few hand-written fixtures.** They are too small to exercise analytics or
   optimization.

## Decision

1. All candidate, campaign, engagement and enrollment records will be synthetic until I
   receive real data. Every such table will have an `is_synthetic` flag, and the interface
   and documentation will label results as simulated.
2. I will generate synthetic candidates by weighted resampling of PLFS records (ages
   15-29, target states) with added noise, so correlations stay realistic. I will use
   Faker only for names and contact placeholders that cannot be real (clearly fake phone
   numbers).
3. I will build the outcome simulator as a separate module. Its parameters will live in a
   versioned configuration file, and my modelling code will never import it.
4. Proposed: I will make optimization decisions with statistical methods computed in code
   (A/B tests with confidence intervals, or a bandit), with the LLM only explaining the
   numbers. I will evaluate the agent against a held-out simulator configuration with
   different parameters.
5. I will never present simulated effectiveness as real IAC performance.

## Consequences

- Easier: I can build, test and demonstrate the full outreach-to-enrollment loop.
- Harder: my results show that the mechanism works, not that it would work in reality. The
  simulator's assumptions are the main validity risk, so I will document them and test
  them with sensitivity analysis.
- When real data arrives, the schemas stay the same. I will add real rows with
  `is_synthetic = false` and never mix the two kinds without the flag.
