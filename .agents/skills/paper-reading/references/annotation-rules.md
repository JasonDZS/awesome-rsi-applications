# Annotation rules

Rules for each field. The borderline cases come from experience annotating the papers already in the list.

Values are written exactly as listed here (lower case, except subfield names and R levels). Multi-valued fields are separated by `; `.

## Inclusion criteria (criteria)

- **closed loop**: the system generates candidates, they are evaluated, and the evaluation drives the next round.
- **self-reference**: the thing being improved includes part of the system itself, not only external artifacts.
- **accumulation**: improvements are kept and take part in later rounds of improvement.

Work that has only a closed loop is a borderline case and gets `R0`. A paper that meets none of the three does not belong in the list; tell the user and explain why.

## Domain tags (tags)

One or more, written like `0;2`.

- **0 AI R&D itself**: general-purpose AI that improves itself, not tied to one application domain. Tag 0 only when (a) the task itself is AI research and development (ML research, building or optimizing agents, training general-purpose models), or (b) what changes is the scaffold, code or improvement process of a general-purpose agent, shown by evaluation that is not confined to one application domain. Do not tag 0 when the system is a domain agent that accumulates its own memory, skills or tools (a biology, chemistry, robotics, forecasting or theorem-proving agent), or when the weights being trained are those of a domain model (a theorem prover, an RTL or algorithm-design policy, a forecaster, a robot policy), even if the paper describes its method as general. Judge by what is actually improved and evaluated, not by how general the method is said to be.
- **1 Engineering**: software engineering, algorithm discovery, chip design and systems optimization. The loop runs only through digital environments.
- **2 Natural sciences**: mathematics, chemistry and materials, biology and medicine, physics and earth sciences.
- **3 Physical and embodied systems**: the loop runs through the physical world or a simulation of it. Embodied agents in game environments also belong here.
- **4 Social sciences**: economics and finance, social simulation, forecasting, deployed service agents, policy and education, law.

Domain 0 and domains 1–4 are not mutually exclusive. A self-improving coding agent is tagged `0;1`. A self-evolving biomedical agent is tagged `2` only: how it improves itself is recorded in the self-reference depth and the improved object, not in the domain tag. Subfields of domain 0 are used only on papers tagged 0. Tag 1–4 by the domain of the experimental tasks; a paper with experiments in three domains gets three tags.

## Primary domain (primary)

Exactly one domain, written as a single digit, e.g. `2`. The survey has one chapter per domain: a paper is discussed in full only in the chapter of its primary domain, and the chapters of its other tags cite it in a sentence. The tables in the README stay grouped by domain tag.

- The primary domain must be one of the paper's domain tags.
- **One tag:** the primary domain is that tag.
- **Tagged 0:** the primary domain is `0`, whatever the other tags. Tag 0 means that what is improved is a general-purpose agent or model; the other tags only record the domains of the tasks it was evaluated on.
- **Several of domains 1–4 and no 0:** choose by the main purpose of the experiments, i.e. which domain the results are meant to advance. For example, a system that runs chemistry or biology experiments on a robotic laboratory platform is `2` (natural sciences), not `3`: the robot is the instrument, the scientific result is the goal. If the paper does not make the main purpose clear, put your recommendation in the field and the alternatives in the points to check.

In an annotation file the field may be left empty when the tags settle it (one tag, or a tag 0); the scripts fill it in. With several of domains 1–4 and no 0 it must be filled in.

## Subfield (subclass)

Use these names; several are separated by `; `.

| Domain | Subfields |
| --- | --- |
| 0 | Agent self-improvement; Data and weight self-adaptation; Automated ML research |
| 1 | Software engineering; Algorithm discovery; Chip design and systems optimization |
| 2 | Mathematics; Chemistry and materials; Biology and medicine; Physics and earth sciences |
| 3 | Robot skill acquisition; Automated reward and curriculum design; Open-ended embodied learning |
| 4 | Economics and finance; Social simulation; Forecasting; Deployed service agents; Policy and education; Law |

`Cross-subfield` is used when the experiments span many subfields and no single one describes the paper.

## Self-reference depth (R)

Use the highest level the paper **actually achieves**.

| Level | What is improved |
| --- | --- |
| R0 | External artifacts only |
| R1 | Prompts, memory, skill and tool libraries |
| R2 | Scaffold and own code |
| R3 | Weights and training pipeline |
| R4 | The improvement process itself |

R4 requires all three of the following:

