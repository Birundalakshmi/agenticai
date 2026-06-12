"""Build rich, domain-aware site content from requirements."""

import hashlib
import json
import re
from typing import Any


DOMAIN_THEMES = {
    "restaurant": {"primary": "#b45309", "accent": "#f59e0b", "secondary": "#92400e"},
    "portfolio": {"primary": "#7c3aed", "accent": "#a78bfa", "secondary": "#5b21b6"},
    "fitness": {"primary": "#059669", "accent": "#34d399", "secondary": "#047857"},
    "shop": {"primary": "#2563eb", "accent": "#60a5fa", "secondary": "#1d4ed8"},
    "hotel": {"primary": "#0d9488", "accent": "#2dd4bf", "secondary": "#0f766e"},
    "business": {"primary": "#2563eb", "accent": "#f59e0b", "secondary": "#1e40af"},
    "education": {"primary": "#1e3a8a", "accent": "#3b82f6", "secondary": "#172554"},
    "medical": {"primary": "#0891b2", "accent": "#06b6d4", "secondary": "#155e75"},
    "saas": {"primary": "#0f172a", "accent": "#6366f1", "secondary": "#1e293b"},
}

BRAND_NAMES = {
    "restaurant": ["Bella Vista", "The Golden Fork", "Ember & Oak", "Savory Table", "La Maison"],
    "portfolio": ["Lens & Light Studio", "Frame Collective", "Pixel & Hue", "Visual Craft"],
    "fitness": ["Iron Peak Fitness", "Core Strength Gym", "Pulse Athletics", "Elevate Training"],
    "shop": ["Urban Goods Co.", "The Curated Shop", "Nest & Bloom", "Prime Select"],
    "hotel": ["Grand Horizon Hotel", "The Willow Inn", "Seaside Retreat", "Metro Suites"],
    "business": ["Apex Solutions", "Summit Group", "Nova Ventures", "Prime Edge"],
    "education": ["Apex Academy", "Beacon University", "Summit School", "Nova Learning Hub"],
    "medical": ["Wellspring Clinic", "CareFirst Hospital", "Apex Medical Center", "Summit Dental"],
    "saas": ["SaaSify", "FlowState AI", "StackHub", "AutomateFlow"],
}


def detect_domain(text: str) -> str:
    patterns = {
        "restaurant": r"restaurant|food|cafe|bistro|dining|menu|chef|kitchen|bakery",
        "portfolio": r"portfolio|photographer|designer|artist|creative|gallery",
        "fitness": r"gym|fitness|workout|yoga|training|health club",
        "shop": r"shop|store|ecommerce|e-commerce|bookstore|retail|products",
        "hotel": r"hotel|resort|hospitality|stay|accommodation",
        "education": r"school|education|university|college|learning|academy|course|class",
        "medical": r"medical|clinic|doctor|dentist|health|hospital|therapy|care",
        "saas": r"software|saas|tech|dashboard|app|platform|startup",
    }
    for domain, pattern in patterns.items():
        if re.search(pattern, text):
            return domain
    return "business"


def derive_brand_name(user_request: str, requirement_doc: dict, domain: str) -> str:
    title = requirement_doc.get("title", "").strip()
    skip_prefixes = ("build ", "create ", "make ", "design ", "develop ")
    cleaned = title
    for prefix in skip_prefixes:
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix) :].strip()
    cleaned = re.sub(r"\b(website|web site|app|application|landing page)\b", "", cleaned, flags=re.I).strip()
    if cleaned and len(cleaned) > 3 and cleaned.lower() not in ("a", "an", "the"):
        return cleaned.title()

    names = BRAND_NAMES.get(domain, BRAND_NAMES["business"])
    idx = int(hashlib.md5(user_request.encode()).hexdigest(), 16) % len(names)
    return names[idx]


