"""
First 10 Customers — Your AI-Powered Customer Discovery Engine
Built with Claude API by Pritika Mehta (YC S20)

Turn your startup idea into a complete customer acquisition plan in 60 seconds.
Input your startup URL or description → get your first 10 customers.
"""

import anthropic
import json
import sys
import os

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────

MODEL = "claude-sonnet-4-20250514"
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


def analyze_startup(startup_input: str) -> dict:
    """
    Step 1: Analyze the startup — understand the business, classify the type,
    and identify the ideal customer profile.
    """
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        temperature=0.3,
        messages=[
            {
                "role": "user",
                "content": f"""Analyze this startup and return a JSON object. No markdown, no code blocks, just raw JSON.

Startup: {startup_input}

Return this exact structure:
{{
    "company_name": "best guess or extract from description",
    "one_liner": "what they do in one sentence",
    "business_type": "B2B Enterprise | B2B SMB | B2C Consumer | Developer Tools | Marketplace",
    "target_audience": "who exactly buys this",
    "problem_solved": "what pain point they address",
    "sales_motion": "Self-serve | Sales-led | Community-led | Product-led Growth",
    "ideal_customer_profile": {{
        "title": "job title or persona of the buyer",
        "company_size": "range",
        "industry": "specific verticals",
        "pain_indicators": ["3 signs they need this product"]
    }}
}}"""
            }
        ]
    )
    
    try:
        return json.loads(response.content[0].text)
    except json.JSONDecodeError:
        # Clean up response if Claude adds markdown
        text = response.content[0].text.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)


def find_channels(analysis: dict) -> dict:
    """
    Step 2: Based on business type, find the specific channels
    where ideal customers hang out.
    """
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        temperature=0.4,
        messages=[
            {
                "role": "user",
                "content": f"""You are an expert growth advisor for startups. Based on this startup analysis, find specific channels where their ideal customers are.

Startup Analysis:
{json.dumps(analysis, indent=2)}

IMPORTANT: Adapt your recommendations based on the business type:

- If B2B Enterprise: Focus on LinkedIn, industry conferences, analyst reports, enterprise Slack communities, and direct outreach to decision makers
- If B2B SMB: Focus on founder communities, Twitter/X, Product Hunt, niche Slack groups, Reddit, and SaaS-specific forums  
- If B2C Consumer: Focus on social media (TikTok, Instagram, Reddit), influencer partnerships, community forums, and viral growth tactics
- If Developer Tools: Focus on GitHub, HackerNews, dev Discord servers, technical blogs, and open source communities
- If Marketplace: Focus on supply-side acquisition first, then demand-side through SEO, content, and partnerships

Return a JSON object. No markdown, no code blocks, just raw JSON:
{{
    "business_type": "{analysis.get('business_type', 'Unknown')}",
    "channels": [
        {{
            "channel": "specific channel name",
            "why": "why this works for this type of business",
            "tactic": "specific action to take this week",
            "expected_response_rate": "realistic percentage"
        }}
    ]
}}

Return exactly 5 channels, ordered by highest expected impact first."""
            }
        ]
    )
    
    try:
        return json.loads(response.content[0].text)
    except json.JSONDecodeError:
        text = response.content[0].text.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)


def find_prospects(analysis: dict, channels: dict) -> dict:
    """
    Step 3: Generate 10 realistic prospect profiles based on the ICP.
    """
    response = client.messages.create(
        model=MODEL,
        max_tokens=3000,
        temperature=0.5,
        messages=[
            {
                "role": "user",
                "content": f"""You are a sales intelligence expert. Based on this startup's ideal customer profile, generate 10 realistic prospect profiles.

Startup: {analysis.get('one_liner', '')}
Business Type: {analysis.get('business_type', '')}
Target Audience: {analysis.get('target_audience', '')}
ICP: {json.dumps(analysis.get('ideal_customer_profile', {}), indent=2)}
Top Channels: {json.dumps(channels.get('channels', [])[:3], indent=2)}

IMPORTANT: 
- For B2B: Generate company profiles with decision maker names and titles
- For B2C: Generate user personas with demographics and behaviors  
- For Developer Tools: Generate developer profiles with tech stacks and projects
- For Marketplace: Generate profiles for the supply side first

Generate realistic but fictional prospect profiles that match the ICP exactly.

Return a JSON object. No markdown, no code blocks, just raw JSON:
{{
    "prospects": [
        {{
            "name": "person or company name",
            "title_or_role": "their role or demographic",
            "company_or_context": "where they work or their situation",
            "pain_point": "their specific problem that maps to this product",
            "best_channel": "how to reach them",
            "hook": "the one line that would get their attention"
        }}
    ]
}}

Generate exactly 10 prospects."""
            }
        ]
    )
    
    try:
        return json.loads(response.content[0].text)
    except json.JSONDecodeError:
        text = response.content[0].text.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)