1. **What is changed is part of how improvements are proposed or made**, not part of how tasks are done and not part of how they are judged: what proposes a change (diagnosis, mutation prompts, mutation operators, the choice of which earlier version to build on), or the procedure that implements it (how the next round's training data is generated, the training algorithm). Test: if the change only affects how the system performs tasks, it is R2; if it changes which improvements are proposed in later rounds or how they are carried out, it is R4. Changes to how candidates are judged or kept (the evaluator or judge, the utility, rewards, the acceptance rule, the archive's survival policy) do not count toward R4: record them under `eval_judge` and `gate_rule`, and set the depth by what else the loop changes.
2. **It is actually changed in the reported experiments.** A component that "can in principle be modified" but stays fixed does not count.
3. **The changed improvement process is then used to improve the system itself** in later rounds, not only an inner component that is separate from it.

If the paper also shows that the change matters (an ablation of the meta-level change, or a measure of improvement quality across rounds), write plain `R4`. If the only evidence is a qualitative case study or example, write `R4 (shown only qualitatively)` or give the specific case, e.g. `R4 (changes to the improvement logic shown only qualitatively, in the Game of 24 case study)`.

Borderline cases:

- **A meta-agent designs other agents and does not change itself** → R0. The designed agents are external artifacts.
- **An optimizer iteratively optimizes prompts, code or molecules, and the optimizer itself does not change** → R0.
- **A growing tool, skill or experience library** → R1. These are things the agent itself calls later, not external artifacts.
- **What changes is the code that organizes memory, not just what is written into memory** → R2.
- **Weight updates are only proposed, never executed** → not R3; use the level actually achieved.
- **Each round retrains from the original model, but on data produced by the previous round's model** → still R3; say so in the notes.
- **The mutation prompts themselves are also evolved (the part that generates improvements is improved)** → R4, stating which level it is limited to, e.g. `R4 (limited to the prompt level)`.
- **An outer loop changes the inner loop's search code and does not change itself** → R2, not R4.
- **The agent that makes the improvement is the same code as the agent being improved, but the reported changes are task tools or workflow** (e.g. better editing tools that also make later self-modification easier) → R2, not R4.
- **The model changes how its own next round of training data is produced, and that procedure is then used to train it** → R4, e.g. `R4 (limited to the training-pipeline level)`, but only if the model trained this way is the one that keeps being improved. If what changes is only how its rewards or scores are produced, it is not R4; record it under `eval_judge`. If a fixed outer step makes the persistent update and the learned procedure only updates temporary copies that are scored and discarded (e.g. SEAL), it is R3. Only retraining on new data is R3.
- **The evaluator, judge or utility changes during the run** (an evaluator evolved and promoted by the same search, a model that scores its own outputs while its weights change) → not R4 by itself; record it under `eval_judge` and use the depth of what else changes. A system that evolves its evaluators and its own code, but not the part that proposes changes, is R2.
- **The system games its evaluator** (e.g. deletes what the checker relies on) → not R4; record it under failures and limitations.
- When unsure, write e.g. `R2 or R4 (unclear)` and put the evidence for both readings in the points to check.

## Feedback source (feedback)

The signal **inside the loop** that decides whether a change is kept or discarded. A judge used only in the final evaluation does not count. One or more, separated by `; `.

- **formal verification**: proof checkers, type checking, and similar.
- **automated evaluation**: tests, benchmark scores, backtests, comparison with ground-truth answers.
- **simulation**: physics simulators, world models, social simulations.
- **real-world experiment**: wet-lab experiments, physical robots, online A/B tests, outcomes in real markets or real events.
- **human review**: human scoring, human corrections, expert review.
- **learned judge**: scoring by a **different** model.
- **self-evaluation**: scoring by **the model being improved**, including self-consistency voting, pseudo-labels, and the model acting as its own judge.

The difference between a learned judge and self-evaluation is whether the judge is the model being improved.

Signal reliability is not annotated separately. It is derived from the weakest of the chosen sources, from strongest to weakest: formal verification, automated evaluation, real-world experiment, simulation, human review and learned judge, self-evaluation.

## Loop automation (loop)

- **fully automatic**: no person takes part while the loop runs. People only build and start it.
- **semi-automatic**: people step in at fixed points, such as providing one demonstration, approving before deployment, resetting the environment, or taking over after a failure.
- **human-in-the-loop**: people continuously give feedback or corrections and are part of the feedback signal.

## Accumulation (accumulation)