def build_site_content(requirement_doc: dict, ui_design: dict, user_request: str = "") -> dict[str, Any]:
    user_text = " ".join(
        filter(
            None,
            [
                user_request,
                requirement_doc.get("title", ""),
                requirement_doc.get("description", ""),
                " ".join(requirement_doc.get("features", [])),
            ],
        )
    ).lower()

    domain = detect_domain(user_text)
    title = derive_brand_name(user_request or requirement_doc.get("title", ""), requirement_doc, domain)
    theme = ui_design.get("theme", {})
    domain_theme = DOMAIN_THEMES.get(domain, DOMAIN_THEMES["business"])

    content = _base_content(domain, title, requirement_doc)
    content["domain"] = domain
    content["title"] = title
    content["theme"] = {
        "primary": theme.get("primary_color") or domain_theme["primary"],
        "accent": theme.get("accent_color") or domain_theme["accent"],
        "secondary": theme.get("secondary_color") or domain_theme["secondary"],
    }
    nav = [
        {"to": p.get("route", "/"), "label": p.get("name", "Page")}
        for p in requirement_doc.get("pages", [])
    ]
    if nav and not any(n["to"] == "/" for n in nav):
        nav.insert(0, {"to": "/", "label": "Home"})
    content["nav"] = nav or [
        {"to": "/", "label": "Home"},
        {"to": "/about", "label": "About"},
        {"to": "/contact", "label": "Contact"},
    ]
    return content