def generate_outreach(analysis: dict, prospects: dict) -> dict:
    """
    Step 4: Write personalized outreach for each prospect.
    """
    response = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        temperature=0.6,
        messages=[
            {
                "role": "user",
                "content": f"""You are an expert copywriter who specializes in startup outreach. Write personalized outreach messages for each prospect.

Startup: {analysis.get('one_liner', '')}
Business Type: {analysis.get('business_type', '')}
Problem Solved: {analysis.get('problem_solved', '')}
Sales Motion: {analysis.get('sales_motion', '')}

Prospects:
{json.dumps(prospects.get('prospects', []), indent=2)}

IMPORTANT: Match the outreach style to the business type:
- B2B Enterprise: Professional, ROI-focused, reference industry pain points
- B2B SMB: Casual but credible, founder-to-founder tone, quick to value
- B2C Consumer: Conversational, benefit-led, easy to try
- Developer Tools: Technical, show-don't-tell, link to docs/repo
- Marketplace: Focus on the value of being early on the platform

Return a JSON object. No markdown, no code blocks, just raw JSON:
{{
    "outreach_messages": [
        {{
            "prospect_name": "name",
            "channel": "email | linkedin | twitter | reddit | dm",
            "subject_or_hook": "subject line or opening hook",
            "message": "the full outreach message, under 150 words",
            "follow_up": "what to send if no response in 5 days"
        }}
    ]
}}

Write messages for all 10 prospects."""
            }
        ]
    )
    
    try:
        return json.loads(response.content[0].text)
    except json.JSONDecodeError:
        text = response.content[0].text.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)


def generate_gtm_plan(analysis: dict, channels: dict) -> dict:
    """
    Step 5: Create a 30-day action plan.
    """
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        temperature=0.4,
        messages=[
            {
                "role": "user",
                "content": f"""You are a startup growth advisor. Create a focused 30-day plan to acquire the first 10 paying customers.

Startup: {analysis.get('one_liner', '')}
Business Type: {analysis.get('business_type', '')}
Sales Motion: {analysis.get('sales_motion', '')}
Top Channels: {json.dumps(channels.get('channels', [])[:3], indent=2)}

Return a JSON object. No markdown, no code blocks, just raw JSON:
{{
    "week_1": {{
        "theme": "what to focus on",
        "actions": ["3-4 specific daily actions"]
    }},
    "week_2": {{
        "theme": "what to focus on",
        "actions": ["3-4 specific daily actions"]
    }},
    "week_3": {{
        "theme": "what to focus on",
        "actions": ["3-4 specific daily actions"]
    }},
    "week_4": {{
        "theme": "what to focus on",
        "actions": ["3-4 specific daily actions"]
    }},
    "success_metrics": ["3 KPIs to track"]
}}"""
            }
        ]
    )
    
    try:
        return json.loads(response.content[0].text)
    except json.JSONDecodeError:
        text = response.content[0].text.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)


# ─────────────────────────────────────────────
# Display Functions
# ─────────────────────────────────────────────

def print_header():
    print("\n" + "=" * 60)
    print("  🚀 First 10 Customers")
    print("  Your AI-Powered Customer Discovery Engine")
    print("  Built with Claude API")
    print("=" * 60)


def print_section(title: str):
    print(f"\n{'─' * 60}")
    print(f"  {title}")
    print(f"{'─' * 60}\n")


def display_analysis(analysis: dict):
    print_section("📊 STARTUP ANALYSIS")
    print(f"  Company: {analysis.get('company_name', 'N/A')}")
    print(f"  What you do: {analysis.get('one_liner', 'N/A')}")
    print(f"  Business Type: {analysis.get('business_type', 'N/A')}")
    print(f"  Target Audience: {analysis.get('target_audience', 'N/A')}")
    print(f"  Problem Solved: {analysis.get('problem_solved', 'N/A')}")
    print(f"  Sales Motion: {analysis.get('sales_motion', 'N/A')}")
    
    icp = analysis.get('ideal_customer_profile', {})
    print(f"\n  Ideal Customer:")
    print(f"    Title: {icp.get('title', 'N/A')}")
    print(f"    Company Size: {icp.get('company_size', 'N/A')}")
    print(f"    Industry: {icp.get('industry', 'N/A')}")
    indicators = icp.get('pain_indicators', [])
    if indicators:
        print(f"    Pain Indicators:")
        for ind in indicators:
            print(f"      → {ind}")


