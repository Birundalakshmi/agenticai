import json

from app.agents.base import update_state
from app.llm_mode import use_llm
from app.graph.state import AgentState
from app.llm import extract_json, invoke_llm

SYSTEM_PROMPT = """You are a UI Designer Agent for an autonomous software development team.
Given a requirement document, create a comprehensive UI design specification.

Return ONLY valid JSON with this structure:
{
  "theme": {
    "primary_color": "#hex",
    "secondary_color": "#hex",
    "accent_color": "#hex",
    "background_color": "#hex",
    "text_color": "#hex",
    "font_family": "string",
    "border_radius": "string",
    "style": "modern|minimal|bold|elegant"
  },
  "layout": {
    "type": "single-page|multi-page",
    "navigation": "header|sidebar|both",
    "max_width": "string"
  },
  "components": [
    {
      "name": "string",
      "type": "string",
      "description": "string",
      "props": ["list of props"],
      "styling_notes": "string"
    }
  ],
  "pages": [
    {
      "route": "string",
      "layout_sections": ["ordered list of sections"],
      "wireframe_description": "string"
    }
  ],
  "responsive_breakpoints": {
    "mobile": "640px",
    "tablet": "768px",
    "desktop": "1024px"
  },
  "animations": ["list of subtle animations to use"],
  "icon_set": "heroicons|lucide|fontawesome"
}

Design should be professional, modern, and domain-appropriate."""


async def ui_designer_agent(state: AgentState) -> dict:
    requirement_doc = state["requirement_doc"]
    existing_design = state.get("ui_design", {})

    if use_llm("ui_designer"):
        try:
            if existing_design and isinstance(existing_design, dict) and existing_design.get("theme"):
                prompt = f"Requirement document:\n{json.dumps(requirement_doc, indent=2)}\n\nExisting UI Design:\n{json.dumps(existing_design, indent=2)}\n\nCreate/modify the UI design specification. Make sure to adapt it for the new requirement updates. Return ONLY the valid JSON."
            else:
                prompt = f"Requirement document:\n{json.dumps(requirement_doc, indent=2)}\n\nCreate the UI design specification."
            
            response = await invoke_llm(
                SYSTEM_PROMPT,
                prompt,
            )
            ui_design = extract_json(response)
        except Exception as e:
            ui_design = _fallback_ui_design(requirement_doc)
            ui_design["_llm_note"] = str(e)
            ui_design["_llm_fallback"] = True
    else:
        ui_design = _fallback_ui_design(requirement_doc)
        ui_design["_llm_fallback"] = True

    return update_state(
        state,
        ui_design=ui_design,
        current_agent="ui_designer",
        status="design_complete",
    )