def _base_content(domain: str, title: str, requirement_doc: dict) -> dict[str, Any]:
    description = requirement_doc.get("description", "")
    features = requirement_doc.get("features", [])

    content: dict[str, Any] = {
        "tagline": f"Welcome to {title}",
        "homeTagline": f"Experience excellence with {title}",
        "aboutStory": (
            f"{title} was founded with a passion for delivering outstanding experiences. "
            f"We combine expertise, creativity, and dedication in everything we do."
        ),
        "cta": "Get Started",
        "ctaSecondary": "Learn More",
        "stats": [
            {"value": "500+", "label": "Happy Clients"},
            {"value": "10+", "label": "Years Experience"},
            {"value": "98%", "label": "Satisfaction Rate"},
            {"value": "24/7", "label": "Support"},
        ],
        "highlights": [],
        "testimonials": [],
        "team": [],
        "menuCategories": [],
        "menuItems": [],
        "products": [],
        "faqs": [],
        "contact": {
            "address": "742 Evergreen Terrace, Springfield, IL 62704",
            "phone": "(555) 234-5678",
            "email": f"hello@{title.lower().replace(' ', '').replace('&', '')[:20]}.com",
            "hours": "Mon–Fri: 9am–6pm | Sat–Sun: 10am–4pm",
        },
    }

    if domain == "restaurant":
        content.update({
            "tagline": "Authentic flavors, crafted with passion",
            "homeTagline": "Where every dish tells a story and every visit feels like home",
            "cta": "View Menu",
            "ctaSecondary": "Reserve a Table",
            "aboutStory": (
                f"At {title}, we believe great food brings people together. "
                f"Our chefs source the finest local ingredients to create dishes that celebrate "
                f"seasonal flavors and time-honored techniques. From intimate dinners to "
                f"celebratory gatherings, we create memorable experiences for every guest."
            ),
            "stats": [
                {"value": "15+", "label": "Years Serving"},
                {"value": "60+", "label": "Signature Dishes"},
                {"value": "4.9", "label": "Average Rating"},
                {"value": "12k+", "label": "Happy Guests"},
            ],
            "highlights": [
                {"icon": "🍽️", "title": "Farm-to-Table", "desc": "Locally sourced ingredients delivered fresh daily from regional farms and suppliers."},
                {"icon": "👨‍🍳", "title": "Master Chefs", "desc": "Our culinary team brings decades of experience from top kitchens around the world."},
                {"icon": "🍷", "title": "Curated Wines", "desc": "An award-winning wine list expertly paired with every course on our menu."},
                {"icon": "🎉", "title": "Private Dining", "desc": "Elegant private rooms for celebrations, corporate events, and special occasions."},
            ],
            "menuCategories": ["Starters", "Mains", "Desserts"],
            "menuItems": [
                {"id": 1, "category": "Starters", "name": "Truffle Arancini", "price": 14, "desc": "Crispy risotto balls with black truffle and parmesan", "tag": "Popular"},
                {"id": 2, "category": "Starters", "name": "Burrata Salad", "price": 16, "desc": "Creamy burrata, heirloom tomatoes, basil oil, aged balsamic"},
                {"id": 3, "category": "Mains", "name": "Wood-Fired Ribeye", "price": 48, "desc": "12oz prime ribeye, roasted garlic butter, seasonal vegetables"},
                {"id": 4, "category": "Mains", "name": "Pan-Seared Salmon", "price": 32, "desc": "Atlantic salmon, lemon herb crust, asparagus, saffron risotto"},
                {"id": 5, "category": "Mains", "name": "Wild Mushroom Risotto", "price": 26, "desc": "Arborio rice, porcini, truffle oil, aged parmesan"},
                {"id": 6, "category": "Desserts", "name": "Chocolate Fondant", "price": 12, "desc": "Warm dark chocolate cake, vanilla bean ice cream"},
                {"id": 7, "category": "Desserts", "name": "Tiramisu", "price": 11, "desc": "Classic Italian dessert with espresso-soaked ladyfingers"},
            ],
            "testimonials": [
                {"quote": "An absolutely incredible dining experience. The ribeye was cooked to perfection!", "author": "Sarah Mitchell", "role": "Food Critic"},
                {"quote": "We celebrated our anniversary here and the staff made it unforgettable.", "author": "James & Lisa Chen", "role": "Regular Guests"},
                {"quote": "Best restaurant in the city. The tasting menu is worth every penny.", "author": "David Okonkwo", "role": "Local Guide"},
            ],
            "team": [
                {"name": "Marco Rossi", "role": "Executive Chef", "bio": "20 years of Michelin-star kitchen experience across Europe"},
                {"name": "Elena Garcia", "role": "Pastry Chef", "bio": "Award-winning desserts trained in Paris and Barcelona"},
                {"name": "Tom Bradley", "role": "General Manager", "bio": "Hospitality expert ensuring every guest feels welcomed"},
            ],
            "faqs": [
                {"q": "Do you take reservations?", "a": "Yes! Book online or call us. Walk-ins welcome based on availability."},
                {"q": "Do you accommodate dietary restrictions?", "a": "Absolutely. Please inform us when booking and our chefs will prepare alternatives."},
                {"q": "Is there parking available?", "a": "We offer complimentary valet parking Thursday through Sunday evenings."},
            ],
            "contact": {
                "address": "128 Culinary Avenue, Downtown District",
                "phone": "(555) 867-5309",
                "email": f"reservations@{title.lower().replace(' ', '').replace('&', '')}.com",
                "hours": "Tue–Thu: 5pm–10pm | Fri–Sat: 5pm–11pm | Sun: 11am–9pm",
            },
        })
    elif domain == "fitness":
        content.update({
            "tagline": "Transform your body, elevate your life",
            "homeTagline": "State-of-the-art facilities and expert coaching for every fitness level",
            "cta": "Start Free Trial",
            "ctaSecondary": "View Classes",
            "aboutStory": (
                f"{title} is more than a gym — it is a community dedicated to helping you "
                f"achieve your health goals. With cutting-edge equipment, certified trainers, "
                f"and motivating group classes, we make fitness accessible and enjoyable."
            ),
            "highlights": [
                {"icon": "💪", "title": "Modern Equipment", "desc": "Premium machines and free weights maintained to the highest standards."},
                {"icon": "🏃", "title": "Group Classes", "desc": "HIIT, yoga, spinning, boxing, and more — 40+ classes weekly."},
                {"icon": "🥗", "title": "Nutrition Coaching", "desc": "Personalized meal plans designed by certified nutritionists."},
                {"icon": "🎯", "title": "Personal Training", "desc": "One-on-one sessions tailored to your specific goals and schedule."},
            ],
            "testimonials": [
                {"quote": "Lost 35 pounds in 5 months. The trainers here genuinely care about your progress.", "author": "Chris Parker", "role": "Member since 2024"},
                {"quote": "Best gym I have ever been to. Clean, modern, and incredibly motivating.", "author": "Maria Santos", "role": "Member since 2023"},
            ],
            "team": [
                {"name": "Alex Rivera", "role": "Head Trainer", "bio": "NASM certified with 12 years of transformation coaching"},
                {"name": "Jordan Kim", "role": "Yoga Instructor", "bio": "500-hour RYT specializing in vinyasa and restorative yoga"},
            ],
            "contact": {"hours": "Mon–Fri: 5am–11pm | Sat–Sun: 7am–8pm"},
        })
    elif domain == "shop":
        content.update({
            "tagline": "Quality products, thoughtfully curated",
            "homeTagline": "Discover our handpicked collection designed for modern living",
            "cta": "Shop Collection",
            "ctaSecondary": "New Arrivals",
            "products": [
                {"id": 1, "name": "Artisan Ceramic Set", "price": 49.99, "desc": "Handcrafted 4-piece dinnerware set", "badge": "Bestseller"},
                {"id": 2, "name": "Linen Throw Blanket", "price": 79.99, "desc": "100% European flax linen, oversized"},
                {"id": 3, "name": "Scented Candle Trio", "price": 34.99, "desc": "Soy wax candles in cedar, lavender, and citrus"},
                {"id": 4, "name": "Minimal Desk Organizer", "price": 29.99, "desc": "Bamboo desktop organizer with phone stand"},
                {"id": 5, "name": "Premium Notebook", "price": 18.99, "desc": "A5 hardcover with 200gsm acid-free pages"},
                {"id": 6, "name": "Wireless Earbuds", "price": 89.99, "desc": "Active noise cancellation, 32hr battery"},
            ],
            "highlights": [
                {"icon": "📦", "title": "Free Shipping", "desc": "Complimentary shipping on all orders over $50."},
                {"icon": "↩️", "title": "Easy Returns", "desc": "30-day hassle-free returns on every purchase."},
                {"icon": "🔒", "title": "Secure Checkout", "desc": "SSL encrypted payments for your peace of mind."},
                {"icon": "⭐", "title": "Top Rated", "desc": "Over 10,000 five-star reviews from happy customers."},
            ],
        })
    elif domain == "portfolio":
        content.update({
            "tagline": "Creative direction, captured beautifully",
            "homeTagline": "Visual storytelling, brand concepts, and product design designed to stand out",
            "cta": "View Projects",
            "ctaSecondary": "Get in Touch",
            "aboutStory": (
                f"We are a multidisciplinary creative studio led by visual storytellers. "
                f"Specializing in photography, branding, and digital interface design, "
                f"we partner with modern brands to transform concepts into powerful experiences."
            ),
            "highlights": [
                {"icon": "📸", "title": "Visual Campaigns", "desc": "High-end conceptual fashion and lifestyle photo production."},
                {"icon": "🎨", "title": "Brand Systems", "desc": "Unique logos, typography systems, and identity design guidelines."},
                {"icon": "🖥️", "title": "Digital Products", "desc": "Clean, interactive web and mobile user interfaces."},
                {"icon": "⚡", "title": "Fast Turnaround", "desc": "Proofing galleries delivered online within 48 hours of shooting."},
            ],
            "products": [
                {"id": 1, "name": "Eco-Brand Identity Suite", "price": 0, "desc": "Full visual system and packaging assets for zero-waste boutique client", "emoji": "🎨", "badge": "Award Winning"},
                {"id": 2, "name": "Urban Wilderness Photo Series", "price": 0, "desc": "A documentary black & white series featured in national art galleries", "emoji": "📸"},
                {"id": 3, "name": "Vanguard Web Platform UI", "price": 0, "desc": "Responsive analytics interface designed for modern data teams", "emoji": "💻"},
            ],
            "testimonials": [
                {"quote": "Their visual strategy took our branding from simple to absolutely stellar.", "author": "Emily Vance", "role": "Creative Director, Nova"},
                {"quote": "Outstanding dedication to lighting and composition. Exceeded our expectations.", "author": "Robert Thorne", "role": "Lead Architect"},
            ],
            "team": [
                {"name": "Sarah Jenkins", "role": "Creative Director", "bio": "12+ years directing campaigns for leading fashion and design brands"},
                {"name": "David Cole", "role": "Lead Photographer", "bio": "Editorial photography specialist trained in New York"},
            ]
        })
    elif domain == "hotel":
        content.update({
            "tagline": "Luxury and comfort, redefined",
            "homeTagline": "Your premium retreat away from home with world-class hospitality",
            "cta": "Book Your Stay",
            "ctaSecondary": "Explore Rooms",
            "aboutStory": (
                f"Welcome to the ultimate destination of luxury and peace. "
                f"At {title}, we blend pristine nature with modern comforts. "
                f"From panoramic view suites to heated wellness spas, every detail of your visit "
                f"is curated to provide a world-class hospitality experience."
            ),
            "highlights": [
                {"icon": "🏨", "title": "Luxury Suites", "desc": "Spacious rooms with scenic balcony views and custom organic amenities."},
                {"icon": "🍽️", "title": "Fine Dining", "desc": "A culinary trip showcasing farm-fresh local delicacies and award-winning wines."},
                {"icon": "💆", "title": "Wellness Spa", "desc": "Indulgent massage therapy, indoor thermal pools, and deep steam saunas."},
                {"icon": "🛎️", "title": "24/7 Concierge", "desc": "Dedicated assistance to organize private tours, travel, and reservations."},
            ],
            "products": [
                {"id": 1, "name": "Deluxe King Room", "price": 199, "desc": "Spacious room with king bed, ocean view terrace, and rain shower", "emoji": "🛏️", "badge": "Popular"},
                {"id": 2, "name": "Executive Garden Suite", "price": 349, "desc": "Two rooms, premium private bar, private garden workspace, and lounge access", "emoji": "🏡"},
                {"id": 3, "name": "Presidential Ocean Villa", "price": 799, "desc": "Private double villa with private infinity pool, dedicated butler, and chef dining", "emoji": "🏝️"},
            ],
            "testimonials": [
                {"quote": "An exceptional property. The service was impeccable from arrival to checkout.", "author": "Robert K.", "role": "VIP Guest"},
                {"quote": "The spa treatments and the rooftop sunset view were absolute highlights of our trip.", "author": "Sophia L.", "role": "Travel Writer"},
            ],
            "team": [
                {"name": "William Sterling", "role": "General Manager", "bio": "Hospitality veteran ensuring guest experiences exceed standard expectations"},
                {"name": "Arthur Pendelton", "role": "Executive Chef", "bio": "Michelin-starred culinary veteran curating seasonal dining experiences"},
            ]
        })
    elif domain == "education":
        content.update({
            "tagline": "Empowering minds, building futures",
            "homeTagline": "Providing academic excellence and leadership development for every student",
            "cta": "Explore Courses",
            "ctaSecondary": "Apply Now",
            "aboutStory": (
                f"{title} is dedicated to fostering curiosity, character, and global leadership. "
                f"Our academic programs are built on rigorous research, collaborative teaching, "
                f"and modern digital infrastructures designed to unlock every student's full potential."
            ),
            "highlights": [
                {"icon": "🎓", "title": "Accredited Programs", "desc": "Top-ranked curriculum prepared by educational research teams and experts."},
                {"icon": "🔬", "title": "Modern Labs", "desc": "Fully-equipped science centers, computing hubs, and creative media studios."},
                {"icon": "🏀", "title": "Athletics & Arts", "desc": "Champion varsity leagues, orchestral theater, and active visual arts workshops."},
                {"icon": "🤝", "title": "Dedicated Faculty", "desc": "Supportive academic advisors and certified teachers with passion for youth mentorship."},
            ],
            "products": [
                {"id": 1, "name": "Advanced AP Calculus", "price": 150, "desc": "A rigorous college-preparatory mathematics course covering limits, integrals, and derivatives", "emoji": "📐", "badge": "STEM Core"},
                {"id": 2, "name": "Introduction to Computer Science", "price": 120, "desc": "Learn core logic, algorithm construction, databases, and Python programming", "emoji": "💻"},
                {"id": 3, "name": "Creative Writing & Literature", "price": 90, "desc": "Explore storytelling patterns, essay structural analysis, and script writing workshop", "emoji": "✍️"},
            ],
            "testimonials": [
                {"quote": "The educators here didn't just teach math; they taught critical problem solving and collaboration.", "author": "Marcus Thorne", "role": "Alumni, Stanford '25"},
                {"quote": "A phenomenal community that supports students in both academic and creative pursuits.", "author": "Clara Stirling", "role": "Parent of 2 Students"},
            ],
            "team": [
                {"name": "Dr. Evelyn Ross", "role": "Principal & Headmaster", "bio": "Ed.D from Harvard with 20+ years leading innovative public and private institutions"},
                {"name": "Marcus Sterling", "role": "Science Lead", "bio": "Expert mentor directing student aerospace and physics projects"},
            ]
        })
    elif domain == "medical":
        content.update({
            "tagline": "Compassionate care, healthy lives",
            "homeTagline": "Advanced clinical technology and expert physicians dedicated to your family's health",
            "cta": "Book Appointment",
            "ctaSecondary": "Meet Doctors",
            "aboutStory": (
                f"At {title}, your health is our sole priority. "
                f"We offer comprehensive medical assessments, specialized pediatric, dental, "
                f"and cardiovascular surgery clinics, and urgent emergency care backed by "
                f"state-of-the-art diagnostic equipment."
            ),
            "highlights": [
                {"icon": "🩺", "title": "Family Medicine", "desc": "Expert checkups, preventative health screens, and personalized treatment plans."},
                {"icon": "🦷", "title": "Specialty Clinics", "desc": "Leading cardiovascular, orthopedic, pediatric, and cosmetic dentistry services."},
                {"icon": "🧪", "title": "Advanced Imaging", "desc": "In-house lab tests, high-definition digital X-rays, ultrasound, and MRI scans."},
                {"icon": "🚑", "title": "Emergency Care", "desc": "24/7 fully-staffed emergency ward with rapid response triage units."},
            ],
            "products": [
                {"id": 1, "name": "Comprehensive Health Scan", "price": 199, "desc": "Complete blood panel, resting ECG, blood pressure tracking, and physician consultation", "emoji": "📋", "badge": "Bestseller"},
                {"id": 2, "name": "Pediatric Preventive Care Package", "price": 149, "desc": "Growth developmental review, vision & hearing screen, and nutritional health guidance", "emoji": "👶"},
                {"id": 3, "name": "Executive Dental Checkup", "price": 110, "desc": "Full digital oral imaging, deep scale plaque cleaning, and custom enamel protection", "emoji": "🦷"},
            ],
            "testimonials": [
                {"quote": "The cardiologists explained my surgical steps in perfect detail and gave amazing follow-up support.", "author": "Arthur Miller", "role": "Patient"},
                {"quote": "A clean, modern clinic with a very warm staff. They always prioritize the patient's convenience.", "author": "Danielle Greene", "role": "Local Resident"},
            ],
            "team": [
                {"name": "Dr. Sarah Lin, MD", "role": "Chief Cardiologist", "bio": "Cardiovascular surgery veteran and fellow of the Cardiology Society"},
                {"name": "Dr. James Vance, DDS", "role": "Cosmetic Dentistry Lead", "bio": "Specialist in advanced dental reconstruction and restoration"},
            ]
        })
    elif domain == "saas":
        content.update({
            "tagline": "Simplify workflows, accelerate growth",
            "homeTagline": "The all-in-one software platform to automate task pipelines, analyze metrics, and scale teams",
            "cta": "Start Free Trial",
            "ctaSecondary": "Book Demo",
            "aboutStory": (
                f"We build cloud software that helps teams coordinate efforts. "
                f"Our secure, real-time automation tools streamline customer operations, "
                f"remove engineering bottlenecks, and deliver clear metrics so you can scale confidently."
            ),
            "highlights": [
                {"icon": "📊", "title": "Real-time Metrics", "desc": "Fully-customizable dashboard widgets displaying clean traffic and conversion audits."},
                {"icon": "⚙️", "title": "Workflow Pipelines", "desc": "Automate triggers and database updates in seconds without a single line of code."},
                {"icon": "🔒", "title": "Bank-Level Security", "desc": "SSL-encrypted file sync, role access permissions, and automated cloud backups."},
                {"icon": "💬", "title": "Sync Collaboration", "desc": "Chat in context, assign tasks, and share development documents on one clean board."},
            ],
            "products": [
                {"id": 1, "name": "Starter Plan", "price": 29, "desc": "Perfect for freelancers and start-up teams up to 5 members with basic integration options", "emoji": "🚀"},
                {"id": 2, "name": "Growth Automation Suite", "price": 79, "desc": "Unlimited boards, multi-platform webhook triggers, advanced charts, and team permissions", "emoji": "📈", "badge": "Recommended"},
                {"id": 3, "name": "Enterprise Cloud Premium", "price": 199, "desc": "Dedicated virtual server, custom database integrations, SSO settings, and 24/7 phone SLA", "emoji": "🛡️"},
            ],
            "testimonials": [
                {"quote": "This tool saved our engineering department 20 hours a week in manual task tracking.", "author": "Tanya Sterling", "role": "CTO, CloudLabs"},
                {"quote": "An invaluable dashboard. The automation triggers are extremely robust and simple to configure.", "author": "Reginald Vance", "role": "Product VP"},
            ],
            "team": [
                {"name": "Alan Chen", "role": "Founder & CEO", "bio": "Former infrastructure architect passionate about simplifying developer tools"},
                {"name": "Nadia Malik", "role": "VP of Engineering", "bio": "Distributed computing systems specialist leading core platform stability"},
            ]
        })
    else:
        feature_list = features[:4] if features else ["Expert Service", "Proven Results", "Dedicated Support", "Innovation"]
        content["highlights"] = [
            {
                "icon": ["✨", "🚀", "💡", "🎯"][i % 4],
                "title": f,
                "desc": f"We deliver exceptional {f.lower()} backed by years of industry expertise and client success.",
            }
            for i, f in enumerate(feature_list)
        ]
        content["testimonials"] = [
            {"quote": f"{title} transformed how we work. Professional, reliable, and truly outstanding.", "author": "Alex Thompson", "role": "CEO, TechFlow Inc."},
            {"quote": "The team went above and beyond. Results exceeded every expectation we had.", "author": "Jordan Lee", "role": "Director of Operations"},
        ]
        content["team"] = [
            {"name": "Alex Johnson", "role": "CEO & Founder", "bio": "15 years leading innovative companies to success"},
            {"name": "Sam Williams", "role": "Head of Operations", "bio": "Expert in scaling teams and delivering excellence"},
            {"name": "Jordan Lee", "role": "Client Success Lead", "bio": "Dedicated to ensuring every client achieves their goals"},
        ]
        if description and "website for:" not in description.lower():
            content["aboutStory"] = description

    return content


def content_to_js(content: dict) -> str:
    """Serialize content as a JavaScript module (safe, no JSX escaping needed)."""
    return f"export const siteContent = {json.dumps(content, indent=2)}\n"
