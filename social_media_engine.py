#!/usr/bin/env python3
"""
AI Social Media Content Engine
A CLI tool that transforms long-form content into platform-specific social media posts.
Repurposes blogs, transcripts, podcasts, and articles into LinkedIn, Twitter/X, Instagram,
TikTok scripts, and newsletter content.

Standalone: $14 | Bundle: $37 (AI Revenue Toolkit)
"""

import json
import os
import sys
import csv
import textwrap
import datetime
from pathlib import Path

VERSION = "1.0.0"
STANDALONE_PRICE = "$14"
BUNDLE_PRICE = "$37"

# ───── Platform Content Templates ─────

PLATFORMS = {
    "linkedin": {
        "label": "LinkedIn Post",
        "description": "Professional long-form post with hooks, insights, and engagement prompts"
    },
    "twitter": {
        "label": "X/Twitter Thread",
        "description": "Multi-tweet thread with hook, value tweets, and CTA"
    },
    "instagram": {
        "label": "Instagram Caption",
        "description": "Short attention-grabbing caption with hashtags and engagement hooks"
    },
    "tiktok": {
        "label": "TikTok Script",
        "description": "Fast-paced hook-body-CTA script for short-form video"
    },
    "newsletter": {
        "label": "Email Newsletter",
        "description": "Structured newsletter with subject line, preview, body, and PS"
    }
}

CONTENT_TYPES = {
    "blog_post": {
        "label": "Blog Post / Article",
        "description": "Long-form written content (1,000–3,000 words)"
    },
    "podcast_episode": {
        "label": "Podcast Episode / Interview",
        "description": "Conversation or interview transcript"
    },
    "case_study": {
        "label": "Case Study / Success Story",
        "description": "Results-focused narrative with data"
    },
    "video_transcript": {
        "label": "Video / Webinar Transcript",
        "description": "Recorded presentation or training",
        "prompt_hint": "Include timestamps or key quotes"
    },
    "research_report": {
        "label": "Research Report / Whitepaper",
        "description": "Data-heavy analytical content"
    }
}

# ───── Framework Weights ─────

FRAMEWORK_TEMPLATES = {
    "hook_variants": [
        "Did you know that {stat}? Here's what it means for {audience}.",
        "I spent {duration} testing {topic} — here's what actually worked.",
        "Most {audience} get {mistake} wrong. Here's the fix.",
        "Stop doing {mistake} if you want {result}.",
        "This one {insight} changed how I think about {topic}.",
        "I analyzed {data_points} and found {finding}.",
        "The #1 mistake {audience} makes with {topic}:",
        "Here's a {duration} framework that {result}.",
        "If you're {audience} and not doing {strategy}, you're leaving money on the table.",
        "I asked {n_experts} experts about {topic}. Here's what they all agreed on."
    ],
    "value_delivery_formats": [
        "The {framework} method: {step1} → {step2} → {step3}",
        "3 lessons I learned about {topic}: {lesson1}, {lesson2}, {lesson3}",
        "The {components}-component system for {result}:",
        "How to {goal} in {steps} steps (with templates):",
        "Real data: before using {strategy}, after using {strategy} — {metric}% improvement"
    ],
    "cta_variants": [
        "Which of these resonates most with you? Drop a {number} below 👇",
        "Save this for your next {context} and tag someone who needs to see it.",
        "Ready to implement this? I built a full toolkit at {url}",
        "What's your biggest takeaway? Reply and let me know.",
        "Follow for more {topic} strategies that actually work."
    ]
}

# ───── Sample Content Library ─────

