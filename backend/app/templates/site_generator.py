"""Generate high-quality modular React sites with real component logic."""

import json

from app.templates.content_builder import build_site_content, content_to_js


def generate_rich_site(requirement_doc: dict, ui_design: dict, user_request: str = "") -> dict[str, str]:
    content = build_site_content(requirement_doc, ui_design, user_request)
    title = content["title"]
    project_name = requirement_doc.get("project_name", "website")
    pages = requirement_doc.get("pages", [])

    if not pages:
        pages = [{"name": l["label"], "route": l["to"]} for l in content["nav"]]

    route_lines = []
    page_imports = []
    for page in pages:
        comp = page.get("name", "Page").replace(" ", "")
        route = page.get("route", "/")
        route_lines.append(f'        <Route path="{route}" element={{<{comp} />}} />')
        page_imports.append(f"import {comp} from './pages/{comp}'")

    files = {
        "package.json": _package_json(project_name),
        "vite.config.js": _vite_config(),
        "tailwind.config.js": _tailwind_config(),
        "postcss.config.js": _postcss_config(),
        "index.html": _index_html(title),
        "src/main.jsx": _main_jsx(),
        "src/index.css": _index_css(),
        "src/data/content.js": content_to_js(content),
        "src/hooks/useContactForm.js": _use_contact_form(),
        "src/components/Navbar.jsx": _navbar(),
        "src/components/Footer.jsx": _footer(),
        "src/components/Hero.jsx": _hero(),
        "src/components/StatsBar.jsx": _stats_bar(),
        "src/components/FeatureGrid.jsx": _feature_grid(),
        "src/components/Testimonials.jsx": _testimonials(),
        "src/components/TeamGrid.jsx": _team_grid(),
        "src/components/ContactForm.jsx": _contact_form(),
        "src/components/FAQ.jsx": _faq(),
        "src/components/SectionHeader.jsx": _section_header(),
        "src/pages/Home.jsx": _home_page(),
        "src/pages/About.jsx": _about_page(),
        "src/pages/Contact.jsx": _contact_page(),
        "src/pages/Menu.jsx": _menu_page(),
        "src/pages/Products.jsx": _products_page(),
        "src/App.jsx": _app_jsx("\n".join(page_imports), "\n".join(route_lines)),
    }

    # Only include pages that exist in requirements
    page_names = {p.get("name", "").replace(" ", "") for p in pages}
    for key in list(files.keys()):
        if "/pages/" in key:
            comp = key.split("/")[-1].replace(".jsx", "")
            if comp not in page_names:
                del files[key]

    # Dynamically generate page components for custom/non-template pages
    for page in pages:
        name = page.get("name", "Page").replace(" ", "")
        file_key = f"src/pages/{name}.jsx"
        if file_key not in files:
            files[file_key] = _generic_page(
                name,
                page.get("description", ""),
                page.get("components", [])
            )

    return files