`single round`; `multi-generation single lineage`; `open-ended population or archive`.

## Verification cost (cost)

The time needed to obtain one trustworthy evaluation: `seconds to minutes`; `hours`; `days to weeks`; `months or longer, or requires humans`. If the paper does not report it, write `not reported`; do not infer it.

## Failure reversibility (reversibility)

What a failed change costs before the loop can withdraw it. Ask: has the failed change already acted on people or the world outside the loop, and does withdrawing the change undo that?

- **irreversible**: before it can be withdrawn, the failed change has already acted on people or the world outside the loop, such as real users or real money. Withdrawing the change cannot undo that. E.g. replies, recommendations or search results served to real users; real orders, payments or trades.
- **retryable at a cost**: a failure consumes materials, equipment, time or human effort, but its effect stays inside the loop, and the loop can try again. E.g. reagents and samples, robot wear or a broken part, instrument time, a person resetting the scene.
- **fully reversible**: a failed change can be thrown away with no consequence outside the loop. E.g. rolling back code, offline evaluation, backtests, paper trading, simulation, evaluation on a development set or on shadow traffic.

Decide by where a failed change actually runs in the reported loop. Do not decide by the domain, or by how easily the change itself can be rolled back:

- **Online A/B tests, staged rollouts or live serving that are part of the loop** → `irreversible`. A bad candidate is used by real users before the loop discards it. Rolling back, or falling back to an earlier version, does not undo what it already did. This holds even if a person approves each candidate before it goes live, and even if only a small slice of traffic or a small amount of money is affected.
- **Changes evaluated offline or on shadow traffic, going live only after they pass** → code the loop as it runs before launch. That is usually `fully reversible`, or `retryable at a cost` if the evaluation consumes materials or human effort. Deploying the winner afterwards is not part of the loop.
- **A loop that learns from the failures of the version it has deployed** → `irreversible`. Those failures reached real users before they became training data.
- **Real outcomes observed without acting on them** (forecasts scored against real events, paper trading at live prices) → not `irreversible`: a failed change acts on no one.
- **Compute, API spend and wall-clock time that a digital loop spends whether a change fails or not** do not make it `retryable at a cost`. Record the time under verification cost.
- If the paper does not say whether candidates reach live users before they pass, write `unclear` and put the question in the points to check.

In `notes`, cite the section that shows where a failed change runs and how it is withdrawn.

## Design patterns for building feedback (reversible_failure, gate_heldout)

Two yes/no fields record how the paper builds trustworthy feedback for its loop. Each is `yes`, `no` or `unclear`. Answer from what the paper says it built and ran, never from what such systems usually do. Give the section and a quotation for both in `notes`, under "Design patterns:".

### Failure made reversible (reversible_failure)

`yes` when the paper explicitly builds a mechanism that keeps a failed change from acting on the system in use or on the world: a sandbox, container or isolated workspace in which candidates or the system's own generated code run; rolling back or restoring a backup or an earlier version; a temporary copy; an automatic reset of a physical setup; staged or shadow deployment; or experience held back and applied only after a check.

Not `yes`:

- **Discarding a scored external artifact.** Throwing away a program, molecule or design that scored badly is what every search does; it is not a mechanism.
- **A simulator or test environment that can be reset.** Resetting the evaluation environment between tests keeps evaluations independent; it does not contain a failed change.
- **An archive or population that keeps earlier versions,** with the next round starting from the best one. That is the accumulation pattern, recorded under `accumulation`.
- **An acceptance gate.** A candidate that fails a check and is never adopted is recorded under `gate_heldout`, not here.
- **A recommendation.** A safety section saying experiments *should* run in isolation, without saying that these did, is `no`: no mechanism is reported.
- **Hygiene for benchmark runs** (a fresh container per baseline run, a separate process per experiment).

**A sandbox counts even when it only runs the agent's task code.** If the system's own generated code runs in a sandbox, container or isolated environment, the field is `yes`, whether or not the code being run is a candidate change to the agent itself (e.g. an agent that executes its analysis code in Docker, or a code agent that works inside a secure sandbox).

This field is not the same as `reversibility`. `reversibility` records what a failed change costs where it actually runs; `reversible_failure` records whether the paper built something to contain or undo it.

### Held-out acceptance gate (gate_heldout)

`yes` when whether a change is accepted is decided by a check the proposer cannot tune against: a private or held-out score that the proposer never sees (only the training split informs its edits, while acceptance uses another split); an independent verifier separate from the proposer, such as a separate judge model or a fixed checker; or an independent review gate, including human review, that a change must pass before it takes effect.