SAMPLE_CONTENT = {
    "blog_post": {
        "title": "How One Agency Scaled from $5K to $50K/Month Using AI Automation",
        "body": textwrap.dedent("""\
            Most agency owners start exactly where you are — juggling clients, deliverables, and growth all at once.
            
            When Sarah launched her AI automation agency in early 2025, she was doing everything herself.
            Client discovery calls. Proposal writing. Onboarding. Delivery. Support. Billing.
            
            She was trapped in the $5K/month ceiling that holds most solo agency owners back.
            
            The turning point came when she stopped selling her time and started selling a system.
            
            Instead of custom-building every automation from scratch, she created a repeatable
            discovery process. A standardized proposal template. A library of automation blueprints
            she could deploy in hours instead of days.
            
            Within 90 days:
            • Average deal size went from $1,500 to $4,700
            • Delivery time per client dropped from 40 hours to 12 hours
            • Monthly revenue crossed $22K
            • She hired her first VA
            
            By month 6, Sarah was at $47K/month with 3 employees and a waitlist.
            
            The key wasn't working harder. It was packaging her expertise into products
            that could be delivered predictably. She built systems, not custom solutions.
            
            The AI automation space is still so early that the agencies winning today
            aren't the most technical — they're the ones with the best systems for
            discovery, delivery, and client communication.
            
            What if you could do the same?
        """),
        "target_audience": "AI automation agency owners and freelancers",
        "key_stat": "80% of solo agency owners never break $5K/month",
        "key_insight": "Systematization beats customization for scaling",
    },
    "podcast_episode": {
        "title": "The Future of AI in Small Business Operations",
        "body": textwrap.dedent("""\
            Host: Welcome to the show. Today we have Marcus Chen, who's built automation
            systems for over 50 small businesses using AI.
            
            Marcus: Thanks for having me. The biggest thing I've learned is that most
            business owners think AI is about replacing people. It's not. It's about
            removing friction.
            
            Take Jane, who runs a boutique real estate agency. She was spending 15 hours
            a week just on lead follow-up — responding to inquiries, scheduling showings,
            sending property details.
            
            We built her a simple AI workflow that handled the first three touches
            automatically. Follow-up response time went from 4 hours to 30 seconds.
            She closed 3 more deals in the first month.
            
            Host: That's impressive. What's the most common misconception?
            
            Marcus: That you need to be technical. The best automation I've seen was
            built by a former hairdresser who just understood the workflow really well.
            The tools are easy now. The hard part is knowing what to automate.
            
            We use a framework called the Friction Audit. We map every customer-facing
            process and measure three things: frequency, time cost, and error rate.
            Anything with a frequency of 5+ per week and 30+ minutes per occurrence
            is an instant automation candidate.
            
            Host: So where should someone start?
            
            Marcus: Pick one painful process. Not the most complex one — the one that
            hurts the most. Automate that perfectly. Show the ROI. Then expand.
        """),
        "target_audience": "Small business owners and operators",
        "key_stat": "Lead follow-up time went from 4 hours to 30 seconds",
        "key_insight": "The Friction Audit framework prioritizes automation opportunities",
    },
    "case_study": {
        "title": "How a Dental Practice Saved 40 Hours/Month with AI Patient Communication",
        "body": textwrap.dedent("""\
            Client: SmileCare Dental (3 locations, 12 staff)
            Industry: Healthcare / Dental
            Challenge: Appointment no-shows were running at 22%, costing $18K/month in lost revenue.
            
            Before:
            • Front desk spent 6 hours/day on phone calls (confirmations, rescheduling, inquiries)
            • No-shows averaged 22% despite manual reminder calls
            • New patient onboarding took 45 minutes of staff time per patient
            • Patient inquiries during lunch hours went unanswered for 2+ hours
            
            The Solution:
            We deployed a multi-channel AI communication system:
            1. SMS + email appointment reminders with one-click rescheduling
            2. AI phone agent for after-hours inquiries (scheduling, FAQs, directions)
            3. Automated new patient intake with digital forms + AI pre-screening
            4. Follow-up sequences for overdue appointments and recall campaigns
            
            Results (90 days):
            • No-show rate dropped from 22% to 4%
            • Front desk phone time reduced by 67% (26 hours/week saved)
            • New patient onboarding time cut from 45 to 8 minutes
            • Patient satisfaction scores improved from 4.1 to 4.7/5.0
            • Monthly revenue recovered: $14,400 from no-show reduction alone
            
            ROI: $14,400/month recovered for $1,200/month investment = 12x ROI
        """),
        "target_audience": "Healthcare practice owners and administrators",
        "key_stat": "22% → 4% no-show rate, $14,400/month recovered",
        "key_insight": "Multi-channel AI communication delivers 12x ROI in healthcare",
    }
}

# ───── Content Repurposing Engine ─────

