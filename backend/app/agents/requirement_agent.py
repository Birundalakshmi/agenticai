from app.agents.base import update_state
from app.llm_mode import provider_config_hint, use_llm
from app.graph.state import AgentState
from app.llm import extract_json, invoke_llm

SYSTEM_PROMPT = """You are a Requirement Analysis Agent for an autonomous software development team.
Analyze the user's natural language request and produce a structured project specification.

Return ONLY valid JSON with this structure:
{
  "project_name": "string (kebab-case slug)",
  "title": "string",
  "description": "string",
  "technology": {
    "frontend": "react" | "html",
    "database": "sqlite" | "none"
  },
  "features": ["list of features"],
  "pages": [
    {
      "name": "string",
      "route": "string",
      "description": "string",
      "components": ["list of UI components needed"]
    }
  ],
  "data_models": [
    {
      "name": "string",
      "fields": [{"name": "string", "type": "string"}]
    }
  ],
  "api_endpoints": [
    {
      "method": "GET|POST|PUT|DELETE",
      "path": "string",
      "description": "string"
    }
  ],
  "non_functional": {
    "responsive": true,
    "accessibility": "basic",
    "seo": true
  }
}

Be thorough. Infer reasonable features for the domain. Prefer React + SQLite for dynamic sites."""


async def requirement_agent(state: AgentState) -> dict:
    user_request = state["user_request"]
    existing_doc = state.get("requirement_doc", {})

    if use_llm("requirement"):
        try:
            import json
            if existing_doc and isinstance(existing_doc, dict) and existing_doc.get("project_name"):
                prompt = f"Existing Requirements:\n{json.dumps(existing_doc, indent=2)}\n\nUser Update Request: {user_request}\n\nModify the requirement document to incorporate the update request. Return ONLY the valid JSON of the updated document."
            else:
                prompt = f"User request: {user_request}\n\nAnalyze and create the requirement document."
            
            response = await invoke_llm(
                SYSTEM_PROMPT,
                prompt,
            )
            requirement_doc = extract_json(response)
        except Exception as e:
            requirement_doc = _fallback_requirements(user_request)
            requirement_doc["_llm_note"] = str(e)
            requirement_doc["_llm_fallback"] = True
    else:
        requirement_doc = _fallback_requirements(user_request)
        requirement_doc["_llm_fallback"] = True
        hint = provider_config_hint()
        if hint:
            requirement_doc["_llm_note"] = hint

    return update_state(
        state,
        requirement_doc=requirement_doc,
        current_agent="requirement",
        status="requirements_complete",
    )


def _fallback_requirements(user_request: str) -> dict:
    from app.templates.content_builder import derive_brand_name, detect_domain

    slug = user_request.lower().replace(" ", "-")[:30]
    slug = "".join(c for c in slug if c.isalnum() or c == "-") or "website"
    text = user_request.lower()
    domain = detect_domain(text)
    brand = derive_brand_name(user_request, {}, domain)

    pages = [
        {"name": "Home", "route": "/", "description": "Landing page with hero, highlights, and testimonials", "components": ["Hero", "FeatureGrid", "Testimonials"]},
        {"name": "About", "route": "/about", "description": "Our story, mission, and team", "components": ["AboutSection", "TeamGrid", "Values"]},
        {"name": "Contact", "route": "/contact", "description": "Contact form, location, and business hours", "components": ["ContactForm", "FAQ", "Hours"]},
    ]
    if domain == "restaurant":
        pages.insert(1, {"name": "Menu", "route": "/menu", "description": "Signature dishes with category filters", "components": ["MenuList", "CategoryFilter"]})
    elif domain == "shop":
        pages.insert(1, {"name": "Products", "route": "/products", "description": "Product catalog with shopping cart", "components": ["ProductGrid", "Cart"]})
    elif domain == "portfolio":
        pages.insert(1, {"name": "Gallery", "route": "/gallery", "description": "Featured projects portfolio gallery", "components": ["ProductGrid"]})
    elif domain == "hotel":
        pages.insert(1, {"name": "Suites", "route": "/suites", "description": "Luxury suites and accommodation options", "components": ["ProductGrid"]})
    elif domain == "education":
        pages.insert(1, {"name": "Courses", "route": "/courses", "description": "Offered programs, curriculum, and class schedules", "components": ["ProductGrid"]})
    elif domain == "medical":
        pages.insert(1, {"name": "Packages", "route": "/packages", "description": "Preventive healthcare and diagnostics packages", "components": ["ProductGrid"]})
    elif domain == "saas":
        pages.insert(1, {"name": "Pricing", "route": "/pricing", "description": "Subscription plans and core platform pricing levels", "components": ["ProductGrid"]})

    features_map = {
        "restaurant": ["Farm-to-table dining", "Award-winning chefs", "Private events", "Online reservations"],
        "fitness": ["Modern equipment", "Group classes", "Personal training", "Nutrition coaching"],
        "shop": ["Free shipping", "Easy returns", "Secure checkout", "Curated collection"],
        "portfolio": ["Portrait photography", "Commercial shoots", "Creative direction", "Fast turnaround"],
        "hotel": ["Luxury rooms", "Fine dining", "Spa & wellness", "Concierge service"],
        "education": ["Accredited programs", "Modern research labs", "Athletic programs", "Dedicated faculty"],
        "medical": ["Family checkups", "Specialist doctors", "Digital X-ray/MRI", "24/7 emergency care"],
        "saas": ["Real-time dashboards", "Workflow automation pipelines", "Bank-level file safety", "Team coordination chat"],
    }
    features = features_map.get(domain, ["Expert service", "Proven results", "Dedicated support", "Innovation"])

    return {
        "project_name": slug,
        "title": brand,
        "description": f"{brand} — {user_request.strip().rstrip('.')}",
        "technology": {"frontend": "react", "database": "sqlite"},
        "features": features,
        "pages": pages,
        "data_models": [
            {
                "name": "ContactMessage",
                "fields": [
                    {"name": "id", "type": "integer"},
                    {"name": "name", "type": "string"},
                    {"name": "email", "type": "string"},
                    {"name": "message", "type": "string"},
                    {"name": "created_at", "type": "datetime"},
                ],
            }
        ],
        "api_endpoints": [
            {"method": "POST", "path": "/api/contact", "description": "Submit contact form"},
            {"method": "GET", "path": "/api/messages", "description": "List contact messages"},
        ],
        "non_functional": {"responsive": True, "accessibility": "basic", "seo": True},
    }