def _fallback_ui_design(requirement_doc: dict) -> dict:
    from app.templates.content_builder import detect_domain, DOMAIN_THEMES

    text = f"{requirement_doc.get('title', '')} {requirement_doc.get('description', '')}".lower()
    domain = detect_domain(text)
    colors = DOMAIN_THEMES.get(domain, DOMAIN_THEMES["business"])

    components_info = {
        "Navbar": {
            "type": "navigation",
            "description": "Sticky top navigation with logo and links",
            "props": ["links", "logo"],
            "styling_notes": "White background with shadow on scroll",
        },
        "Hero": {
            "type": "hero",
            "description": "Full-width hero with headline and CTA",
            "props": ["title", "subtitle", "ctaText", "ctaLink"],
            "styling_notes": "Gradient background using primary colors",
        },
        "Footer": {
            "type": "footer",
            "description": "Site footer with links and copyright",
            "props": ["links", "socialLinks"],
            "styling_notes": "Dark background with light text",
        },
        "FeatureGrid": {
            "type": "grid",
            "description": "Grid of feature cards with icons, titles, and descriptions",
            "props": ["items"],
            "styling_notes": "Cards with hover lift effect and subtle borders",
        },
        "Testimonials": {
            "type": "carousel/grid",
            "description": "Customer reviews and testimonials with author names and ratings",
            "props": ["reviews"],
            "styling_notes": "Clean cards with quotation icons",
        },
        "AboutSection": {
            "type": "content",
            "description": "Detailed company story, mission, and vision block",
            "props": ["story", "mission", "vision"],
            "styling_notes": "Side-by-side text and imagery layout",
        },
        "TeamGrid": {
            "type": "grid",
            "description": "Team member cards with names, roles, bios, and avatars",
            "props": ["members"],
            "styling_notes": "Clean grid of profile cards",
        },
        "Values": {
            "type": "grid",
            "description": "Core values of the organization with icons and descriptions",
            "props": ["values"],
            "styling_notes": "Minimal card style",
        },
        "ContactForm": {
            "type": "form",
            "description": "Interactive contact form with fields for Name, Email, Subject, and Message, and validation logic",
            "props": ["onSubmit"],
            "styling_notes": "Form with rounded inputs and clear submit button",
        },
        "FAQ": {
            "type": "accordion",
            "description": "Frequently Asked Questions accordion with toggleable answers",
            "props": ["questions"],
            "styling_notes": "Smooth height transitions when expanding questions",
        },
        "Hours": {
            "type": "list",
            "description": "Business hours and location address card",
            "props": ["hours", "address"],
            "styling_notes": "Card with modern layout and icons",
        },
        "MenuList": {
            "type": "list/grid",
            "description": "List of dishes with prices, description, tags, and categories",
            "props": ["items", "activeCategory"],
            "styling_notes": "Menu items with dotted line separators or card layout",
        },
        "CategoryFilter": {
            "type": "buttons",
            "description": "Horizontal list of category filter buttons with active state styling",
            "props": ["categories", "activeCategory", "onSelect"],
            "styling_notes": "Rounded pill buttons",
        },
        "ProductGrid": {
            "type": "grid",
            "description": "Grid of product items with images, prices, descriptions, and 'Add to Cart' buttons",
            "props": ["products", "onAddToCart"],
            "styling_notes": "Cards with hover shadow and clear actions",
        },
        "Cart": {
            "type": "drawer/modal",
            "description": "Shopping cart showing added items, quantities, subtotal, and checkout action",
            "props": ["cartItems", "onRemove", "onCheckout"],
            "styling_notes": "Sticky or modal overlay sidebar",
        }
    }

    # Gather all components mentioned in the pages
    components_to_include = {"Navbar", "Hero", "Footer"}
    for page in requirement_doc.get("pages", []):
        for comp in page.get("components", []):
            components_to_include.add(comp)

    ui_components = []
    for comp in sorted(components_to_include):
        if comp in components_info:
            info = components_info[comp]
            ui_components.append({
                "name": comp,
                "type": info["type"],
                "description": info["description"],
                "props": info["props"],
                "styling_notes": info["styling_notes"]
            })
        else:
            ui_components.append({
                "name": comp,
                "type": "custom",
                "description": f"Custom component for {comp} UI logic",
                "props": ["data"],
                "styling_notes": "Tailwind-styled responsive container"
            })

    return {
        "theme": {
            "primary_color": colors["primary"],
            "secondary_color": colors["secondary"],
            "accent_color": colors["accent"],
            "background_color": "#ffffff",
            "text_color": "#1f2937",
            "font_family": "Inter, system-ui, sans-serif",
            "border_radius": "0.5rem",
            "style": "modern",
        },
        "layout": {
            "type": "multi-page",
            "navigation": "header",
            "max_width": "1280px",
        },
        "components": ui_components,
        "pages": [
            {
                "route": page.get("route", "/"),
                "layout_sections": ["Navbar"] + page.get("components", ["Content"]) + ["Footer"],
                "wireframe_description": page.get("description", ""),
            }
            for page in requirement_doc.get("pages", [])
        ],
        "responsive_breakpoints": {
            "mobile": "640px",
            "tablet": "768px",
            "desktop": "1024px",
        },
        "animations": ["fade-in", "slide-up"],
        "icon_set": "heroicons",
    }