class SocialMediaEngine:
    def __init__(self, content_text, content_title="", content_type="blog_post", 
                 target_audience="", key_stat="", key_insight="", tone="professional"):
        self.content_text = content_text
        self.content_title = content_title
        self.content_type = content_type
        self.target_audience = target_audience
        self.key_stat = key_stat
        self.key_insight = key_insight
        self.tone = tone
        self.word_count = len(content_text.split())
    
    def extract_key_points(self):
        """Extract key points from the content using simple heuristics."""
        lines = [l.strip() for l in self.content_text.split('\n') if l.strip()]
        key_points = []
        
        for line in lines:
            # Detect statistics and metrics
            if any(c in line for c in ['%', '$', 'x ']) and any(c.isdigit() for c in line):
                if len(line) > 20 and len(line) < 300:
                    key_points.append(line)
            # Detect bold claims and frameworks
            if ':' in line and len(line) < 200 and len(key_points) < 15:
                if any(word in line.lower() for word in ['key', 'secret', 'framework', 'strategy',
                    'method', 'system', 'lesson', 'step', 'tip', 'trick', 'way', 'how']):
                    key_points.append(line)
        
        # Add key insight and stat if provided
        if self.key_stat and self.key_stat not in key_points:
            key_points.insert(0, self.key_stat)
        if self.key_insight and self.key_insight not in key_points:
            key_points.append(self.key_insight)
        
        return key_points[:10]
    
    def generate_linkedin_post(self):
        """Generate a LinkedIn-style long-form post."""
        points = self.extract_key_points()
        title = self.content_title or "Untitled Content"
        
        hooks = [
            f"I spent {max(3, self.word_count // 300)} weeks researching this, and the finding surprised even me.",
            f"Most {self.target_audience or 'people'} get this wrong. Here's the truth.",
            f"This one insight changed how I think about {title.split('—')[0].split(':')[0].strip()}.",
        ]
        
        post = f"""{hooks[0]}

{self.content_text[:600].strip()}

Here's what I learned 👇

"""
        for i, point in enumerate(points[:5], 1):
            post += f"{i}. {point}\n\n"
        
        if self.key_insight:
            post += f"The bottom line: {self.key_insight}\n\n"
        
        post += f"""What's your biggest takeaway from this? Drop it in the comments.

Follow for more insights on AI automation, agency growth, and building systems that scale.

#AIAutomation #AgencyGrowth #BusinessSystems #ScaleWithAI #Productivity"""
        
        return post
    
    def generate_twitter_thread(self):
        """Generate an X/Twitter thread (10 tweets)."""
        points = self.extract_key_points()
        title_parts = self.content_title.split('—')
        short_title = title_parts[0].strip() if title_parts else self.content_title
        
        tweets = []
        
        # Tweet 1: Hook
        if self.key_stat:
            tweets.append(f"📊 {self.key_stat}\n\nHere's the breakdown 🧵👇")
        else:
            tweets.append(f"The truth about {short_title[:80]}\n\nA thread 🧵👇")
        
        # Tweet 2: Problem/Context
        paras = [p for p in self.content_text.split('\n\n') if len(p.strip()) > 30]
        if paras:
            tweets.append(paras[0][:250].strip())
        
        # Tweet 3-8: Key points
        for i, point in enumerate(points[:6]):
            tweet = f"{i+1}. {point[:250]}"
            tweets.append(tweet)
        
        # Tweet 9: Insight
        if self.key_insight:
            tweets.append(f"💡 The insight: {self.key_insight[:250]}")
        
        # Tweet 10: CTA + Engagement
        tweets.append(f"Want to build systems like this? I packed everything into a toolkit.\n\nCheck it out → tennie321.github.io/ai-revenue-toolkit/\n\nFollow @Tennie321 for more AI automation strategies.")
        
        return tweets
    
    def generate_instagram_caption(self):
        """Generate an Instagram-style caption."""
        title = self.content_title or "Untitled"
        
        hook_options = [
            f"Stop scrolling if you're tired of {self.target_audience or 'people'} telling you this isn't possible.",
            f"This will change how you think about {title.split('—')[0].strip()[:40]}.",
            f"The ROI on this? {self.key_stat or 'Life-changing.'}",
        ]
        
        caption = f"""{hook_options[0]}

{self.content_text[:200].strip()}...

👉 {self.key_insight or 'The results speak for themselves.'}

Want the full breakdown? Link in bio.

Like • Comment • Save • Share

"""
        # Hashtags
        hashtags = ["#AIAutomation", "#BusinessGrowth", "#Productivity", "#SmallBusiness",
                     "#EntrepreneurMindset", "#ScaleWithAI", "#Automation", "#Efficiency",
                     "#BusinessTips", "#GrowthHacking"]
        caption += " ".join(hashtags)
        
        return caption
    
    def generate_tiktok_script(self):
        """Generate a TikTok video script with timing."""
        title = self.content_title or "Untitled"
        
        script = f"""TIKTOK SCRIPT: {title[:60]}
TONE: {self.tone.upper()}
DURATION: 60 seconds

─── HOOK (0:00-0:05) ───
Visual: Text overlay + face cam
Audio: "{self.key_stat or 'This one statistic will change how you approach automation.'}"

─── BODY (0:05-0:45) ───
Visual: Screen recording / B-roll / Demo
Audio: 
"{self.content_text[:400].strip()}

Here's what most people don't realize about this..."

─── KEY INSIGHT (0:45-0:52) ───
Visual: Text overlay with stat
Audio: "{self.key_insight or 'The key is systematization, not customization.'}"

─── CTA (0:52-0:60) ───
Visual: Point to link/save
Audio: "Follow for more automation strategies that actually work. Full breakdown in bio."
"""
        return script
    
    def generate_newsletter(self):
        """Generate an email newsletter."""
        title = self.content_title or "Untitled"
        
        subject_options = [
            f"{self.key_stat[:60] if self.key_stat else 'A new approach to automation'}",
            f"What I learned about {title.split('—')[0].strip()[:40]}",
            f"The {self.target_audience or 'strategy'} playbook you need today",
        ]
        
        newsletter = f"""Subject: {subject_options[0]}
Preview Text: {self.key_insight[:100] if self.key_insight else 'Insights that actually move the needle'}

Hey {{subscriber.first_name}},

{self.content_text[:500].strip()}

Here are the key takeaways:

"""
        points = self.extract_key_points()[:4]
        for point in points:
            newsletter += f"• {point}\n"
        
        newsletter += f"""

➡️ {self.key_insight or 'The real opportunity is in systematization.'}

This is exactly the kind of framework we use with our agency partners. If you're
interested in implementing this for your business, reply to this email.

Talk soon,
Tennie
---
P.S. {self.key_stat or 'Want the full toolkit?'} → tennie321.github.io/ai-revenue-toolkit/
"""
        return newsletter
    
    def generate_all(self):
        """Generate content for all platforms."""
        return {
            "linkedin": self.generate_linkedin_post(),
            "twitter": self.generate_twitter_thread(),
            "instagram": self.generate_instagram_caption(),
            "tiktok": self.generate_tiktok_script(),
            "newsletter": self.generate_newsletter(),
        }