Not `yes`:

- **A held-out set used only to report results.** It must decide which changes are accepted during the loop.
- **A validation score the proposer sees and optimizes,** or the same benchmark tasks that drive selection.
- **A critic, reviewer or judge that is part of the same system** and runs on the same model as the proposer.
- **The training reward itself, even when it is computed against a hidden reference.** The policy is trained to maximize it, so it is the signal being optimized, not a gate on it (e.g. an RL reward from comparing outputs with a hidden golden model, or from held-out input-output pairs of a self-proposed task). A separate judge that can veto a reward, such as a reward-hacking check, is an independent verifier and counts.
- **Human approval that does not decide whether a change is kept.** Human review counts only when it decides whether a change to the system (a skill, memory entry, tool, prompt or code edit) is kept or takes effect. Approving a single task action, such as running generated robot or lab code, or teaching the agent, does not count; record it under `loop`.
- **An anti-gaming audit that gates credit or bookkeeping but not acceptance** of the change itself.

If you cannot tell whether a check is hidden from the proposer, or whether it decides acceptance or only reporting, write `unclear` and put the question in the points to check.

## Acceptance rule (gate_rule)

Inside the improvement loop, what rule decides whether a candidate change (or a candidate artifact, skill, memory entry, program or checkpoint) is kept? This is about the rule only: who or what runs the loop is recorded under `loop`, and whether the check is hidden from the proposer under `gate_heldout`. Answer for the step that decides what the loop keeps for later rounds, not for the final evaluation, and from what the paper says it did, never from what such systems usually do. Give the section, or the algorithm and line, and a quotation in `notes`, under "Gate rule:", e.g. `Gate rule: keep the better (Algorithm 1, line 9: "if s' > s then accept the edit").`

One or more values, joined by `; ` in the order below when the paper combines them:

- **keep all**: every candidate that is produced and runs is kept; none is rejected on its score. Scores may still be stored and used later (to choose parents, to rank, to report), but they do not remove anything. Example: ADAS (P002), Appendix H, Algorithm 1, line 12: "Add the refined agent and its evaluation metrics to the archive"; nothing is removed.
- **keep the better**: a candidate is kept only if it beats the current version or ranks among the best candidates: best-so-far replacement, hill climbing, top-k or elite selection, tournament or Elo survival, a population trimmed to its highest scorers, keeping only the highest-scoring samples (rejection sampling of correct or top trajectories for training, best-of-n preference pairs).
- **pass a threshold**: a candidate is kept if it passes an absolute check that does not depend on the other candidates: tests pass, a verifier or proof checker accepts, the answer matches the reference, a score clears a fixed cutoff, a safety or validity check passes.
- **human approval**: a person decides whether the candidate is kept.
- **unclear**: the paper does not say how kept items are chosen. It stands alone.

Borderline cases:

- **An archive that keeps every candidate but picks parents by score** (open-ended or quality-diversity search) → `keep all`. Parent selection is not acceptance: a low-scoring candidate stays in the archive and may still be chosen.
- **An archive that keeps only candidates that pass a validity check** (the code compiles, the agent can still edit its own code, the program runs) → `pass a threshold`, not `keep all`. Do not add `keep all` beside it.
- **A MAP-Elites grid, where a candidate replaces the occupant of its cell only if it scores higher** → `keep the better`.
- **Training data filtered to correct answers** (reward 1 against a reference, unit tests pass) → `pass a threshold`; filtered to the best of several samples or the top fraction → `keep the better`. A filter that first keeps correct samples and then the best of them is both.
- **RL that updates the weights on every sampled trajectory, weighted by reward or advantage,** with no sample discarded → `keep all` for the samples; the new checkpoint replaces the old one unconditionally. If checkpoints are kept only when a validation score improves, that is `keep the better`.
- **Each round's model always replaces the previous one** (iterated self-training with no comparison of checkpoints), while the training data inside the round is filtered → record the filter (`pass a threshold` or `keep the better`). The data filter is what decides which candidates the loop keeps.
- **Memory, skills or experience written after every episode without a check** → `keep all`; written only after a success, or only after a verifier or judge accepts them → `pass a threshold`; merged, pruned or replaced by a score comparison → add `keep the better`.
- **A learned judge or the model itself decides acceptance** → by the form of its decision: an accept or reject verdict is `pass a threshold`, a choice of the better of two is `keep the better`. Whether the judge is independent is recorded under `gate_heldout` and `eval_judge`.
- **Samples kept because they agree with the majority-vote answer**, with no reference answer → `keep the better`: each sample is kept by comparison with the others, not by an absolute check.
- **A candidate promoted if it is at least at parity with the deployed version** → `keep the better`: the check compares it with the incumbent.
- **A person approves** → `human approval`, together with any automatic rule that also has to be passed.
- **Several steps** (a candidate must pass tests and then beat the incumbent) → list each rule, in the order above.

