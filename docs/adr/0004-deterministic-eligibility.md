
# ADR-0004: Eligibility and application state are decided by code, not by the LLM

## Context

The Enrollment Agent answers candidate questions and guides registration. I do not have
the real program rules, so the prototype uses clearly labelled demonstration policies. A
wrong eligibility statement harms candidates, and LLM output varies between runs and can
be steered by text in a candidate message or a retrieved document.

## Options considered

1. **The LLM decides eligibility from retrieved text.** It is flexible, but not
   reproducible, hard to test and open to prompt injection.
2. **Hybrid: the LLM understands and explains, code decides.** I chose this.
3. **A pure form-based workflow with no LLM.** It is safe, but it fails my conversational,
   multilingual goal.

## Decision

- I will implement eligibility checks and application state transitions as plain, tested
  Python functions that read rules from versioned configuration.
- I will let the LLM identify intent, extract candidate-provided fields into a validated
  schema, and explain a computed result in the candidate's language.
- The LLM will not be able to change a status or declare anyone eligible. Status changes
  will happen only through tools that validate the transition.
- I will label all rules "demonstration" until I have verified IAC policies.

## Consequences

- Easier: I can unit test the rules (including property-based tests), audit them and
  explain them. An injected instruction cannot directly alter an application.
- Harder: a rule change needs a configuration release, and I must write the rules
  explicitly. Cases the rules do not cover are escalated to a human instead of guessed.