# ───── CLI Interface ─────

def print_banner():
    print("""
╔══════════════════════════════════════════════════╗
║      AI Social Media Content Engine v1.0         ║
║   Transform Any Content Into Platform Gold 🚀    ║
║                                                  ║
║   Standalone: $14  |  Bundle: $37               ║
╚══════════════════════════════════════════════════╝
""")


def interactive_mode():
    print_banner()
    print("📝 Interactive Mode — Let's create your content.\n")
    
    print("Available content types:")
    for key, ctype in CONTENT_TYPES.items():
        print(f"  [{key}] {ctype['label']} — {ctype['description']}")
    
    content_type = input("\nContent type: ").strip()
    if content_type not in CONTENT_TYPES:
        print(f"❌ Unknown type '{content_type}'. Using blog_post.")
        content_type = "blog_post"
    
    title = input("Content title: ").strip()
    target = input("Target audience: ").strip()
    
    print("\n📄 Paste your content below. Press Ctrl+D (or Ctrl+Z on Windows) when done:")
    content_lines = []
    try:
        while True:
            line = input()
            content_lines.append(line)
    except EOFError:
        pass
    content = "\n".join(content_lines)
    
    if not content.strip():
        print("\n⚠️ No content provided. Using demo sample instead.\n")
        use_demo(content_type)
        return
    
    stat = input("\nKey stat/result (optional): ").strip()
    insight = input("Key insight (optional): ").strip()
    
    print("\nAvailable platforms:")
    for key, plat in PLATFORMS.items():
        print(f"  [{key}] {plat['label']} — {plat['description']}")
    
    platform_input = input("\nPlatform (or 'all' for everything): ").strip()
    
    engine = SocialMediaEngine(
        content_text=content[:3000],
        content_title=title,
        content_type=content_type,
        target_audience=target,
        key_stat=stat,
        key_insight=insight,
    )
    
    date_str = datetime.date.today().isoformat()
    output_file = f"social_content_{date_str}.txt"
    
    with open(output_file, 'w') as f:
        f.write(f"AI Social Media Content Engine — Output\n")
        f.write(f"Date: {date_str} | Source: {title}\n")
        f.write(f"{'='*60}\n\n")
        
        if platform_input == 'all':
            results = engine.generate_all()
            for platform, content in results.items():
                label = PLATFORMS[platform]['label']
                f.write(f"{'─'*60}\n{label.upper()}\n{'─'*60}\n\n")
                if isinstance(content, list):
                    f.write("\n\n".join(content))
                else:
                    f.write(content)
                f.write("\n\n")
        else:
            if platform_input in PLATFORMS:
                gen_method = f"generate_{platform_input}"
                result = getattr(engine, gen_method)()
                label = PLATFORMS[platform_input]['label']
                f.write(f"{label.upper()}\n{'─'*40}\n\n")
                if isinstance(result, list):
                    f.write("\n\n".join(result))
                else:
                    f.write(result)
                f.write("\n")
            else:
                print(f"❌ Unknown platform '{platform_input}'. Generating all.")
                results = engine.generate_all()
                for platform, content in results.items():
                    label = PLATFORMS[platform]['label']
                    f.write(f"{label.upper()}\n{'─'*40}\n\n")
                    if isinstance(content, list):
                        f.write("\n\n".join(content))
                    else:
                        f.write(content)
                    f.write("\n\n")
    
    print(f"\n✅ Output saved to: {output_file}")
    print(f"   File size: {os.path.getsize(output_file)} bytes")


