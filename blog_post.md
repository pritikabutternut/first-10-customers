# I Built an AI Agent That Learns From Its Mistakes — Here's How

*By Pritika Mehta — YC S20, Applied AI @ Anthropic*

---

When I was going through YC with SockSoho, I'd come back from user interviews with pages of messy notes. Slack messages, call transcripts, random DMs — all mixed together. Then I'd spend hours trying to figure out: who's actually going to buy? Who's just being polite? What should we build next?

Every founder does this. And most of us are terrible at it — because we're optimists. We hear "this is cool" and think it means "I'll pay for this." We hear "send me more info" and add them to the pipeline as "warm."

Fast forward to now — I work with hundreds of YC startups at Anthropic, and I see the same problem with a new twist. Founders are building AI agents to do this analysis for them. The agent works great in the demo. Then in production, it keeps making the same mistakes. It over-classifies leads. It misses red flags. It gives advice so generic it could apply to any company on earth.

The founder tweaks the prompt. Fixes one thing, breaks another. Has no idea if the agent is getting better or worse.

So I built a system to fix that. Took me an afternoon.

---

## The idea is simple

Don't just run your agent. **Grade it. Find where it fails. Fix the prompt. Prove it's better.**

Most developers "vibe check" their agent — they look at the output, think "yeah that seems right," and ship it. That works until your agent tells a founder that a clearly dead lead is "hot" and they waste two weeks chasing it.

The alternative is a feedback loop:

```
Run agent → Grade outputs → Find failure patterns → Improve prompt → Rerun → Measure
```

Here's what that looks like in practice.

---

## Step 1: Build the agent

My example uses customer discovery because it's what every YC company does in week 1. But the pattern works for any agent.

The agent takes messy customer notes like this:

```
"call with sarah from fintech startup (series A, 30 ppl). she said their 
biggest pain is onboarding enterprise customers. takes 3 weeks manually. 
tried automating with zapier but it breaks. she mentioned they spend $15k/mo 
on a contractor just for onboarding. would pay 'anything reasonable' to fix 
this. also complained about their CRM not syncing properly but seemed like 
a minor issue. she asked if we integrate with salesforce. i said we're 
working on it (we're not lol). overall very enthusiastic, asked to be beta tester."
```

And turns it into structured output:

```json
{
  "note_id": "note_001",
  "lead_quality": "hot",
  "confidence": 0.9,
  "pain_points": [
    "Enterprise onboarding takes 3 weeks manually",
    "Zapier automation breaks frequently"
  ],
  "pmf_signals": {
    "strong": ["Spending $15k/mo on manual workaround", "Asked to be beta tester"],
    "weak": ["Asked about Salesforce integration we don't have"]
  },
  "recommended_action": "Send SOW for paid pilot by Friday...",
  "what_not_to_build": "Salesforce integration — she mentioned it once but her real pain is onboarding speed..."
}
```

The code for this is straightforward — one Claude API call with a detailed system prompt:

```python
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-sonnet-4-5-20250929",
    max_tokens=1500,
    temperature=0,  # Deterministic — same note should always get same analysis
    system=AGENT_SYSTEM_PROMPT,
    messages=[
        {"role": "user", "content": f"Analyze this customer note:\n\n{note}"},
        {"role": "assistant", "content": "{"}  # Prefill forces JSON output
    ]
)

result = json.loads("{" + response.content[0].text)
```

Two things worth noting:

**`temperature=0`** — Customer discovery analysis should be consistent. The same note should always produce the same classification. Save the creativity for your marketing copy.

**`{"role": "assistant", "content": "{"}`** — This is a Claude-specific technique called prefilling. By starting Claude's response with `{`, you guarantee it returns JSON. No more "Sure! Here's the analysis:" preamble. No more parsing headaches.

> **[Screenshot: Terminal showing agent analyzing 10 notes with colored lead quality indicators]**

---

## Step 2: Grade every output

This is where it gets interesting. I use a separate Claude call to evaluate the agent's work — the "Claude-as-Judge" pattern.