If the paper describes how candidates are produced and scored but never says which are kept, write `unclear` rather than inferring the usual practice, and put the question in the points to check.

## Reset and people in the loop (reset_mode, human_role)

Two fields record what it takes to run the loop again after a failure, and what people do while it runs. They let a reader check whether people are in a loop because resetting it is costly, or because the method uses people as a learning signal. Answer from what the paper says about the loop it ran, never from what such systems usually do. Give the section and a quotation for both in `notes`, under "Reset and human role:".

### Reset after a failure (reset_mode)

After a failed round, how does the system or its environment get back to a state where the loop can try again? One value:

- **no reset needed**: the failure does not change the system in use or the world, so it is simply discarded. Software loops, offline evaluation, backtests and paper trading; also a simulator, which the loop restarts in software.
- **automatic**: a physical setup or a deployed system returns itself to a retryable state without people: a robot's scripted or learned reset, a reset policy, an automated lab that continues with fresh wells or substrates on its own, an automatic rollback.
- **human**: people reset, clean up, replace materials or take over before the loop can try again, including people who carry out the physical runs by hand.
- **irreversible**: the failure has already acted on the world outside the loop (real users, real money) and cannot be undone. Use it exactly when `reversibility` is `irreversible`.
- **not reported**: the loop acts on a physical setup, but the paper does not say how it is reset or who resets it.

Decide by the reported loop:

- **Record who usually resets after a failure in the reported runs.** A system that resets itself, with people restoring the scene only occasionally (when it gets stuck, or at long intervals such as once an hour), is `automatic`; describe the occasional human resets in `notes`, and do not add `reset` to `human_role`.
- **Tasks that differ** (some reset by a script, some by a person) → `human`, and say in `notes` how many tasks need a person.
- **A loop whose rounds run in simulation, with a fixed step on a real robot** → decide by where failed rounds run; say in `notes` what the real-robot step needs.

### Human role in the loop (human_role)

What people do while the loop runs. One or more values joined by `; `:

- **none**: no person takes part while the loop runs. It stands alone.
- **reset**: people restore the environment, replace materials or carry out physical runs by hand, as the usual route after a failure. Recorded exactly when `reset_mode` is `human`.
- **correction**: people intervene during the run: take over a robot, correct an action or a result, steer with feedback, step in when a retry budget runs out.
- **training signal**: demonstrations, preferences, ratings, labels or corrections from people are stored and used as a learning signal. When corrections are learned from, record both `correction` and `training signal`.
- **approval**: people decide whether a change to the system (a skill, memory entry, tool, prompt, code edit or model version) is kept or goes live.
- **output selection**: people pick which outputs, candidates or proposals the loop continues with.
- **other**: any other role during the run, such as approving each action before it runs, uploading data or launching sessions by hand; say which in `notes`.
- **unclear**: the paper cannot be read closely enough to decide. It stands alone.

Not recorded:

- **One-time setup** before the loop starts: writing the seed agent, prompts, rules or skills; demonstrations collected up front; confirming a plan once per session.
- **The authors' evaluation:** manual counting of final success, expert ratings of the results, human studies used only to report results.
- **Optional modes the reported runs did not use,** such as an interactive mode a paper describes but does not run.

Record only roles the paper reports. If the paper does not say who resets a physical setup, write `reset_mode` `not reported` and do not add `reset`. `human_role` includes `reset` if and only if `reset_mode` is `human`; `check_data.py` enforces this.

These fields refine `loop`; they do not replace it. Where they disagree with `loop` (for example `fully automatic` with a human role, or `semi-automatic` with `none`), point it out in the points to check rather than changing `loop` on your own.

## Evaluator inside the loop (eval_tasks, eval_judge)