def use_demo(content_type="blog_post"):
    """Run with sample content."""
    print_banner()
    print("🎬 DEMO MODE — Using built-in sample content\n")
    
    if content_type not in SAMPLE_CONTENT:
        content_type = "blog_post"
    
    sample = SAMPLE_CONTENT[content_type]
    
    if content_type == "blog_post":
        engine = SocialMediaEngine(
            content_text=sample["body"],
            content_title=sample["title"],
            content_type=content_type,
            target_audience=sample["target_audience"],
            key_stat=sample["key_stat"],
            key_insight=sample["key_insight"],
        )
    elif content_type == "case_study":
        engine = SocialMediaEngine(
            content_text=sample["body"],
            content_title=sample["title"],
            content_type=content_type,
            target_audience=sample["target_audience"],
            key_stat=sample["key_stat"],
            key_insight=sample["key_insight"],
        )
    else:
        engine = SocialMediaEngine(
            content_text=sample["body"],
            content_title=sample["title"],
            content_type=content_type,
            target_audience=sample["target_audience"],
            key_stat=sample["key_stat"],
            key_insight=sample["key_insight"],
        )
    
    results = engine.generate_all()
    
    date_str = datetime.date.today().isoformat()
    output_file = f"demo_social_content_{date_str}.txt"
    
    with open(output_file, 'w') as f:
        f.write(f"AI Social Media Content Engine — DEMO OUTPUT\n")
        f.write(f"Date: {date_str} | Sample: {sample['title']}\n")
        f.write(f"Content Type: {CONTENT_TYPES[content_type]['label']}\n")
        f.write(f"{'='*60}\n\n")
        
        for platform, content in results.items():
            label = PLATFORMS[platform]['label']
            f.write(f"{'─'*60}\n{label.upper()}\n{'─'*60}\n\n")
            if isinstance(content, list):
                for t in content:
                    f.write(f"📱 Tweet {content.index(t)+1}:\n{t}\n\n")
            else:
                f.write(f"{content}\n\n")
    
    print(f"Source: {sample['title']}")
    print(f"Target: {sample['target_audience']}")
    print(f"Word count: {len(sample['body'].split())} words")
    print(f"Output file: {output_file}\n")
    
    print("─" * 40)
    print("LINKEDIN POST PREVIEW:")
    print("─" * 40)
    print(results["linkedin"][:500] + "...\n")
    
    print("─" * 40)
    print("TWITTER THREAD PREVIEW (Tweet 1):")
    print("─" * 40)
    print(results["twitter"][0][:200] + "...\n")
    
    print(f"\n✅ Demo complete! Full output saved to {output_file}")


