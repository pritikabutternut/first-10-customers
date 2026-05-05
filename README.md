# 🚀 First 10 Customers

**Your AI-powered customer discovery engine — built with Claude API.**

Go from "I have no idea where to find customers" to "I have 10 outreach messages ready to send" in 60 seconds.

---

## What This Does

Paste your startup URL or describe what you're building. Claude does the rest:

1. **Analyzes your startup** — understands your business, classifies it (B2B/B2C/Dev Tools), and builds your ideal customer profile
2. **Finds where your customers are** — not generic advice like "use LinkedIn" but specific channels, communities, and tactics based on YOUR business type
3. **Generates 10 prospect profiles** — realistic prospects that match your ICP
4. **Writes personalized outreach** — custom messages for each prospect, adapted to the right channel and tone
5. **Creates a 30-day plan** — week-by-week actions to land your first 10 customers

The output adapts based on what you're building:

| Your Business Type | What You Get |
|---|---|
| **B2B Enterprise** | Decision makers, cold emails, LinkedIn outreach, conference strategy |
| **B2B SMB/Startup** | Founder communities, Twitter strategy, Product Hunt playbook |
| **B2C Consumer** | Social channels, influencer angles, viral growth tactics |
| **Developer Tools** | GitHub strategy, HackerNews playbook, dev community outreach |
| **Marketplace** | Supply-side acquisition first, then demand generation |

---

## Why Claude?

I built this with Claude's API because of three things that matter for this use case:

- **Instruction following** — when I say "return JSON with exactly these fields," Claude does it. Every time. No hallucinated extra fields, no missing data. This reliability is why the whole pipeline works without breaking.
- **Reasoning depth** — analyzing a business, identifying pain points, matching prospects to channels — this requires genuine reasoning, not pattern matching. Claude's analysis is consistently more thoughtful.
- **Structured output** — the entire pipeline outputs clean JSON at every step. Claude handles complex nested structures reliably, which means you can pipe this output directly into your CRM, email tool, or whatever you're using.

---

## Quick Start

**1. Clone the repo**
```bash
git clone https://github.com/pritikam/first-10-customers.git
cd first-10-customers
```

**2. Install the dependency**
```bash
pip install anthropic
```

**3. Add your API key**
```bash
export ANTHROPIC_API_KEY="your-key-here"
```

Don't have one? Get free credits at [console.anthropic.com](https://console.anthropic.com)

**4. Run it**
```bash
python first_10_customers.py
```

Then type your startup description or URL when prompted.

Or pass it directly:
```bash
python first_10_customers.py "AI-powered contract review for startup legal teams"
```

---

## Example Output

**Input:**
```
AI-powered compliance monitoring for fintech startups
```

**Output:**

```
📊 STARTUP ANALYSIS
  Business Type: B2B SMB
  Target Audience: Compliance officers and CTOs at seed-to-Series B fintech companies
  Sales Motion: Sales-led

📍 WHERE TO FIND YOUR CUSTOMERS
  1. Fintech Slack communities (Fintech Devs, LendIt)
     This week: Post a teardown of a recent compliance failure
  2. Twitter/X fintech founder accounts
     This week: Reply to 10 founders complaining about compliance
  ...

🎯 YOUR FIRST 10 PROSPECTS
  1. Sarah Chen — Head of Compliance, NeoBank (Series A, 45 employees)
     Pain: Manual compliance checks taking 20 hours/week
     Hook: "What if your compliance checks ran themselves?"
  ...

✉️ PERSONALIZED OUTREACH
  Subject: Quick question about compliance at NeoBank
  "Hi Sarah — I noticed NeoBank just launched cross-border payments.
   Compliance for that is brutal. We built an AI that monitors
   transactions in real-time and flags issues before regulators do..."
  ...

📅 30-DAY PLAN
  Week 1: Research & warm-up — join 3 fintech communities, engage daily
  Week 2: Direct outreach — send 10 personalized messages
  Week 3: Follow-up & demo — book 5 calls from responses
  Week 4: Close — convert 2-3 trials into paid customers
```

---

## How It Works Under the Hood

The script runs a 5-step Claude API pipeline:

```
Your Input
    ↓
[1] analyze_startup()    → Understands business, classifies type, builds ICP
    ↓
[2] find_channels()      → Identifies top 5 channels based on business type
    ↓
[3] find_prospects()     → Generates 10 prospect profiles matching ICP
    ↓
[4] generate_outreach()  → Writes personalized messages for each prospect
    ↓
[5] generate_gtm_plan()  → Creates a 30-day action plan
    ↓
Output: Terminal display + my_first_10_customers.json
```

Each step uses a carefully designed prompt that adapts based on your business type. The output of each step feeds into the next, creating a coherent strategy — not disconnected AI-generated pieces.

Total API cost per run: ~$0.05

---

## Adapt This For Your Startup

This script took one afternoon to build. Here's how you can use the same patterns for YOUR product:

**If you're building a sales tool:**
Swap the prospect generation prompt to match your users' ICPs. You now have an AI-powered lead research feature.

**If you're building a marketing tool:**
Use the channel identification logic to recommend marketing strategies to your users.

**If you're building any B2B product:**
The "analyze → identify → personalize" pipeline works for any workflow where you're turning unstructured input into actionable output.

**The pattern is always the same:**
```
Messy input → Claude API → Structured, actionable output
```

Whatever your startup does — if you're turning chaos into clarity — Claude is your foundation.

---

## About

Built by [Pritika Mehta](https://www.linkedin.com/in/pritikam/) — YC S20 alum, founder of [Butternut AI](https://butternut.ai) and [SockSoho](https://socksoho.com).

I've been through YC, raised from top VCs, and taken a company from zero to millions in ARR. The hardest part was always the first 10 customers. I wish I had this tool when I started.

Now you do.

**Start building on Claude →** [docs.anthropic.com](https://docs.anthropic.com)