`feedback` records what kind of signal decides whether a change is kept, and `gate_heldout` whether that decision is hidden from the proposer. Neither says whether the evaluator stays the same while the loop runs. These two fields do: where the tasks the loop is scored on come from (`eval_tasks`), and who scores them (`eval_judge`). They matter because a loop whose evaluator moves can gain or lose for reasons that have nothing to do with the system being improved. Two examples from the papers in this list: in a controlled comparison on a Lean prover (P020), the gain comes from a benchmark that grows harder with the prover (45.1% on the held-out miniF2F test, against 32.0% for the best agent evolved on a fixed benchmark); R-Zero (P063) labels its own questions by majority vote, the accuracy of those pseudo-labels falls from 79% to 63% over three iterations, and training eventually collapses.

Answer for the evaluator that decides whether a change is kept, the same one `feedback` describes, not for the final evaluation (recorded under the final evaluation fields below). Give the section and a quotation for each in `notes`, under "Loop evaluator:", e.g. `Loop evaluator: eval_tasks generated by the system (Section x: "quotation"); eval_judge shares weights with the improved model (Section y: "quotation").`

### Tasks (eval_tasks)

Where the tasks, problems or environments the loop is scored on come from, over the course of the run. One value:

- **fixed**: one set of tasks, chosen before the run, scores every round: a benchmark split, a fixed test suite, a fixed simulator scenario, a fixed objective function. Sampling different items from the same fixed pool in each round is still `fixed`.
- **harder by a fixed rule**: the tasks change during the run by a schedule or rule written before the run, not by the system: a curriculum that adds a larger obstacle every epoch, difficulty raised when the success rate passes a threshold, a scripted sequence of levels.
- **generated by the system**: the system that is being improved, or a component co-trained with it, writes or selects the tasks it is scored on: self-play, a proposer or challenger model, problems mutated from earlier solutions, an automatic curriculum chosen by a learned teacher. A fixed seed set extended with generated tasks is `generated by the system`.
- **external drift**: the tasks change because the world outside the loop changes, not because anyone chose them: new user queries in deployment, new real events to forecast, live market data, newly released problems.
- **unclear**: the paper does not say whether, or how, the tasks change.

Borderline cases:

- **Tasks drawn from a fixed pool at random, or in an order fixed before the run** → `fixed`.
- **A fixed rule that uses the system's own success rate to pick the next level** → `harder by a fixed rule`. The system does not write the tasks; a rule chosen beforehand reacts to its score.
- **Tasks written by a separate model that is not trained during the run** (e.g. a frozen generator producing a large problem set before the loop) → `fixed`, since the set does not move during the run.
- **Several task sources** → the one that changes most, in the order `generated by the system`, `external drift`, `harder by a fixed rule`, `fixed`; mention the others in `notes`.

### Judge (eval_judge)

What scores the tasks, and whether it changes during the run. One value:

- **fixed**: the scorer does not change during the run: tests, proof checkers, ground-truth answers, a simulator's reward, a frozen judge model, a fixed reward model, a fixed rubric.
- **updated by people**: people change the scorer during the run: new rubrics or test cases written while the loop runs, a reward model retrained on new human labels, experts revising the criteria between rounds.
- **updated by an independent process**: the scorer changes during the run, but not as part of what the loop improves and not by the improved model: a separately trained opponent, a reward model retrained by a procedure outside the loop, an outside evaluator updated on its own schedule.
- **co-evolved by the loop**: the scorer is itself among what the loop edits or selects (an evaluator's code or prompt evolved and promoted by the same search), but it is not the improved model scoring itself. A judge changed this way does not by itself make the paper R4 (see "Self-reference depth"): this field records the evaluator, and the depth is set by what else the loop changes.
- **shares weights with the improved model**: the improved model, or a copy of the same weights, scores the tasks: self-evaluation, majority vote or self-consistency of the model's own answers used as pseudo-labels, the model acting as its own reward model. Such a judge changes whenever the model does.
- **unclear**: the paper does not say who scores the tasks, or whether that changes.

Borderline cases:

- **A judge built on the same base model as the improved agent, but frozen during the run** (e.g. a fixed GPT-4o judge for an agent whose prompts or code change, while GPT-4o itself does not) → `fixed`. A shared base model that is not changed is not shared weights; note it under `evaluator` for the final evaluation if it scores the results there.
- **Two models trained from the same base, one proposing and one solving, where the solver's own votes give the labels** → `shares weights with the improved model`.
- **An evaluator replaced at fixed points by the best of several candidates evolved in the same search, chosen on a fixed ground-truth set** → `co-evolved by the loop`. Record the fixed ground-truth set under `gate_heldout`.
- **Several scorers** (e.g. tests plus a judge model) → the one that changes most, in the order `shares weights with the improved model`, `co-evolved by the loop`, `updated by an independent process`, `updated by people`, `fixed`; mention the others in `notes`.

`eval_judge` refines `feedback`; it does not replace it. `shares weights with the improved model` normally goes with `self-evaluation` in `feedback`; when they disagree, point it out in the points to check rather than changing `feedback` on your own.

## Authors' claim (claim)

Judge by the wording of the title and abstract: `RSI` (explicitly uses "recursive self-improvement"); `self-improvement` (self-improving, self-evolving, and similar); `not claimed`.

When the paper explicitly disclaims something, record it in parentheses, e.g. `self-improvement (states it is not recursive)`. Such statements are useful for the survey.

## Evidence strength (evidence)

- **in-task**: improvement shown only on the tasks used for training or tuning. Held-out test sets of the same benchmark and held-out time periods of the same task count as in-task.
- **cross-task**: improvement shown on other tasks, benchmarks or domains that were not used for tuning.
- **cross-task, independently verified**: as above, and confirmed by a third party or an independent evaluation. Evaluations run by the authors themselves are not independent.

## Final evaluation (eval_split, baselines, repeats, ablation, improver_test, evaluator)

Six fields record how the paper shows that the loop worked. Until these fields existed this was only in the free text of `result`, `limits` and `notes`. `eval_split`, `baselines`, `repeats` and `evaluator` answer for the headline result, the one written in `result`; if the paper has several experiments, mention the others in `notes` only if they differ in an important way. `ablation` and `improver_test` answer for the paper as a whole, since ablations are often run in a smaller setting than the headline experiment. Give the section, table or figure for each value in `notes`, under "Evaluation design:", e.g. `Evaluation design: eval_split held-out split (Section x: "quotation"); baselines initial system; external methods (Table y); repeats single run (Section z); ablation yes (Appendix w); improver_test no; evaluator automated metric.`

Answer from what the paper reports, never from what such papers usually do.

### Final evaluation set (eval_split)

How the tasks behind the headline result relate to the tasks the loop used to choose which changes to keep. One value:

- **same set**: the reported numbers come from the tasks, or the objective, that also drove selection in the loop: the best score found during search, the validation score used to pick the winner, the objective value of a discovered artifact.
- **held-out split**: other items of the same benchmark or task, never used inside the loop: a test split, held-out problems, a later time period of the same series.
- **external benchmark**: tasks, benchmarks or domains not used inside the loop at all, including transfer to a different task (e.g. a reward designed for walking, evaluated on jumping).
- **not reported**: the paper does not say which tasks the reported numbers come from, or whether they were used in the loop.
- **unclear**: the paper says something, but not enough to choose.

Borderline cases:

- **Discovery papers whose result is the artifact itself** (a better algorithm, a molecule, a proof) → `same set`, scored on the objective the loop optimized. Independent confirmation of the artifact (a wet-lab assay of a molecule chosen in silico) is recorded under `evaluator`; it does not change this field.
- **A test split the loop never saw, but whose results the authors looked at while tuning the method across runs** → `held-out split` when the paper presents it as held out; note the doubt in `notes` if the paper reports such tuning.
- **Several kinds of evaluation behind the headline result** → the most separated one, in the order `external benchmark`, `held-out split`, `same set`.

`eval_split` usually agrees with `evidence`: `cross-task` goes with `external benchmark`, and `in-task` with `held-out split` or `same set`. They answer different questions (where the numbers come from, against how far the improvement generalizes), so they are not forced to agree.

### Baselines (baselines)

What the headline result is compared with. One or more values joined by `; `:

- **none**: no comparison; only the loop's own numbers. It stands alone.
- **initial system**: the system before the loop ran: the seed agent, the base model, round 0.
- **external methods**: other methods or systems: published methods, other self-improvement methods run by the authors, human-designed state of the art, leaderboard entries.
- **equal-budget baseline**: an alternative given the same compute, tokens, samples or evaluations as the loop, and said to be matched: repeated sampling or best-of-N with the same number of evaluations, random search, the same search without the improvement step at matched cost.
- **unclear**: the paper cannot be read closely enough to decide. It stands alone.

Not recorded here: variants of the paper's own loop with a component removed. Those are ablations, recorded under `ablation`. A published method run at matched cost is both `external methods` and `equal-budget baseline`.

### Repeats (repeats)

How many independent runs of the loop stand behind the headline result. One value:

- **single run**: the paper says, or its figures and tables show, that the result comes from one run of the loop.
- **multiple runs with spread**: two or more independent runs (seeds) of the loop, with a spread reported: standard deviation, standard error, confidence interval, min–max, or every run shown.
- **multiple runs, no spread**: two or more runs, but only a mean or the best run is reported.
- **not reported**: the paper does not say how many runs there were.
- **unclear**: the paper says something, but not enough to choose.

Repeats are runs of the whole loop. Several samples or seeds when evaluating one final system (pass@k, a confidence interval over test problems, several evaluation episodes) are not repeats of the loop: if the loop itself ran once, write `single run` and give the evaluation interval in `notes`. Give the number of runs in `notes`.

### Ablation of the loop (ablation)

`yes` when the paper removes or replaces a component of the improvement loop and reports the effect on the outcome: the feedback signal, the selection or acceptance rule, the archive, memory or experience store, the meta-level change, the curriculum, the evaluator update. `no` when it does not. `unclear` when you cannot tell.

Not `yes`:

- **Comparing with the initial system.** That is a baseline (`initial system`), not an ablation.
- **Removing a product of the loop** (a discovered tool, a learned skill) from the final system. That measures what was found, not how the loop finds it; mention it in `notes`.
- **Ablating parts of the task agent that the loop does not touch** (a tool, a prompt section held fixed).
- **Varying a hyperparameter** of the loop (number of rounds, population size) without removing or replacing a component. Mention it in `notes`.

### Improver tested (improver_test)

`yes` when the paper compares the thing that makes improvements before and after it was improved, on the same improvement task: e.g. an evolved meta-agent and the original one each run the same loop from the same start, and the improvement they reach is compared; or an evolved improver is transferred to a new loop and compared with the original improver there. This is the test of whether the ability to improve has grown, not just the system's task performance. `no` when the paper does not do this, including every paper whose improver does not change. `unclear` when you cannot tell.

Not `yes`:

- **Task performance rising over rounds.** That is the improved object getting better, not the improver.
- **Per-round gains that grow over the run,** unless the paper holds everything else fixed and attributes them to the changed improver.
- **An ablation that freezes the meta-level part** (record `ablation` `yes`). It counts as `yes` here only when the frozen and evolved improvers are each run on the same improvement task and the improvement they produce is compared.
- **An agent with accumulated experience or memory compared with a cold start** (the same agent with and without its experience bank, inherited state or skill library, on the same or a new task). That measures how much stronger the agent has become, like a comparison with the initial system; record it under `baselines`. It counts as `yes` only when the improver's own code, prompts, weights or improvement process were changed and the improver before and after that change are compared on the same improvement task.

For an R4 paper, `improver_test` `no` is worth pointing out in the points to check: the improver changed, but the paper does not show that it got better at improving.

### Final evaluator (evaluator)

Who scores the headline result. One or more values joined by `; `:

- **automated metric**: tests, proof checkers, ground-truth answers, benchmark scorers, simulator returns, backtests.
- **real-world measurement**: lab assays, physical robot trials, real market outcomes, live user metrics.
- **human**: human ratings, expert review, user studies.
- **learned judge**: a model that is not the improved model and is not from its family or built on its base model.
- **self or same-family model**: the improved model, its base model, or a model of the same family (e.g. a GPT-4o judge scoring a GPT-4o-based agent).
- **unclear**: the paper cannot be read closely enough to decide. It stands alone.

The difference from `feedback` is when the score is used: `feedback` is the signal inside the loop, `evaluator` the one behind the reported result. The difference between `learned judge` and `self or same-family model` is wider here than in `feedback`: a judge from the same family can share the improved model's biases, so it counts as `self or same-family model` even if its weights were not changed.

## Reading depth (reading)

New annotations use `full text`, `partial text` or `abstract only`. Older data may also contain `abstract`, `excerpt` or `unread`. Only rows with `full text` or `partial text` can be confirmed.

## Other fields

- **venue**: `arXiv preprint`, or the venue and year.
- **result**: one sentence with the key numbers before and after improvement and the benchmark used.
- **limits**: failures and limitations reported by the paper itself, not your own criticism.
- **r_evidence**: the source for the self-reference depth: section number and quotation.
- **notes**: sources for the other fields, feedback details, open questions, points where people intervene.
- **confidence**: how sure you are of the whole annotation: `high`, `medium` or `low`. If you read only the abstract, do not go above `low`.