def _generic_page(name: str, description: str, components: list[str]) -> str:
    slug = name.lower()
    
    # 1. Booking / Reservation / Appointment Form Template
    if any(keyword in slug for keyword in ("book", "reserv", "appoint", "schedul", "register", "enroll")):
        return """import { useState } from 'react'
import SectionHeader from '../components/SectionHeader'
import { siteContent } from '../data/content'

export default function {name}() {
  const { theme } = siteContent
  const [form, setForm] = useState({ name: '', email: '', date: '', time: '', guests: '1', note: '' })
  const [submitted, setSubmitted] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!form.name || !form.email || !form.date) return
    setSubmitted(false)
    setTimeout(() => {
      setSubmitted(true)
    }, 200)
  }

  return (
    <div className="py-16 bg-gray-50 min-h-screen">
      <div className="max-w-xl mx-auto px-4">
        <SectionHeader title="{name}" subtitle="{description}" />
        
        {submitted ? (
          <div className="bg-white rounded-2xl shadow-xl p-8 text-center border border-green-100 mt-10 animate-fade-in">
            <span className="text-5xl block mb-4">✅</span>
            <h3 className="text-2xl font-bold text-gray-900 mb-2">Booking Confirmed!</h3>
            <p className="text-gray-600 mb-6">Thank you, {form.name}. Your request for {form.date} at {form.time} has been registered.</p>
            <button 
              onClick={() => { setSubmitted(false); setForm({ name: '', email: '', date: '', time: '', guests: '1', note: '' }) }} 
              className="px-6 py-2.5 text-white font-medium rounded-lg hover:opacity-90 transition" 
              style={{ backgroundColor: theme.primary }}
            >
              Book Another
            </button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="bg-white rounded-2xl shadow-xl p-8 space-y-6 border border-gray-100 mt-10">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-1">Full Name *</label>
              <input 
                type="text" 
                required 
                value={form.name} 
                onChange={(e) => setForm({ ...form, name: e.target.value })} 
                className="w-full px-4 py-2.5 rounded-lg border border-gray-200 focus:outline-none focus:ring-2 focus:ring-opacity-50" 
                style={{ '--tw-ring-color': theme.primary }} 
              />
            </div>
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-1">Email Address *</label>
                <input 
                  type="email" 
                  required 
                  value={form.email} 
                  onChange={(e) => setForm({ ...form, email: e.target.value })} 
                  className="w-full px-4 py-2.5 rounded-lg border border-gray-200 focus:outline-none" 
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-1">Guests / Seats</label>
                <select 
                  value={form.guests} 
                  onChange={(e) => setForm({ ...form, guests: e.target.value })} 
                  className="w-full px-4 py-2.5 rounded-lg border border-gray-200 bg-white focus:outline-none"
                >
                  <option value="1">1 Person</option>
                  <option value="2">2 People</option>
                  <option value="3">3 People</option>
                  <option value="4">4 People</option>
                  <option value="5">5 People</option>
                  <option value="6">6 People</option>
                  <option value="8">8 People</option>
                  <option value="10">10+ People</option>
                </select>
              </div>
            </div>
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-1">Date *</label>
                <input 
                  type="date" 
                  required 
                  value={form.date} 
                  onChange={(e) => setForm({ ...form, date: e.target.value })} 
                  className="w-full px-4 py-2.5 rounded-lg border border-gray-200 focus:outline-none" 
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-1">Time Slot *</label>
                <input 
                  type="time" 
                  required 
                  value={form.time} 
                  onChange={(e) => setForm({ ...form, time: e.target.value })} 
                  className="w-full px-4 py-2.5 rounded-lg border border-gray-200 focus:outline-none" 
                />
              </div>
            </div>
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-1">Special Requests / Notes</label>
              <textarea 
                rows={3} 
                value={form.note} 
                onChange={(e) => setForm({ ...form, note: e.target.value })} 
                className="w-full px-4 py-2.5 rounded-lg border border-gray-200 focus:outline-none" 
                placeholder="Any specific requirements..."
              />
            </div>
            <button 
              type="submit" 
              className="w-full py-3 text-white font-bold rounded-lg shadow-md hover:shadow-lg transition" 
              style={{ backgroundColor: theme.primary }}
            >
              Confirm Booking
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
""".replace("{name}", name).replace("{description}", description or 'Reserve your spot today.')

    # 2. Services / Features / Solution Grid Template
    if any(keyword in slug for keyword in ("serv", "feat", "solut", "galler", "portfolio")):
        return """import SectionHeader from '../components/SectionHeader'
import { siteContent } from '../data/content'

export default function {name}() {
  const { theme, highlights } = siteContent
  return (
    <div className="py-16 bg-gray-50 min-h-screen">
      <div className="max-w-6xl mx-auto px-4">
        <SectionHeader title="{name}" subtitle="{description}" />
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8 mt-12">
          {highlights?.map((s, idx) => (
            <div key={idx} className="bg-white rounded-2xl p-8 shadow-md border border-gray-100 hover:shadow-xl hover:-translate-y-1 transition duration-300 flex flex-col justify-between">
              <div>
                <span className="text-4xl mb-4 block">{s.icon || '✨'}</span>
                <h3 className="text-xl font-bold mb-3 text-gray-900">{s.title}</h3>
                <p className="text-gray-600 text-sm leading-relaxed mb-6">{s.desc}</p>
              </div>
              <a href="/contact" className="font-semibold text-sm hover:underline flex items-center gap-1" style={{ color: theme.primary }}>Get Started &rarr;</a>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
""".replace("{name}", name).replace("{description}", description or 'Professional grade offerings suited to your business.')

    # 3. Pricing / Plans comparison Template
    if any(keyword in slug for keyword in ("price", "plan", "cost", "subscrib")):
        return """import { useState } from 'react'
import SectionHeader from '../components/SectionHeader'
import { siteContent } from '../data/content'

export default function {name}() {
  const { theme } = siteContent
  const [selectedPlan, setSelectedPlan] = useState(null)
  
  const plans = [
    { name: 'Starter', price: '19', period: 'mo', desc: 'Essential elements for small projects.', features: ['1 User Access', 'Basic Analytics Dashboard', '5GB Safe Cloud Storage', 'Email & Forum Support'], badge: '' },
    { name: 'Professional', price: '49', period: 'mo', desc: 'Advanced tools designed for growing teams.', features: ['Up to 5 Users', 'Priority 24/7 Support', '50GB Safe Cloud Storage', 'Advanced Report Exports', 'Integrations & API'], badge: 'Popular' },
    { name: 'Enterprise', price: '99', period: 'mo', desc: 'Full capacity suite for large operations.', features: ['Unlimited Users', 'Dedicated Manager', '500GB Safe Cloud Storage', 'Custom Single-Sign-On (SSO)', '99.9% Uptime SLA'], badge: 'Ultimate' },
  ]

  return (
    <div className="py-16 bg-gray-50 min-h-screen">
      <div className="max-w-6xl mx-auto px-4">
        <SectionHeader title="{name}" subtitle="{description}" />
        
        {selectedPlan && (
          <div className="max-w-md mx-auto mb-8 p-4 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-xl text-center">
            <span>Selected the <strong>{selectedPlan} Plan</strong>. Welcome aboard! We will finalize your setup shortly.</span>
            <button onClick={() => setSelectedPlan(null)} className="ml-4 font-bold hover:underline">Close</button>
          </div>
        )}

        <div className="grid md:grid-cols-3 gap-8 mt-12">
          {plans.map((p) => (
            <div key={p.name} className={`bg-white rounded-3xl p-8 shadow-md hover:shadow-xl transition relative flex flex-col justify-between border ${p.badge ? 'border-2' : 'border-gray-100'}`} style={p.badge ? { borderColor: theme.primary } : {}}>
              {p.badge && <span className="absolute -top-3 left-1/2 -translate-x-1/2 text-xs font-bold uppercase tracking-wider text-white px-3 py-1 rounded-full" style={{ backgroundColor: theme.primary }}>{p.badge}</span>}
              <div>
                <h3 className="text-xl font-bold text-gray-900 mb-2">{p.name}</h3>
                <p className="text-sm text-gray-500 mb-6">{p.desc}</p>
                <div className="flex items-baseline mb-6">
                  <span className="text-4xl font-extrabold text-gray-900">${p.price}</span>
                  <span className="text-gray-500 ml-1">/{p.period}</span>
                </div>
                <ul className="space-y-3 mb-8">
                  {p.features.map(f => (
                    <li key={f} className="text-sm text-gray-600 flex items-center gap-2">
                      <span className="text-emerald-500 font-bold">✓</span> {f}
                    </li>
                  ))}
                </ul>
              </div>
              <button 
                onClick={() => setSelectedPlan(p.name)} 
                className="w-full py-2.5 text-center font-bold text-sm rounded-xl transition hover:opacity-90" 
                style={{ backgroundColor: p.badge ? theme.primary : '#f3f4f6', color: p.badge ? '#fff' : '#1f2937' }}
              >
                Select {p.name}
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
""".replace("{name}", name).replace("{description}", description or 'Flexible pricing built to grow with you.')

    # 4. Standard Composite Page Layout
    import_list = []
    render_list = []

    for comp in components:
        if comp in (
            "Hero", "FeatureGrid", "Testimonials", "TeamGrid", "ContactForm",
            "FAQ", "StatsBar", "AboutSection", "Values", "Hours", "MenuList",
            "CategoryFilter", "ProductGrid", "Cart"
        ):
            import_list.append(f"import {comp} from '../components/{comp}'")
            render_list.append(f"      <{comp} />")

    if not render_list:
        render_list.append(
            f"      <div className='bg-white rounded-2xl p-10 shadow-md text-center max-w-2xl mx-auto border border-gray-100'>\n"
            f"        <p className='text-gray-600 leading-relaxed mb-6'>{description or 'Discover our tailored solutions.'}</p>\n"
            f"        <a href='/contact' className='inline-block px-6 py-2.5 text-white font-medium rounded-lg hover:opacity-90 transition' style={{{{ backgroundColor: theme.primary }}}}>Get in Touch</a>\n"
            f"      </div>"
        )

    imports_str = "\n".join(import_list)
    renders_str = "\n".join(render_list)

    return f"""import SectionHeader from '../components/SectionHeader'
import {{ siteContent }} from '../data/content'
{imports_str}

export default function {name}() {{
  const {{ theme }} = siteContent

  return (
    <>
      <section className="py-16 bg-gray-50">
        <div className="max-w-4xl mx-auto px-4">
          <SectionHeader title="{name}" subtitle="{description or 'Discover our tailored solutions.'}" />
        </div>
      </section>

      <section className="py-12">
        <div className="max-w-7xl mx-auto px-4 space-y-12">
{renders_str}
        </div>
      </section>
    </>
  )
}}
"""