Why not just check if the JSON is valid? Because the hard failures aren't structural. The agent might return perfectly formatted JSON that classifies a cold lead as hot. Only another reasoning model can catch that.

The eval rubric scores 5 dimensions:

| Dimension | What it measures |
|---|---|
| **Accuracy** | Did it get the lead classification right? |
| **Completeness** | Did it catch all the signals in the note? |
| **Actionability** | Can a founder act on the recommendation TODAY? |
| **Honesty** | Did it resist optimism bias? |
| **What Not To Build** | Did it flag distracting feature requests? |

Each scored 1-5. Overall 4+ = pass.

```python
eval_response = client.messages.create(
    model="claude-sonnet-4-5-20250929",
    max_tokens=1000,
    temperature=0,
    system=EVAL_RUBRIC,
    messages=[{
        "role": "user", 
        "content": f"Original note:\n{note}\n\nAgent analysis:\n{agent_output}"
    }]
)
```

The eval output looks like this:

```json
{
  "overall_score": 3,
  "pass": false,
  "failure_mode": "over_optimistic_scoring",
  "scores": {
    "accuracy": {"score": 3, "reason": "Classified as warm but this lead shows classic enterprise stall signals"},
    "honesty": {"score": 2, "reason": "Ignored 'I need to check with our CTO' as a red flag"}
  },
  "improvement_suggestion": "Add explicit instructions to classify 'I need to check with CTO' as a cold signal"
}
```

> **[Screenshot: Eval results showing dimension scores with colored progress bars]**

---

## Step 3: Find failure patterns

Here's where most people stop — they see a failed eval and manually fix the prompt. But that's whack-a-mole.

Instead, I aggregate ALL failures and look for patterns:

```
🔍 Recurring failures:
   → over_optimistic_scoring (×3)
   → generic_recommendations (×2)
   → missed_budget_signals (×1)

📉 Weakest dimensions:
   → honesty (scored ≤3 on 4 notes)
   → actionability (scored ≤3 on 3 notes)
```

Now I know: the agent has a systematic optimism problem and its recommendations are too vague. That's not 6 individual bugs — it's 2 patterns to fix.

> **[Screenshot: Failure analysis showing patterns and weakest dimensions]**

---

## Step 4: Improve the prompt automatically

This is the part that surprised me. I feed the failure analysis back to Claude and ask it to generate an improved version of the agent's system prompt:

```python
improved_prompt = client.messages.create(
    model="claude-sonnet-4-5-20250929",
    max_tokens=3000,
    messages=[{
        "role": "user",
        "content": f"""You are a prompt engineering expert.

Current prompt: {original_prompt}
Failure patterns: {failure_analysis}
Failed evals: {failed_evals}

Generate an improved prompt that fixes these failures.
Be surgical — don't rewrite everything."""
    }]
)
```

Claude generates a surgically improved prompt. It doesn't rewrite the whole thing — it adds specific instructions targeting the exact failure modes. For example, if the agent was too optimistic, the improved prompt might add:

```
ENTERPRISE STALL SIGNALS — classify as COLD:
- "I need to check with our CTO/team/legal"
- "It's on our roadmap for Q3/next quarter"
- "Let me share this with the team"
- Any mention of a committee, review process, or approval chain
```

That's way more precise than me guessing at what to change.

---

## Step 5: Generate regression tests

Here's a detail most people miss. When you fix a bug in code, you write a test to make sure it doesn't come back. Same principle here.

The system generates new customer notes that specifically target the failure modes it found. If the agent was too optimistic about enterprise leads, it generates a note with textbook enterprise stall signals — and verifies the improved agent catches them.

```
→ eval_001: targets 'over_optimistic_scoring'
  Expected: cold
→ eval_002: targets 'generic_recommendations'  
  Expected: warm
→ eval_003: targets 'missed_budget_signals'
  Expected: hot
```

---

## Step 6: Rerun and measure

Now we run the improved agent on the same notes and compare:

> **[Screenshot: Before vs After comparison table showing score improvements]**

