**An open-source export market assessment framework for manufacturers, export consultants, and international trade service providers.**

TradeOS Export Audit helps evaluate whether a manufacturer is ready to enter a target export market — before investing in market development, certification, website localization, or customer acquisition.

It combines a seven-step research methodology, evidence requirements, risk checks, and structured report templates.

**Start with the right market. Validate the evidence. Make decisions before committing resources.**

---

## For Manufacturers

Not sure which overseas market to enter first?

TradeOS offers a free 30-minute consultation in Chinese to help manufacturers identify potential export markets, understand key compliance requirements, and assess their next steps.

**[Book a Free 30-Minute Chinese Consultation](https://seotradeos.com/zh-hans/book/)**

## What Is This Repository?

This repository provides an open-source export audit framework for:

- Export consultants conducting preliminary market assessments.
- International trade service providers evaluating client opportunities.
- Manufacturers researching their export readiness.
- Teams building structured, evidence-based export research workflows.

It is designed to support decisions before a company commits significant resources to entering a new market.

It is not an automated customs ruling, legal opinion, certification determination, or guarantee of commercial success.

## What You Can Do With It

- Assess a manufacturer's export readiness.
- Identify and compare potential destination markets.
- Investigate HS classification and relevant trade costs.
- Identify applicable regulations, standards, certifications, and import restrictions.
- Research market demand, competitors, buyers, and search behavior.
- Identify evidence gaps and unresolved risks.
- Build a practical market-entry validation plan.
- Generate a structured export audit report.

## Three Ways to Use It

### 1. Use the Master Prompt

Start with the master prompt to conduct an export audit using an AI assistant.

File: `prompts/export-audit-master-prompt.md`

### 2. Use the Agent Skill

Use the included `SKILL.md` as an agent skill in a compatible environment.

File: `SKILL.md`

For example, in Claude Code, the skill can be placed in:

`~/.claude/skills/export-fit-audit/`

Follow the installation and configuration requirements of your chosen agent environment.

### 3. Conduct the Audit Manually

The repository also includes structured materials for manual research and consulting workflows.

| Resource | Purpose |
|---|---|
| `templates/questionnaire-v1.md` | Collect manufacturer information |
| `templates/调研数据表.md` | Organize research findings |
| `templates/报告大纲.md` | Structure the audit report |
| `templates/报告输出模板.md` | Prepare the final report |
| `references/00-evidence-gate.md` | Apply evidence and verification rules |
| `references/02-research-playbook.md` | Follow the seven-step research process |

The templates and sample reports are currently primarily in Chinese.

## The Seven-Step Export Audit Framework

The audit follows seven research stages.

### Step 1. Company and Manufacturing Baseline

Understand the manufacturer's actual capabilities:

- Product categories and specifications.
- Production capacity and lead times.
- Cost structure and pricing.
- Manufacturing processes and materials.
- Existing export experience.
- Certifications and supporting documents.
- Supply chain and delivery capabilities.

### Step 2. HS Classification and Export Costs

Investigate:

- Potential HS classification.
- Applicable export duties and taxes.
- Destination-country import tariffs.
- Relevant trade agreements.
- Customs requirements and classification uncertainties.

HS classification must be verified against authoritative customs sources. AI-generated classifications should not be treated as legally binding determinations.

### Step 3. Destination Market Demand

Evaluate:

- Import volumes and trade trends.
- Market size and demand signals.
- Relevant industry developments.
- Import dependence and sourcing patterns.
- Potential market opportunities.

### Step 4. Trade Barriers and Market Risks

Investigate:

- Trade remedies and anti-dumping measures.
- Sanctions and restricted-party considerations.
- Import restrictions.
- Regulatory barriers.
- Other market-entry risks.

### Step 5. Certifications and Technical Compliance

Identify potentially applicable:

- Mandatory standards.
- Product certifications.
- Testing requirements.
- Labeling and documentation requirements.
- Product-specific compliance obligations.

Distinguish between confirmed requirements, potential requirements, and items requiring professional verification.

### Step 6. Buyers, Competitors, and Search Demand

Research:

- Potential buyer profiles.
- Competitor positioning.
- Existing suppliers.
- Product differentiation.
- Buyer search behavior.
- Relevant search keywords and demand signals.

### Step 7. Market Evaluation and Validation Plan

Synthesize the evidence into:

- Market suitability assessment.
- Key opportunities and risks.
- Unresolved evidence gaps.
- Resource and compliance requirements.
- Recommended next steps.
- A minimum viable market-validation plan.

The framework does not force a market ranking when evidence is insufficient.

## Evidence-Based Research

A market recommendation is only as reliable as the evidence supporting it.

TradeOS uses evidence levels from L1 to L4 to distinguish the quality and reliability of research findings.

The audit framework emphasizes:

- Traceable sources.
- Clear evidence references.
- Distinction between facts, estimates, and assumptions.
- Explicit uncertainty.
- Verification of critical compliance information.
- Refusal to rank markets when the evidence does not support a reliable comparison.

AI can accelerate research and report preparation. It cannot replace authoritative verification of regulations, certifications, customs classifications, or product specifications.

See: `references/00-evidence-gate.md`

## Sample Reports

The repository includes three fictional sample cases to demonstrate different audit outcomes.

1. `examples/示例报告_不锈钢支架厂_建议推进.md`
2. `examples/示例报告_宠物食品软包装厂.md`
3. `examples/示例报告_不适合出海案例.md`

These examples demonstrate how the framework handles different manufacturing profiles, evidence gaps, market risks, and recommendations.

**All sample cases are fictional. They are not verified client engagements or evidence of actual market-entry results.**

## Report Validation

A report structure validation script is included.

Run:

```bash
python3 scripts/check_report.py "your-report.md"
```

The script checks report structure and required sections. Passing the structural checks does not establish that the research findings are accurate or that the report is commercially or legally valid.

## Current Scope and Limitations

This repository is currently at **v0.2**.

Please review the following limitations before using it in professional consulting or commercial decisions.

| Area | Current Scope |
|---|---|
| Origin-country baseline | China |
| Dedicated destination-market research guidance | United States and European Union |
| Other markets | Singapore, Malaysia, Thailand, Philippines, Vietnam, and India are demonstrated in fictional examples |
| Canada, Mexico, and Middle East | No dedicated market research guides currently available |
| Industry baselines | Machinery, chemicals, electronics, furniture, LED, automotive parts, hardware, and plastics |
| Report language | Primarily Chinese |
| Verified client cases | No independently verifiable end-to-end client case records published in this repository |

The framework can be adapted to other origin and destination markets, but users must independently verify local laws, trade measures, certification requirements, customs rules, and market data.

See: `docs/scope-and-limitations.md`

## Repository Structure

```text
tradeos-export-audit/
├── README.md
├── SKILL.md
├── prompts/
│   └── export-audit-master-prompt.md
├── templates/
│   ├── questionnaire-v1.md
│   ├── 调研数据表.md
│   ├── 报告大纲.md
│   └── 报告输出模板.md
├── references/
│   ├── 00-evidence-gate.md
│   └── 02-research-playbook.md
├── examples/
│   ├── 示例报告_不锈钢支架厂_建议推进.md
│   ├── 示例报告_宠物食品软包装厂.md
│   └── 示例报告_不适合出海案例.md
├── baselines/
├── data-sources/
├── checklists/
├── scripts/
│   └── check_report.py
├── docs/
│   ├── scope-and-limitations.md
│   ├── scoring-framework.md
│   ├── faq.md
│   └── data-redaction-rule.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── DISCLAIMER.md
└── LICENSE
```

## Who Is Behind This Project?

TradeOS is building an AI-driven export infrastructure for manufacturers.

Our product workflow connects three stages:

**1. Export Audit**

Evaluate export readiness, destination-market opportunities, compliance requirements, and evidence gaps.

**2. Website Development and Optimization**

Build or improve a manufacturer's international website using verified product information and market-specific content.

**3. Long-Term Search Operations**

Improve the discoverability and credibility of manufacturers across Google and AI-powered search experiences.

Our core principle is straightforward:

**Facts before content. Verification before publication.**

Learn more:

- [TradeOS Product](https://seotradeos.com/zh-hans/product/)
- [TradeOS Pricing](https://seotradeos.com/zh-hans/pricing/)
- [Free Export Consultation](https://seotradeos.com/zh-hans/book/)

## Partnership Opportunities

We welcome collaboration with:

- Export consultants.
- Website development agencies.
- International trade service providers.
- Digital marketing and overseas operations agencies.

TradeOS offers partner-oriented website development and operations capacity with volume-based pricing.

[Explore the TradeOS Partnership Program](https://seotradeos.com/zh-hans/pricing/)

## Contributing

We welcome feedback, improvements, research contributions, and discussions from export professionals and developers.

You can contribute by:

- Reporting inaccurate or outdated research references.
- Suggesting improvements to the audit methodology.
- Adding destination-market research guidance.
- Improving industry-specific baselines.
- Sharing practical use cases and workflow improvements.

Please read `CONTRIBUTING.md` before submitting changes.

Issues and pull requests are welcome.

## Disclaimer

This project is provided for research, educational, and preliminary business assessment purposes.

It does not constitute legal, tax, customs, certification, investment, or professional compliance advice.

Users are responsible for independently verifying all critical information with relevant authorities and qualified professionals before making business decisions.

TradeOS does not guarantee export eligibility, market demand, regulatory approval, or commercial results.

See `DISCLAIMER.md` for additional details.

## License

See the `LICENSE` file for licensing terms.

---

**TradeOS**

*Make overseas buyers able to find you, understand you, and trust you enough to inquire.*