def _app_jsx(imports: str, routes: str) -> str:
    return f"""import {{ Routes, Route }} from 'react-router-dom'
import Navbar from './components/Navbar'
import Footer from './components/Footer'
{imports}

export default function App() {{
  return (
    <div className="min-h-screen flex flex-col bg-white">
      <Navbar />
      <main className="flex-1">
        <Routes>
{routes}
        </Routes>
      </main>
      <Footer />
    </div>
  )
}}
"""


def _use_contact_form() -> str:
    return """import { useState } from 'react'

export function useContactForm() {
  const initial = { name: '', email: '', phone: '', message: '', subject: 'general' }
  const [form, setForm] = useState(initial)
  const [errors, setErrors] = useState({})
  const [sent, setSent] = useState(false)
  const [submitting, setSubmitting] = useState(false)

  const validate = () => {
    const next = {}
    if (!form.name.trim()) next.name = 'Name is required'
    if (!form.email.trim()) next.email = 'Email is required'
    else if (!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(form.email)) next.email = 'Enter a valid email'
    if (!form.message.trim()) next.message = 'Message is required'
    else if (form.message.trim().length < 10) next.message = 'Message must be at least 10 characters'
    setErrors(next)
    return Object.keys(next).length === 0
  }

  const update = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }))
    if (errors[field]) setErrors((prev) => ({ ...prev, [field]: undefined }))
  }

  const submit = async (e) => {
    e.preventDefault()
    if (!validate()) return
    setSubmitting(true)
    await new Promise((r) => setTimeout(r, 800))
    setSent(true)
    setSubmitting(false)
    setForm(initial)
  }

  const reset = () => { setSent(false); setErrors({}) }

  return { form, errors, sent, submitting, update, submit, reset }
}
"""


def _navbar() -> str:
    return """import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { siteContent } from '../data/content'

export default function Navbar() {
  const [open, setOpen] = useState(false)
  const { pathname } = useLocation()
  const { title, theme, nav } = siteContent

  const linkClass = (path) =>
    pathname === path
      ? 'font-bold text-sm md:text-base border-b-2 pb-1'
      : 'text-gray-600 hover:text-gray-900 transition text-sm md:text-base hover:-translate-y-[1px]'

  return (
    <nav className="bg-white/80 backdrop-blur-md shadow-sm sticky top-0 z-50 border-b border-gray-100/80 transition-all duration-300">
      <div className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
        <Link to="/" className="text-xl md:text-2xl font-black tracking-tight flex items-center gap-2" style={{ color: theme.primary }}>
          <span className="p-1.5 rounded-xl text-white text-base md:text-lg flex items-center justify-center font-bold" style={{ backgroundColor: theme.primary }}>{title.charAt(0)}</span>
          {title}
        </Link>

        <div className="hidden md:flex gap-8 items-center">
          {nav.map((link) => (
            <Link key={link.to} to={link.to} className={linkClass(link.to)} style={pathname === link.to ? { color: theme.primary, borderColor: theme.primary } : {}}>
              {link.label}
            </Link>
          ))}
          <Link to="/contact" className="ml-4 px-5 py-2 rounded-xl text-white text-sm font-bold shadow-md hover:shadow-lg transition-all hover:scale-[1.03]" style={{ backgroundColor: theme.primary }}>
            Get Started
          </Link>
        </div>

        <button
          type="button"
          className="md:hidden p-2 rounded-lg hover:bg-gray-100 transition"
          onClick={() => setOpen(!open)}
          aria-label="Toggle menu"
        >
          <span className="text-2xl font-bold">{open ? '✕' : '☰'}</span>
        </button>
      </div>

      {open && (
        <div className="md:hidden border-t border-gray-100 bg-white/95 px-6 py-4 space-y-3 shadow-inner">
          {nav.map((link) => (
            <Link
              key={link.to}
              to={link.to}
              onClick={() => setOpen(false)}
              className={`block py-2 ${linkClass(link.to)}`}
              style={pathname === link.to ? { color: theme.primary, borderColor: theme.primary } : {}}
            >
              {link.label}
            </Link>
          ))}
          <Link to="/contact" onClick={() => setOpen(false)} className="block text-center py-2.5 rounded-xl text-white font-bold" style={{ backgroundColor: theme.primary }}>
            Get Started
          </Link>
        </div>
      )}
    </nav>
  )
}
"""