def display_channels(channels: dict):
    print_section("📍 WHERE TO FIND YOUR CUSTOMERS")
    print(f"  Business Type: {channels.get('business_type', 'N/A')}\n")
    
    for i, ch in enumerate(channels.get('channels', []), 1):
        print(f"  {i}. {ch.get('channel', 'N/A')}")
        print(f"     Why: {ch.get('why', 'N/A')}")
        print(f"     This week: {ch.get('tactic', 'N/A')}")
        print(f"     Expected response: {ch.get('expected_response_rate', 'N/A')}")
        print()


def display_prospects(prospects: dict):
    print_section("🎯 YOUR FIRST 10 PROSPECTS")
    
    for i, p in enumerate(prospects.get('prospects', []), 1):
        print(f"  {i}. {p.get('name', 'N/A')}")
        print(f"     Role: {p.get('title_or_role', 'N/A')}")
        print(f"     Context: {p.get('company_or_context', 'N/A')}")
        print(f"     Pain Point: {p.get('pain_point', 'N/A')}")
        print(f"     Best Channel: {p.get('best_channel', 'N/A')}")
        print(f"     Hook: \"{p.get('hook', 'N/A')}\"")
        print()


def display_outreach(outreach: dict):
    print_section("✉️ PERSONALIZED OUTREACH — READY TO SEND")
    
    for i, msg in enumerate(outreach.get('outreach_messages', []), 1):
        print(f"  ── Prospect {i}: {msg.get('prospect_name', 'N/A')} ──")
        print(f"  Channel: {msg.get('channel', 'N/A')}")
        print(f"  Subject/Hook: {msg.get('subject_or_hook', 'N/A')}")
        print(f"\n  Message:")
        print(f"  {msg.get('message', 'N/A')}")
        print(f"\n  Follow-up (if no response in 5 days):")
        print(f"  {msg.get('follow_up', 'N/A')}")
        print()


def display_plan(plan: dict):
    print_section("📅 YOUR 30-DAY PLAN")
    
    for week_key in ['week_1', 'week_2', 'week_3', 'week_4']:
        week = plan.get(week_key, {})
        week_num = week_key.split('_')[1]
        print(f"  Week {week_num}: {week.get('theme', 'N/A')}")
        for action in week.get('actions', []):
            print(f"    → {action}")
        print()
    
    metrics = plan.get('success_metrics', [])
    if metrics:
        print(f"  Success Metrics:")
        for m in metrics:
            print(f"    📈 {m}")


def save_results(analysis, channels, prospects, outreach, plan, startup_input):
    """Save all results to a JSON file for reference."""
    results = {
        "input": startup_input,
        "analysis": analysis,
        "channels": channels,
        "prospects": prospects,
        "outreach": outreach,
        "plan": plan
    }
    
    filename = "my_first_10_customers.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n  💾 Full results saved to {filename}")


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def main():
    print_header()
    
    # Get startup input
    if len(sys.argv) > 1:
        startup_input = " ".join(sys.argv[1:])
    else:
        print("\n  Describe your startup (or paste your URL):")
        print("  Example: 'AI-powered legal review for startup contracts'")
        print("  Example: 'https://www.mystartup.com'\n")
        startup_input = input("  → ")
    
    if not startup_input.strip():
        print("  ❌ Please provide a startup description or URL.")
        return
    
    # Run the pipeline
    print(f"\n  🔍 Analyzing your startup...")
    analysis = analyze_startup(startup_input)
    display_analysis(analysis)
    
    print(f"\n  🗺️  Finding where your customers are...")
    channels = find_channels(analysis)
    display_channels(channels)
    
    print(f"\n  🎯 Identifying your first 10 prospects...")
    prospects = find_prospects(analysis, channels)
    display_prospects(prospects)
    
    print(f"\n  ✍️  Writing personalized outreach...")
    outreach = generate_outreach(analysis, prospects)
    display_outreach(outreach)
    
    print(f"\n  📅 Building your 30-day plan...")
    plan = generate_gtm_plan(analysis, channels)
    display_plan(plan)
    
    # Save results
    save_results(analysis, channels, prospects, outreach, plan, startup_input)
    
    print_section("🎉 DONE")
    print("  You now have everything you need to find your first 10 customers.")
    print("  Open my_first_10_customers.json for the full data.")
    print()
    print("  Built with Claude API → https://docs.anthropic.com")
    print("  This took ~60 seconds. Imagine what else you could build.")
    print()


if __name__ == "__main__":
    main()