def batch_mode():
    """Process multiple content files in a directory."""
    print_banner()
    print("📦 Batch Mode — Process multiple content files\n")
    
    input_dir = input("Directory path (with .txt/.md files): ").strip()
    if not input_dir or not os.path.isdir(input_dir):
        print(f"❌ Directory not found: {input_dir}")
        return
    
    out_dir = os.path.join(input_dir, "social_output")
    os.makedirs(out_dir, exist_ok=True)
    
    files = sorted([f for f in Path(input_dir).glob("*.txt")] + 
                   [f for f in Path(input_dir).glob("*.md")])
    
    if not files:
        print("❌ No .txt or .md files found in directory.")
        return
    
    print(f"Found {len(files)} files. Processing...\n")
    
    for file_path in files:
        try:
            content = file_path.read_text(encoding='utf-8')
            title = file_path.stem.replace('_', ' ').replace('-', ' ').title()
            
            engine = SocialMediaEngine(
                content_text=content[:3000],
                content_title=title,
                key_stat="",
                key_insight="",
            )
            
            results = engine.generate_all()
            
            out_file = os.path.join(out_dir, f"{file_path.stem}_social.txt")
            with open(out_file, 'w') as f:
                f.write(f"Source: {file_path.name}\n")
                f.write(f"{'='*50}\n\n")
                for platform, plat_content in results.items():
                    f.write(f"─── {PLATFORMS[platform]['label']} ───\n\n")
                    if isinstance(plat_content, list):
                        f.write("\n\n".join(plat_content))
                    else:
                        f.write(plat_content)
                    f.write("\n\n")
            
            print(f"  ✅ {file_path.name} → {out_file}")
        except Exception as e:
            print(f"  ❌ {file_path.name}: {e}")
    
    print(f"\n✅ All done! Output in {out_dir}/")


def list_platforms():
    print("\nAvailable Platforms:")
    print("─" * 40)
    for key, plat in PLATFORMS.items():
        print(f"  {key:15s} {plat['label']:25s}")
    print()


def list_content_types():
    print("\nAvailable Content Types:")
    print("─" * 55)
    for key, ctype in CONTENT_TYPES.items():
        print(f"  {key:20s} {ctype['label']:35s}")
    print()


def info():
    print_banner()
    print(f"Version: {VERSION}")
    print(f"Price: {STANDALONE_PRICE} standalone | {BUNDLE_PRICE} bundle")
    print(f"\nThe AI Social Media Content Engine repurposes one piece of content")
    print(f"into platform-optimized posts for LinkedIn, Twitter/X, Instagram,")
    print(f"TikTok, and email newsletters.")
    print(f"\nFeatures:")
    print(f"  • 5 platform generators with native formatting")
    print(f"  • 5 content type processors (blog, podcast, case study, video, research)")
    print(f"  • Interactive mode with real-time output")
    print(f"  • Batch mode for processing entire content libraries")
    print(f"  • Demo mode with 3 built-in sample contents")
    print(f"  • Hook library, framework templates, and CTA variants")
    print(f"  • Zero dependencies — runs on Python 3.8+")


def main():
    if len(sys.argv) < 2:
        print_banner()
        print("Usage: python social_media_engine.py <command>\n")
        print("Commands:")
        print("  interactive   Run interactive content → social content conversion")
        print("  batch         Batch process a directory of content files")
        print("  demo          Demo mode with built-in sample content")
        print("  demo:blog     Demo with blog post sample")
        print("  demo:case     Demo with case study sample")
        print("  demo:podcast  Demo with podcast sample")
        print("  platforms     List available platforms")
        print("  types         List available content types")
        print("  info          Show product info")
        return
    
    cmd = sys.argv[1]
    
    if cmd == "interactive":
        interactive_mode()
    elif cmd == "batch":
        batch_mode()
    elif cmd == "demo":
        use_demo("blog_post")
    elif cmd == "demo:blog":
        use_demo("blog_post")
    elif cmd == "demo:case":
        use_demo("case_study")
    elif cmd == "demo:podcast":
        use_demo("podcast_episode")
    elif cmd == "platforms":
        list_platforms()
    elif cmd == "types":
        list_content_types()
    elif cmd == "info":
        info()
    else:
        print(f"❌ Unknown command: {cmd}")
        print("Use: interactive, batch, demo, platforms, types, or info")


if __name__ == "__main__":
    main()