def _footer() -> str:
    return """import { Link } from 'react-router-dom'
import { siteContent } from '../data/content'

export default function Footer() {
  const { title, tagline, contact, nav, theme } = siteContent
  const year = new Date().getFullYear()

  return (
    <footer className="bg-slate-900 text-slate-400">
      <div className="max-w-7xl mx-auto px-6 py-16 grid md:grid-cols-4 gap-10">
        <div className="md:col-span-2">
          <Link to="/" className="text-white text-xl md:text-2xl font-black tracking-tight flex items-center gap-2 mb-4">
            <span className="p-1.5 rounded-xl text-white text-sm md:text-base flex items-center justify-center font-bold" style={{ backgroundColor: theme.primary }}>{title.charAt(0)}</span>
            {title}
          </Link>
          <p className="text-sm text-slate-400 leading-relaxed max-w-sm mb-6">{tagline}</p>
        </div>
        <div>
          <h4 className="text-white font-semibold text-sm tracking-wider uppercase mb-4">Quick Links</h4>
          <div className="space-y-3 text-sm">
            {nav.map((link) => (
              <Link key={link.to} to={link.to} className="block hover:text-white transition-all hover:translate-x-1">{link.label}</Link>
            ))}
          </div>
        </div>
        <div>
          <h4 className="text-white font-semibold text-sm tracking-wider uppercase mb-4">Contact Info</h4>
          <ul className="space-y-3 text-sm">
            <li className="flex items-center gap-2">📞 <span className="hover:text-white transition">{contact.phone}</span></li>
            <li className="flex items-center gap-2">✉️ <span className="hover:text-white transition">{contact.email}</span></li>
            <li className="flex items-start gap-2">📍 <span className="hover:text-white transition">{contact.address}</span></li>
            <li className="text-xs text-slate-500 mt-2">🕒 Hours: {contact.hours}</li>
          </ul>
        </div>
      </div>
      <div className="border-t border-slate-800 text-center py-6 text-sm text-slate-500">
        &copy; {year} {title}. Designed with premium style. All rights reserved.
      </div>
    </footer>
  )
}
"""


def _hero() -> str:
    return """import { Link } from 'react-router-dom'
import { siteContent } from '../data/content'

export default function Hero() {
  const { title, tagline, homeTagline, cta, ctaSecondary, theme } = siteContent

  return (
    <section
      className="relative min-h-[60vh] flex items-center justify-center text-white overflow-hidden py-20"
      style={{ background: `linear-gradient(135deg, ${theme.primary}, ${theme.secondary})` }}
    >
      <div className="absolute inset-0 opacity-15" style={{
        backgroundImage: 'radial-gradient(circle at 25% 50%, white 1px, transparent 1px), radial-gradient(circle at 75% 80%, white 1.5px, transparent 1.5px)',
        backgroundSize: '64px 64px, 48px 48px',
      }} />
      <div className="max-w-5xl mx-auto px-6 text-center relative z-10">
        <p className="text-xs md:text-sm font-semibold uppercase tracking-widest bg-white/10 backdrop-blur-md px-4 py-1.5 rounded-full inline-block mb-6 border border-white/20">{tagline}</p>
        <h1 className="text-4xl md:text-6xl font-extrabold mb-6 leading-tight tracking-tight drop-shadow-sm">{title}</h1>
        <p className="text-lg md:text-xl opacity-90 mb-10 max-w-2xl mx-auto leading-relaxed drop-shadow-sm">{homeTagline}</p>
        <div className="flex flex-wrap gap-4 justify-center">
          <Link
            to={siteContent.domain === 'restaurant' ? '/menu' : '/contact'}
            className="px-8 py-3.5 rounded-xl font-bold bg-white hover:bg-gray-50 hover:scale-105 active:scale-95 transition-all shadow-xl text-sm md:text-base"
            style={{ color: theme.primary }}
          >
            {cta}
          </Link>
          <Link
            to="/about"
            className="px-8 py-3.5 rounded-xl font-semibold text-white border-2 border-white/60 hover:border-white hover:bg-white/10 hover:scale-105 active:scale-95 transition-all text-sm md:text-base"
          >
            {ctaSecondary}
          </Link>
        </div>
      </div>
    </section>
  )
}
"""


def _stats_bar() -> str:
    return """import { siteContent } from '../data/content'

export default function StatsBar() {
  const { stats, theme } = siteContent
  if (!stats?.length) return null

  return (
    <section className="py-12 bg-white border-b border-gray-100">
      <div className="max-w-5xl mx-auto px-4 grid grid-cols-2 md:grid-cols-4 gap-8">
        {stats.map((s) => (
          <div key={s.label} className="text-center">
            <p className="text-3xl md:text-4xl font-bold" style={{ color: theme.primary }}>{s.value}</p>
            <p className="text-gray-500 mt-1 text-sm md:text-base">{s.label}</p>
          </div>
        ))}
      </div>
    </section>
  )
}
"""