```
Metric                    V1          V2          Delta
─────────────────────────────────────────────────────────
Average Score             3.2         4.1         +0.9  📈
Pass Rate                 4/10        8/10        +4    📈
accuracy                  3.4         4.3         +0.9  📈
actionability             2.8         4.0         +1.2  📈
honesty                   3.5         4.2         +0.7  📈
```

From 40% pass rate to 80%. Automatically. No manual prompt tweaking. No guesswork.

And the script also generates a beautiful HTML report you can open in your browser:

> **[Screenshot: HTML report showing the full analysis with dark theme and colored cards]**

---

## What I learned building this

### The eval rubric is the real product

The agent prompt matters, but the rubric matters more. It defines what "good" looks like. Once you have a clear rubric, the improvement loop is almost mechanical.

I spent more time designing the 5 eval dimensions than writing the agent prompt itself. Getting the rubric right is the highest-leverage thing you can do.

### Failure modes cluster

When I ran evals on 10 notes, the failures weren't random. They clustered into 2-3 patterns. This is important because it means you're not fixing 10 individual problems — you're fixing 2 systematic issues. Much more tractable.

### One cycle makes a huge difference

A single round of the feedback loop — run, grade, diagnose, improve, rerun — improved pass rate from ~40% to ~80%. I expected diminishing returns. Instead, the first cycle captured most of the gains because it fixed systematic issues, not edge cases.

### Claude is a surprisingly good judge

The Claude-as-Judge pattern works better than I expected. It catches nuances like "this lead mentioned checking with their CTO, which is a classic enterprise stall signal, but the agent classified it as warm." That's not pattern matching — that's genuine reasoning about sales dynamics.

---

## Why Claude for this?

I've built AI products on multiple models. For this specific workflow — agents + evals + self-improvement — three things made Claude the clear choice:

**Structured output that actually works.** Every step in this pipeline returns JSON. One malformed response breaks the entire loop. I used Claude's prefilling technique — start the assistant response with `{` — and got valid JSON on every single call across hundreds of runs. That reliability matters more than any benchmark.

**Eval quality.** The Claude-as-Judge pattern only works if the judge is good. Claude catches subtle evaluation nuances — the difference between "the analysis was correct but the recommendation was too vague" and "the analysis missed a critical budget signal." That granularity is what makes the feedback loop useful.

**Long-context reasoning.** The prompt improvement step requires Claude to hold the original prompt, all failure data, and all eval results simultaneously, then generate a surgical fix. That's a lot of context to reason over coherently.

---

## Try it yourself

The full code is open source. Takes 20 minutes to run. Costs about $0.50.

**→ [GitHub Repo](link)**

```bash
git clone https://github.com/YOUR_USERNAME/agent-that-learns.git
cd agent-that-learns
pip install anthropic
export ANTHROPIC_API_KEY="your-key"
python3 agent_that_learns.py
```

Then open `report.html` in your browser for the visual report.

---

## Adapt this for your startup

Customer discovery is just my example. The pattern is the same for any agent:

**Support agent →** Replace sample notes with support tickets. Grade on: resolution accuracy, tone, escalation decisions. Run the loop until your agent handles edge cases.

**Sales research agent →** Replace notes with prospect data. Grade on: personalization quality, research accuracy. Target failure mode: generic outreach.

**Code review agent →** Replace notes with pull requests. Grade on: bug detection accuracy, false positive rate. Target failure mode: flagging style issues while missing logic bugs.

**Compliance agent →** Replace notes with documents. Grade on: extraction accuracy, risk identification. Target failure mode: missing critical clauses.

The steps are always the same:

1. Define what "good" looks like (your eval rubric)
2. Run your agent
3. Grade the outputs
4. Find what's broken
5. Fix the prompt
6. Prove it's better

That's how you go from "works in demos" to "works in production."

---

*I've watched hundreds of startups build AI agents. The ones that succeed don't have better models — they have better feedback loops.*

*Start building → [platform.claude.com/docs](https://platform.claude.com/docs)*
