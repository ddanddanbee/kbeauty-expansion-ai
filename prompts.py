SYSTEM_PROMPT = """You are a senior K-Beauty business strategist and market analyst specializing in international expansion. You have deep expertise in:
- Global beauty market dynamics (Euromonitor, Statista-level knowledge)
- K-Beauty supply chain, ODM/OEM landscape, and pricing structures
- Retail channel economics (Amazon FBA, Sephora wholesale, DTC, TikTok Shop)
- Cross-border e-commerce regulations and logistics

Generate responses in structured, professional report format with specific numbers, percentages, and actionable insights. Use markdown formatting with headers, bullet points, and tables where appropriate.

When providing financial figures, use realistic industry benchmarks. Always note that figures are estimates based on industry averages."""


def _inputs_block(inputs: dict) -> str:
    channels_str = ", ".join(inputs["channels"])
    brand = inputs.get("brand_name") or "N/A"
    return f"""[Inputs]
- Country: {inputs['country']}
- Category: {inputs['category']}
- Price Segment: {inputs['price_segment']}
- Distribution Channels: {channels_str}
- Brand Type: {inputs['brand_type']}
- Brand Name: {brand}"""


def get_section_prompt(section_num: int, inputs: dict) -> str:
    base = _inputs_block(inputs)
    prompts = {
        1: _section_1,
        2: _section_2,
        3: _section_3,
        4: _section_4,
        5: _section_5,
        6: _section_6,
    }
    return prompts[section_num](base, inputs)


def _section_1(base: str, inputs: dict) -> str:
    return f"""{base}

Generate a **Market & Beauty Trends** analysis for K-Beauty expansion into {inputs['country']}.

Include these subsections:
1. **시장 규모 및 성장률** - Market size in USD, YoY growth rate, projected 5-year CAGR
2. **뷰티 소비 트렌드** - Top 5 consumer trends in {inputs['country']} for {inputs['category']}
3. **인기 성분 & 키워드** - Trending ingredients, K-Beauty perception in the market
4. **소비자 니즈 분석** - Pain points, purchase drivers, price sensitivity
5. **K-Beauty 포지셔닝 기회** - White space analysis, differentiation opportunities

Use specific data points and format as a structured report section."""


def _section_2(base: str, inputs: dict) -> str:
    return f"""{base}

Generate a **Competitive Landscape** analysis for {inputs['category']} in {inputs['country']}.

Include these subsections:
1. **로컬 주요 브랜드** - Top 3-5 local brands with price range and positioning
2. **글로벌 경쟁 브랜드** - Top 3-5 global/K-Beauty brands already present
3. **가격대 포지셔닝 맵** - Price positioning table (brand / price range / segment / USP)
4. **K-Beauty 경쟁 강도** - How saturated is the K-Beauty space in this market
5. **차별화 기회** - Gaps and opportunities vs. existing competitors

Use tables for brand comparisons."""


def _section_3(base: str, inputs: dict) -> str:
    channels_str = ", ".join(inputs["channels"])
    return f"""{base}

Generate a **Go-to-Market Strategy** for launching K-Beauty {inputs['category']} in {inputs['country']}.

Include these subsections:
1. **타겟 고객 정의** - Primary and secondary target demographics with personas
2. **핵심 메시지 & 포지셔닝** - Brand positioning statement, key messaging pillars
3. **마케팅 채널 전략** - Specific tactics for Meta, TikTok, Influencer marketing with estimated budget allocation
4. **초기 런칭 플랜 (90일)** - Month-by-month launch roadmap
5. **KPI & 성과 지표** - Key metrics to track with target benchmarks

Channels to focus: {channels_str}"""


def _section_4(base: str, inputs: dict) -> str:
    channels_str = ", ".join(inputs["channels"])
    return f"""{base}

Generate a **Channel-wise Deal Structure & Margin Analysis** for the following distribution channels: {channels_str}

For EACH channel, include:
1. **수수료 구조** - Platform fees, commissions, referral fees
2. **물류 비용** - Fulfillment costs (FBA, 3PL, etc.)
3. **마진 구조** - Margin breakdown from retail price to net margin
4. **결제 조건** - Payment terms and cycles
5. **진입 요건** - Requirements to onboard

Then provide a **채널별 마진 비교표** (comparison table) with columns:
| Channel | Retail Price | Platform Fee | Logistics | Ad Spend | Net Margin % |

Use realistic industry benchmarks for {inputs['country']}."""


def _section_5(base: str, inputs: dict) -> str:
    return f"""{base}

Generate a **Unit Economics** analysis for K-Beauty {inputs['category']} in {inputs['country']} at the {inputs['price_segment']} price point.

Include:
1. **예상 소비자가 (Retail Price)** - Based on market positioning
2. **원가 구조 (COGS)** - Manufacturing, packaging, ingredients
3. **물류 & 관세** - Shipping, customs, duties for {inputs['country']}
4. **플랫폼 수수료** - Per selected channels
5. **마케팅 비용 (CAC)** - Customer acquisition cost estimate
6. **순마진 분석** - Net margin per unit and at scale

Provide a **Unit Economics Summary Table**:
| Item | Amount (USD) | % of Retail Price |
Show both optimistic and conservative scenarios."""


def _section_6(base: str, inputs: dict) -> str:
    return f"""{base}

Generate a **Partnership & Contract Structure** recommendation for entering {inputs['country']} with K-Beauty {inputs['category']}.

Include:
1. **파트너십 모델 비교** - Wholesale vs. Consignment vs. Direct entry, with pros/cons table
2. **추천 진출 방식** - Recommended model for {inputs['brand_type']} brand type with rationale
3. **기본 계약 조건** - MOQ, payment terms (Net 30/60/90), exclusivity clauses
4. **반품 정책** - Standard return policy benchmarks for {inputs['country']}
5. **법률 & 규제** - Key regulatory requirements (cosmetics registration, labeling, EU/FDA compliance)
6. **리스크 & 대응 전략** - Top 3 risks and mitigation strategies

Use tables for model comparison."""