def _feature_grid() -> str:
    return """import { siteContent } from '../data/content'

export default function FeatureGrid({ title = 'Why Choose Us', subtitle = 'Everything you need for an exceptional experience' }) {
  const { highlights, theme } = siteContent
  if (!highlights?.length) return null

  return (
    <section id="highlights" className="py-20 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4">
        <h2 className="text-3xl font-bold text-center mb-3">{title}</h2>
        <p className="text-gray-500 text-center mb-12 max-w-2xl mx-auto">{subtitle}</p>
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {highlights.map((h) => (
            <div key={h.title} className="bg-white rounded-2xl p-7 shadow-md hover:shadow-lg transition-shadow group">
              <span className="text-4xl mb-4 block group-hover:scale-110 transition-transform">{h.icon}</span>
              <h3 className="text-lg font-bold text-gray-900 mb-2">{h.title}</h3>
              <p className="text-gray-600 text-sm leading-relaxed">{h.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
"""


def _testimonials() -> str:
    return """import { siteContent } from '../data/content'

export default function Testimonials() {
  const { testimonials } = siteContent
  if (!testimonials?.length) return null

  return (
    <section className="py-20 bg-white">
      <div className="max-w-7xl mx-auto px-4">
        <h2 className="text-3xl font-bold text-center mb-12">What Our Clients Say</h2>
        <div className="grid md:grid-cols-3 gap-8">
          {testimonials.map((t) => (
            <blockquote key={t.author} className="bg-gray-50 rounded-2xl p-8 border border-gray-100">
              <p className="text-gray-600 italic mb-5 leading-relaxed">&ldquo;{t.quote}&rdquo;</p>
              <footer>
                <p className="font-semibold text-gray-900">{t.author}</p>
                <p className="text-sm text-gray-500">{t.role}</p>
              </footer>
            </blockquote>
          ))}
        </div>
      </div>
    </section>
  )
}
"""


def _team_grid() -> str:
    return """import { siteContent } from '../data/content'

export default function TeamGrid() {
  const { team, theme } = siteContent
  if (!team?.length) return null

  return (
    <section className="py-20 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4">
        <h2 className="text-3xl font-bold text-center mb-12">Meet Our Team</h2>
        <div className="grid md:grid-cols-3 gap-10">
          {team.map((m) => (
            <div key={m.name} className="text-center bg-white rounded-2xl p-8 shadow-md">
              <div
                className="w-20 h-20 rounded-full mx-auto mb-4 flex items-center justify-center text-2xl text-white font-bold"
                style={{ backgroundColor: theme.primary }}
              >
                {m.name.charAt(0)}
              </div>
              <h3 className="font-bold text-lg">{m.name}</h3>
              <p className="text-sm font-medium mt-1" style={{ color: theme.primary }}>{m.role}</p>
              <p className="text-gray-500 text-sm mt-3 leading-relaxed">{m.bio}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
"""


def _contact_form() -> str:
    return """import { useContactForm } from '../hooks/useContactForm'
import { siteContent } from '../data/content'

export default function ContactForm() {
  const { form, errors, sent, submitting, update, submit, reset } = useContactForm()
  const { theme } = siteContent

  if (sent) {
    return (
      <div className="text-center py-12">
        <span className="text-5xl mb-4 block">✅</span>
        <h3 className="text-xl font-bold text-gray-900">Message Sent Successfully!</h3>
        <p className="text-gray-600 mt-2 mb-6">We will get back to you within 24 hours.</p>
        <button type="button" onClick={reset} className="text-sm underline text-gray-500 hover:text-gray-700">
          Send another message
        </button>
      </div>
    )
  }

  const inputClass = (field) =>
    `w-full px-4 py-3 border rounded-lg focus:ring-2 focus:outline-none transition ${
      errors[field] ? 'border-red-400 focus:ring-red-200' : 'border-gray-300 focus:ring-blue-200'
    }`

  return (
    <form onSubmit={submit} className="space-y-5" noValidate>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
        <input type="text" value={form.name} onChange={(e) => update('name', e.target.value)} className={inputClass('name')} placeholder="John Smith" />
        {errors.name && <p className="text-red-500 text-xs mt-1">{errors.name}</p>}
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
        <input type="email" value={form.email} onChange={(e) => update('email', e.target.value)} className={inputClass('email')} placeholder="you@example.com" />
        {errors.email && <p className="text-red-500 text-xs mt-1">{errors.email}</p>}
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
        <input type="tel" value={form.phone} onChange={(e) => update('phone', e.target.value)} className={inputClass('phone')} placeholder="(555) 123-4567" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Subject</label>
        <select value={form.subject} onChange={(e) => update('subject', e.target.value)} className={inputClass('subject')}>
          <option value="general">General Inquiry</option>
          <option value="reservation">Reservation</option>
          <option value="support">Support</option>
          <option value="feedback">Feedback</option>
        </select>
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Message *</label>
        <textarea rows={4} value={form.message} onChange={(e) => update('message', e.target.value)} className={`${inputClass('message')} resize-none`} placeholder="How can we help you?" />
        {errors.message && <p className="text-red-500 text-xs mt-1">{errors.message}</p>}
      </div>
      <button
        type="submit"
        disabled={submitting}
        className="w-full py-3 text-white font-semibold rounded-lg hover:opacity-90 transition disabled:opacity-60"
        style={{ backgroundColor: theme.primary }}
      >
        {submitting ? 'Sending...' : 'Send Message'}
      </button>
    </form>
  )
}
"""


def _faq() -> str:
    return """import { useState } from 'react'
import { siteContent } from '../data/content'

export default function FAQ() {
  const [open, setOpen] = useState(0)
  const { faqs } = siteContent
  if (!faqs?.length) return null

  return (
    <section className="py-16 max-w-3xl mx-auto px-4">
      <h2 className="text-2xl font-bold text-center mb-8">Frequently Asked Questions</h2>
      <div className="space-y-3">
        {faqs.map((item, i) => (
          <div key={item.q} className="border border-gray-200 rounded-xl overflow-hidden">
            <button
              type="button"
              className="w-full text-left px-5 py-4 font-medium flex justify-between items-center hover:bg-gray-50"
              onClick={() => setOpen(open === i ? -1 : i)}
            >
              {item.q}
              <span>{open === i ? '−' : '+'}</span>
            </button>
            {open === i && (
              <div className="px-5 pb-4 text-gray-600 text-sm leading-relaxed">{item.a}</div>
            )}
          </div>
        ))}
      </div>
    </section>
  )
}
"""


def _section_header() -> str:
    return """export default function SectionHeader({ title, subtitle }) {
  return (
    <div className="text-center mb-12">
      <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">{title}</h1>
      {subtitle && <p className="text-xl text-gray-600 max-w-2xl mx-auto">{subtitle}</p>}
    </div>
  )
}
"""


def _home_page() -> str:
    return """import { Link } from 'react-router-dom'
import Hero from '../components/Hero'
import StatsBar from '../components/StatsBar'
import FeatureGrid from '../components/FeatureGrid'
import Testimonials from '../components/Testimonials'
import { siteContent } from '../data/content'

function FeaturedMenu() {
  const { menuItems, theme, domain } = siteContent
  if (domain !== 'restaurant' || !menuItems?.length) return null
  const featured = menuItems.filter((m) => m.category === 'Mains').slice(0, 3)

  return (
    <section className="py-20 bg-white">
      <div className="max-w-4xl mx-auto px-4">
        <h2 className="text-3xl font-bold text-center mb-10">Chef&apos;s Recommendations</h2>
        <div className="space-y-4">
          {featured.map((item) => (
            <div key={item.id} className="flex justify-between items-start p-5 rounded-xl bg-gray-50 hover:bg-gray-100 transition">
              <div>
                <div className="flex items-center gap-2">
                  <h4 className="font-semibold text-gray-900">{item.name}</h4>
                  {item.tag && <span className="text-xs px-2 py-0.5 rounded-full bg-amber-100 text-amber-800">{item.tag}</span>}
                </div>
                <p className="text-sm text-gray-500 mt-1">{item.desc}</p>
              </div>
              <span className="font-bold text-lg ml-4" style={{ color: theme.accent }}>${item.price}</span>
            </div>
          ))}
        </div>
        <div className="text-center mt-8">
          <Link to="/menu" className="font-semibold hover:underline" style={{ color: theme.primary }}>View Full Menu →</Link>
        </div>
      </div>
    </section>
  )
}

function FeaturedProducts() {
  const { products, theme, domain } = siteContent
  if (!products?.length || domain === 'restaurant' || domain === 'fitness') return null

  const titleMap = {
    shop: 'Featured Products',
    hotel: 'Featured Suites',
    portfolio: 'Recent Projects',
    education: 'Popular Programs',
    medical: 'Our Health Packages',
    saas: 'Pricing Plans',
  }
  const sectionTitle = titleMap[domain] || 'Featured Offerings'

  const iconMap = {
    shop: '🛍️',
    hotel: '🏨',
    portfolio: '🎨',
    education: '🎓',
    medical: '🩺',
    saas: '📊',
  }
  const itemIcon = iconMap[domain] || '⭐'

  const linkMap = {
    shop: '/products',
    hotel: '/suites',
    portfolio: '/gallery',
    education: '/courses',
    medical: '/packages',
    saas: '/pricing',
  }
  const linkPath = linkMap[domain] || '/products'

  const linkLabelMap = {
    shop: 'Shop All Products',
    hotel: 'Explore All Suites',
    portfolio: 'View All Projects',
    education: 'View All Programs',
    medical: 'See All Packages',
    saas: 'Explore Subscription Plans',
  }
  const linkLabel = linkLabelMap[domain] || 'See More'

  return (
    <section className="py-20 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4">
        <h2 className="text-3xl font-bold text-center mb-10">{sectionTitle}</h2>
        <div className="grid md:grid-cols-3 gap-6">
          {products.slice(0, 3).map((p) => (
            <div key={p.id} className="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-lg transition flex flex-col justify-between">
              <div>
                <div className="h-40 bg-gradient-to-br from-gray-100 to-gray-200 flex items-center justify-center text-5xl">{p.emoji || itemIcon}</div>
                <div className="p-5">
                  <div className="flex items-center gap-2">
                    <h3 className="font-bold">{p.name}</h3>
                    {p.badge && <span className="text-xs px-2 py-0.5 rounded-full bg-blue-100 text-blue-800">{p.badge}</span>}
                  </div>
                  <p className="text-sm text-gray-500 mt-2">{p.desc}</p>
                </div>
              </div>
              <div className="p-5 pt-0 flex justify-between items-center mt-3">
                <span className="font-bold" style={{ color: theme.primary }}>
                  {p.price > 0 ? `$${p.price}` : 'Free/Inquire'}
                </span>
                <Link to={linkPath} className="text-xs px-3 py-1.5 rounded-lg text-white font-medium hover:opacity-90 transition" style={{ backgroundColor: theme.primary }}>
                  Details
                </Link>
              </div>
            </div>
          ))}
        </div>
        <div className="text-center mt-8">
          <Link to={linkPath} className="font-semibold hover:underline" style={{ color: theme.primary }}>{linkLabel} →</Link>
        </div>
      </div>
    </section>
  )
}

export default function Home() {
  const { theme } = siteContent

  return (
    <>
      <Hero />
      <StatsBar />
      <FeatureGrid />
      <FeaturedMenu />
      <FeaturedProducts />
      <Testimonials />
      <section className="py-20 text-white text-center" style={{ background: `linear-gradient(135deg, ${theme.primary}, ${theme.secondary})` }}>
        <div className="max-w-3xl mx-auto px-4">
          <h2 className="text-3xl font-bold mb-4">Ready to Get Started?</h2>
          <p className="text-lg opacity-90 mb-8">Join thousands of satisfied customers. We are here to help.</p>
          <Link to="/contact" className="inline-block px-8 py-3 bg-white rounded-lg font-semibold hover:bg-gray-100 transition shadow-lg" style={{ color: theme.primary }}>
            Contact Us Today
          </Link>
        </div>
      </section>
    </>
  )
}
"""


def _about_page() -> str:
    return """import SectionHeader from '../components/SectionHeader'
import TeamGrid from '../components/TeamGrid'
import { siteContent } from '../data/content'

const values = [
  { icon: '🎯', title: 'Our Mission', desc: 'Delivering excellence and exceeding expectations in everything we do.' },
  { icon: '💎', title: 'Our Values', desc: 'Integrity, quality, and a genuine commitment to our community.' },
  { icon: '🌟', title: 'Our Vision', desc: 'To be the trusted choice that sets the standard in our industry.' },
]

export default function About() {
  const { title, aboutStory, theme } = siteContent

  return (
    <>
      <section className="py-20 bg-gray-50">
        <div className="max-w-4xl mx-auto px-4">
          <SectionHeader title={`About ${title}`} subtitle={aboutStory} />
        </div>
      </section>
      <section className="py-16">
        <div className="max-w-7xl mx-auto px-4 grid md:grid-cols-3 gap-8">
          {values.map((v) => (
            <div key={v.title} className="bg-white rounded-2xl p-8 shadow-md text-center hover:shadow-lg transition">
              <span className="text-4xl mb-4 block">{v.icon}</span>
              <h3 className="text-xl font-bold mb-2">{v.title}</h3>
              <p className="text-gray-600 text-sm leading-relaxed">{v.desc}</p>
            </div>
          ))}
        </div>
      </section>
      <TeamGrid />
      <section className="py-16 text-center bg-gray-50">
        <div className="max-w-3xl mx-auto px-4">
          <h2 className="text-2xl font-bold mb-4">Our Commitment</h2>
          <p className="text-gray-600 leading-relaxed">
            Every decision we make is guided by our dedication to quality and the trust our customers place in us.
          </p>
        </div>
      </section>
    </>
  )
}
"""


def _contact_page() -> str:
    return """import ContactForm from '../components/ContactForm'
import FAQ from '../components/FAQ'
import SectionHeader from '../components/SectionHeader'
import { siteContent } from '../data/content'

export default function Contact() {
  const { contact } = siteContent

  return (
    <>
      <section className="py-16 bg-gray-50">
        <div className="max-w-4xl mx-auto px-4">
          <SectionHeader title="Contact Us" subtitle="We would love to hear from you. Reach out anytime!" />
        </div>
      </section>
      <section className="py-12">
        <div className="max-w-6xl mx-auto px-4 grid md:grid-cols-2 gap-12">
          <div className="space-y-6">
            <h2 className="text-2xl font-bold">Get in Touch</h2>
            {[
              { icon: '📍', label: 'Address', value: contact.address },
              { icon: '📞', label: 'Phone', value: contact.phone },
              { icon: '✉️', label: 'Email', value: contact.email },
              { icon: '🕐', label: 'Hours', value: contact.hours },
            ].map((item) => (
              <div key={item.label} className="flex gap-4 p-4 rounded-xl bg-gray-50">
                <span className="text-2xl">{item.icon}</span>
                <div>
                  <p className="font-semibold text-gray-900">{item.label}</p>
                  <p className="text-gray-600">{item.value}</p>
                </div>
              </div>
            ))}
          </div>
          <div className="bg-white rounded-2xl shadow-lg p-8 border border-gray-100">
            <ContactForm />
          </div>
        </div>
      </section>
      <FAQ />
    </>
  )
}
"""


def _menu_page() -> str:
    return """import { useState, useMemo } from 'react'
import SectionHeader from '../components/SectionHeader'
import { siteContent } from '../data/content'

export default function Menu() {
  const { menuCategories, menuItems, theme } = siteContent
  const [active, setActive] = useState(menuCategories[0] || 'All')

  const filtered = useMemo(() => {
    if (!menuItems?.length) return []
    if (active === 'All') return menuItems
    return menuItems.filter((item) => item.category === active)
  }, [active, menuItems])

  const categories = menuCategories?.length ? menuCategories : [...new Set(menuItems.map((m) => m.category))]

  return (
    <section className="py-16">
      <div className="max-w-3xl mx-auto px-4">
        <SectionHeader title="Our Menu" subtitle="Crafted with passion, served with love" />

        <div className="flex flex-wrap gap-2 justify-center mb-10">
          {categories.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setActive(cat)}
              className={`px-5 py-2 rounded-full text-sm font-medium transition ${
                active === cat ? 'text-white shadow-md' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
              style={active === cat ? { backgroundColor: theme.primary } : {}}
            >
              {cat}
            </button>
          ))}
        </div>

        <div className="bg-white rounded-2xl shadow-lg p-6 md:p-8 space-y-1">
          {filtered.map((item) => (
            <div key={item.id} className="flex justify-between items-start py-5 border-b border-gray-100 last:border-0">
              <div className="pr-4">
                <div className="flex items-center gap-2 flex-wrap">
                  <h3 className="text-lg font-semibold text-gray-900">{item.name}</h3>
                  {item.tag && <span className="text-xs px-2 py-0.5 rounded-full bg-amber-100 text-amber-800">{item.tag}</span>}
                </div>
                <p className="text-gray-500 mt-1 text-sm leading-relaxed">{item.desc}</p>
              </div>
              <span className="font-bold text-lg shrink-0" style={{ color: theme.accent }}>${item.price}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
"""


def _products_page() -> str:
    return """import { useState } from 'react'
import SectionHeader from '../components/SectionHeader'
import { siteContent } from '../data/content'

export default function Products() {
  const { products, theme, domain } = siteContent
  const [cart, setCart] = useState([])
  const [bookedItem, setBookedItem] = useState(null)

  const addToCart = (product) => {
    if (domain !== 'shop') {
      setBookedItem(product)
      return
    }
    setCart((prev) => {
      const existing = prev.find((p) => p.id === product.id)
      if (existing) {
        return prev.map((p) => p.id === product.id ? { ...p, qty: p.qty + 1 } : p)
      }
      return [...prev, { ...product, qty: 1 }]
    })
  }

  const total = cart.reduce((sum, p) => sum + p.price * p.qty, 0)
  const itemCount = cart.reduce((sum, p) => sum + p.qty, 0)

  const titleMap = {
    shop: { title: 'Our Products', subtitle: 'Handpicked quality for every need' },
    hotel: { title: 'Available Suites', subtitle: 'Luxury accommodation and premium amenities' },
    portfolio: { title: 'Creative Gallery', subtitle: 'A showcase of our recent design and photography work' },
    education: { title: 'Offered Courses & Programs', subtitle: 'Empowering classes and academic curriculums' },
    medical: { title: 'Our Health Packages', subtitle: 'Preventive healthcare scans, checks, and dental plans' },
    saas: { title: 'Subscription Plans', subtitle: 'Simple pricing designed to grow with your business' },
  }
  const { title: pageTitle, subtitle: pageSubtitle } = titleMap[domain] || { title: 'Our Offerings', subtitle: 'High quality services tailored for you' }

  const iconMap = {
    shop: '🛍️',
    hotel: '🏨',
    portfolio: '🎨',
    education: '🎓',
    medical: '🩺',
    saas: '📊',
  }
  const itemIcon = iconMap[domain] || '⭐'

  const ctaMap = {
    shop: 'Add to Cart',
    hotel: 'Book Suite',
    portfolio: 'Inquire',
    education: 'Enroll Now',
    medical: 'Book Package',
    saas: 'Choose Plan',
  }
  const ctaText = ctaMap[domain] || 'Select'

  return (
    <section className="py-16 bg-gray-50 min-h-screen">
      <div className="max-w-7xl mx-auto px-4">
        <SectionHeader title={pageTitle} subtitle={pageSubtitle} />

        {itemCount > 0 && (
          <div className="mb-8 p-4 bg-white rounded-xl shadow-md flex justify-between items-center">
            <span className="font-medium">{itemCount} item{itemCount > 1 ? 's' : ''} in cart</span>
            <span className="font-bold text-lg" style={{ color: theme.primary }}>${total.toFixed(2)}</span>
          </div>
        )}

        {bookedItem && (
          <div className="mb-8 p-4 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-xl flex justify-between items-center animate-fade-in">
            <span>Successfully selected <strong>{bookedItem.name}</strong>! We will contact you with details shortly.</span>
            <button onClick={() => setBookedItem(null)} className="text-emerald-900 font-bold hover:underline">Dismiss</button>
          </div>
        )}

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          {products.map((p) => (
            <div key={p.id} className="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition group flex flex-col justify-between">
              <div>
                <div className="h-52 bg-gradient-to-br from-gray-100 to-gray-200 flex items-center justify-center text-6xl group-hover:scale-105 transition-transform">{p.emoji || itemIcon}</div>
                <div className="p-6">
                  <div className="flex items-center gap-2">
                    <h3 className="font-bold text-xl">{p.name}</h3>
                    {p.badge && <span className="text-xs px-2 py-0.5 rounded-full bg-blue-100 text-blue-800">{p.badge}</span>}
                  </div>
                  <p className="text-gray-500 mt-2 text-sm">{p.desc}</p>
                </div>
              </div>
              <div className="p-6 pt-0">
                <div className="flex justify-between items-center mt-5">
                  <span className="text-xl font-bold" style={{ color: theme.primary }}>
                    {p.price > 0 ? `$${p.price}` : 'Free/Inquire'}
                  </span>
                  <button
                    type="button"
                    onClick={() => addToCart(p)}
                    className="px-5 py-2 text-white text-sm rounded-lg hover:opacity-90 transition"
                    style={{ backgroundColor: theme.primary }}
                  >
                    {ctaText}
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
"""


def _package_json(name: str) -> str:
    return json.dumps(
        {
            "name": name,
            "private": True,
            "version": "1.0.0",
            "type": "module",
            "scripts": {"dev": "vite", "build": "vite build", "preview": "vite preview"},
            "dependencies": {"react": "^18.3.1", "react-dom": "^18.3.1", "react-router-dom": "^6.28.0"},
            "devDependencies": {
                "@vitejs/plugin-react": "^4.3.4",
                "autoprefixer": "^10.4.20",
                "postcss": "^8.4.49",
                "tailwindcss": "^3.4.16",
                "vite": "^6.0.3",
            },
        },
        indent=2,
    )


def _vite_config() -> str:
    return """import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], server: { port: 5173, host: true } })
"""


def _tailwind_config() -> str:
    return """/** @type {import('tailwindcss').Config} */
export default { content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'], theme: { extend: {} }, plugins: [] }
"""


def _postcss_config() -> str:
    return "export default { plugins: { tailwindcss: {}, autoprefixer: {} } }\n"


def _index_html(title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="{title} - professional website" />
    <title>{title}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
"""


def _main_jsx() -> str:
    return """import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import App from './App'
import './index.css'
ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode><BrowserRouter><App /></BrowserRouter></React.StrictMode>
)
"""


def _index_css() -> str:
    return """@tailwind base;
@tailwind components;
@tailwind utilities;
body { margin: 0; font-family: 'Inter', system-ui, sans-serif; -webkit-font-smoothing: antialiased; }
html { scroll-behavior: smooth; }
"""
